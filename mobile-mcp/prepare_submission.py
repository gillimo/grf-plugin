"""Build a combined package only for a real, reachable MCP endpoint."""
import argparse, asyncio, hashlib, json, re, zipfile
from pathlib import Path
from urllib.parse import urlsplit
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"plugins/grf"
TOOLS={"grf_verify_acceptance_criteria","grf_check_protected_values"}

def https_url(raw, mcp=False):
    u=urlsplit(raw)
    if u.scheme!="https" or not u.hostname or u.username or u.password or u.fragment or u.query:
        raise ValueError("Supply a clean public HTTPS URL")
    if u.hostname=="localhost" or u.hostname.endswith((".local",".invalid",".example",".test")) or "." not in u.hostname:
        raise ValueError("Use a stable hosted origin")
    if mcp and u.path!="/mcp": raise ValueError("Endpoint must end in /mcp")
    return raw

async def probe(url):
    async with streamable_http_client(url) as (read,write,_):
        async with ClientSession(read,write) as c:
            await c.initialize()
            tools=(await c.list_tools()).tools
            if {t.name for t in tools}!=TOOLS: raise ValueError("Unexpected advertised tool list")
            for t in tools:
                if not t.annotations or not t.annotations.readOnlyHint or t.annotations.destructiveHint or t.annotations.openWorldHint: raise ValueError("Unexpected tool annotations")
            r=await c.call_tool("grf_verify_acceptance_criteria",{"artifact":{"total":7},"rules":[{"id":"minimum","path":"/total","op":"min","value":7}]})
            value=r.structuredContent or json.loads(r.content[0].text)
            if r.isError or value.get("result",value).get("status")!="PASS": raise ValueError("Remote acceptance smoke test failed")

def metadata(url,demo=None):
    m=json.loads((SOURCE/"plugin.json").read_text(encoding="utf-8"))
    m["version"]="0.2.0"
    m["description"]="AI work verification and software project governance: deterministic acceptance checks for structured JSON deliverables, protected-value regression checks, and execution-enabled GRF software workflows."
    m["keywords"]=["AI reliability","work verification","acceptance criteria","acceptance testing","regression prevention","regression testing","AI mistakes","data validation","JSON validation","protected values","verify AI output","completion evidence","persistent project instructions","resumable sessions","software quality","GRF","Runtime Forge"]
    x=m["extensions"]["com.openai"]
    i=x["interface"]
    i["shortDescription"]="Verify AI work and revisions"
    i["longDescription"]="GRF by Runtime Forge checks structured JSON deliverables against explicit acceptance criteria and detects changes to protected values using a supplied known-good baseline. The hosted read-only tools return per-rule pass/fail results and content hashes. Use them to verify data transformations, report fields, and unchanged values in revisions. They do not verify external facts or actions, run arbitrary code, store sessions, or certify overall correctness. The bundled GRF software workflow also supports project-local acceptance checks and resumable sessions in execution-enabled environments with Python 3.11+; ordinary chat cannot run that local workflow. Existing non-GRF projects require reviewed adoption. GRF is not global memory or an operating-system sandbox."
    i["capabilities"]=["Verify structured JSON acceptance criteria","Compare protected values with a baseline","Return per-rule results and content hashes","Initialize GRF software projects with execution access","Resume existing GRF software sessions with execution access"]
    i["defaultPrompt"]=["Verify this JSON report against my acceptance criteria.","Check whether a revision changed previously approved values.","Set up persistent regression checks for a new coding project."]
    i["privacyPolicyURL"]="https://github.com/gillimo/grf-plugin/blob/main/PRIVACY.md"
    i["termsOfServiceURL"]="https://github.com/gillimo/grf-plugin/blob/main/TERMS.md"
    x["review"]={"test_cases":json.loads((ROOT/"mobile-mcp/review-cases.json").read_text()),"commerce":False,"commerce_description":"No purchases, payments or financial transactions."}
    if demo: x["review"]["demo_recording_url"]=https_url(demo)
    x["publication"]["release_notes"]="Initial MCP-inclusive candidate: deterministic hosted verification plus bundled GRF software workflow."
    c={"$schema":"https://agent-plugins.org/schemas/1.0.0/mcp.schema.json","mcpServers":{"grf-verification":{"type":"streamable-http","url":https_url(url,True),"extensions":{"com.openai":{"auth":{"type":"none"}}}}}}
    return m,c

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--endpoint",required=True)
    p.add_argument("--demo-url",required=True,help="Reviewer-accessible recording of actual working ChatGPT integration")
    a=p.parse_args()
    m,c=metadata(a.endpoint,a.demo_url)
    asyncio.run(probe(a.endpoint))
    # Verify that public policy URLs are accessible; this does not verify policy accuracy.
    for key in ("privacyPolicyURL","termsOfServiceURL"):
        r=httpx.get(m["extensions"]["com.openai"]["interface"][key],follow_redirects=True,timeout=10)
        r.raise_for_status()
    out=ROOT/"dist/grf-0.2.0-mcp.zip"
    manifest=json.loads((SOURCE/"skills/grf-build/assets/runtime/MANIFEST.json").read_text())
    for name,sha in manifest["files"].items():
        assert hashlib.sha256((SOURCE/"skills/grf-build/assets/runtime"/name).read_bytes()).hexdigest()==sha
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for path in sorted(SOURCE.rglob("*")):
            if path.is_file() and path.name!="plugin.json" and "__pycache__" not in path.parts and path.suffix!=".pyc":
                z.write(path,path.relative_to(SOURCE).as_posix())
        z.writestr("plugin.json",json.dumps(m,indent=2))
        z.writestr("mcp.json",json.dumps(c,indent=2))
    print(out,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=="__main__": main()
