"""Synthetic MCP test against the CI container, not a production endpoint."""
import asyncio
import json
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def main():
    async with streamable_http_client("http://127.0.0.1:8080/mcp") as (read,write,_):
        async with ClientSession(read,write) as client:
            await client.initialize()
            tools=(await client.list_tools()).tools
            assert {t.name for t in tools}=={"grf_verify_acceptance_criteria","grf_check_protected_values"}
            r=await client.call_tool("grf_check_protected_values",{"baseline":{"id":"a"},"candidate":{"id":"b"},"protected_paths":["/id"]})
            assert not r.isError
            data=r.structuredContent or json.loads(r.content[0].text)
            assert data.get("result",data)["status"]=="FAIL", data
    r=httpx.post("http://127.0.0.1:8080/mcp",json={"payload":"x"*262145})
    assert r.status_code==413, r.status_code
    print("Linux container MCP smoke test: PASS")
if __name__=="__main__":
    asyncio.run(main())
