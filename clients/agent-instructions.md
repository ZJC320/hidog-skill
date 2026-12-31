## 此客户端的本地入口

从包含 `SKILL.md` 的目录执行。先确认客户端可以访问本地文件并运行终端命令。数据保留在用户授权的本地环境，不自动上传或切换云端。缺少权限、依赖或支持的平台时报告具体阻塞。

### Linux / WSL x86_64 与 Apple Silicon Mac

```bash
bash scripts/agent.sh check
```

- Linux/WSL 使用 `bash scripts/agent.sh run --help` 查看核心参数。仅在用户已授权安装或更新时执行 `bash scripts/agent.sh setup`，该命令可能联网安装核心和报告环境。检查退出码、`SELFTEST PASS` 和日志。已有环境仅做合成检查可用 `example`。
- Apple Silicon Mac 要求 macOS 14+、原生 arm64 终端。预览版 `bash scripts/agent.sh setup` 可自动安装编译版 CLI 与依赖、核验 SHA-256 并自测，也可复用兼容的 rc.5 mac2。首次下载前说明建议预留 3 GB、CLI 暂无 Developer ID 签名和 Apple 公证，取得用户许可后再执行。若系统拦截或同名入口冲突，请保留原件并停止。勿使用 `sudo` 或绕过系统安全检查。

### Windows PowerShell

先用 `wsl --list --quiet` 确认可用发行版，将能访问数据的名称赋给 `$distro`。所有调用沿用同一发行版。

```powershell
& .\scripts\agent.ps1 -Distro $distro -Action check
if ($LASTEXITCODE -ne 0) { throw "HiDOG check failed ($LASTEXITCODE)" }
& .\scripts\agent.ps1 -Distro $distro -Action run -HidogArgs @('--help')
if ($LASTEXITCODE -ne 0) { throw "HiDOG help failed ($LASTEXITCODE)" }
```

`-Action setup` 与 Linux 的授权要求一致。受执行策略限制时报告原因，保留安全设置。选项和值分别作为 `-HidogArgs` 数组元素，盘符绝对路径由入口转换。WSL 内只传 Linux 路径。调用后立即核对 `$LASTEXITCODE`，外层脚本须传递失败状态。

### 真实任务

先读 `references/input-format.md`。Linux/WSL 按 `references/prepare-confirm.md` 准备与确认，Mac 按 `references/plan.md` 执行。双端 FASTQ 使用含校验和报告的分析流程。保留原件、历史结果、过程日志和中间文件，核对正式统计与交付副本后报告本次结果。
