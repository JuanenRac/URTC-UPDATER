<!-- =============================================================================
URTC-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/URTC_UPDATER_BANNER.svg" alt="URTC-UPDATER banner" width="100%">
</p>

# 🛠️ URTC-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | 🇨🇳 <b>简体中文</b> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 📦 检测、安装并手动更新整个 URTC 生态系统

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.10%2B-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="stdlib-only CLI core">
  <img src="https://img.shields.io/badge/Desktop-PySide6%20%7C%20Qt%20Quick-367BF5.svg" alt="PySide6 Qt Quick desktop GUI">
</p>

> **可视化桌面模式：** 默认桌面界面现通过可选的 `PySide6` GUI 运行时使用
> **Qt Quick / QML**。更新器核心与 `--cli` 模式仍仅使用标准库，适合无桌面的机器。
>
> **Windows 启动和操作证据：** 双击 `run-gui.vbs`（或不带参数运行
> `run.bat`）即可启动无控制台图形客户端。更新面板会显示真实的预检查、源更新、
> 清单验证、构建测试和完成检查点及捕获的证据；`run.bat --cli ...` 保留诊断终端。
> 仅在缺少检出时启用安装，仅在 GitHub 版本更高时启用更新。已批准操作期间，
> 检查点会替换项目控制区；选择其他项目即可恢复控制区。
> **安装全部缺失项目**和**更新全部过期项目**是分别确认的顺序批量操作，使用相同的
> 实时状态和安全流程。

---

**诚实核查 - 今天真正能运行的部分：** **成熟度：成熟（established，仅有一次有记录的完整运行，并非持续使用）。** 本项目把 HYDRA-UMC-UPDATER 已验证的设计（同样的清单发现、通过原子验证的临时克隆进行安装/更新，以及证据日志）仅用于 URTC 生态系统的仓库。它已在隔离的工作区中针对 GitHub 完整地端到端运行过：一次全新安装和随后对真实仓库的一次更新都正确地完成了克隆、构建和提升，并把之前的副本保留为备份。发现与版本逻辑（`registry.py`, `project_manifest.py`, `version_parse.py`, `detect.py`）、带重试/退避并缓存仓库列表的 GitHub raw-content 客户端（`github_client.py`）、按提交比较（`commits.py`）以及克隆-暂存-验证-提升流水线（`install.py`）都有测试覆盖（`python -m pytest`），包括本地 HTTP 测试服务器，以及带本地 bare 远程的真实临时 git 仓库。Qt 桥接层自身的逻辑在测试中无界面运行，窗口及其对话框也会在无屏幕模式下加载，以检查它能打开并作出响应；外观靠人眼检查，没有测试。`i18n.py` 的 8 种语言覆盖通过测试检查键和占位符是否一致，而不检查翻译质量。具体已交付的内容请见 `CHANGELOG.md`。

---

> **安全与安防现状：**本生态系统不是经认证的安全系统，目前也不存在已组装的 URTC 板卡。主引导程序使用 CRC32 和针对公钥表的 Ed25519 记录校验固件镜像，且不保存任何密钥机密；正式版本使用发布用的镜像签名密钥签名，而台架构建信任一个公开的开发密钥（`signing_key_kind: dev`），因此任何人都可以生成台架引导程序接受的镜像；尚未向任何真实板卡发送过任何内容。在依赖此处任何说法来保障人身安全之前，请先阅读[安全基线](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md)和[威胁模型](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md)。

## 📋 速览

| | |
|---|---|
| 版本 | `0.4.2` |
| 成熟度 | 成熟 |
| 测试 | 1034 (`python -m pytest`) |
| 技术栈 | Python 3.10+ / PySide6 / Qt Quick (QML) / Git / GitHub raw content |
| 目标 | 使用者的电脑 |
| 真实硬件 | 不适用：这里的内容不在硬件上运行 |

