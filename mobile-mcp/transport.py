"""Bounded stateless MCP HTTP ingress; no payload logging or client identity storage."""
import asyncio
import json
import os
import time
from collections import deque
from pathlib import Path

class Ingress:
    def __init__(self, app, *, max_bytes=262144, max_requests=120, window=60, max_inflight=8, read_timeout=10, challenge_file=None, clock=time.monotonic):
        self.app=app
        self.max_bytes=max_bytes
        self.max_requests=max_requests
        self.window=window
        self.max_inflight=max_inflight
        self.read_timeout=read_timeout
        self.challenge_file=Path(challenge_file) if challenge_file else None
        self.clock=clock
        self.arrivals=deque()
        self.inflight=0
        self.counts={}

    async def reply(self, send, status, body, content_type=b"application/json", extra=()):
        if not isinstance(body,bytes):
            body=json.dumps(body,separators=(",",":")).encode()
        await send({"type":"http.response.start","status":status,"headers":[(b"content-type",content_type),(b"cache-control",b"no-store"),(b"x-content-type-options",b"nosniff"),*extra]})
        await send({"type":"http.response.body","body":body})

    async def reject(self,send,status,reason,extra=()):
        self.counts[reason]=self.counts.get(reason,0)+1
        await self.reply(send,status,{"error":reason},extra=extra)

    async def __call__(self,scope,receive,send):
        if scope["type"]!="http":
            return await self.app(scope,receive,send)
        path=scope.get("path")
        method=scope.get("method")
        if path=="/healthz" and method=="GET":
            return await self.reply(send,200,{"status":"ok","service":"grf-work-verification"})
        if path=="/.well-known/openai-apps-challenge" and method=="GET":
            try:
                if not self.challenge_file: raise FileNotFoundError()
                with self.challenge_file.open("rb") as f:
                    token=f.read(4097)
                if not token or len(token)>4096 or any(c<33 or c>126 for c in token):
                    raise ValueError()
            except (OSError,ValueError):
                return await self.reject(send,404,"challenge_not_configured")
            return await self.reply(send,200,token,b"text/plain")
        if path!="/mcp":
            return await self.reject(send,404,"not_found")
        # This server deliberately supports JSON responses and stateless POST only.
        if method!="POST":
            return await self.reject(send,405,"method_not_allowed",((b"allow",b"POST"),))
        now=self.clock()
        while self.arrivals and self.arrivals[0]<=now-self.window:
            self.arrivals.popleft()
        if len(self.arrivals)>=self.max_requests or self.inflight>=self.max_inflight:
            return await self.reject(send,429,"busy",((b"retry-after",str(self.window).encode()),))
        self.arrivals.append(now)
        self.inflight+=1
        try:
            headers=scope.get("headers",[])
            lengths=[v for k,v in headers if k==b"content-length"]
            encodings=[v.lower().strip() for k,v in headers if k==b"content-encoding"]
            types=[v.split(b";",1)[0].lower().strip() for k,v in headers if k==b"content-type"]
            if encodings and encodings!=[b"identity"]:
                return await self.reject(send,415,"unsupported_encoding")
            if types!=[b"application/json"]:
                return await self.reject(send,415,"expected_json")
            if len(lengths)>1 or (lengths and (not lengths[0].isdigit() or len(lengths[0])>12)):
                return await self.reject(send,400,"invalid_content_length")
            if lengths and int(lengths[0])>self.max_bytes:
                return await self.reject(send,413,"request_too_large")
            body=bytearray()
            async def collect():
                while True:
                    message=await receive()
                    if message["type"]=="http.disconnect": return "disconnected"
                    if message["type"]!="http.request": return "invalid_request"
                    chunk=message.get("body",b"")
                    if len(body)+len(chunk)>self.max_bytes: return "request_too_large"
                    body.extend(chunk)
                    if not message.get("more_body",False): return None
            try:
                error=await asyncio.wait_for(collect(),self.read_timeout)
            except TimeoutError:
                return await self.reject(send,408,"body_timeout")
            if error=="disconnected": return
            if error:
                return await self.reject(send,413 if error=="request_too_large" else 400,error)
            if lengths and int(lengths[0])!=len(body):
                return await self.reject(send,400,"content_length_mismatch")
            # Reject deeply nested JSON before the SDK parses it; count only unquoted brackets.
            depth=0
            quoted=escaped=False
            for byte in body:
                if quoted:
                    if escaped: escaped=False
                    elif byte==92: escaped=True
                    elif byte==34: quoted=False
                elif byte==34: quoted=True
                elif byte in (91,123):
                    depth+=1
                    if depth>40: return await self.reject(send,400,"json_depth_exceeded")
                elif byte in (93,125): depth-=1
            delivered=False
            async def replay():
                nonlocal delivered
                if not delivered:
                    delivered=True
                    return {"type":"http.request","body":bytes(body),"more_body":False}
                return await receive()
            await self.app(scope,replay,send)
        finally:
            self.inflight-=1

def make_app(app):
    return Ingress(app, challenge_file=os.getenv("GRF_CHALLENGE_FILE"))
