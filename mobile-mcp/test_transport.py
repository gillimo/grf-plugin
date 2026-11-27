"""Real localhost HTTP MCP smoke test; no public listener."""
import asyncio,json,socket,subprocess,sys,time,unittest
from pathlib import Path
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

class TransportTest(unittest.TestCase):
    def test_http_discovery_and_invocation(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1",0))
            port=s.getsockname()[1]
        root=Path(__file__).resolve().parent
        proc=subprocess.Popen([sys.executable,"-c",f"import uvicorn; from server import mcp; uvicorn.run(mcp.streamable_http_app(),host='127.0.0.1',port={port},log_level='warning')"],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                if proc.poll() is not None: self.fail("MCP server exited before readiness")
                try:
                    with socket.create_connection(("127.0.0.1",port),timeout=.1): break
                except OSError: time.sleep(.1)
            else: self.fail("MCP server not ready")
            async def run():
                async with streamable_http_client(f"http://127.0.0.1:{port}/mcp") as (read,write,_):
                    async with ClientSession(read,write) as client:
                        await client.initialize()
                        tools=(await client.list_tools()).tools
                        self.assertEqual({t.name for t in tools},{"grf_verify_acceptance_criteria","grf_check_protected_values"})
                        self.assertTrue(all(t.annotations.readOnlyHint and not t.annotations.openWorldHint for t in tools))
                        def output(r):
                            self.assertFalse(r.isError,str(r))
                            v=r.structuredContent
                            if not v: v=json.loads(r.content[0].text)
                            return v.get("result",v)
                        r=output(await client.call_tool("grf_verify_acceptance_criteria",{"artifact":{"total":7},"rules":[{"id":"minimum","path":"/total","op":"min","value":7}]}))
                        self.assertEqual(r["status"],"PASS")
                        r=output(await client.call_tool("grf_verify_acceptance_criteria",{"artifact":{"total":6},"rules":[{"id":"minimum","path":"/total","op":"min","value":7}]}))
                        self.assertEqual(r["status"],"FAIL")
                        r=output(await client.call_tool("grf_check_protected_values",{"baseline":{"id":"a"},"candidate":{"id":"b"},"protected_paths":["/id"]}))
                        self.assertEqual(r["status"],"FAIL")
                        r=output(await client.call_tool("grf_check_protected_values",{"baseline":{"id":"a"},"candidate":{"id":"a"},"protected_paths":["/id"]}))
                        self.assertEqual(r["status"],"PASS")
            asyncio.run(run())
        finally:
            proc.terminate()
            proc.wait(timeout=10)
if __name__=="__main__": unittest.main()
