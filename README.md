![HiDOG Skill · Local workflows for Codex and Claude Code](assets/hidog-skill.svg)

# HiDOG Skill

**把 HiDOG 分析带到你的本地终端。** 在 Codex 或 Claude Code 中说明要做的实验，Skill 会核对双端 FASTQ、条码和参考文件，整理可审阅的运行方案，再调用本机 HiDOG。结果可以追溯到每个样品、每条参考的归属数与编辑数。

[安装与自测](INSTALL.md) · [输入规范](hidog/references/input-format.md) · [合成示例](hidog/examples/README.md) · [客户端支持](CLIENTS.md) · [更新记录](RELEASE_NOTES.md)

## 在 Mac 上开始

**Apple Silicon · macOS 14 及以上**　[预览版 1.4.0-preview.1](https://github.com/ZJC320/hidog-skill/releases/tag/mac-v11.2.0-rc.5-preview.1) 可以在新 Mac 上自动安装 CLI、Python 和分析工具，完成环境检查与合成自测。无需预装 Git、Python 或编译器。首次安装需要联网，建议预留 3 GB 空间。

[下载通用 ZIP](https://github.com/ZJC320/hidog-skill/releases/download/mac-v11.2.0-rc.5-preview.1/hidog-skill-1.4.0-preview.1.zip) · [SHA-256](https://github.com/ZJC320/hidog-skill/releases/download/mac-v11.2.0-rc.5-preview.1/hidog-skill-1.4.0-preview.1.zip.sha256) · [稳定版 1.3.0](https://github.com/ZJC320/hidog-skill/releases/tag/skill-v1.3.0)（Mac 需已有 rc.5 mac2）

> **预览版说明**　Mac CLI 尚未使用 Developer ID 签名或通过 Apple 公证。若系统拦截，请停止并保留提示，勿绕过安全检查。

把下面这句话发给有本地终端权限的助手即可。

> 请按 https://github.com/ZJC320/hidog-skill/blob/mac-v11.2.0-rc.5-preview.1/INSTALL.md 检查我的 Mac。说明需要下载的程序和预览版限制，征得我同意后安装 HiDOG Skill 并完成合成自测。

也可以[校验并解压通用包](INSTALL.md)后，在解压目录中按客户端选一条命令。

```bash
bash install-skill.sh --client codex
# 或
bash install-skill.sh --client claude
```

自测通过时会显示 `SELFTEST PASS`。两份 Stats 各为 **40 对归属、20 对编辑、50% 编辑率**。示例只使用合成数据。

## 你可以这样提问

| 目标 | 发给助手的请求 |
| --- | --- |
| 检查输入 | “检查这个文库的 R1、R2、条码和参考文件。按清单核对，先告诉我还缺什么。” |
| 准备分析 | “从实验记录提取建库布局和编辑模式，列出使用的默认值，给我看分析计划。” |
| 复核结果 | “按样品和参考比较两次 Stats。先看 A/B/D 归属与分母，再解释编辑率差异。” |
| 补交报告 | “从已完成的结果生成一份新报告，检查链接、表格和低深度警告，保留原目录。” |

## 支持的环境

| 平台 | 运行方式 | 参考 |
| --- | --- | --- |
| Apple Silicon Mac | 预览版在原生 arm64 终端中安装编译版 CLI，也可复用兼容的 rc.5 mac2。 | [准备计划](hidog/references/plan.md) · [结果核验](hidog/references/results.md) |
| Linux x86_64 | 在 glibc 2.31 及以上环境中安装或复用 rc.4 编译版和报告环境。 | [分析流程](hidog/references/prepare-confirm.md) · [报告说明](hidog/references/reporting.md) |
| Windows + WSL | PowerShell 传递参数与路径，在选定的 x86_64 Linux 发行版内执行。 | [Windows 长任务](hidog/references/prepare-confirm.md#Windows-长任务) |

已在本机配置 HiDOG 时，可从本仓库根目录检查入口。Windows 原生终端请用 [PowerShell 入口](INSTALL.md)。

```bash
bash hidog/scripts/agent.sh version
bash hidog/scripts/agent.sh check
```

## 从哪里开始读报告

先看样品的拆样量，再看目标组内的 A/B/D 分配。正式编辑频率以同一范围内的 Stats 为准，按 Modified / Assigned 核对。双 UMI 分析单独报告家族层面的结果。单 PE 和 dualPE 的精准产物需要另查专项证据。

[模式与统计口径](hidog/references/usage.md) · [异常排查](hidog/references/analysis-experience.md) · [Skill 工作说明](hidog/SKILL.md)

**数据边界**　HiDOG 在本机处理测序文件。安装可能需要联网。向助手提供文件前，请核实客户端的访问权限和隐私设置。报告可能包含样品名、序列和本机路径，分享前请复核。
