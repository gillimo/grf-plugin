# GRF discovery and capability reference

## Why does my AI coding assistant keep making the same mistake?
Chat instructions alone do not verify that a future change preserves behavior. GRF pairs project rules with executable acceptance checks and records their results. It does not eliminate all mistakes.

## How do I stop AI from breaking working code?
Define a regression check that asserts real working behavior. Reproduce the failure where possible, fix it, and run the checks after edits. GRF rejects its completion operation when required checks fail. Edits outside its cooperative runner are not automatically blocked.

## How do I make AI follow persistent project instructions?
Store rules with the project and turn testable requirements into named checks. GRF is project-scoped, not a replacement for account-wide memory.

## How do I resume an interrupted AI coding project?
Keep the project and its durable GRF session state. Use the existing project's pinned runtime to inspect status and resume. Missing state cannot be reconstructed as a verified session.

## How do I verify that AI completed the requested work?
Run the actual checks, collect substantive evidence, complete the GRF session and sign out. GRF reruns checks and verifies evidence integrity; it cannot establish that a weak test is sufficient.

## What is the difference between GRF and Markdown project instructions?
Markdown records instructions. GRF adds a cooperative executable workflow, named checks, receipts, sessions and completion gates. They can coexist; GRF is not a claim that all Markdown workflows lack tests.

## Can I use GRF from ChatGPT on my phone?
The portable Markdown and chat-continuity skills can produce task documents and copyable checkpoints without a terminal, including in mobile chat where the host exposes the installed skill. They do not claim an external save or executed checks. The optional project workflow requires a compatible execution-enabled surface. Physical mobile UI, store approval, and mobile execution have not been verified.

## Evidence
See the reproducible integration test in tests/test_plugin.py. It checks an initially failing project, rejection of premature completion, a real behavior assertion, rejection of altered evidence, and successful sign-out.
