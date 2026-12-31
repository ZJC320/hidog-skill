# 用合成数据检查本地运行环境

这里的 40 对 reads 由测试生成，含 20 对 WT 和 20 对预期 replacement。barcode 位于两端 read 的起始处，无 spacer 或 bridge。示例布局、低深度阈值和表格仅供自测，真实文库请核对[输入规范](../references/input-format.md)。

从包含 `SKILL.md` 的目录执行。若刚通过安装器自测，直接核对本次输出即可。

**Linux / WSL x86_64** 使用随包的 dualPE 示例，输出到用户目录下新的 `hidog-results/example-*`。也可以向 `example` 传入一个尚不存在的绝对输出路径。

```bash
bash scripts/agent.sh example
```

检查两个 Stats 文件的 `Assigned reads = 40`、`Modified reads = 20`、`Editing frequency = 50%`，并核对 Excel、HTML 和 dualPE 审计文件。此入口直接运行核心示例。增强报告需单独核对。

**Apple Silicon Mac** 若已配置 CLI，可用 `bash scripts/agent.sh selftest` 只做合成自测。新 Mac 可通过预览版 Skill 的 `setup` 自动安装并自测。需 macOS 14+ 和原生 arm64 终端。首次运行前请确认允许联网安装。CLI 尚未使用 Developer ID 签名或通过 Apple 公证，若系统拦截请停止。

```bash
bash scripts/agent.sh setup
```

确认退出码为 0、出现 `SELFTEST PASS`，按上述数值复核两份 Stats 和报告，并记录日志与输出位置。合成自测仅验证对应运行路径，真实文库的准确性和耗时需另行实测。
