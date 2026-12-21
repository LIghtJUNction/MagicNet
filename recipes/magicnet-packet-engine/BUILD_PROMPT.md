# TUN 与 eBPF 引擎

重建满足 MagicNet 的 sing-box 兼容数据面。生产 Android arm64 保留 tun 与 with_ebpf；Linux amd64 用于校验/主机测试。模块只允许 tun|ebpf；内部 eBPF mode local/shared/hybrid 是其子配置，不是第三种模块模式。
来源 fork 为 LIghtJUNction/sing-box，当前固定完整 revision `4899fb136d3932a4bdc92a6a93bd628424e8067f`，已同步上游 testing `e5d91fa79f6319d5de940d6c81d81f0fe53b9476`。父仓库 sing-box.version 为 `1.15.0-alpha.13`，正式构建身份应包含 `1.15.0-alpha.13+LIghtJUNction.4899fb136d39`，验证二进制也须明确构建身份；完整提交、基础版本、with_lx_probe 标签与二进制摘要分别核对，不能只看版本名。更新前的消费固定点和历史版本差异保留于 PROVENANCE / VERIFICATION。
可以按其实际许可证复用固定 fork/上游协议实现；源码是明确外部构建前提，不藏进配方，不作为无配方的依赖。需要网络/上游许可时显式记录。语言自由不意味着要手写未经验证的密码学。

完整阅读 [CORE_LIFECYCLE.md](CORE_LIFECYCLE.md) 的 CORE-001–005 与 CORE-A01–A06。上游同步目标、连接资源归属、并发关闭和内存验证由该合同约束；当前固定点的宿主测试、交叉构建及设备验收边界见根配方 VERIFICATION.md。

## 0.2.5 Tailscale 直连

定制 WireGuard 设备仍输出零偏移数据报。仅对 Tailscale magicsock 的发送接口逐包预留八字节可写空间，与 Geneve 接口约定一致，原始数据保持完整。普通 WireGuard 和 AWG 绑定保持原样。默认网络改变时，CLI 和平台接口均需通知网络监视器，恢复直连无需重启核心。

## 兼容接口

提供 sing-box run、check、version 及本地 Clash API 所需配置/API；支持混合入站 127.0.0.1:7892、controller 默认 127.0.0.1:9090、TUN、selector/urltest/direct/block、DNS 与规则集、Tailscale/WireGuard endpoint 和订阅原生协议。
配置失败、未知字段/缺失出站/空不合格代理组不能假成功；管理器激活前执行真实 check。配置能力与编译 tags 写入可检验元数据。

完整阅读 [VLESS_ENCRYPTION.md](VLESS_ENCRYPTION.md) 的 VE-001–006。固定 fork 已有客户端 Encryption 能力；重建必须把来源导入、自定义出站与私密编辑链路接通，不能将 encryption 静默删掉或改成 none。该能力独立于 TLS/Reality，长公钥不能按 tag 长度截断；语法、核心 check 和真实通信分层验收，不扩成服务端 decryption 承诺。

## TUN

root 管理 magicnet0，不调用 Android VpnService.establish，不占 VPN slot。只捕获应由本模块管理的流量；应用 bypass 同时退出 DNS 捕获。管理自己创建的路由和规则，不清除其他 VPN/OEM 的规则。
保留 IPv4/IPv6、MTU、DNS 端口、内核路由/应用策略集成；不能用“tun 存在”推断 API 与出站网络成功。

## eBPF inbound

JSON type=ebpf。支持 network tcp/udp、udp_timeout 默认 5m、bypass_rule_set；local/shared/hybrid，其中引擎默认 local，MagicNet materializer 默认 hybrid。
local 支持 cgroup_path、ipv6、bypass_private_address、include/exclude UID/range、Android user、package；exclude 优先，存在 include 时其他主体绕过。包启动时解析 UID，共享 UID 无法区分；系统 resolver/下载器/isolated UID 代发流量的边界必须说明。
shared 支持接口、独立 ipv6/private bypass、来源 CIDR/MAC include/exclude、TC priority。仅确认的下游接口挂 ingress/egress，非 lo/上游/L3-only；不会创建 DHCP/NAT/RA/热点。
hybrid 可无下游，local 工作，shared pending；shared-only 无接口拒绝。不在首个真实接口出现前冒充 TC attached。接口出现/消失时维护 attachment，短暂消失可以保留 backend，状态准确。
每个 Box 最多一个 local/hybrid backend，自己创建 socket 通过该 Box 的 cookie 绕过，不能进程全局串扰或自环。

两平面的 dns_mode 都支持 hijack/respect_policy/off，默认 respect_policy：
- hijack：53 拦截在主体/来源和目的绕过前；
- respect_policy：尊重 UID/包或来源策略，但选中主体的 DNS 不受私网/目的绕过而逃逸；
- off：用户策略前放过 53。
自身防回环、协议开关、DHCP/报文有效性、禁用该平面 IPv6 等正确性门控始终优先。只处理启用协议的 53，不声称能识别 DoH/DoT。
FakeIP 的地址范围在私网/规则集 bypass 前捕获，但主体选择、自身防回环、本地真实地址等安全门控仍优先；危险范围冲突启动拒绝。规则集只提取目的 CIDR，域名/端口不在 BPF 中求值；更新 map，不篡改已有流既定选择。
shared 真实 IPv4/IPv6 非原子分片按 best effort 原样绕过；egress 内部 token 来源碎片丢弃，防止内部地址泄漏；IPv6 atomic fragment 正常解析。

