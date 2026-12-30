# 双端 FASTQ 输入核对

先从已有文件和实验记录提取信息，集中询问仍缺少的关键项。输入保持只读，数据目录或归档中的脚本不执行。发现缺项、压缩损坏、配对错误或清单不符时，逐项报告并暂停受影响的文库。保留原件，任何格式转换另存新副本并记录。

| 项目 | 要求 |
|---|---|
| R1 / R2 | 两个不同的 `.fq.gz` 或 `.fastq.gz`，每条记录四行，序列为大写 ACGTN，Phred+33 质量串与序列等长。两端同序同数，首字段去掉 `/1`、`/2` 后一致，方向标记与输入顺序相符 |
| 未编辑参考 | UTF-8 无 BOM 的 amplicon FASTA，序列 ACGTN。ID 全局唯一，不附描述。多个文件逐个传入 |
| barcode | UTF-8 无 BOM，无表头，按空格或制表符分隔 `sample_id barcode_R1 barcode_R2`。两端大写 ACGT、等长且符合布局。样品 ID 和 barcode 对各自唯一，保留预期空孔 |
| 编辑与布局 | 确认 `disjoint` 或 `overlap`、[编辑模式及设计文件](usage.md)、spacer、barcode、bridge、post-barcode spacer 和 UMI 布局 |
| 板孔表 | 按孔报告需带表头的 TSV，含 `sample_id`、`plate`、`well` 三列。完整覆盖 barcode 表，板号与孔位组合唯一。缺表时按样品 ID 报告 |
| 输出与资源 | 新的绝对输出路径、可用线程、内存和磁盘空间。保留历史结果及本次日志 |

样品和参考 ID 用 ASCII 字母或数字开头，其后可含字母、数字、`_`、`-`、`.`。格式示例见 [barcode 表](../examples/barcodes.tsv) 和[板孔表](../examples/sample_sheet.tsv)。示例值仅供自测。

## 校验与运行

- Linux/WSL 使用[准备与确认](prepare-confirm.md)。Mac 使用 [Mac 计划](plan.md)。检查两端全量记录、配对、质量及供方校验值。对同目录 `MD5.txt` 中缺失的文件名标记未核实，不能记为通过。
- 按参考复核 guide 的双链精确命中、方向和边界。预检的 PAM 标注针对 Cas9。无命中、多命中或其他工具需结合实验设计复核，格式通过无法证明设计正确。
- Linux/WSL 直接调用格式为 `bash scripts/agent.sh analyze [报告选项] -- <核心参数>`。仅校验用 `validate`。Windows 用 `agent.ps1 -Action analyze -HidogArgs @(...)`，各选项和值独立传递。正式运行遵循同一方案确认规则。
- 报告选项为 `--sample-sheet` 和 `--abd-design`，放在 `--` 前。核心参数按本地帮助写全，包含 `-i`、`-I`、`-r`、`-b`、`-o`、`-t`、`--editing-tool`、`--spacer-length`、`--barcode-length`、`--bridge-length`、`--post-barcode-spacer-length` 和 `--umi-mode`。计划自动填入的字段不得重复传入。
- 双端 UMI 另需正整数 `--umi-length-r1` 和 `--umi-length-r2`，保持 `--sample-ratio 1`。Hi-TOM 表格导入与 Vector Trace 使用各自原生入口，仅报告该模式实际生成的结果。

## A/B/D 预期

[示例 JSON](../examples/abd_design.json) 按目标组配置。仅在用户确认实验预期和提示规则后使用。每组 `references` 应精确对应 A/B/D 三条参考，`expected` 为按 A、B、D 顺序排列的三个正数，`min_pairs` 为组内最低归属总量，`max_fold` 须大于 1。缺少依据时只报告可核实的计数和比例，偏倚标为未评估。该配置仅供报告使用。