**跳转到：** [概述](#-概述) · [架构](#-架构) · [安全](#-安全与防护) · [接口](#-接口) · [快速开始](#-快速开始) · [测试](#-测试) · [故障排除](#-故障排除) · [结构](#-仓库结构) · [相关项目](#-相关项目)

<!-- urtc-section:status_updater -->
## 🚦 项目状态

🟢 已完成并已验证 · 🟡 可用，但有已知限制 · 🟠 做了一半或未验证 · 🔴 未完成或不能用。从未在真实硬件上运行过的内容不会是绿色。

| 部分 | 状态 | 仓库能够证明的内容 |
| --- | :---: | --- |
| 软件 | 🟡 | 可在电脑上和模拟器上运行；从未在真实板卡上运行过。 |
| 界面 | 🟡 | 窗口可运行，并用模拟板卡检查；未用真实适配器试过。 |
| 测试 | 🟢 | 每次推送时测试套件都会在 CI 中通过。 |
| 更新 | 🟡 | 从已签名的软件包安装，并可回滚；仅在电脑上试过。 |
| 安全 | 🟡 | 发布版使用 Ed25519 签名，并在使用前检查；密钥的处理没有他人审阅过。 |
| 语言与无障碍 | 🟡 | 界面及其帮助有八种语言；键盘和屏幕阅读器的使用尚未测试 |
| 文档 | 🟡 | 提供八种语言的 README 和参考文档；翻译未经母语者审阅。 |

<!-- /urtc-section:status_updater -->

## 🎯 概述

URTC-UPDATER 是一个小型工具：默认是带窗口的 GUI，加上 `--cli` 则是完整的命令行。它运行在开发者自己的 Windows/Linux/macOS 电脑上（任何以相同方式检出的工作区均可），对于通过相邻各检出自带的 `urtc.project.json` 清单发现的其他每个真实项目，都回答三个问题。项目数量会随生态系统增长，因此这里从不写死：

1. **这里实际安装了什么，版本是多少？**
2. **GitHub 上发布的最新版本是什么？**
3. **如果 GitHub 上的版本更新，让我选择一个项目或已确认的顺序批量操作。**

最后一点是刻意为之、不容妥协的：本工具绝不会自行更改任何项目。对选定项目的操作始终需要明确确认。GUI 还可以提供**安装全部缺失项目**或**更新全部过期项目**；二者都是分别确认的顺序批量操作，并经过相同的清单、版本和安全检查。不存在无人批准的夜间自动更新。

每个真实的 URTC 仓库都声明 `deployment_target: "user-pc"`——与 HYDRA-UMC 不同，本生态系统中没有 CM5/服务器角色。固件仓库（URTC、URTC-SMART-RACK、URTC-VISION-TOOL）仍然是从工作站编译和刷写的，只是之后不会在那里运行；`registry.py` 自身的 `deploy`
字段记录了这一点（见第 3 节），GUI 项目表格的筛选器始终从“显示全部”开始，因为没有值得设为默认的平台专属子集。

示例说明（下面的项目数量和每个版本号都是为了展示输出格式而虚构的，并非真实捕获的执行结果——真实数量始终是 `registry.py` 当下实际发现的数量，绝不是写死在本文档中的固定数字）：

```
$ urtc-updater --cli status
Workspace root: /home/user/GitHub
PROJECT       MATURITY     ROLE      STACK           LOCAL     GITHUB    STATE
-------------------------------------------------------------------------------
URTC          functional   firmware  firmware-c      0.3.0     0.3.1     OUTDATED
URTC-FLASHER  functional   tool      python-qtquick  0.2.1     0.2.1     up to date
URTC-TESTER   functional   tool      python-qtquick  0.2.2     0.2.2     NEW COMMITS

3/3 installed, 1 outdated, 1 with new commits at the same version
Run `urtc-updater update <project>` to update one by hand - never automatic, see this tool's own README.

$ urtc-updater --cli update URTC
Updating URTC into /home/user/GitHub ...
OK  Updated /home/user/GitHub/URTC to v0.3.1 (commit 1a2b3c4d5e6f) after a verified build; previous installation kept at /home/user/GitHub/URTC.backup-1a2b3c4d
```

不带任何参数运行 `urtc-updater`（或直接双击它）会改为在深色桌面控制界面中打开同样的信息：一个带有实时发现/安装/更新指标的 **本地生态系统** 面板、一棵由清单驱动的 **项目注册表** 树，以及针对所选项目的 **安全更新**
面板。该布局让真正的防护措施清晰可见：通过清单发现、一次只执行一个明确的项目操作、手动确认、可选的构建，以及屏幕上的活动轨迹；完整日志还会写入
`~/.urtc_updater/logs` 下的文件（保留最新的 20 个）。

## 🧩 在 URTC 中的角色

URTC-UPDATER 是让装有 URTC 仓库的电脑保持最新的程序。它根据每个仓库自带的清单找到旁边的每个项目，说明已安装的版本和 GitHub 上的版本，并在明确确认之后一次安装或更新一个项目，运行该项目自己的 `build-test` 脚本，自己从不构建任何东西。它不会擅自改动任何东西：机器人控制单元绝不能在没有人批准确切操作的情况下于夜间自动更新。它还能从发布版的签名包安装桌面程序（刷写器、测试器和它自己），并可把已核对发布签名的固件镜像交给负责刷写的 URTC-FLASHER。

## 🏛️ 架构

<p align="center">
  <img src="images/architecture.svg" alt="URTC-UPDATER 的架构：谁在使用、包含什么、依赖什么" width="100%">
</p>

本仓库各部分如何协作：谁在使用它、它包含什么、它依赖什么。图片由 `docs/architecture.json` 绘制，并与代码核对。

### 检查/更新实际是如何工作的

- **版本来源**：项目的版本保存在该项目的一个源文件中（视技术栈而定，如 `pyproject.toml`、`Cargo.toml`、`version.go`、`package.json`、`version.properties`、`pubspec.yaml` 或固件的 `#define`），由它自己的 `bump.py` 步骤写入，而这一步从未创建过 git 标签或 GitHub Release。因此本工具通过 GitHub 的原始内容主机直接从仓库默认分支读取同一个文件，而不是使用 Releases API——后者会报告每个项目都没有发布版。
- **本地检测**：对于每一个发现的项目，检查工作区根目录下是否存在一个与该项目名称完全一致的目录（标准的生态系统布局——每个项目作为同级目录，这正是 URTC-FLASHER/URTC-TESTER 自身的构建脚本已经假定的方式），如果存在，则读取该项目*自身*的本地版本文件副本。
- **单一解析实现**（`version_parse.py`）在本地读取和 GitHub 抓取之间共享，因此本地检出和 GitHub 抓取绝不会被两个独立漂移的正则表达式分别解读。
- **安装/更新**：`git clone`（安装）之后作为单独的一步再编译。更新一个已存在的检出则改为「通过验证实现原子性」：候选版本先被克隆、进行快进合并（绝不使用强制重置，因此真实的本地修改会明确报错，而不是被丢弃），然后首先在一个完全独立的暂存克隆中编译/验证——只有当那次暂存编译真正成功时，正在使用的安装才会被改动（通过两次连续的目录重命名，之前的安装会被保留在 `<name>.backup-xxxxxxxx` 中，而不是被删除）。在最终提升之前的任何时刻发生编译失败、检出分叉/存在未提交修改、崩溃或磁盘写满，都会让之前的安装完全不受影响、继续保持可运行——详见 `install.py` 自身 `clone_or_pull` 的 docstring。暂存克隆自身的 git 远程仓库会在创建后立即恢复为真实的 GitHub 上游（否则一个普通的本地克隆会指向旧的安装路径，一旦被提升就会在不知不觉中终止所有未来的更新），并且已安装检出自身真实的本地数据（任何 git 视为未跟踪或被忽略的内容——`data/settings.json` 及类似文件，不包括可重新生成的构建产物）会在编译前被带入暂存克隆，这样一个项目自身真实的运行状态就能在更新后保留下来，而不是被困在保留的 `.backup-xxxxxxxx` 检出中。无论哪种情况，只要该项目自身实际拥有 `build-test.sh`/`build-test.bat`（不递增版本号的检查——见第 3 节），就会运行它。本工具从不重新实现某个项目自身的构建步骤。

### 架构与设计决策

- **默认 Qt Quick GUI，`--cli` 用于无桌面环境。** `main.py` 会在导入可选 PySide6
  运行时之前检查 `--cli`，因此 CLI 模式可在真正无显示器、没有桌面依赖的机器上工作；无参数时，在已安装运行时的环境中会启动 QML 客户端，旧的 Tkinter 界面仅保留为临时兼容回退。
- **带窗口的 GUI 是真实的，支持 8 种语言（`i18n.py`）—— `--cli` 则有意不支持。** 每个控件，以及安装或更新中每个检查点和每次失败的文字，都会以选择器中选定的语言显示（en/es/fr/it/de/zh/ja/pt，其中 pt 为欧洲葡萄牙语），语言取自已保存的偏好或系统区域设置。安装和更新的步骤以消息代码加参数的形式传递，只有窗口把它们转换为文字，因此切换语言会重新渲染它们。项目名、家族名以及每个项目自己的 `notes`/`tech` 文本不翻译：清单是它们唯一的事实来源。`--cli` 的输出有意保持英文，因为它是为脚本和管道准备的。
- **`deploy` 是一种分类，而非一种限制。** 本适配的第一版原样复制了 HYDRA-UMC-UPDATER 自身的 GUI 默认值——在 Linux 上把 deploy 筛选器默认设为 `"cm5"`——却没有核实是否没有任何真实的 URTC 仓库声明过该部署目标（它们全都是 `"user-pc"`：固件是从工作站编译并刷写的，之后从不在那里运行）。这样 GUI 在 Linux 上会打开一个空表格。已修复：筛选器在这里始终从“显示全部”开始，因为本生态系统中没有需要特殊处理的 CM5/服务器角色。`registry.py` 的 `deploy` 字段（"cm5" / "user-pc" / "mobile" / "wearable" / "dev-server"）仍会按仓库清单记录这种分类——只是从不用作启动默认值。
- **本工具中不包含针对特定技术栈的构建逻辑。** 本生态系统涉及多种工具链（Python、Rust、Go、Node/TS、Android/Kotlin、Flutter、ARM 固件）。在这里重新实现每个项目的构建，会多出第二个声称知道如何构建它的地方，必然与项目自己的脚本逐渐偏离。`install.py` 改为运行项目自己的、不改版本号的 `build-test.sh`（Windows 上为 `build-test.bat`），若某个副本没有它则安全地失败。会提升版本号的构建脚本（`build.sh` 等）本工具永远不会运行。
- **使用 GitHub 原始内容，而非 Releases API。** 见上方第 2 节——本生态系统的版本控制惯例从不创建标签/发布，因此在这里使用 Releases API 不仅不够方便，而且会得出彻底错误的结果。
- **临时性网络故障会重试；已得到的明确答复绝不重试。** 每一次真实的 GitHub 请求（`github_client.py` 的 `_urlopen_with_retries`）最多重试 3 次并带有退避延迟，但仅限于连接从未获得任何响应的情况（DNS/超时/重置），以及带有不超过 60 秒 `Retry-After` 的 403 或 429（次级速率限制，会等待后重试）。GitHub 实际返回的真实 HTTP 状态——404、500、超过 60 秒的 `Retry-After`、每小时速率限制——永远不会被重试：GitHub 已经给出了答复，再次请求只会消耗更多的速率限制额度而得到相同的结果。
- **格式错误的远程目录会明确报错；单个格式错误的项目不会让整体中止。** 如果 GitHub 的仓库列表本身无法访问或无法解析，`discover_remote_projects()` 会抛出异常，桌面桥接层会回退到本地发现的项目列表，而不是显示一次损坏或空白的扫描。相反，单个仓库格式错误的清单会被隔离到该次扫描自己的 `errors` 列表中，绝不会中止对其余项目的发现——一个真实的、基于夹具服务器的测试（`tests/test_github_client.py`）证明了这两条路径。
- **CLI 操作保持明确；GUI 批量操作保持确认。** CLI 的 `install`/`update`
  命令需要一个项目名称。桌面 GUI 可以执行**安装全部缺失项目**或**更新全部过期项目**，但只会在独立确认后，并按顺序通过相同安全检查执行。不存在无人值守的自动更新。
- **仅使用标准库。** `urllib` 用于 GitHub 抓取（`github_client.py`），`subprocess` 用于 git/构建脚本调用（`install.py`），仅此而已——一个负责维护其他*所有*项目依赖健全性的工具，其自身保持零依赖，这是刻意为之的。
- **已知的简化处理：** 由多个独立版本的二进制文件组成的仓库（URTC 有四个：主控与从控、应用与引导程序）只用一个版本来跟踪，即其自身 `urtc.project.json` 在 `native_version` 中声明的版本。这回答的是“这个仓库大致是否最新”，并不能替代刷写时按组件进行的版本检查。

<!-- urtc-section:updates -->
### 如何更新

本程序可以查找自身的较新版本：“检查更新”按钮只向 GitHub 查询一次，只有当包适用于你的系统且更新时才会提供已签名的包。除非你打开检查，否则不会自行检查或安装，更新需要你的确认。包必须与其 SHA-256 以及程序中固定的发布密钥签名一致；上一版本会保留，新版本无法启动时会自动恢复。`urtc-updater --cli package list|check|install|rollback` 可在命令行中为刷写器和测试器完成同样的操作，`install --file` 无需网络即可使用。
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ 屏幕截图

在测试台上使用虚构的示例数据截取，背后没有真实的安装。

<p align="center">
  <img src="images/screenshots/deck.png" alt="主窗口" width="100%">
</p>

<p align="center"><em>显示包含整个系列的工作区的窗口：每个项目的成熟度、技术栈和本地版本，以及安全更新操作。</em></p>

<p align="center">
  <img src="images/screenshots/packages.png" alt="软件包" width="100%">
</p>

<p align="center"><em>软件包窗口：系列中以已签名软件包形式发布的程序，每个程序检查各自的发布版本。</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="历史记录" width="100%">
</p>

<p align="center"><em>历史窗口：程序为每块板卡写下的所有记录，最新的在前，每条单独校验；“签名”列显示它是否已签名、由您的哪把密钥签名，或是否无效。</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="检查更新" width="100%">
</p>

<p align="center"><em>更新窗口：只有在你确认之后，才会安装较新的已签名软件包。</em></p>
<!-- /urtc-section:screenshots -->

## 🔒 安全与防护

| 威胁 | 防御 |
|---|---|
| 没有人批准的更新，例如夜间在机器人控制单元上 | 不会自行更改任何东西：对项目的操作需要明确确认，批量操作单独确认并逐个项目运行 |
| 损坏或做了一半的更新让原本可用的安装无法使用 | 候选版本先被克隆、以快进方式合并（绝不强制重置，本地修改会明显报错），并先在暂存克隆中构建；只有该构建通过，才通过两次目录重命名替换正在使用的安装，之前的安装保留为 `<名称>.backup-xxxxxxxx` |
| 在这里无法运行的检查 | build-test 返回 75 表示验证不可用：除非使用者在设置中接受，否则拒绝更新 |
| 没有人签名的提交 | 没有有效签名的修订默认会被拒绝；设置 `"signature_policy": "warn"` 后会带警告安装 |
| 被篡改的包 | 只有大小、SHA-256 和 Ed25519 签名都匹配且（下载时）来自 GitHub 下载主机的包才会被接受（磁盘上的包按其旁边的 `.sha256` 和 `.sig` 检查）；确认后才安装，绝不在另一个安装运行时安装，并可恢复之前的版本 |
| 所做之事的痕迹丢失 | 每次安装、更新和恢复都会连同时间、主机和用户写入按哈希链接的日志 |

策略的其余部分如下，用的是程序自己的措辞。

**build-test 可以返回什么：** 退出码 0 表示已验证，其他任何退出码都表示失败，唯独 75 表示验证*不可用*（缺少它需要的工具）。这会如实报告并拒绝更新，除非你在设置中把 `validation_unavailable` 设为 `accept`（或设置 `URTC_UPDATER_ACCEPT_UNAVAILABLE_VALIDATION=1`）来接受。build-test 应让目录树保持原样：如果它修改了 git 跟踪的文件，该文件会在提升之前恢复为已提交的内容，步骤中会说明是哪些文件。

**已签名提交（默认要求；改回仅警告需要明确选择）：** 没有有效签名的修订（`git verify-commit`：GPG 密钥环，或使用 `"allowed_signers_file"` / `URTC_UPDATER_ALLOWED_SIGNERS` 的 SSH）会被拒绝。在 `~/.urtc_updater_settings.json` 中设置 `"signature_policy": "warn"`（或 `URTC_UPDATER_REQUIRE_SIGNED=0`，单次运行可用 `--no-require-signed`；旧的 `"require_signed_commits": false` 含义相同）后，它仍会安装，窗口和命令行的步骤会说明它未签名。使用默认值（`"signature_policy": "require"` 或 `URTC_UPDATER_REQUIRE_SIGNED=1`；旧的 `"require_signed_commits": true` 含义相同）时，候选版本（新克隆的 `HEAD` 或更新所获取的 `FETCH_HEAD`）必须在读取其清单或构建任何内容之前通过 `git verify-commit`，被拒绝的候选版本不会改动已安装的检出。默认只认可维护者的 SSH 密钥（其公钥已内置于更新器，无需任何配置）。若要信任其他密钥（可选），请在 `"trusted_signers"` / `URTC_UPDATER_TRUSTED_SIGNERS` 中列出它们的指纹（GPG，或 SSH `SHA256:...`），或指定你自己的 `allowed_signers_file`；空列表（`[]`）接受 git 认可的任何签名。

**安全选项（两者默认都开启；可通过窗口的“安全”按钮、`security` 命令、设置文件、环境变量和命令行修改）：** 除了要求已签名的提交，更新器还可以在运行候选版本的构建检查*之前先询问*（`"confirm_before_build": true`（默认）、`URTC_UPDATER_CONFIRM_BUILD=1`、`--confirm-build`）。它获取并验证候选版本，显示项目、提交、作者、签名以及已更改的构建或工具脚本，在你回答之前不运行任何东西；如果没有窗口也没有终端可询问，则按“失败即关闭”处理：不运行也不安装任何内容，并说明如何回答。无人值守的运行通过 `--yes`、`URTC_UPDATER_ASSUME_YES=1` 或设置 "assume_yes_without_asking": true（默认关闭）明确回答“是”。设置 `"signature_policy": "warn"` 和 `"confirm_before_build": false` 即可恢复先前的行为。`--require-signed` / `--no-require-signed` 和 `--confirm-build` / `--no-confirm-build` 只对一次运行有效，关闭已保存设置中开启的保护的运行会明确提示；窗口以及 `urtc-updater --cli security --require-signed off` 在保存较低级别之前会要求确认。存在但无法读取的设置文件会被视为“要求签名”，直到它被修复或删除。构建检查还会收到 `URTC_PYTHON`（运行更新器的解释器），因此项目用该 Python 测试，而不是系统最先找到的那个。

签名发布版本与您的本地工作：当最新的提交没有用受信任的密钥签名时，只需最新发布版本的签名标签即可，安装的就是该发布版本。更新会保留 dist/、您的 git 设置和钩子，以及在检查新副本期间发生的改动；当检出目录中有 stash、从未推送的提交或链接的工作副本，或者有程序正在其中运行时，更新会被拒绝。中途被打断的替换会在下次启动时撤销，清理副本时也绝不会删除某个项目的唯一副本。

**时间限制、取消以及绝不覆盖的内容：** 超过 15 分钟的 git 命令或超过一小时的构建检查会被停止（`~/.urtc_updater_settings.json` 中的 `git_timeout_seconds` 和 `build_timeout_seconds`），窗口的取消按钮可停止正在进行的操作，git 绝不会停在那里等待密码。被拒绝或未通过检查的首次安装不会保留。如果新版本带来的文件正好位于您自己的被忽略文件处，更新会被拒绝；您用链接或目录联接（junction）替换的文件夹，更新后仍然是链接。

## 🔌 接口

不带参数运行时程序会打开 Qt Quick 窗口，并通过 `--cli` 提供完整的命令行（不需要显示器，也不需要 PySide6）：`status [--offline]`、`install 项目`、`update 项目 [--preview]`、`restore-backup 项目 [--list]`、`clean-backups [--keep N] [--dry-run]`、`check [--notify] [--quiet]`（有可更新内容时退出码为 10）、`package list|check|install|rollback`、`evidence [--export FILE]` 和 `security`。每个命令、选项和退出码以及真实输出见 [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)；窗口在 [docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md) 中说明。维护和工作站命令的作用如下：

- **保留的旧安装。** 每次更新都会把被替换的安装保留在 `<名称>.backup-xxxxxxxx` 中。每个项目保留最新的 2 份（在 `~/.urtc_updater_settings.json` 中设置 `"backups_to_keep"` 可更改数量），更新成功后会移除更旧的。`urtc-updater --cli clean-backups [--keep N] [--dry-run]` 可按需移除它们，同时移除因运行中断而遗留的隐藏暂存文件夹。
- **可选：从发布版的已签名包安装。** `urtc-updater --cli package list|check|install|rollback` 用发布版附带的 `.zip` / `.tar.gz` 安装程序（刷写器、测试器或本更新器），而不是克隆加构建。只提供严格更高的版本，只来自 GitHub 的下载主机，并且包必须与公布的大小和 SHA-256 以及程序中固定的发布密钥的 Ed25519 签名一致；任何检查未通过的包都会被删除。安装前会询问（`--yes` 为脚本代答），保留最近两个发布版，`rollback` 可退回上一个。`install --file 包` 可使用磁盘上的文件（旁边放着 `.sha256` 和 `.sig`），无需网络。窗口里有给更新器自身用的“检查更新”按钮，规则相同；启动时的自动检查是一个选项，默认关闭。已用在计算机上生成的软件包测试，尚未用已发布的版本测试。
- **软件包窗口和帮助窗口。** “软件包”按钮列出刷写器、测试器和本更新器的已签名软件包：按下“检查更新”后，每一行检查自己的版本，下载并验证软件包，安装前先询问，并可退回上一版本，规则和安全选项与 `package` 命令相同；有项目正在安装或更新时不会安装任何东西。“帮助”按钮以窗口所用语言打开五步指南。
- **恢复其中一份。** `urtc-updater --cli restore-backup <项目> [--backup 文件夹] [--list]` 会把保留的安装放回原位。被替换的安装也会被保留，因此这次互换可以撤销。窗口中在“更新所选项”旁边提供同样的两个操作：预览更新（不更改任何内容，查看更新会带来什么）和恢复上一个版本。
- **版本相同，但有新提交。** 版本号只在发布构建时变化，所以 `status` 还会把每个已安装项目的提交与远程提交（`git ls-remote`）比较，当 GitHub 上有该副本没有的内容时显示 `NEW COMMITS`。窗口显示同样的状态并提供更新。
- **批准前先看。** `urtc-updater --cli update <项目> --preview` 会获取候选版本并显示其提交、作者、版本、签名状态以及它更改的构建或工具文件，而不触碰该副本。
- **仅通知。** `urtc-updater --cli check [--notify] [--quiet]` 列出可以更新的内容，但不做任何更改。有可更新内容时以代码 10 退出，便于计划任务通知相关人员；`--notify` 还会显示桌面通知。当有内容无法检查（GitHub 未响应、无法比较提交、清单无法读取）且没有其他待处理项时，退出码为 11。
- **证据。** 每次安装、更新和恢复都会连同时间、主机和用户记录在 `.urtc-updater/evidence.jsonl` 中，每一行都通过哈希与上一行链接。`urtc-updater --cli evidence [--export 文件]` 会验证该链，并可将其导出为一个 JSON 文档。
- **工作站配置档。** 设置文件中的 `"profiles"` 指明一台机器处理哪些项目以及是否允许批量操作；`--profile 名称`（或设置中的 `"profile"`）会把 `status`、`check`、`install` 和 `update` 限制在其中，窗口也遵循同一配置档。

- **尝试历史。** 顶部栏的**历史**按钮把工作区的安装和更新尝试显示为证据记录（`urtc-evidence/1`）；带哈希链的证据文件保持不变，窗口使用 `.urtc-updater/common` 下的第二份视图。每一行显示类型、结果、工具、板卡和版本，最新的在前；写入后被编辑的记录、不是 JSON 的文件或其他格式的记录会显示为无效，并说明问题所在。列表可按结果和文本筛选，也可只显示失败的记录；每次打开都会重新读取文件夹，最多显示 500 行（并告知总数），不会更改磁盘上的任何内容。URTC-FLASHER、URTC-TESTER 和 URTC-UPDATER 使用同一个窗口，由 URTC-COMMON 共享，支持八种语言。命令行中，`urtc-updater --cli evidence --history FOLDER [--json]` 列出文件夹中的记录并逐条检查，只要有无效记录就以状态 1 退出；它只读取。

- **固件窗口与 `firmware sync`。** **固件**按钮会询问固件镜像（一个输入框和文件选择器），按要求检查其发布签名，并在选中该镜像的情况下打开已安装的 Flasher，规则与 `firmware check` 和 `firmware open` 相同：签名缺失或错误会被拒绝，原因以窗口的语言说明，并且从这里不会向板卡写入任何内容。可选地，`urtc-updater --cli firmware sync [--dry-run] [--yes]` 会在用发布签名检查每个镜像之后，把 `URTC/firmware` 中每种类型的最新镜像复制到 `URTC-FLASHER/firmware`，先显示将要做的事并征求确认（没有终端时不复制任何内容）；被替换的镜像会移到工作区，绝不删除。`--option on` 让 `update URTC` 以同样的询问结束；该选项默认关闭。只要其中一个镜像被拒绝，就什么都不复制。

## 🚀 快速开始

```bash
chmod +x build.sh   # 仅需一次
./build.sh          # 创建 .venv，pip install -e .，对一切进行编译检查
./run.sh                              # 窗口化 GUI（默认）
./run.sh --cli status                 # 已安装的内容，本地版本与 GitHub 版本对比
./run.sh --cli status --offline       # 相同，但跳过 GitHub 检查
./run.sh --cli install <PROJECT-NAME> # 克隆 + 构建一个尚未安装的项目
./run.sh --cli update  <PROJECT-NAME> # 拉取 + 重新构建一个已安装的项目
```

在 Windows 上：先 `build.bat`，然后 `run.bat`（GUI）/ `run.bat --cli
status` / `run.bat --cli install <name>` / `run.bat --cli update
<name>`。

推荐的 GUI 需要可选 Qt 运行时（`pip install -e ".[gui]"`；
`build.bat`/`build.sh` 已经安装它）。`--cli` 没有图形依赖，适合无桌面的机器。没有 Qt 时，旧 Tkinter 窗口仅作为兼容回退。

<!-- urtc-section:compatibility -->
### 要求与兼容性

哪些版本的 URTC 程序可以配合使用、各自使用哪个协议版本，列在 URTC-COMMON 生成的兼容性表中：[docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md)。带有 `tools/changelog_section.py` 的仓库（固件、刷写器、测试器和更新器）的发布说明，就是该版本的 CHANGELOG 小节后面接上这张表：`python tools/changelog_section.py VERSION --compat`。
<!-- /urtc-section:compatibility -->

## 🧪 测试

测试套件共有 1034 个测试（`QT_QPA_PLATFORM=offscreen python -m pytest tests -q`；缺少可选依赖时有些会被跳过）：发现和清单、唯一的版本解析器、针对本地服务器的 GitHub 客户端（重试、错误、格式错误的目录）、在真实本地 git 仓库上的安装和更新（暂存、提升、备份、拒绝情形、返回 75 的 build-test、工作区安全）、恢复和清理备份、签名提交策略、安全选项、签名包及其回滚、证据链、设置和配置档案、八种语言的窗口文本和 Qt 桥接，以及无需屏幕绘制的窗口指南图片。CI 中会运行 `python -m mypy` 和 `ruff check .`。

### 运维与工具

* **更新后程序的首次启动：** 启动器（`src/urtc_updater/urtc_pkg/launcher.py`） 运行 `current.txt` 指向的版本；首次启动失败（在程序报告 `mark_started` 之前以错误结束）时会自动回到上一版本。把 `URTC_UPDATE_FIRST_START_MIN_S` 设为大于零的秒数后，比该时间更早以代码 0 结束的首次启动同样视为失败；未设置、为 0 或为负数时不会有任何变化，因此有意快速结束的命令行程序不受影响。

## 🏗️ 构建与发布

`build.sh` / `build.bat` 创建 `.venv`、安装软件包（`pip install -e .`，并为窗口安装 Qt 运行时）并编译检查所有内容；`build-test.sh` / `build-test.bat` 只检查不安装；`run.sh` / `run.bat` 打开窗口，或用 `--cli` 打开命令行；`run-gui.vbs` 在 Windows 上无控制台窗口地打开它。目前还没有构建打包的独立可执行文件。

## 🩺 故障排除

- `status` 在某个项目的 GitHub 版本处显示 `?`：无法为它读取 GitHub。STATE 列会说明原因（例如 `installed, GitHub unknown (HTTP 404)` 或请求限额提示）。
- `status` 对 GitHub 显示 `-` 但没有显示任何错误：运行 `status`（不带 `--offline`）——`-` 只会在 GitHub 检查被完全跳过时出现。
- `install`/`update` 失败并提示 "No non-versioning build-test.sh/.bat found"：该副本没有 `build-test.sh`（Windows 上为 `build-test.bat`）。请更新项目本身，或手动验证；本工具绝不会改为运行会提升版本号的构建脚本。
- 因本地工作（未提交的修改、stash、从未推送的提交、历史分叉，或新版本文件所在位置已有本地文件）`update` 会被拒绝：提示信息会说明是哪一种。请在该项目自身的目录中解决（`git status`）后再重试。本工具从不对检出进行强制重置。

## 📂 仓库结构

<p align="center">
  <img src="images/repository-structure.svg" alt="URTC-UPDATER 的仓库结构" width="100%">
</p>

<details>
<summary>目录树的文本版</summary>

```text
URTC-UPDATER/
├── src/urtc_updater/                                  程序：发现、版本、安装和更新、安全、签名包、Qt Quick 窗口及其八种语言的文本
├── tests/                                             每个模块的真实测试
├── docs/                                              命令参考、界面和窗口指南
├── tools/                                             构建检查、截图、图标、发布包和共用工具
├── images/                                            横幅和本 README 的图片
├── .github/                                           CI 与打包工作流，Issue 和 PR 模板
├── build.sh build.bat                                 构建脚本
├── build-test.sh build-test.bat                       构建并测试的脚本，不会修改仓库内容
├── test.sh test.bat                                   运行测试
├── run.sh run.bat                                     启动程序
├── urtc.project.json                                  清单：版本、角色、成熟度和构建命令
├── CHANGELOG.md                                       每个版本的变更
├── SECURITY.md SUPPORT.md LICENSE                     安全政策、支持和许可证
├── NOTICE                                             所含第三方部分的许可证
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 如何参与贡献和行为准则
├── .gitattributes .gitignore                          Git 设置
├── run-gui.vbs                                        无控制台窗口的 Windows 启动器
├── bump.py bump_version.py bump_manifest_version.py   提升版本号的脚本
├── urtc_i18n.lock.json                                窗口文本的锁文件
├── LICENSE.md .env.example                            文档许可证和环境变量
└── pyproject.toml requirements-dev.lock ruff.toml     软件包、锁定的工具、lint 设置和文本锁文件
```

</details>

每个源文件的带注释清单（每个文件一行）见 [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md)。

## 🗺️ 路线图与已知限制

- 一个打包的独立 GUI 可执行文件（PyInstaller，与 URTC-FLASHER/URTC-TESTER 自身的 `build_exe.bat`/`.sh` 惯例一致），实现完全无需 `pip`/venv 步骤的双击安装——目前的 GUI 仍然需要像 CLI 一样先执行 `./build.sh`。
- 可选的逐项目依赖预检查（在 `install` 中途失败之前，报告缺失的 arm-none-eabi-gcc/Node 工具链）。
- 针对 URTC 自身多二进制固件的逐组件跟踪（见第 3 节中的“已知的简化处理”），一旦出现超出目前所跟踪的单一代表性组件的真实需求。

## 🌍 语言

README 和文本提供英语、西班牙语、法语、意大利语、德语、汉语、日语和欧洲葡萄牙语版本。

## 🔗 相关项目

URTC 由相互独立的仓库组成，每个仓库都有自己的版本、测试和 README。以下是按组划分的家族：

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - 工具头板卡的固件（25 个工具配置、CAN 引导程序）以及 CAN 协议参考。
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - 只写一次的 CAN 协议数据（规范、生成的表格、一致性向量）以及各程序共享的代码。
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - 通过 CAN 或 SWD/JTAG 更新板卡固件的桌面工具。
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - 位于 CAN 总线前的网关：只放行列表中的标识符，限制其速率，并要求会话密钥。
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - 用于带预热和生命周期跟踪的工具架的、与硬件无关的 C 逻辑和命令协议。
  * [URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER) - 桌面实时 CAN 总线测试器，显示板卡所报告工具配置的控件和遥测。
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - C 语言的传感器帧协议，以及用于检测工具头的 Python 热成像/RGB 配套程序。
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - 通过 Web Serial 和 SLCAN 刷写并测试板卡的浏览器应用，无需安装。
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - 家族共用的仓库工具，作为带版本的整套工具，并用锁文件区分被改动的副本和已过时的副本。
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - 生态系统的架构、接口、安全基线和生成的目录，以及比较所有仓库的工具。
  * **URTC-UPDATER** (本仓库) - 检测、安装并更新 URTC 家族仓库的桌面工具，每次只执行一个明确的操作。

**姊妹项目（相互独立，共用同一基础和工具）：**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - 姊妹项目：HYDRA-UMC 的文档中心，一个独立的生态，与本生态共用基础和工具
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - 姊妹项目：A.R.M.O.R. 安全生态的文档中心，同样独立，建立在同一基础上
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - 所有生态的个人主页和状态面板

## 📚 文档

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — 带图片的窗口指南：主窗口、帮助窗口和更新窗口。
- **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — 每一个 `--cli` 子命令、从真实安装环境中获取的真实输出，以及退出码契约。
- **[docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md)** — Qt Quick/QML 桌面客户端的真实结构，以及它为何始终是同一个后端之上的真实控制界面（与 `--cli` 共用后端），而不是第二套实现。
- **[本仓库的更新日志](CHANGELOG.md)**
- 问题、想法与报告：electrohobby3d@gmail.com

## 🤝 参与贡献与社区

* 提交 Pull Request 之前请运行 `URTC_CI=1 python tools/ci_validate.py`：必须通过。参见 [CONTRIBUTING.md](CONTRIBUTING.md) 和[行为准则](CODE_OF_CONDUCT.md)。
* README 有八种语言：修改文字时要同步修改全部八个文件，与其他仓库共用的章节由 URTC-COMMON 的 `tools/readme_sections.py` 写入。
* 对 CAN 协议的修改从 URTC-COMMON（`spec/can_protocol.json`）开始，并通过经过核对的副本进入本仓库。
* 不要把仅仅构建过的东西描述为已在板卡上运行。
* 请私下报告漏洞：[SECURITY.md](SECURITY.md)。问题、想法和报告：electrohobby3d@gmail.com（[SUPPORT.md](SUPPORT.md)）。

## 👤 作者

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 许可证

GPL-3.0-or-later —— 详见 [LICENSE](LICENSE)。
