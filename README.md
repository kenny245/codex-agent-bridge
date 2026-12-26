# Codex Agent Bridge

[简体中文](README.zh-CN.md) · [MIT License](LICENSE)

Two Windows skills let Codex hand off short text tasks to **DeepSeek Harness** and engineering tasks to **Google Antigravity**. Codex chooses the model and reasoning effort available for each Antigravity task, then checks the result.

两个 Windows 版 Codex 技能，分别用 DeepSeek Harness 处理短文本，用 Google Antigravity 审查、修改和测试代码。Codex 负责选型和验收。

| Skill | Try asking Codex |
| --- | --- |
| [`$deepseek-harness`](skills/deepseek-harness/SKILL.md) | “Extract the dates from these public release notes as a JSON array.” |
| [`$antigravity`](skills/antigravity/SKILL.md) | “Review the parser in `src` for edge cases. Leave the files unchanged.” |

## Install

Use Windows, PowerShell 7, Python 3.10+ and Codex. Install and sign in to the tools you want to use. DeepSeek Harness needs its desktop CLI and [Antigravity CLI](https://antigravity.google/docs/cli/headless) needs a working `agy` login. The Python wrappers use only the standard library.

```powershell
git clone https://github.com/kenny245/codex-agent-bridge.git
cd codex-agent-bridge
./install.ps1
```

The installer copies both skills into `$CODEX_HOME/skills` or `~/.codex/skills` and skips existing folders. Pass `-Skill antigravity` or `-Skill deepseek-harness` to install one. Start a new Codex session and name a skill in your prompt.

The scripts check common Windows locations and PATH. For custom installs, set `CODEX_DSH_CLI` to the full path of `dsh.cmd` and/or `CODEX_AGY_CLI` to `agy.exe` in the environment used to start Codex.

## Routing and access

For automatic routing, review the [example rules](examples/AGENTS.example.md) and copy the parts you want into your project’s `AGENTS.md`. The installer leaves existing instructions alone.

- DeepSeek runs a text-only request from a temporary directory using a per-call profile.
- Antigravity accepts any available model ID. Supply a workspace for read-only review, add `--edit` for changes, and use `--check` only for trusted project commands. [See the examples](skills/antigravity/SKILL.md).
- Prompts and accessible project content may reach the selected provider, consume quota and appear in its history. Share only approved material. Review diffs and rerun checks yourself.

Run the offline tests with `python -m unittest discover -s tests -v`. This independent project distributes the skills only. Vendor software and accounts are separate.
