---
name: grf-chat-continuity
description: Use when someone asks to continue, resume, pick up, or carry a task across chat turns or a later session, especially ordinary or mobile chat without a repository or executor; create a portable task checkpoint from the conversation. Not for unrelated information questions or actual local project lifecycle commands.
---

# Continue a task in chat

Keep doing the user's task in this conversation when possible. When a checkpoint will help a later turn, return a compact Markdown artifact they can copy or paste. No project, terminal, GRF installation, new mobile app, or backend account is required.

1. Recover only decisions and facts present in the conversation or supplied files. Separate confirmed decisions from open questions; don't invent progress or claim durable storage outside the chat.
2. Preserve the same task and its unfinished state. Summarize the intended outcome, constraints, completed work with evidence source, current blocker (if any), and the smallest concrete next action.
3. Add a few observable acceptance criteria that fit the task. Label them as planned/pending until actually checked. For mobile development or other work without a device/executor, define useful manual or later-executable checks but do not claim they ran.
4. If the user requests GRF or a format artifact, use the portable `grf.public-document/v1` envelope from `grf-markdown-workflows`. Otherwise return plain Markdown without imposing branding.
5. End with the useful continuation itself, not generic setup instructions. State where it can be resumed: in this chat if the session remains available, or by pasting the checkpoint into a later chat. Do not imply plugin context or chat history is guaranteed to persist across accounts/devices.

A conversational checkpoint is a continuity aid, not a GRF executable session, hashed receipt, saved project file, or proof of regression testing. For a real local project and available executor, route only its lifecycle actions to `grf-build`.
