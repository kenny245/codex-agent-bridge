# Codex Agent Bridge

[English](README.md) · [MIT 许可证](LICENSE)

给 Windows 上的 Codex 增加两个技能。**DeepSeek Harness** 负责翻译、摘要、分类和字段提取，**Google Antigravity** 负责代码审查、修复和测试。Codex 可以按任务选择反重力账号下任意可用模型及其支持的推理强度，并核验结果。

| 技能 | 可以这样对 Codex 说 |
| --- | --- |
| [`$deepseek-harness`](skills/deepseek-harness/SKILL.md) | 把下面这段公开更新日志里的日期提取为 JSON 数组。 |
| [`$antigravity`](skills/antigravity/SKILL.md) | 只读检查 `src` 里的解析器，找出容易遗漏的边界情况。 |

## 安装

准备 Windows、PowerShell 7、Python 3.10 及以上版本和 Codex。按需安装并登录 DeepSeek Harness 桌面端或 [Antigravity CLI](https://antigravity.google/docs/cli/headless)。Python 脚本仅使用标准库。

```powershell
git clone https://github.com/kenny245/codex-agent-bridge.git
cd codex-agent-bridge
./install.ps1
```

安装脚本把两个技能复制到 `$CODEX_HOME/skills` 或 `~/.codex/skills`，遇到同名目录会跳过。可以加 `-Skill antigravity` 或 `-Skill deepseek-harness` 只安装一个。打开新的 Codex 会话，在提示词里点名技能即可。

脚本会检查常见的 Windows 安装位置和 PATH。自定义安装时，在启动 Codex 的环境中把 `CODEX_DSH_CLI` 设为 `dsh.cmd` 的完整路径，或把 `CODEX_AGY_CLI` 设为 `agy.exe` 的完整路径。

## 自动路由与权限

如需自动路由，查看[规则示例](examples/AGENTS.example.md)，把需要的部分加入项目的 `AGENTS.md`。安装脚本会保留原有指令。

- DeepSeek 在临时目录里使用单次配置处理文本。
- 反重力默认处理输入文本。指定工作目录后可以只读审查，加 `--edit` 允许修改，加 `--check` 允许运行选定的可信检查。[查看调用示例](skills/antigravity/SKILL.md)。
- 提示词和可读取的项目内容可能发送到所选服务商，消耗账号额度并留下历史记录。请只共享允许外发的内容，独立检查改动并复跑测试。

运行 `python -m unittest discover -s tests -v` 即可离线测试。本项目由社区独立维护，仅提供技能代码，第三方软件和账号需另行准备。
