# MagicNet

安装模块后，填入一个订阅链接，点击「添加并启用」即可开始使用。

[简体中文](README.zh-CN.md) · [English](README.en.md) · [Русский](README.ru.md)

默认使用 **MagicNet 的配置**。进阶使用可切换为**订阅商的完整 sing-box 配置**，并通过[配置复写](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/config-overrides.md)按需调整配置。

## 装到手机上

<a href="https://github.com/LIghtJUNction/MagicNet/releases/latest"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-install.gif" alt="MagicNet ZIP 装入已 root 的 Android 手机，重启后启用模块。点图打开下载页。" width="100%" /></a>

**适用于已 root 的 Android arm64 手机，支持 Magisk、KernelSU 和 APatch。** 打开[最新软件版本](https://github.com/LIghtJUNction/MagicNet/releases/latest)，按需要选包。

| 下载哪个 | 什么时候选 |
| --- | --- |
| `MagicNet.zip` | 安装时手机可以联网下载组件 |
| `MagicNet-full.zip` | 希望组件随包提供，离线完成安装 |

在 root 管理器里安装 ZIP，重启，再打开模块的 WebUI。关闭 Android 系统的**私人 DNS / Private DNS**，让 DNS 按模块配置的路径处理。

## 放入自己的订阅

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#url-与本地订阅"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-subscription.gif" alt="导入订阅，校验后展开为 A、B、C 三个节点。点图查看配置步骤。" width="100%" /></a>

进入**订阅**，粘贴自己的公网 HTTPS 订阅地址，点击**添加并启用**。MagicNet 会准备配置、校验后应用；也支持导入本地文件。校验失败时继续保留上一次有效配置。节点和订阅需要你自己提供。

[URL 与文件导入](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#url-与本地订阅) · [第一次使用](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#第一次使用跟着新手引导完成)

## 按需调整应用策略

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#应用策略"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-routing.gif" alt="浏览器经过 MagicNet 后从代理切到直连，其他应用保持原来的路径。点图查看应用策略。" width="100%" /></a>

后续需要调整时，可在**应用**页面为应用选择策略。图里只切换浏览器，其余应用继续按自己的规则连接。

| 策略 | 流量怎样走 |
| --- | --- |
| **Proxy · 代理** | 由 MagicNet 接管，经过代理节点 |
| **Direct · 直连** | 由 MagicNet 接管，使用直连出口 |
| **Bypass · 绕过** | 同时绕过 MagicNet 的流量接管和 DNS 捕获 |

还可以给[不同 Wi-Fi 设置规则](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#wi-fi-ssidbssid-策略)，为[已经开启的热点](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#热点)选择直连或代理。

## 按需选择节点，查看连接状态

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#节点测试与自动组"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-nodes.gif" alt="手动选中节点 B，当前出口随选择切换。点图查看节点和状态说明。" width="100%" /></a>

需要调整节点时，打开**节点**测试延迟、手动选择，或切回自动组。再到**概览**和**诊断**里检查连接。默认使用 **TUN**，进阶的 eBPF 模式需要设备内核支持。

这些动图是操作与原理示意。更细的配置和排障步骤见[完整用户指南](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md)，遇到问题可以[提交反馈](https://github.com/LIghtJUNction/MagicNet/issues)。

## 一个链接。就够了。

<a href="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link-preview.gif" alt="模块安装后，填入一个订阅链接，点击添加并启用。输入框变为就绪状态，再呈现零手工配置。点图打开 14 秒静音宣传片。" width="100%" /></a>

影片演示模块安装后的默认流程：填入订阅链接，点击**添加并启用**，由 MagicNet 自动准备配置。地址与动画时长均为示意。

[下载宣传片 · 14 秒，静音 MP4](https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4) · [动画源码](docs/promo/one-link/)

<details>
<summary>给 AI 和开发者的资料</summary>

主仓库保存产品配方，Android 实现在固定提交的 [magicnet-android](https://github.com/LIghtJUNction/magicnet-android) 子模块中。当前版本、源码固定提交和构建命令见[主文档](README.md#start-here)。

[构建指南](generated/magicnet-android/docs/build.md) · [产品要求](recipes/magicnet/BUILD_PROMPT.md) · [验收要求](recipes/magicnet/ACCEPTANCE.md) · [验证记录](recipes/magicnet/VERIFICATION.md) · [发布指南](docs/releasing.md) · [GIF 源码](docs/promo/readme-gifs/)

</details>

[MIT 许可](LICENSE) · [来源与署名](recipes/magicnet/PROVENANCE.md)
