# 核验与交付

1. 先核实输出属于本次任务。检查 `task_record.json` 的 PASS、核心退出码 0、`mac_run.json`、`input_validation.json`、`analysis.log` 及文库子目录的 `resume_state.json`。按文库分列核心秒数和包括预检、报告、核验的总秒数。旧记录缺少字段时注明缺失。并行负载、线程和环境不同的时间不能直接作性能结论。
2. `hidog verify-delivery "$out"` 可核验完整的 run 输出或标准精简目录。检查 hard-only 样品和参考组合、计数和频率、工作簿 ZIP 可读性、增强报告及本地链接。核验通过不能证明原始设计和生物学解释正确。
3. 完整结果入口为 `skill-report/report.html`。正式值以文库目录的 `*_summary_by_reference/*.stats.tsv` 为准，结合 Excel、原生 HTML、质控表和等位表复核。编辑频率使用同一口径的 Modified / Assigned。保留 NA，区分无归属、低深度和真实零值。hard-only 与 hard_plus_rescued 分开。双端记录与 UMI family 分开。总编辑率不代表精准编辑率，单 PE 多碱基插入缺失需复核产物分类。
4. `sample_reference_review.tsv` 保留支持最多的已展示等位及并列行。按样品和参考去重，不能把并列行、同一组不同参考的 BWA 计数或不同靶标数相加解释成独立 reads。检查低深度、极端值、组内 A/B/D 分配和样品分布。缺少设计或实验依据时明确未评估。`guide_sites.tsv` 仅作双链精确命中核对，不参与重分类。
5. 版本归因先核对输入摘要、参数、参考和统计范围，再比较拆样、比对、最终分配和分类。报告差异行数、分母、绝对差值与百分点。遇到相同版本跨平台证据不足时注明边界。只读诊断不要修改核心。
6. 仅需重建报告时用 `hidog report --run-root "$library_dir" --preflight "$out/input_validation.json" --output "$new_report"`。文库目录要有完成状态和拆样文件。无匹配预检证据时省略 `--preflight`。已知板孔及 A/B/D 设计应沿用对应文件。新报告不代表新一轮核心分析。
7. 如需精简副本，使用 `hidog package-result "$out" "$new_delivery"`。仅适用于已完成的常规双端 read-level 流程。它复制汇总、报告、图、核验和必要审计文件，在副本中记录并核对每个文件的 SHA-256，保留完整原件。Finder 自动生成的普通 .DS_Store 不影响核验。UMI family 或特殊模式另行检查所需表格和证据。报告与日志可能含样品标识、序列和本机路径，外发前先核对权限及隐私。
