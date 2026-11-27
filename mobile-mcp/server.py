"""Local-only development MCP server; production hosting is not configured."""
from typing import Any, Annotated
from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from verifier import verify, compare
from transport import make_app

mcp = FastMCP("GRF Work Verification", host="127.0.0.1", port=8765,
              stateless_http=True, json_response=True)
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                            idempotentHint=True, openWorldHint=False)

@mcp.tool(annotations=READ_ONLY)
def grf_verify_acceptance_criteria(
    artifact: Annotated[Any, Field(description="Actual structured JSON artifact to check; not a summary or a fabricated claim of success. Example: {\"total\":3,\"approved\":true}.")],
    rules: Annotated[list[dict[str,Any]], Field(description="User-approved acceptance rules. Each contains unique id, RFC 6901 path, op (exists, equals, nonempty, min, max, length, unique), and value only for equals/min/max/length. Example: [{\"id\":\"total\",\"path\":\"/total\",\"op\":\"min\",\"value\":3}].",min_length=1,max_length=50)]
) -> dict:
    """Use when the user wants deterministic acceptance checks, evidence of completion, or repeatable verification of an AI-generated JSON report, calculation output, data transformation or deliverable against explicit structured criteria. Returns per-rule results and reproducible content hashes. Do not use for arbitrary code execution, factual source verification, subjective quality, hidden files or claims about external actions. A PASS applies only to supplied JSON and rules, not overall task correctness."""
    return verify(artifact,rules)

@mcp.tool(annotations=READ_ONLY)
def grf_check_protected_values(
    baseline: Annotated[Any, Field(description="Actual previously accepted JSON artifact, not reconstructed from memory.")],
    candidate: Annotated[Any, Field(description="Actual revised JSON artifact to compare against the baseline.")],
    protected_paths: Annotated[list[str], Field(description="1-50 RFC 6901 paths whose exact JSON values must remain unchanged, e.g. /customer/id, /totals/net. Empty string means entire artifact.",min_length=1,max_length=50)]
) -> dict:
    """Use when a user wants to prevent repeat mistakes or unintended regressions in a structured AI deliverable by comparing specific protected values with a known-good baseline. Returns deterministic pass/fail for each protected path and baseline/candidate hashes. Do not use without an actual supplied baseline, to claim all code behavior is preserved, to inspect external files, or to enforce rules outside this check."""
    return compare(baseline,candidate,protected_paths)

app = make_app(mcp.streamable_http_app())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
