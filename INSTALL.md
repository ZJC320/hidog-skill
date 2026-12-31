# 安装和验证 HiDOG Skill

本指南适用于 [Skill 1.4.0-preview.1 与 Mac CLI 11.2.0-rc.5-preview.1](https://github.com/ZJC320/hidog-skill/releases/tag/mac-v11.2.0-rc.5-preview.1)。使用[稳定版 Skill 1.3.0](https://github.com/ZJC320/hidog-skill/releases/tag/skill-v1.3.0) 的 Mac 仍需预先配置 rc.5 mac2。

## 1. 确认平台和安装许可

| 环境 | 开始前必须具备 | 安装器会做什么 |
| --- | --- | --- |
| Apple Silicon Mac | macOS 14 及以上、原生 arm64 终端，建议预留 3 GB | 下载编译版 CLI 并配置 Python 和分析工具，或复用兼容的 mac2。运行环境检查和合成自测 |
| Linux / WSL | x86_64、glibc ≥ 2.31、Bash、curl、tar、GNU coreutils、flock | 从 GitHub 获取并检查 rc.4 编译包，建立或复用工具与报告环境，完成自测 |
| Windows PowerShell | 已初始化、可访问项目文件的兼容 WSL 发行版 | 在 Windows 注册 Skill，通过 WSL 调用 Linux 流程 |

Mac 可用 `uname -m` 和 `sw_vers -productVersion` 查看架构与系统版本。若 Apple Silicon 终端显示 `x86_64`，请切换到原生 arm64 终端。暂不支持 Intel Mac、Linux arm64 或未启用 WSL 的原生 Windows。

> **Mac 预览版尚未使用 Developer ID 签名或通过 Apple 公证。** SHA-256 用于核对下载内容。若 macOS 或组织策略拦截，保留提示并停止安装。请勿关闭 Gatekeeper、移除隔离属性或跳过校验。

首次安装会访问 GitHub、PyPI、conda-forge 与 bioconda。Mac 使用固定 SHA-256 核对 CLI 和依赖，在用户目录中配置运行环境，无需预装 Python、Git 或编译器。请勿使用 `sudo`。让助手操作时，先确认用户已同意安装和联网下载。只需检查现有环境时，直接使用第 4 节的 `version` 和 `check`。

## 2. 下载并核对安装包

Mac 新用户下载[通用 ZIP](https://github.com/ZJC320/hidog-skill/releases/download/mac-v11.2.0-rc.5-preview.1/hidog-skill-1.4.0-preview.1.zip) 和[对应校验文件](https://github.com/ZJC320/hidog-skill/releases/download/mac-v11.2.0-rc.5-preview.1/hidog-skill-1.4.0-preview.1.zip.sha256)，保留原文件名，放在同一个新目录。打开终端进入该目录，执行以下命令。校验成功后才会解压。

```bash
shasum -a 256 -c hidog-skill-1.4.0-preview.1.zip.sha256 && \
  unzip -n hidog-skill-1.4.0-preview.1.zip -d hidog-skill-preview
```

确认出现 `hidog-skill-1.4.0-preview.1.zip: OK`，解压成功后执行 `cd hidog-skill-preview`。若浏览器自动解压了下载文件，重新保存原 ZIP 后再核对。校验失败时请停止，不要运行包内脚本。

Linux / WSL 可以用 `sha256sum -c` 核对同名校验文件。PowerShell 可用 `Get-FileHash -Algorithm SHA256` 计算 ZIP 摘要，再与校验文件第一列比对。其他版本请从 [Releases](https://github.com/ZJC320/hidog-skill/releases) 选择同一版本的一对附件，并按包内说明操作。

已检出对应版本仓库时，也可从仓库根目录直接执行下一节。记录实际版本或提交，核对 [Skill 说明](hidog/SKILL.md)、[安装器](install-skill.sh) 和 [运行入口](hidog/scripts/agent.sh)。保留已有工作区和历史结果。

## 3. 在客户端注册

**Mac、Linux 或 WSL 内运行的客户端**从仓库根目录按实际客户端任选一条。

```bash
bash install-skill.sh --client codex
# 或
bash install-skill.sh --client claude
```

Codex 优先复用已经存在的 Skill 位置。首次安装时，Mac 使用 `${CODEX_HOME:-$HOME/.codex}/skills`，Linux / WSL 使用 `~/.agents/skills`。Claude Code 使用 `~/.claude/skills`。存在两个不同的 Codex 副本时，用 `--skills-dir` 明确选择父目录。Bash 安装器先自测再替换，保留已修改的旧 Skill，并打印备份位置。Mac 仅支持默认运行时目录。已有兼容的 mac2 时继续复用，遇到其他同名入口会停止并保留原件。先核实来源，勿直接覆盖。

已注册本预览版 Skill 时，可从含 `SKILL.md` 的目录执行 `bash scripts/agent.sh setup`。该命令也会在缺少运行时时触发联网安装。若稳定版已注册但希望使用新安装流程，请先使用本节的通用包命令更新 Skill。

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

Windows 用 `.\hidog\scripts\agent.ps1 -Action version -Distro 'Ubuntu'` 和同一路径的 `-Action check`。Mac 新安装的 CLI 入口为 `"$HOME/.local/bin/hidog"`。可用 `"$HOME/.local/bin/hidog" version` 查看构建版本。若终端找不到 `hidog`，可直接使用完整路径。预览版的分析核心为 `v11.2.0-rc.5`，报告模块沿用 `1.2.8`。请分别记录 Skill、CLI 和报告版本。

刷新客户端的技能列表或打开新会话，使用 `$hidog` 或 `/hidog`。参阅[输入规范](hidog/references/input-format.md)和[示例](hidog/examples/README.md)。
