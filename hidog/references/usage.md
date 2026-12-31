# 选择运行环境和分析模式

先核对运行环境，再按[输入规范](input-format.md)确认文库、编辑工具、建库布局和输出位置。命令从含 `SKILL.md` 的目录执行。

| 环境 | 本版使用的核心 | 准备与交付 |
|---|---|---|
| Linux / WSL x86_64 | `v11.2.0-rc.4` | [准备与确认](prepare-confirm.md) · [报告与交付](reporting.md) |
| Apple Silicon Mac | `v11.2.0-rc.5` 编译版或已部署的 mac2 | [Mac 计划](plan.md) · [Mac 结果](results.md) |

## 识别实际安装的版本

核心短版本 `hidogV11.2 11.2.0` 不能区分候选版。Linux / WSL 记录实际启动器路径、版本目录、`VERSION` 和 `build-metadata.json`。Mac 用 `bash scripts/agent.sh version` 与 `"$HOME/.local/bin/hidog" version` 核对 Skill、CLI 和核心版本。预览版配套的 CLI 为 `11.2.0-rc.5-preview.1`，报告模块沿用 `1.2.8`。

- [Skill 1.4.0-preview.1](https://github.com/ZJC320/hidog-skill/releases/tag/mac-v11.2.0-rc.5-preview.1) 可在 macOS 14+ 的原生 arm64 终端中自动安装。首次使用建议预留 3 GB。明确获准后运行 `bash scripts/agent.sh setup`，从 GitHub、PyPI、conda-forge 和 bioconda 下载 CLI 与依赖，检查摘要后完成自测。已有兼容的 mac2 可直接复用。
- [稳定版 1.3.0](https://github.com/ZJC320/hidog-skill/releases/tag/skill-v1.3.0) 在 Mac 上只检查已配置的 mac2 并运行自测。
- Mac 预览版 CLI 暂无 Developer ID 签名或 Apple 公证。遇到系统拦截、校验不符或同名命令冲突时保留现场，报告具体原因。不要绕过安全策略或替换未知程序。

Linux/WSL 可用以下只读命令核对本地入口与完整参数名。

```bash
bash scripts/agent.sh check
bash scripts/agent.sh version
bash scripts/agent.sh run --help
bash scripts/agent.sh run vector-trace --help
```

## 需要核实的实验信息

| 模式 | 核对项 |
|---|---|
| Cas9、Cpf1、BE | 实际编辑工具、guide 与参考的对应关系、适用的 PAM 和窗口 |
| Custom | 切点偏移和窗口参数。有 guide 时显式提供 `--cleavage-offset` |
| amplicon | 目标、引物对、建库布局及本版支持的 primer 参数 |
| 单 pegRNA PE | 原始未编辑参考、spacer、按 pegRNA 5′→3′ 提供的 RTT+PBS 和 scaffold。保留原方向 |
| dualPE | 两组配对的 spacer 和 RTT+PBS。按设计提供可选的 scaffold 或完整编辑后模板 |
| dual-primer UMI | 两端有序 UMI、barcode 及实际布局。本版要求 18 bp bridge、`--sample-ratio 1` |

### dualPE

当前支持 SpCas9 NGG 相向延伸设计。spacer 和 extension 两份 FASTA 使用相同的 `<Gene>-spacer-NGG`、`<Gene>-spacer-CCN` ID。NGG/CCN 按原始参考正链命名。spacer 是不含 PAM 的 20 nt，extension 为 RTT+PBS，均按实际 pegRNA 的 5′→3′ 提供。A/B/D 可共用 Gene 配对或分别使用精确参考 ID。

提供预期模板时，按原参考精确 ID 命名完整编辑后 amplicon，保持方向和对应的 A/B/D 背景。重构失败时核对设计或补充完整模板。解读时结合 `PE subtype` 与 `dualpe_evidence.complete`。仅凭 Precise 标签不能确认产物完整。Unresolved 保留为未决。`prime-edited`、`indel byproducts` 和 `Scaffold-incorporated` 可以重叠。

### UMI

按样品、目标组及有序的 UMI_R1、UMI_R2 区分 family，不跨样品或目标合并，不抽样拆散 family。低支持变异保留审计。分别报告 read 和 family 统计，沿用已确认的共识与支持阈值。

### Vector Trace

独立使用 `vector-trace`，核对 paired gzip reads、barcode、vector anchor 及 spacer 文件。首选 `-s/--spacer-ref`，与旧 `-g/--guide-manifest` 互斥。以 exact 为主，unique 1 mismatch 只作辅助，ambiguous 不分配。

核对 `vector_trace_summary.xlsx`、`spacer_detection.tsv`、`run_parameters.json` 和 `sample_details/`。spacer 检出仅支持 sgRNA cassette 证据，不能推出完整 T-DNA 整合、拷贝数或目标编辑。

## 复跑与版本追溯

分别记录本次输入摘要、参考与设计、参数、资源、版本、退出状态、实际耗时和输出位置。旧记录只用于对照，优先核对两次运行的输入、统计范围和分母是否可比。历史版本说明见 [Release Notes](https://github.com/ZJC320/hidog-skill/blob/main/RELEASE_NOTES.md)。差异排查见[跨文库复核](analysis-experience.md)。
