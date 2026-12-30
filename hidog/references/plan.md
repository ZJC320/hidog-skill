# 输入和确认计划

核对每个文库的原始 R1/R2、未编辑参考、条码、模式、设计文件、布局和输出位置。读取 `hidog guide` 查看 zsh 模板，实际选项以 `hidog --help` 为准。使用本机路径，参数逐项传递，不拼接 Shell 命令。云端占位文件要先确认已下载。

## 核对输入

- 双端 gzip FASTQ 文件应独立、同序同数。检查记录 ID、双端标记、序列质量长度、Phred+33、Q30、N 比例和条码匹配率。程序会读取同目录 `MD5.txt` 中匹配文件名的条目。缺少校验值时报告未核实。另有清单时核对原清单。
- 条码表无表头，三列依次为样品 ID、R1 条码、R2 条码。样品名和双端组合唯一，条码为大写 ACGT。参考 FASTA 用唯一的 ASCII ID，不带描述。两者使用 UTF-8 无 BOM。Mac 上仅大小写不同的 ID 可能冲突。需要规范化 FASTA 时用 `hidog normalize-fasta --source 原文件 --target 新文件`，保留原件，不猜测生物学内容。
- 核对 disjoint 或 overlap、编辑工具、guide 或 pegRNA 文件、参考对应、spacer、barcode、bridge、post-barcode spacer 和 UMI。双端 UMI 需要两个长度，完整分析使用全量数据。双端条码零匹配会停止。非零匹配不能证明实验布局正确。
- 孔位表为 TSV，表头为 `sample_id`、`plate`、`well`。没有板孔表时按样品 ID 汇报。A/B/D 偏倚判断需有明确的组别、参考、预期比、最小深度和判定规则。未提供时不假设等比例。
- 对比历史结果要保留原始参数，包括 scaffold 阈值、最小深度和统计口径。当前单 PE 默认 scaffold 最短匹配为 1 nt，dualPE 为 8 nt。历史版本可能不同。示例参数只用于合成自测。

## 可复核的运行

用一个新目录保存请求 JSON 和计划。请求中的路径全部用绝对路径。以下为结构示例，`arguments` 需填写核实过的原生参数数组，不能直接运行空数组。

```json
{
  "project": "/实际项目的绝对路径",
  "library": "LIB1",
  "arguments": [],
  "output": "/实际项目的绝对路径/hidog-results/LIB1-新批次"
}
```

参数数组每项都是字符串，包括数值。不要传 `-o`、`--outdir` 或启动程序。省略 `output` 时默认是项目下的 `hidog-results/文库名-UTC时间`。可选字段有 `input_files`（额外文件路径数组）、`sample_sheet`、`abd_design`。有确切依据为标准 96 孔、未剪切、非 UMI Hi-TOM 时，设 `library_method` 为 `Hi-TOM` 并省去条码及布局选项。此时使用本机配套的 `hitom-standard-96`，校验条码摘要并检查每端前 1000 条的结构。每端完整结构至少匹配 80%。条码表相同不能替代完整结构检查。若失败，保留诊断并复核，不降低要求。

```zsh
hidog prepare --manifest "$request" --directory "$plan_dir"
hidog run-plan --plan "$plan_dir/plan.json" --confirmed-plan "$confirmed_digest"
```

两条命令分步执行。第一条仅预检。核对计划中的文库、原始文件、模式、布局、资源、参数默认值、结果目录和 SHA-256。第二条仅在用户确认所示方案后运行，使用第一条给出的完整标识。校验失败或方案改变后重新准备和确认。复现既有已授权命令时可直接使用 `hidog run`。不要把日常检查变成无关的强制确认。
