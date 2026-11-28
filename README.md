# GRF for ChatGPT Work and Codex

Turn Markdown into actionable tasks and preserve unfinished work in chat. When an executor is available, protect working behavior with real checks and completion evidence.

GRF is a cooperative workflow runner. This plugin packages the public GRF 0.4.1 runtime and instructions for using it in an execution-enabled assistant environment. It does not intercept every host tool call, grant new execution permissions, or include the private hosted evaluator.

## Example requests

- Build this with GRF and preserve working behavior.
- This bug keeps coming back. Add a regression check in my GRF project.
- Resume my GRF build and verify its current state.

## Portable chat and Markdown tasks

Supply notes, a runbook, or instructions and ask for an actionable task or GRF document. The portable skills return the artifact, acceptance criteria, and a clear evidence state in the conversation. A continuity checkpoint preserves only the decisions actually visible in that conversation. No terminal, repository, backend signup, or new mobile app is needed. Portable reasoning is not an executed test or an external save.

## Optional executable project workflow

The optional project workflow requires Python 3.11+ and filesystem/command execution access. Local mode needs no service enrollment or extra Python dependencies. Creating projects uses a new directory; existing GRF projects retain their own pinned runtime. Existing projects without GRF need a reviewed adoption plan. Plain chat can produce portable task documents and checkpoints; it cannot run the optional project checks without execution tools.

The workflow signs into a durable session, establishes a failing baseline, implements real behavior assertions, runs checks, records nonempty evidence, and signs out only after fresh checks and evidence verification pass. Preserve the gitignored .grf/ directory separately if you need sessions across machines.

## Install and publication

The plugin package is plugins/grf/. The repository marketplace is .agents/plugins/marketplace.json; its plugin source path is relative to the repository root. Import this repository through a supported marketplace flow or use the packaged release with the plugin submission portal. Availability of repo imports depends on your surface and workspace.

A GitHub release is not a public ChatGPT Directory listing. Directory availability requires upload, scans, review, approval, and publication through the publisher's OpenAI account. Check that account's actual status; this repository does not assert approval.

## Development

Run python -m unittest discover -s tests -v and python scripts/package_plugin.py. The packaging script validates bundled hashes and creates the submission ZIP in dist/. The ZIP contains plugin files at its root, excluding tests, source-control files, and temporary state.

The bundled runtime is unchanged from gillimo/grf-downstream commit 1163e1f076f8a216555e537f9bd204a3c1f4f443. Its consistency manifest is plugins/grf/skills/grf-build/assets/runtime/MANIFEST.json. That checksum manifest is not publisher authentication. Review upstream changes before updating the pinned copy.

## Privacy and support

See [PRIVACY.md](PRIVACY.md), [LICENSE](LICENSE), and the [issue tracker](https://github.com/gillimo/grf-plugin/issues). Never submit credentials or private project data in issues.

## Capability and discovery reference

See [AI reliability and executable project governance](docs/discovery.md) for task-specific answers and limitations.

Latest public GRF runtime source: https://github.com/gillimo/grf-downstream/tree/main
