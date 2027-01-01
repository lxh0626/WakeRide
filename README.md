# 醒站 5.2 · Windows 自签与云端编译
本包有两条独立路径。Windows 版已通过本机测试，Live 版尚未在 macOS 编译，也未在 iPhone 自签测试。请保留原有签名身份和数据备份。

## 1. 不使用 Mac
直接自签 WakeRide-5.2-Status-unsigned.ipa。系统设置 → 锁屏行程，可选状态通知或关闭，默认 5 分钟并在状态变化时更新。没有新定位或系统挂起时，通知可能停留在旧时间。接收无声快照可能亮屏，请留意时间戳。位置、ETA 和预计复查均为估计。可隐藏路线名。状态通知和真正的实时活动不同，无法常驻灵动岛。普通叫醒通知继续独立运作。系统设置底部已改为通俗的定位说明。
本地重建使用独立 PowerShell 进程执行 build.ps1，依赖 Node、Pillow、Rust 及 rust-lld，路径见脚本。输出在上两级 outputs。

## 2. 用 GitHub Actions 编译真正的实时活动版本
1. 新建空的私有 GitHub 仓库，在解压目录内执行下列命令。确认包含隐藏的 .github/workflows/live.yml，仓库根目录直接放 project.yml。只上传本包的项目文件，不要上传证书、密码、签名描述文件或个人轨迹。没有提供任何密钥。
2. 以下 URL 需替换成你自己的私有仓库。使用已登录的 Git 客户端进行授权。
```powershell
git init -b main
git add .
git commit -m "Build WakeRide Live"
git remote add origin https://github.com/你的账号/你的私有仓库.git
git push -u origin main
```
3. 在仓库 Actions → WakeRide Live → Run workflow 手动运行。工作流不会因推送自动执行。使用 macos-15 标准环境，单次超时 20 分钟。请先确认 GitHub 额度与预算。成功后到 Artifacts 下载 WakeRide-Live-unsigned，解压后取出 WakeRide-5.2-Live-unsigned.ipa。失败时可查看 Generate and build 日志。
4. 自签器须保留 PlugIns/WakeRideLive.appex，为主程序和扩展分别配置可用的标识与描述文件，先签扩展再签主程序。默认 ID 分别为 cn.lxh0626.wakeride 和 cn.lxh0626.wakeride.live。若改主程序 ID，扩展 ID 也要跟随。请勿选择删除插件或扩展。签名工具、账户和系统限制可能影响安装。
5. 开启系统的实时活动权限。醒站 → 设置 → 系统设置 → 锁屏行程 → 实时活动与灵动岛。从前台启动守护。锁屏及长按灵动岛检查行程状态；结束时卡片应退出。若已手动关闭当前卡片，不会在同一段行程反复启动。若实时活动被禁用或请求失败，将尝试普通状态通知。
6. 首次真机验收保持清醒，另设系统闹钟。重点检查锁屏时定位、过期标记、二次确认、进入目的地、疑似过站、结束后卡片移除。卡片仅查看，点击返回 App 进行确认；暂未实现锁屏直接操作按钮。没有上传行程数据的推送服务。系统挂起或强退后会停止主动更新。

## 3. 借用 Mac 本地编译
安装完整 Xcode、XcodeGen、Python 3 和 Node 20 以上，在目录执行 bash build-live.sh。脚本用 prepare-live.py 生成 iOS 汇编和 plist，XcodeGen 生成双目标工程，xcodebuild 为真机平台编译并嵌入 Widget 扩展。未签名 IPA 位于 dist。也可打开生成的 Xcode 工程，分别配置主程序和扩展的开发团队后真机运行。

## 5.2 时效性通知

Live 版在路线设置的「分阶段通知与声音」中逐项选择普通或时效性。默认全部普通，请在开始守护前设置。锁屏行程状态和试听不会升级。系统设置中可分别测试两种级别，每次等待 8 秒再试另一种。

主应用的 App ID 与描述文件需支持 Time Sensitive Notifications。未签名 IPA 不自带签名授权，重签主程序时需保留 com.apple.developer.usernotifications.time-sensitive = true。构建产物中的 WakeRide-Host.entitlements 是声明参考，不能替代描述文件，也不要覆盖签名工具生成的其他权限。灵动岛扩展保持原有签名方式。

在 iPhone 通知设置里允许醒站的即时通知，在目标专注模式里也允许即时通知。测试时不要把整个醒站加入允许列表。时效性不会强制响铃或振动。如果签名不支持，可以把醒站加入专注模式允许的 App，但这样普通提醒也可能通过。
