# MagicNet TUN 与 eBPF 数据面合同

~~~toml
format = "recipkg/1"

[package]
name = "magicnet-packet-engine"
version = "0.2.5"
kind = "software"
description = "MagicNet TUN 与 eBPF 数据面合同"
entry = "BUILD_PROMPT.md"
~~~

0.2.5 修复 Tailscale UDP 直连所需的发送空间，并验证默认网络往返切换后的数据传输。

0.2.4 增加可选 with_lx_probe：现有 Clash delay API 在 expected_status=204 时按指定出站执行 HTTPS GET，校验证书、禁止重定向并给出严格能力标记、真实 HTTP 状态与结果。未请求严格模式或未启用构建标签时保留既有 API 行为；模块必须核验标记，不能把旧 HEAD 延迟结果当作联网成功。

配方版本与被观察软件版本分开管理；来源为 MagicNet v1.7.2，提交 96993ea5c851b8d51cc562c3ca0766a2ca571210。实现源码不属于本包。

2026-10-29 本轮读取固定 v1.8.0 源码 0dca28dd984d82333707cbf4b222596934b4d847 并补齐重建合同；来源与实际验证见根 SOURCE_AUDIT.md、PROVENANCE.md、VERIFICATION.md。本次配方升级不表示 Android 实现已修复或已发布。

0.2.1 增加 CORE_LIFECYCLE.md：固定上游同步范围，明确握手失败的关闭回调、流绑定/关闭竞态、内存测量口径与生产能力保留。合同先于内核实现提交；已采用源码和实测结果由根 PROVENANCE.md、VERIFICATION.md 记录。
