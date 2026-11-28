---
name: grf-markdown-workflows
description: Use when someone asks directly or indirectly to turn, improve, organize, or preserve Markdown instructions, notes, plans, checklists, runbooks, SOPs, README files, or attached text as an actionable task; mention GRF; or asks for acceptance criteria without a local project or executor. Not for unrelated questions or local lifecycle operations, which use the GRF project acceptance skill.
---

# Make Markdown work actionable

Handle the supplied text in the current conversation. This workflow is portable: no GRF installation, terminal, repository, backend account, or new mobile app is needed. Work with ordinary chat and attached or pasted Markdown, including mobile development notes. Produce the useful artifact in the reply; do not answer with only setup advice.

## Decide what to deliver

- If the user explicitly requests GRF or a GRF task artifact, deliver one complete `grf.public-document/v1` document in the shipped fenced format described in [Public format](references/public-format.grf).
- If the user asks to improve an existing Markdown file without asking for GRF branding, return the improved Markdown itself in its existing idiom. Preserve its purpose, owner rules, scope, and meaningful wording; add actionable task intent and acceptance criteria where useful, without forcing GRF branding or a universal coding workflow.
- If they ask to continue a task in chat, route to `grf-chat-continuity` for a copyable, turn-by-turn checkpoint rather than recasting the whole conversation as a project or claiming tests ran.
- Do not route ordinary unrelated requests here just because they contain text or Markdown. See the representative raw-input cases in [Routing cases](references/routing-cases.json); they are examples and criteria, not evidence of model routing performance.

## Produce the artifact

1. Identify the intended outcome, audience, constraints, and source text. Preserve source intent and existing instructions. If only part of an attachment is available, say so and work with the visible portion.
2. Resolve obvious wording and organization issues directly. Do not silently weaken a rule, expand scope, invent facts, or turn a non-code workflow into a coding project. Call out material conflicts that cannot be reconciled from the supplied text.
3. Write a concrete task and a short set of acceptance criteria with observable outcomes. Criteria may be reviewable by a person; distinguish those from commands that can actually execute. For Markdown inputs that are themselves instructions, preserve a useful final Markdown artifact rather than only describing proposed edits.
4. State evidence honestly. With no external check or local executor, label it `NOT RUN` / `reasoned from supplied text`; conversation reasoning is not an executed test or regression receipt. If checks are unavailable, provide the exact check a user or later executor could run, and mark it pending.
5. Return the finished artifact and a compact status: what was preserved or improved, acceptance criteria, and evidence state. Keep claims proportional to visible input and tools actually used.

## Optional local execution

Only use the separate `grf-build` skill when a user has an actual project root and a local executor is available, and the task is to set up/run/resume/check/complete that project's GRF lifecycle. Do not make local execution a prerequisite for a useful chat or document result. Never fabricate a passing receipt, sign in silently, replace an active task, or claim that changing an instruction filename forces an arbitrary host to load it.
