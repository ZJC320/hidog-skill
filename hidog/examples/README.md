# 用合成数据检查本地运行环境

这里的 40 对 reads 由测试生成，含 20 对 WT 和 20 对预期 replacement。barcode 位于两端 read 的起始处，无 spacer 或 bridge。示例布局、低深度阈值和表格仅供自测，真实文库请核对[输入规范](../references/input-format.md)。

从包含 `SKILL.md` 的目录执行。以下命令使用已有环境。

**Linux / WSL x86_64** 使用随包的 dualPE 示例，输出到用户目录下新的 `hidog-results/example-*`。也可以向 `example` 传入一个尚不存在的绝对输出路径。

```bash
bash scripts/agent.sh example
```

检查两个 Stats 文件的 `Assigned reads = 40`、`Modified reads = 20`、`Editing frequency = 50%`，并核对 Excel、HTML 和 dualPE 审计文件。此入口直接运行核心示例。增强报告需单独核对。

**已配置的 Apple Silicon Mac** 使用现有 CLI 的环境检查与自测，无需下载。

```bash
bash scripts/agent.sh setup
```

记录实际退出码、日志和输出位置。合成自测仅验证对应运行路径，真实文库的准确性和耗时需另行实测。
