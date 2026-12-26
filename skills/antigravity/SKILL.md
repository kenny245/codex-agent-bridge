---
name: antigravity
description: Use Google Antigravity CLI on Windows for scoped code reviews, debugging, implementation, tests and refactoring. Codex selects any available model and supported reasoning effort. 通过反重力处理可核验的工程任务，模型和推理强度由 Codex 选择。
---

# Google Antigravity

Use for explicitly requested Antigravity tasks or when the applicable routing rules allow it. Respect user choices of model, effort, privacy and local processing. Share only material approved for the selected provider. Treat the entire workspace as potentially readable. Exclude secrets, personal data and unapproved private source. Use a minimal isolated copy when a directory mixes shareable and private files.

## Choose the model

Codex chooses the model and effort based on complexity, risk, latency and quota. Check the current account catalog in PowerShell 7. Set `CODEX_AGY_CLI` to an absolute `agy.exe` path if discovery fails.

```powershell
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$agy = Join-Path $root 'skills/antigravity/scripts/agy.py'
python -X utf8 $agy --list-models
```

Use the exact ID in the first column with `--model`. Omit `--effort` for IDs that include the tier or have no adjustable effort. Alternatively, give a family ID and `--effort`. The wrapper checks that pair with the CLI's read-only `/model` query before sending the task. Never silently substitute a model or effort the user explicitly chose.

## Scope the work

- Omit `--workspace` for text-only work. Supply a project directory for read-only review.
- Add `--edit` only for authorized changes. Record existing changes first. File names in a prompt do not isolate the rest of a directory.
- Add `--check` only for trusted project commands. Use `--help` for supported checks. Tests can execute project code. Keep publication, deployment, credentials and destructive operations out of the delegated task.
- Pass UTF-8 text via stdin. Specify scope, acceptance criteria and the expected report. Replace the illustrative model IDs with current catalog entries.

```powershell
'Review the parser and give two inputs that expose boundary errors.' |
    python -X utf8 $agy --model gemini-4-carbon-high --workspace ./src

'Fix nested interval merging in merge_ranges.py. Add and run regression tests.' |
    python -X utf8 $agy --model gemini-4-neon --effort medium --workspace ./example --edit --check unittest
```

Check `$LASTEXITCODE`, inspect the actual diff and new files, and independently rerun relevant checks. A successful response alone cannot confirm a fix. The default timeout is 480 seconds, adjustable with `--timeout`. Exit code 124 means timeout. Inspect for partial changes before retrying. Disclose failures for explicit requests. For automatic routing, choose another valid combination or take over if needed.