## 能力与风险边界

要求 BPF_SYSCALL，local/hybrid 要 cgroup v2/CGroup BPF，shared/hybrid 要 scheduler/TC/clsact/BPF。IPv6 功能需要 IPv6。JIT 是性能优化；BTF、CO-RE、BPF_LSM、STREAM_PARSER 不是本入站通用必需项。按运行探测而非内核版本猜能力，厂商可能 backport。
来源文档标明 Linux 6.6.0–6.6.46 的 LPM trie 更新风险；涉及 UID/来源 CIDR/bypass rule set 的策略需 6.6.47 或相应修复，已知不安全组合应拒绝而非冒险。其他厂商能力未知就报告未知。
内部 tools ebpf status --mode ... --json 只做能力探测；模块 public 诊断为 cli transparent status/health。实际 readiness 必须检查当前受控进程的 cgroup/TC，而不是仅成功加载探针。


## 安装清理与突发 UDP 内存（2026-11-03）

更新和安装继续使用唯一、有 ownership 标记的事务目录；失败先恢复再清理，恢复失败保留唯一恢复材料。清理分批遍历，避免文件数量决定瞬时列表内存，不新增时间戳备份。UDP 索引达到 1024 项后，在最后一项释放时丢弃空索引的底层空间；小流量仍复用索引。保留分片锁、共享引用计数和旧连接不能删除新连接的规则。测试覆盖大批连接释放、重建及安装成功/失败/恢复/未知目录保护；记录性能与内存实测，不把微基准当作真机 RSS。接口和运行依赖不变。

## 0.2.3 原生栈与 Android 默认接口观测

sing-box 1.15 默认使用原生 sing-tun 栈，受管配置不再写 stack。Android CLI 关闭 auto_detect_interface，且无 default_interface、network_strategy、network_type/fallback 选择时，接口监控返回空应允许系统策略路由继续处理实际拨号，不把探测失败扩大为全局 NetworkPause。图形客户端、显式绑定及依赖接口的消费者仍按自身条件等待或报错。

失网必须取消旧 interface update 的上下文，并保留恢复时需要的 reset；接口恢复后调用原 wake/reset 流程。设备暂停状态独立保留。日志说明等待接口或使用系统路由，不伪造接口与连通性。此修复不改 Android 路由表、DNS 提供者或第三方 VPN。

## 0.2.4 严格出站 HTTPS 探测

严格探测用于验证指定出站实际完成 HTTPS 请求，避免路由规则将测试域名送到其他代理后产生错误结论。功能由可选构建标签 `with_lx_probe` 启用，MagicNet 构建明确加入；不修改核心默认构建标签和未带严格参数的延迟测试行为。

复用 `GET /proxies/{tag}/delay?url=<https-url>&timeout=<1..32767ms>&expected_status=204`。请求必须通过指定 tag 的出站执行 HTTPS GET，保持核心证书与时钟上下文、正常 TLS 验证和请求取消，不跟随重定向；只有真实 HTTP 204 成功。URL 长度上限 4 KiB，响应头上限 16 KiB，不读取错误响应正文。这里的 timeout 是有界请求期限，不允许变成无限等待。

合法的严格探测一律返回 HTTP 200 和结构化结果。成功为 `{"strict_probe":true,"expected_status":204,"ok":true,"http_status":204,"delay":0}`，其中 delay 是 0–65535 的毫秒数，0 是有效值。失败保留 `strict_probe=true`、`expected_status=204`、`ok=false`，reason 只取 `http_status`、`timeout`、`cancelled`、`transport_failure`；http_status 为实际收到的状态码，未取得响应时为 null。非法 expected_status、URL 或 timeout 返回 HTTP 400、reason=invalid_request。成功或失败都不得携带响应正文、私密出站配置或 TLS 密钥材料。

严格模式不切换 selector、不更新旧 HEAD 测速历史。未提供 expected_status 时保留原 HEAD API 及响应；未编译 with_lx_probe 的兼容 stub 同样保留旧 API。调用方必须核验 strict_probe、expected_status、ok 和真实 http_status，缺少能力标记不得判成功或据此执行自动节点恢复。

## #472 / #473 fork 增量

当前 alpha fork 回移植 SagerNet/sing-box 6a8ad09383035e51cd807eae3d0250360c5ce4d9 的 Tailscale 默认路由监控行为；已有 sing-tun alpha 依赖包含 Android 路由规则事件订阅，保留其 API 与 MagicNet eBPF/探测 tags。普通 Clash PUT 在受控启用 hook 时先持久化有效 selector 成员；失败返回 503。非 MagicNet 构建默认不启用此集成。
