# 报告与交付

Linux/WSL 的 `analyze` 依次完成全量预检、核心运行、统计核对及增强报告生成。Mac 的交付命令见 [Mac 结果](results.md)。两端均默认保留输入、运行目录、日志、中间文件和历史结果。整理副本不会授权删除任何文件。

## 如何确认本次运行完成

1. 核对退出码及 `task_record.json` 中的 `status=PASS`、`core_exit_code=0`。对照本次输入和路径，检查预期样品、目标、Stats、工作簿、QC 和专项审计。失败时报告具体阶段、错误和可用日志。
2. 从本次输出目录打开 `skill-report/report.html`，配套保存 JSON、TSV、PNG/SVG。保留 `input_validation.json`、`analysis.log` 和任务记录。分别记录核心、报告、复制校验和总耗时，未单独计时的阶段标明未测。
3. 提供本地入口、关键结果、失败项和未评估项。报告、计划及日志可能含样品标识、序列和路径。未经授权不上传或外发。

## 看哪些数

| 指标 | 分母和解释 |
|---|---|
| 建库质量 | 分开看 R1/R2 全长 Q30、N 比例、barcode 过滤及拆样保留率。缺少实验标准时不判定整批建库合格 |
| 样品或孔深度 | 每对计一次。分别报告占全批拆样保留量及原始 pairs 的比例。拆样量小于 1000 对时显示 `LOW_READS(<1000)`，含零，等于 1000 不警告。抽样须注明 |
| 目标归属 | 以最终 `hard-only` assigned pairs 衡量有效量。不同目标可能共享 qname，不能相加当作独立总量。另列 `hard_plus_rescued` |
| A/B/D | 分母为组内 A+B+D 归属数。设计已确认、深度足够且各分量非零时，按 expected 归一化后比较最大与最小之比。缺行不能填零，零分母记 N/A。偏倚提示不能单独证明 PCR 原因 |
| Read-level 编辑频率 | 逐样品、逐参考核对 Stats。有效值为 Modified assigned qnames / Total assigned qnames × 100%。即使归属量非零，也须保留正式统计的 NA |
| Family-level 编辑频率 | 分子为 edited assigned eligible families，分母为全部 assigned eligible families。单列频率与图。terminal family 不能直接折算为原始 DNA 分子数 |

`sample_reference_review.tsv` 保留支持最高的全部并列展示等位，空样品保留空字段。事件、代表序列和展示比例来自原生表。组级 BWA 数会跨参考重复，样品计数也会跨并列行重复。不要累加这些重复值或用展示比例替代正式频率。PE 和 dualPE 另看[专项证据](usage.md)。

## 整理 read-level 交付副本

在本次输出内创建全新的 `clean-result/`，仅复制所需文件，保留源目录原状。若已有同名目录，另选新的交付位置。Linux/WSL 的 `analyze` 不自动打包。

```text
clean-result/
├── <文库名>_summary_by_reference/
├── html_reports/
│   ├── native_hidog/
│   └── skill-report/
├── plots/
└── qc_reports/
```

完整复制汇总表、原生图、QC 和增强报告。将本次 `task_record.json`、输入校验及必要的参数与审计记录复制到 `qc_reports/`。若原生 HTML 移入 `html_reports/native_hidog/`，在副本中核对相对路径，必要时将 `../plots/` 调整为 `../../plots/`。对照原件核对文件数和摘要，记录改过链接的副本。

```bash
bash scripts/agent.sh verify-delivery "/absolute/path/clean-result"
```

Windows 用 `-Action verify-delivery`。该检查覆盖 read-level 目录结构、任务记录、工作簿、逐行 Stats 和本地链接。失败时保留副本与原件，修正副本后重查。UMI 另核对 family 表、单位、过滤与共识审计。Hi-TOM 导入、Vector Trace 等独立模式按原生输出验收。

## 为已有分析补报告

Linux/WSL 使用包含 `resume_state.json`、`split_raw/`、`qc_reports/` 和 `*_summary_by_reference/` 的实际运行子目录。需已完成报告导出，启用 UMI 时还需完成 family 阶段。

```bash
bash scripts/agent.sh report --run-root "/absolute/path/run" --output "/absolute/path/new-report"
```

按需附加 `--sample-sheet`、`--abd-design` 和与本次输入匹配的 `--preflight`。无预检记录时原始 Q30/N 标为无数据。拆样文件缺失时说明受阻并保留原生结果。补生成报告只复用旧分析，须与本次重新计算区分。
