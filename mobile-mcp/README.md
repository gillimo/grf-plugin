# Mobile MCP verification candidate (not submitted)

This is a separate, locally testable candidate, not a replacement for the pinned GRF runtime. It exposes two deterministic, read-only tools for verifying structured JSON work against explicit acceptance criteria and comparing protected values against a known-good baseline.

The server does not execute arbitrary commands, fetch external files, persist user records, or claim that supplied data is true. A passing receipt proves only the checks actually applied to the supplied JSON; hashes are content fingerprints, not signed attestations. User must provide real artifacts and criteria. No account storage or persistent session enforcement is implemented.

Local development: install dependencies in an isolated venv, run python -m unittest discover -s mobile-mcp -v, then python mobile-mcp/server.py. Server binds loopback only. No hosting costs or changes to existing infrastructure are authorized by this prototype. Public HTTPS hosting, domain verification, request-size/rate limits at the transport boundary, privacy disclosures, authentication assessment, real ChatGPT integration tests, and review are separate release gates. Do not submit this prototype as a finished public app.

Discovery: tool names, descriptions and parameter descriptions map to repeatable work verification and regression prevention; they do not claim arbitrary code verification or account-wide memory. Test independent unbranded prompts before making discovery claims.
