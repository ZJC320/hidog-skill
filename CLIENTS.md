# 选择客户端

优先使用[统一安装流程](INSTALL.md)。需要本地文件访问权和执行命令的能力。仅能聊天或访问云端工作区的会话无法直接处理本机数据。

| 客户端 | 注册方式 | 验收重点 |
| --- | --- | --- |
| Codex | Bash 选 `--client codex`，PowerShell 选 `-Client codex` | 新会话用 `$hidog` 检查环境，核实实际启动器与自测记录 |
| Claude Code | Bash 选 `--client claude`，PowerShell 选 `-Client claude` | 在运行 Claude Code 的同一环境中安装，使用 `/hidog` |
| 其他本地 Agent | 支持目录导入时选择 `hidog/`，或用 `--skills-dir` 指定技能父目录 | 核对 `SKILL.md`、`scripts/`、`references/`、`profiles/` 和 `examples/` 都存在 |

## 使用独立客户端包

[GitHub Releases](https://github.com/ZJC320/hidog-skill/releases) 中的客户端 ZIP 与同版本 SHA-256 成对使用。不同版本的系统支持有差异。Mac 适配始于 Skill 1.3.0，需预先配置 HiDOG rc.5 mac2。

- **Claude Code** 的独立包需要完整解压。使用包内 `install-claude.sh` 或 `install-claude.cmd` 注册，已有同名技能会保留。随后从技能目录运行 `setup` 验证。
- **WorkBuddy** 在支持技能导入的版本中上传 `hidog-workbuddy-*.zip`，确认授权在本机执行命令。
- **豆包工作电脑版** 的 `hidog-doubao-work-preview-*.zip` 是兼容预览，仅适用于支持自定义技能和本地执行的版本。尚未完成真实客户端验收。

导入成功后用[合成示例](hidog/examples/README.md)核对数值与报告。工作站之间迁移时，重新核对平台、版本和输入清单。未经授权不要上传 FASTQ、项目报告或日志。
