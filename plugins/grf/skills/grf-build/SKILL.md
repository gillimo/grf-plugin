---
name: grf-build
description: Use only for an actual local software project with filesystem execution available. For Markdown-only task planning or chat continuation without an executor, use grf-markdown-workflows or grf-chat-continuity. Use when a user wants to stop recurring AI coding mistakes, keep fixed bugs from returning, protect working code from regressions, maintain persistent project rules with executable checks, resume an interrupted GRF project, or verify software completion with actual test evidence. Initialize new projects, resume existing GRF projects, or plan reviewed adoption for existing projects. Real checks require Python 3.11+ and filesystem execution. Do not use for unrelated tasks, global chat memory, generic one-off coding help, or host-wide enforcement.
---

# Build with GRF

Use actual project checks and receipts as evidence. Match the user's goal and existing project constraints. Do not equate installing this workflow with automatic interception of host tool calls.

## Check the execution environment

Locate this skill's assets/runtime/ directory using the skill's absolute location. Treat it as read-only. Require Python 3.11+ and filesystem/command execution tools. If absent, explain that checks cannot run on this surface; provide setup guidance without reporting a governed build or passing checks.

Use the bundled 0.4.1 runtime. Do not fetch unpinned latest code or install dependencies for local mode. Before first initialization, compare every file listed in assets/runtime/MANIFEST.json against its SHA-256. The bundled manifest checks consistency, not publisher identity. Stop on a mismatch.

## Locate the project and session

Inspect the selected project for project.grf, AGENTS.grf, grf.py, .grf-runtime/, and .grf/. Read the project's existing instructions before editing. Preserve unrelated changes.

For an existing GRF project, use its own pinned runner, not this plugin's runtime. Read AGENTS.grf and project.grf, then run from its root:

    python grf.py session status

Resume unfinished work with python grf.py session resume. Never replace an active session. A completed but unsigned-out session needs evidence verification and sign-out before another task; do not silently reopen it or alter its evidence.

For a new project, choose a new directory under the task's authorized project location and run the bundled starter with an absolute path:

    python /ABSOLUTE/SKILL/assets/runtime/grf_starter.py init /ABSOLUTE/NEW_PROJECT --intent "Concrete user outcome"

Replace the example paths. The starter refuses existing directories. Read the generated AGENTS.grf and project.grf. The new directory must have an existing parent. Then sign in from the new project root:

    python grf.py session sign-in --task "Concrete implementation task"
    python grf.py check

The initial acceptance check must fail. Preserve that result as the baseline.

For an existing project without GRF, do not run init over it or silently move its files. Explain that this version initializes new projects and resumes existing GRF projects. Prepare a reviewed adoption plan identifying all generated files and collisions before integrating; treat adoption as unverified until actual checks run in the target project.

## Protect behavior while implementing

Identify the concrete behavior to preserve. Replace the generated failing placeholder with assertions against actual application output. For a bug fix, reproduce the failure with the check before making the fix when feasible, then demonstrate the check passes afterward. A test runner exiting zero with no discovered assertions is insufficient.

Keep REG-PROJECT-ACCEPTANCE and all check IDs already bound at sign-in. Add named checks to project.grf with IDs of the form REG-UPPERCASE-NAME, nonempty argv arrays, and integer timeout_seconds from 1 through 3600. {python} selects the current interpreter. Shell expansion does not occur. Preserve scope, existing regressions, admission settings, and runtime pins. Do not weaken checks, redefine expected behavior, change remote mode to local, or rewrite pins merely to obtain PASS. User-authorized requirement changes may need corresponding reviewed check changes; state their effect.

Implement the requested work and run python grf.py check after relevant edits. Inspect the receipt's actual checks and failures. Resolve failures in the implementation or explicitly report the blocker. Do not invent a passing receipt or create evidence containing only an assertion of success.

## Finish with evidence

Keep evidence inside the project. Use nonempty application artifacts or actual test reports that substantiate the requested behavior. After implementation, run:

    python grf.py check
    python grf.py session complete --evidence PATH_TO_REAL_EVIDENCE --summary "Concrete verified result"
    python grf.py session sign-out

Replace the evidence path and summary. Repeat --evidence for additional files. Completion and sign-out rerun checks; sign-out also checks evidence has not changed. Report completion only if those commands succeed. If blocked or interrupted, leave the session resumable and report the actual state and next step. Never delete a writer lock without confirming its writer is no longer running.

Preserve .grf/ session state, event history and receipts using the environment's supported durable project storage. It is gitignored by default; committing source alone does not preserve session state. Warn about missing state when resuming from a new checkout. Keep credentials private and excluded from commits and deliverables.

## Boundaries

Use local mode without a hosted service. Remote admission requires separately issued enrollment; follow the existing project's verified configuration and fail closed on denial, unavailable service, or missing credentials. Do not request private keys in chat. No shared credentials, hosted evaluator, production service address, or enrollment are bundled.

Describe the result precisely: checks executed, behaviors verified, and remaining limitations. This is a cooperative workflow and explicit command runner, not an OS sandbox, immutable policy store, or host-wide enforcement hook. Scope prose is guidance. Project owners can modify checks and runtime. A receipt records what ran and its result; it does not prove test quality or arbitrary correctness. Installing this plugin does not grant tools or make GRF global across every conversation.
