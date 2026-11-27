import asyncio
import unittest
import httpx
from transport import Ingress

async def echo(scope,receive,send):
    msg=await receive()
    await send({"type":"http.response.start","status":200,"headers":[]})
    await send({"type":"http.response.body","body":msg["body"]})

class IngressTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.app=Ingress(echo,max_bytes=80,max_requests=3)
        self.client=httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),base_url="http://test")
    async def asyncTearDown(self): await self.client.aclose()
    async def test_size_header(self):
        r=await self.client.post("/mcp",json={"text":"x"*100})
        self.assertEqual(r.status_code,413)
    async def test_chunked_size(self):
        async def chunks():
            yield b'{"a":"'
            yield b'x'*100
            yield b'"}'
        r=await self.client.post("/mcp",content=chunks(),headers={"content-type":"application/json"})
        self.assertEqual(r.status_code,413)
    async def test_type_and_encoding(self):
        self.assertEqual((await self.client.post("/mcp",content=b'{}')).status_code,415)
        self.assertEqual((await self.client.post("/mcp",json={},headers={"content-encoding":"gzip"})).status_code,415)
    async def test_rate(self):
        for i in range(3): self.assertEqual((await self.client.post("/mcp",json={})).status_code,200)
        self.assertEqual((await self.client.post("/mcp",json={})).status_code,429)
        self.assertEqual((await self.client.get("/healthz")).status_code,200)
    async def test_routes(self):
        self.assertEqual((await self.client.get("/mcp")).status_code,405)
        self.assertEqual((await self.client.get("/.well-known/openai-apps-challenge")).status_code,404)
        self.assertEqual((await self.client.get("/admin")).status_code,404)
    async def test_challenge(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"challenge"
            p.write_bytes(b"example-test-token")
            self.app.challenge_file=p
            r=await self.client.get("/.well-known/openai-apps-challenge")
            self.assertEqual(r.content,b"example-test-token")
            self.assertEqual(r.headers["content-type"],"text/plain")
            p.write_bytes(b"bad\n")
            self.assertEqual((await self.client.get("/.well-known/openai-apps-challenge")).status_code,404)
    async def test_depth(self):
        self.app.max_bytes=1000
        r=await self.client.post("/mcp",content=b"["*41+b"]"*41,headers={"content-type":"application/json"})
        self.assertEqual(r.status_code,400)
        r=await self.client.post("/mcp",json="["*60)
        self.assertEqual(r.status_code,200)
    async def test_rate_recovers(self):
        t=[0]
        self.app.clock=lambda:t[0]
        self.app.max_requests=1
        self.assertEqual((await self.client.post("/mcp",json={})).status_code,200)
        self.assertEqual((await self.client.post("/mcp",json={})).status_code,429)
        t[0]=61
        self.assertEqual((await self.client.post("/mcp",json={})).status_code,200)
