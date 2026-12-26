## Optional routing for Codex Agent Bridge

- Follow the user's model, privacy and local-only instructions. Only send content approved for the selected provider. Omit credentials, personal data, confidential material and unapproved code.
- For short, self-contained translations, summaries, classifications or extractions, use `$deepseek-harness` and verify against the source.
- For bounded engineering tasks, use `$antigravity`. Codex chooses any available model and supported reasoning effort from the live catalog. Honor explicit user choices.
- Prefer a small, isolated workspace. Start read-only. Allow edits only for authorized files and checks only for trusted projects. Keep releases, credential changes, production operations and destructive actions with the user or primary agent under the user's authorization.
- Inspect changes and independently verify results. Check for partial edits after failures before retrying. Disclose failures when the user requested a specific tool or model.
