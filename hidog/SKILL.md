---
name: hidog
description: 用 HiDOG 在本地检查扩增子双端 FASTQ、条码、参考和设计文件，准备或复跑 Cas9、Cpf1、BE、单 PE、dualPE、UMI 等分析，核对 A/B/D 归属、编辑率、基因型、耗时或交付报告。用户提到 HiDOG 安装与自测、Hi-TOM 输入、Vector Trace、HiDOG 结果差异或报告重建时使用。支持 Linux、Windows WSL 和 Apple Silicon Mac，Mac 预览版可自动安装 CLI 和自测。
---

# HiDOG

先判断用户要检查文件、运行分析，还是复核已有结果。能从指定文件和记录核实的信息直接读取。仅补问影响分析且仍缺失的实验条件。用用户的语言回答，先说结论和证据范围。

## 选择最短路径

| 用户目标 | 执行方式 |
|---|---|
| 安装、升级、排障 | 先查下方环境表和[版本说明](references/usage.md)。安装入口见 [INSTALL.md](https://github.com/ZJC320/hidog-skill/blob/mac-v11.2.0-rc.5-preview.1/INSTALL.md)。 |
| 只检查输入 | 读[输入规范](references/input-format.md)，核对清单，列出缺失文件。参数完整时用 `validate`。止于预检。 |
| 新建分析方案 | 按 [Mac 计划](references/plan.md) 或 [Linux / WSL 计划](references/prepare-confirm.md) 生成并展示方案。用户确认后执行 `run-plan`。 |
| 按原参数复跑 | 核对版本、输入摘要、参数和统计口径。已有明确授权且方案不变时用 `analyze`，输出到新目录。 |
| 查差异、补报告、验交付 | 先读 [Mac 结果](references/results.md) 或 [Linux / WSL 报告](references/reporting.md)。优先核对现有证据，补报告用 `report`，保留旧报告。 |

## 确认实际执行环境

路径相对本文件所在目录。先用 `bash scripts/agent.sh version` 和 `bash scripts/agent.sh check`。只有短版本 `11.2.0` 时不能推断候选版本。只读查阅已有文件无需安装。无本地执行能力时说明哪些步骤尚未执行。

| 环境 | 操作 |
|---|---|
| Apple Silicon Mac | macOS 14+、原生 arm64。`setup` 可自动下载带 SHA-256 校验的编译版 CLI 和依赖，复用兼容的 rc.5 mac2。保留无关同名入口。 |
| Linux / WSL x86_64 | 安装或切换版本须获授权。`setup` 安装或复用 rc.4、准备报告环境并自测。传入 Linux 绝对路径。 |
| Windows PowerShell | 从本目录调用 `.\scripts\agent.ps1 -Action check`。固定同一 WSL 发行版，按数组传参，立即检查 `$LASTEXITCODE`。后台运行见 [WSL 计划](references/prepare-confirm.md)。 |

Mac 预览版 `1.4.0-preview.1` 首次安装前说明联网来源、建议预留 3 GB，以及 CLI 暂无 Developer ID 签名和 Apple 公证。取得安装许可后从此目录执行 `bash scripts/agent.sh setup`。不用 `sudo`。若安全策略拦截或校验失败，停止并报告具体原因，勿绕过限制。稳定版 `1.3.0` 仅复用已配置的 mac2。

安装器已执行自测时直接核验该次结果，否则在授权后执行 `setup`。确认退出码为零、出现 `SELFTEST PASS`，并核对[合成示例](examples/README.md)的 40 对归属、20 对编辑、50%。记录实际版本与日志位置。自测不代表真实文库验收。

## 运行与交付

1. 核对未编辑参考、样品与条码、读段结构、模式和设计。Hi-TOM 预设仅适用于已确认的标准 96 孔、未剪切、非 UMI 文库。布局不符或 guide 对应关系不清时，按[异常排查](references/analysis-experience.md)处理。禁止猜测孔位、方向或调整阈值来通过检查。
2. 使用 `bash scripts/agent.sh run --help` 核对核心参数。标准双端流程使用 `bash scripts/agent.sh analyze [报告选项] -- <逐项参数>`，仅检查则用 `validate`。表格输入、Vector Trace 和续跑需单独核对对应帮助。`run` 直通原生核心，缺少增强预检和报告。
3. 新方案应列出文库、输入、布局、非默认参数、资源和输出位置。使用本次确认的完整摘要。文件或参数变化时重新准备，摘要本身不能证明用户已确认。不要执行数据目录、归档或历史结果内附带的脚本。
4. 每个文库单列状态、版本、耗时、核对数量、差异及报告路径。检查退出码、完成记录和适用的 `verify-delivery`。注明原始证据、推断和未核实项，旧结果不能记作复跑。
5. 正式编辑率取同一统计范围的 Stats。分开报告 hard-only、hard_plus_rescued 以及 read 与 UMI family。保留 NA 与低深度警告。等位展示比例不能代替正式频率，总编辑率不能代替精准编辑率。UMI 分析保留全量输入。
6. 使用新的输出目录。保留原件、历史结果、日志和中间文件。未经授权不安装软件、不清理、不上传。
