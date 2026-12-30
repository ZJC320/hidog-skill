# 安装和验证 HiDOG Skill

此页适用于 Skill 1.3.0。让有权使用本机终端的助手完成下面的操作。先识别实际客户端、终端和 CPU 架构，确认是否已安装 HiDOG。只做环境检查时，运行 `version` 和 `check` 即可。

## 1. 选择运行环境

| 环境 | 开始前必须具备 | 安装器会做什么 |
| --- | --- | --- |
| Apple Silicon Mac | 原生 arm64 终端、已配置并激活的 HiDOG rc.5 mac2 | 离线运行 `doctor` 和 `selftest`，通过后注册 Skill |
| Linux / WSL | x86_64、glibc ≥ 2.31、Bash、curl、tar、GNU coreutils、flock | 从 GitHub 获取并检查 rc.4 编译包，建立或复用工具与报告环境，完成自测 |
| Windows PowerShell | 已初始化、可访问项目文件的兼容 WSL 发行版 | 在 Windows 注册 Skill，通过 WSL 调用 Linux 流程 |

Mac 上先运行 `"$HOME/.local/bin/hidog" version`。公开包不含 Mac 引擎。若没有 rc.5 mac2，先向部署维护者取得匹配的运行环境，不能改装 Linux 包。Intel Mac、Linux arm64 和无 WSL 的原生 Windows 不在支持范围内。

Linux 和 WSL 首次安装会访问 GitHub、conda-forge、bioconda 和 PyPI。先取得安装许可，版本切换前核对当前版本和运行中任务。保留旧目录，不需要 sudo，不改系统 Python。遇到下载、证书、哈希或权限错误时保留日志并报告具体原因。

## 2. 取得并检查 Skill

以下命令在新的工作目录中使用。记录完整提交号，复现时使用相同提交。已有仓库先核对远程地址与工作区改动，不覆盖本地修改。

```bash
git clone --branch main --single-branch https://github.com/ZJC320/hidog-skill.git
cd hidog-skill
git rev-parse HEAD
```

核对 [Skill 说明](hidog/SKILL.md)、[安装器](install-skill.sh) 和 [运行入口](hidog/scripts/agent.sh)。从 [Releases](https://github.com/ZJC320/hidog-skill/releases) 使用历史 ZIP 时，选择同一版本的 ZIP 和 `.sha256`，计算并比对 SHA-256 后解压完整目录，遵循该版本说明。

## 3. 在客户端注册

**Mac、Linux 或 WSL 内运行的客户端**从仓库根目录按实际客户端任选一条。

```bash
bash install-skill.sh --client codex
# 或
bash install-skill.sh --client claude
```

Codex 优先复用已经存在的 Skill 位置。首次安装时，Mac 使用 `${CODEX_HOME:-$HOME/.codex}/skills`，Linux / WSL 使用 `~/.agents/skills`。Claude Code 使用 `~/.claude/skills`。存在两个不同的 Codex 副本时，用 `--skills-dir` 明确选择父目录。Bash 安装器先自测再替换，保留已修改的旧 Skill，并打印备份位置。Mac 仅支持默认运行时目录。

**Windows 原生客户端**用 PowerShell 查询可用发行版，选择正确的客户端和发行版。只在 Windows 侧注册一次。

```powershell
wsl.exe --list --quiet
.\install-skill.ps1 -Client codex -Distro 'Ubuntu'
if ($LASTEXITCODE -ne 0) { throw 'HiDOG setup failed' }
```

将 `Ubuntu` 换成实际名称。Claude Code 选 `-Client claude`。如果组织策略阻止执行，说明阻塞并保留现有策略。不要自行启用 WSL 或重启设备。

## 4. 核验安装

检查安装命令的退出码为 0，输出含 `SELFTEST PASS`，两份 Stats 各有 40 对归属、20 对编辑、编辑率 50%，并找到新生成的 HTML 和 Excel。记录版本、日志与结果位置。安装失败时保留已有环境和诊断，注册文件存在不能证明分析可用。

```bash
bash hidog/scripts/agent.sh version
bash hidog/scripts/agent.sh check
```

Windows 用 `.\hidog\scripts\agent.ps1 -Action version -Distro 'Ubuntu'` 和同一路径的 `-Action check`。Mac 的 `hidog version` 显示内置报告来源 `Skill 1.2.8`，`agent.sh version` 另列当前 Skill 版本。二者独立维护。

刷新客户端的技能列表或打开新会话，使用 `$hidog` 或 `/hidog`。参阅[输入规范](hidog/references/input-format.md)和[示例](hidog/examples/README.md)。
