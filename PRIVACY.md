# GRF plugin privacy policy

Effective November 11, 2026. Publisher: Runtime Forge.

This policy covers the GRF plugin's portable chat skills and optional bundled local workflow and runtime. It does not cover ChatGPT, Codex, GitHub, or a separately operated GRF admission service.

## Portable chat skills
The portable skills process the text and attachments you choose to provide through your assistant platform. They return task documents and checkpoints in the conversation. They do not operate a Runtime Forge backend, create an external account, or independently transmit the conversation to Runtime Forge. The host platform processes and retains conversations and attachments under its own policies. A copyable checkpoint is not independent storage or an automatic account-wide memory service.

## Local processing and storage

GRF reads the project instructions, configured check commands, project files selected as evidence, and process output needed to run the requested checks. It writes task descriptions, session identifiers, timestamps, command arguments, captured check output, hashes, completion summaries, and receipts into the project workspace. These may contain personal information if you include it in project content or command output. Do not configure checks to print credentials or other secrets.

The local runtime contains no analytics or telemetry. In local mode, the runtime does not itself transmit project content, receipts, or check results to Runtime Forge. The host assistant and execution platform process files and commands under their own policies. User-defined commands can contact external services and have their own data practices.

## Recipients and optional remote admission

The host platform and any storage destinations you choose can receive project files and outputs as part of your requested work. GitHub receives files or issues you choose to publish there. The plugin does not automatically upload your project to GitHub or Runtime Forge.

If you independently enroll with an admission service and enable remote mode, the bundled client sends the action digest, project and policy identifiers, and grant exchange to that service. The service can observe connection metadata, certificate identity, and timing. The client does not send command text, output, or evidence content in admission requests. Digests are not encryption. That operator's separate policy governs its server retention. Enrollment is not included with this plugin, and the workflow does not ask for private keys in chat.

## Retention and controls

Local state remains until you delete or archive it, or the execution/storage platform expires it. Runtime Forge does not receive local-mode data through this runtime and therefore has no server copy to retain or delete. You control check configuration, evidence selection, backups, and removal of the local project state. Deleting state removes its resume and audit history. Copies you save to platform storage or external services follow those services' retention and deletion controls.

## Contact

Report plugin privacy questions through the issue tracker at https://github.com/gillimo/grf-plugin/issues. Do not include private project content or credentials in public issues.
