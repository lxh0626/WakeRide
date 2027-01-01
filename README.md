<div align="center">

<img src="ios/Assets/Icon60@3x.png" width="96" alt="醒站应用图标">

# 醒站 · WakeRide

**在班车上安心睡一会儿，快到站时再醒来。**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-087F70?style=flat-square)](LICENSE)
![iOS 17+](https://img.shields.io/badge/iOS-17%2B-162D35?style=flat-square)
![WakeRide 5.3](https://img.shields.io/badge/WakeRide-5.3-087F70?style=flat-square)
[![WakeRide Live 构建状态](https://github.com/lxh0626/WakeRide/actions/workflows/live.yml/badge.svg)](https://github.com/lxh0626/WakeRide/actions/workflows/live.yml)
[![GitHub Stars](https://img.shields.io/github/stars/lxh0626/WakeRide?style=flat-square&color=087F70)](https://github.com/lxh0626/WakeRide/stargazers)

[认识醒站](#一趟班车) · [Fork 与编译](#自己编译) · [自签安装](#自签安装) · [第一次出发](#第一次出发) · [常见问题](#常见问题)

</div>

**5.3 · 液态玻璃**　Live 版在 iOS 26 及以上使用原生悬浮导航栏。开始守护后，导航栏切换为清醒确认和结束行程按钮。旧系统和 Status 版沿用原有底栏。

## 一趟班车

早上七点，坐上熟悉的班车。找到靠窗的位置，戴上耳机，离公司还有四十多分钟。正好够补一觉。

睡前往往还有一道小小的算术题。昨天这段路走了四十五分钟，今天要是一路绿灯呢？把闹钟定早了，醒来一看，车还堵在半路。定晚了，又怕睁开眼时，熟悉的路口已经退到了身后。

醒站的出发点很简单。**既然每天都在同一个地方下车，能不能等车快开到那儿了，再叫醒我？**

### 上车时，选好今天的路线

第一次坐这趟车，可以在地图上依次标出起点、途经点和下车点，也可以清醒地坐完全程，记录班车实际走过的路线。下次上车，选「上班」或「下班」，点一下「开始守护」就好。

有时候，你只想睡十五分钟。首页的「本次倒计时」可以临时改这一趟，明天上车，仍然是原来的设置。

### 途中，偶尔看一眼就够了

车开出一段路，醒站会根据位置和速度估算还有多久到站。离目的地还远时，醒站会拉长定位更新的间隔。越接近下车点，更新越勤。你可以在系统设置里调整这套规则，页面末尾会用一段话解释调整后的效果。

如果中途醒来，看看锁屏，或长按灵动岛，就能知道还剩多远、上一次定位是什么时候。刚上车、速度尚不稳定时，预计到站时间可能暂时留空。

### 快到了，给自己一点醒盹的时间

假设把提前叫醒设为 **2 公里或 5 分钟**。路况顺畅时，车还在两公里以外，预计五分钟内就能到，醒站会先提醒你。遇上堵车，即使预计还要十分钟，车一进入两公里范围，也会触发提醒。两个条件，先满足一个就够了。

最容易坐过站的那几分钟，有时恰好在闹钟响过之后。你迷迷糊糊按下「我醒了」，心想再靠一会儿，下一秒又睡着了。

所以，醒站允许你把清醒确认设为 **1～6 次**。设为一次，确认后就不再追问；设为两次，过一会儿还会再问一次。没等到回应时，可以换一段更醒目的声音。即将到站和已经到站也各有独立的提醒范围。

### 如果车继续往前开

画路线时，可以多画一小段，把下车点之后的转弯和下一站也标出来。

这段路平时用不上。可当你已经靠近过下车点，随后又沿着班车下一段路线渐渐远离它，这段轨迹就能帮助醒站判断你可能坐过了站。定位会有误差，所以收到「疑似过站」时，请先看看窗外，确认自己到了哪里。

## 让上班和回家听起来不一样

早上可以用清晰的报站声，晚上换成一句轻松的「快到家了」。音频只需导入一次，命名后就能在不同路线里反复选用。

| 想调整什么 | 在哪里设置 |
| --- | --- |
| 提前叫醒、清醒确认、即将到站、已经到站 | 在路线设置里分别调整触发条件、确认次数和间隔 |
| 每个阶段听到的声音 | 在「分阶段通知与声音」里选音频、试听，并选择正常播放、压低或暂停媒体 |
| 哪些提醒可以穿过勿扰模式 | Live 版可按阶段选择普通或时效性，默认均为普通，实际效果取决于签名和系统授权 |
| 两条路线共用一段录音 | 设置 → 系统设置 → 共享音频库 |
| 在家试走一趟 | 设置 → 系统设置 → 演练与测试，可体验清醒确认和疑似过站。演练会发出真实通知，不写入正式行程 |

## 自己编译

如果你也在一条熟悉的路上反复定闹钟，欢迎 [Fork WakeRide](https://github.com/lxh0626/WakeRide/fork)，给自己的 iPhone 编译一份。觉得它有用，也欢迎在[项目首页](https://github.com/lxh0626/WakeRide)右上角点一颗 **Star**，方便下次回来找它。

**推荐从 GitHub Actions 开始。** 你只需要浏览器、GitHub 账号和一套可用的 iOS 自签方式。编译由 GitHub 的 macOS 环境完成，签名留在自己手里。

### 1. 在自己的 Fork 里启动构建

1. 点击 [Fork](https://github.com/lxh0626/WakeRide/fork)，选择自己的账号，保留默认分支，点击 **Create fork**。
2. 确认页面左上角显示的是 **你的账号 / WakeRide**。进入 **Actions**。如果 GitHub 提示工作流尚未启用，先检查[工作流文件](.github/workflows/live.yml)和[构建脚本](build-live.sh)，确认后启用。
3. 在左侧选择 **WakeRide Live**，点击 **Run workflow**，选择 `main` 并确认运行。
4. 打开刚生成的运行记录。成功后，在 **Summary → Artifacts** 下载 **WakeRide-Live-unsigned**，解压下载的 ZIP。

工作流仅支持手动触发。Fork、Star 或推送代码都不会自动开始编译。当前使用 `macos-15`，单次任务超时为 20 分钟，产物保留 5 天。运行前可以查看 [GitHub Actions 计费说明](https://docs.github.com/en/billing/concepts/product-billing/github-actions)。

### 2. 认清下载的两个文件

| 文件 | 用途 |
| --- | --- |
| `WakeRide-5.3-Live-unsigned.ipa` | 待签名的 iPhone 安装包，内含主应用和实时活动扩展 |
| `WakeRide-Host.entitlements` | 主应用的权限声明参考，供核对时效性通知能力使用，不能代替签名证书或描述文件 |

> [!IMPORTANT]
> 工作流生成的是**未签名 IPA**。构建过程无需上传 Apple ID、证书、私钥或描述文件。请勿将这些资料提交到仓库或贴进 Issue。

## 自签安装

醒站支持 **iOS 17 及以上**。灵动岛需要对应机型，其他受支持的 iPhone 仍可使用锁屏实时活动。

| 签名对象 | 项目默认 Bundle ID |
| --- | --- |
| 主应用 `WakeRide.app` | `cn.lxh0626.wakeride` |
| 实时活动扩展 `WakeRideLive.appex` | `cn.lxh0626.wakeride.live` |

1. 为主应用和扩展配置同一开发团队下可用的标识与对应描述文件。若更换主应用 ID，扩展 ID 也要同步修改，例如 `com.example.wakeride` 和 `com.example.wakeride.live`。
2. 保留 `PlugIns/WakeRideLive.appex`。如果签名工具有 **Remove All Plugin Apps**，保持关闭。手动签名时先签扩展，再签主应用。
3. 需要时效性通知时，确认主应用的 App ID、描述文件和最终签名都支持 `com.apple.developer.usernotifications.time-sensitive`。不要用随包附带的参考文件覆盖签名工具生成的全部权限。
4. 完成签名并安装。更新已有版本前，建议备份重要路线和音频，并保持原有签名身份及应用标识。

## 第一次出发

建议先在家花几分钟熟悉提醒，再带它坐一趟班车。

- [ ] 打开醒站，允许定位和通知。设置一条路线，核对下车点的位置。
- [ ] 进入 **设置 → 系统设置 → 演练与测试**，戴上平时通勤用的耳机，试一次叫醒、清醒确认和过站提醒。
- [ ] 运行 **8 秒锁屏测试**，立即锁屏。普通和时效性测试分开做，等前一条送达再启动下一条。
- [ ] 在 **设置 → 系统设置 → 锁屏行程** 选择实时活动与灵动岛，从前台开始守护。检查锁屏卡片上的定位时间是否更新，结束行程后确认卡片退出。

> [!NOTE]
> 首次实乘请保持清醒，另设一个系统闹钟。隧道、定位漂移、低电量和后台调度都会影响提醒时机。预计复查时间只是下一次尝试更新的时间，系统可能延迟返回位置。强制退出应用后，行程无法继续主动更新。

## 常见问题

<details>
<summary><strong>为什么找不到 Run workflow？</strong></summary>

确认打开的是自己的 Fork，并在 Actions 左侧选中了 WakeRide Live。检查 Actions 是否已启用、当前账号是否有写入权限，以及默认分支是否包含 [.github/workflows/live.yml](.github/workflows/live.yml)。如果用的是旧版 Fork，先通过 Sync fork 同步上游。

</details>

<details>
<summary><strong>构建失败，或者成功了却找不到安装包？</strong></summary>

失败时展开 `ios → Generate and build`，从第一条报错开始排查。成功后回到本次运行的 Summary 页面，向下找到 Artifacts。产物过期后可重新运行工作流。若使用的是旧版 Fork，文件名中的版本号可能不同。

</details>

<details>
<summary><strong>应用能打开，为什么没有灵动岛？</strong></summary>

先确认安装的是 Live 版，重签时保留了扩展，且 iPhone 已允许醒站使用实时活动。卡片用于查看状态，点击后回到应用确认清醒。手动划掉卡片后，同一趟行程不会反复重新创建。实时活动不可用时，应用会尝试用普通状态通知显示进度。

</details>

<details>
<summary><strong>选择了时效性，勿扰模式下还是没听到？</strong></summary>

检查主应用的签名权限，在 iPhone 的醒站通知设置和当前专注模式里都允许即时通知。想比较两种通知级别时，先确认没有把整个醒站加入专注模式的允许列表。时效性通知无法强制响铃或振动，静音和触感设置仍然生效。

</details>

<details>
<summary><strong>路线、定位和音频会上传到哪里？</strong></summary>

行程判断在设备端完成，项目没有自建的行程上传或推送服务器。地点搜索、地图加载和道路规划使用 Apple 地图服务，相关请求可能联网。公开反馈问题前，请遮挡家庭地址、公司位置、路线名称和地图坐标。

</details>

## 本地开发

### macOS · Live 版

安装完整 Xcode 26 或更新版本、XcodeGen、Python 3 和 Node.js 20 或更高版本。在仓库根目录运行与云端相同的脚本。

```bash
bash build-live.sh
```

脚本先运行逻辑测试，再生成工程、编译真机版本并检查扩展。产物位于 `dist/`。需要真机调试时，打开生成的 `WakeRide.xcodeproj`，分别配置两个目标的开发团队和签名。

### Windows · Status 版

[build.ps1](build.ps1) 提供另一条构建路径，使用普通状态通知显示行程，**不含灵动岛扩展**。需要 Node.js、Python 3、Pillow、Rust 和 `rust-lld`。请先核对脚本中的 Rust 工具链版本与路径，打包脚本会将 IPA 写入仓库上两级的 `outputs/` 目录。只想在 Windows 上获得 Live 版时，直接使用前面的 GitHub Actions 流程即可。

### 代码导览

| 入口 | 职责 |
| --- | --- |
| [engine.js](engine.js) | 定位策略、到站判断、清醒确认和提醒调度 |
| [panel.html](panel.html) | 路线编辑、守护面板、音频库和演练交互 |
| [make.py](make.py) · [native.py](native.py) · [bridge.py](bridge.py) · [media.py](media.py) | 生成连接 iOS 原生能力与网页界面的 ARM64 代码，处理地图、定位、通知和媒体 |
| [ios/Host](ios/Host) · [ios/Shared](ios/Shared) · [ios/Widget](ios/Widget) | 实时活动的生命周期、共享数据结构与锁屏及灵动岛界面 |
| [project.yml](project.yml) · [prepare-live.py](prepare-live.py) | 工程配置、原生代码与应用清单生成 |

修改提醒逻辑后，可以先在仓库根目录运行这四组测试，无需 Xcode。

```bash
node test.js
node flow.js
node stages.js
node cards.js
```

界面回归测试见 [ui_test.py](ui_test.py)，需要 Python、Playwright 和 Microsoft Edge。提交改动时，请说明复现步骤、预期行为和测试结果。涉及定位的案例尽量使用虚构坐标。

## 一起改进醒站

如果某次提醒早了、晚了，或者你找到了一种更舒服的通勤设置，欢迎[分享使用反馈](https://github.com/lxh0626/WakeRide/issues)。附上设备型号、iOS 版本、醒站版本，以及当时是否锁屏、是否连接耳机，往往比单独一张截图更有帮助。

也欢迎[提交 Pull Request](https://github.com/lxh0626/WakeRide/compare)。希望下一次坐上班车时，你能少看几次时间，多睡一会儿。

## 开源许可

醒站（WakeRide）采用 [GNU 通用公共许可证第 3 版](LICENSE)（`GPL-3.0-only`）。

欢迎把醒站改成适合自己通勤的样子。你可以私下修改、编译并自用，无需公开个人改动。如果你把基于醒站的修改版分享给别人，也请把继续改进它的自由留给下一位使用者。

- 分发修改版时，须按 GPLv3 授权整个受该许可约束的衍生作品，保留相关版权和许可声明，附上许可证，并注明修改及日期。
- 分发 IPA 等二进制版本时，须按 GPLv3 第 6 条向接收者提供完整对应源码。一种方便的做法是在同一个发布页提供该版本的源码和构建脚本，并明确标出下载链接。

以上是使用提示，具体条款以 [LICENSE](LICENSE) 为准。

## Star 趋势

<a href="https://www.star-history.com/#lxh0626/WakeRide&amp;Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=lxh0626/WakeRide&amp;type=Date&amp;theme=dark">
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=lxh0626/WakeRide&amp;type=Date">
    <img alt="WakeRide 在 GitHub 上的 Star 增长趋势" src="https://api.star-history.com/svg?repos=lxh0626/WakeRide&amp;type=Date" width="100%">
  </picture>
</a>
