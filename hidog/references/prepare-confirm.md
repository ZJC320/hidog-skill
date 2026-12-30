# Linux / WSL 的准备、确认与执行

适用于已有核心和报告环境的 Linux / WSL x86_64。Mac 请用 [Mac 计划](plan.md)。以下命令从含 `SKILL.md` 的目录执行。路径都使用 Linux 绝对路径，替换示例值后再运行。

## 1. 准备清单

核对[输入规范](input-format.md)。用实际项目目录、文库 ID 和完整参数数组生成 `request.json`。下例仅表示字段结构，空参数数组不能直接运行。

```json
{
  "project": "/absolute/project",
  "library": "library01",
  "arguments": [],
  "input_files": []
}
```

- `arguments` 中每个选项和值各占一个字符串，按本地核心帮助填写。文件使用独立的绝对路径参数。其余需要绑定的设计文件列入 `input_files`，先核实每个文件存在。
- `output`、`sample_sheet`、`abd_design` 为可选绝对路径。省略 `output` 时在项目的 `hidog-results/` 下规划唯一新目录。数组中不传 `-o` 或 `--outdir`。
- 如需去除 FASTA 的 BOM、统一大小写与空白，可运行 `bash scripts/agent.sh normalize-fasta --source 原始文件 --target 新副本`。ID、方向和设计映射需另行核对。

## 2. 生成计划

```bash
request="/absolute/project/request.json"
prep="/absolute/project/new-preparation"
bash scripts/agent.sh prepare --manifest "$request" --directory "$prep"
```

入口使用已安装的 `reporting-1.2.0` 环境运行 `scripts/prepare_analysis.py prepare`，执行阶段调用同一脚本的 `run` 子命令。启动器由安装位置确定，无需在清单中指定。使用自定义前缀时，在各动作前加 `--prefix "$prefix"`。准备目录必须尚不存在。此步读取核心帮助并全量预检，不启动核心分析。成功后保留 `plan.json` 和本次确认标识。计划记录实际版本入口、参数和输入 SHA256，并纳入存在的 `VERSION`、`build-metadata.json` 与核心二进制。计划含本地路径，只在授权范围内使用。

### 标准 Hi-TOM 原始 reads

仅在确认标准 96 孔、无 UMI、未经剪切的原始 reads 时设置 `"library_method": "Hi-TOM"`，加载 [内置配置](../profiles/hitom-standard-96/profile.json)。其布局为 4 nt 前置 spacer、4 nt barcode、1 nt 后置 spacer、18 nt bridge。清单不要重复传 barcode 或布局参数。Hi-TOM 表格导入另走原生接口。

自定义 `profile` 指向已核实的 JSON，需包含 `source`、`version`、`barcode`、`barcode_sha256`、`layout`。相对 barcode 路径以配置文件所在目录为准。布局含四种长度和 `umi-mode: off`。UMI 文库使用显式参数。

配置含 `read_motifs` 时，每端最多检查前 1000 条，任一端精确结构匹配率低于 80% 就停止。检查 `layout_check.json` 中的精确命中数与样本量。允许一处差异的 post+bridge 偏移从零起算，仅用于排查。经实验记录确认需改用显式布局时，移除 `profile` 和 `library_method`，提供实际布局，将 `layout_diagnostic` 指向同批 FASTQ 的诊断文件，用 `layout_basis` 说明依据，重新准备。

## 3. 确认后执行

向用户展示文库、模式、输入、布局、关键参数和默认项、资源及输出路径。取得对这份方案的明确确认后，再把本次确认标识赋给 `confirmed_digest`。摘要用于绑定计划，不能替代用户授权。

```bash
bash scripts/agent.sh run-plan \
  --plan "$prep/plan.json" --confirmed-plan "${confirmed_digest:?需要已确认计划的摘要}"
```

计划或已登记文件变化会导致校验失败。调整参数、输入或核心版本后应重新准备并确认。按[报告与交付](reporting.md)复核结果，保留计划、日志与运行目录。

## Windows 长任务

优先保持前台会话直到执行结束。若客户端只支持短调用，在 PowerShell 中使用已核实的发行版、计划绝对路径及本次确认摘要启动独立工作进程。

```powershell
$job = & .\scripts\start-wsl-plan.ps1 -Distro $distro -Plan $planPath -ConfirmedPlan $confirmedDigest
$job
Get-Content -LiteralPath (Join-Path $job.jobDir 'stdout.log') -Tail 15
```

记录 PID、启动时间和 `jobDir`。核对 `stdout.log`、`stderr.log` 和 `exit-code.txt`。只有退出码为零且任务记录与报告通过检查，才报告完成。进程消失且无退出码时标记中断，保留现场并检查宿主回收、WSL 状态、内存、磁盘与休眠。不要自动重提任务。
