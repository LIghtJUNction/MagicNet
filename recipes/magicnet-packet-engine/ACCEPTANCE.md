# 引擎验收

1. 真实 Android arm64 二进制 version 元数据含审核 revision 与 with_ebpf；同一二进制合法 TUN/eBPF 配置 check 成功，缺关键能力/缺出站失败。
2. TUN 启动创建 magicnet0，停止只撤销自有资源；Android VPN slot 未占用。应用绕过与 DNS 同时验证。
3. eBPF local/hybrid 只作用于目标 UID/cgroup；重复 backend、自身 socket、共享 UID、include/exclude、TCP-only/UDP-only、IPv4-mapped IPv6 逐项验证。
4. hybrid 下游空→出现→消失→恢复：local 继续，shared pending/attached 正确；shared-only 无接口不假 ready；TC 检查有实际程序归属。
5. dns_mode 三值乘 local/shared，含私网 DNS、排除主体、协议禁用和 DHCP。结果符合优先级，不用 DoH 误作明文 DNS。
6. FakeIP 与 bypass 重叠、危险范围、分片/token 来源、防回环和热更新的现有流行为有真实数据包用例。
7. 缺 cgroup/TC/helper、已知未修复内核组合安全失败；capability probe 成功但实际挂载失败时，公共状态不能 ready。
8. TLS/UDP/QUIC、支持的分享协议、DNS、Clash selector/urltest、userspace Tailscale 实际端到端通信验证；仅 check 成功不算通信通过。
9. hotspot 有真实客户端时验证双栈 TCP/UDP 返回路径；没有客户端全局 IPv6 时将 IPv6 结论标记为未覆盖。`route_status=ready` 不能由规则存在单独推导。
10. 按 2026-11-06 用户要求迁移 sing-box 1.15 原生 TUN 栈，模板/生成器/旧快照恢复均省略 stack，真实核心 check 不再输出该弃用告警。保留同一锁定核心的 hotspot 回程、DNS、IPv4/IPv6、应用策略、长连接、CPU/RSS/延迟比较；真实设备结果单独记录。该 stack 维度独立于 tun|ebpf 模式。
11. 执行 VLESS_ENCRYPTION.md 的 VE-005 矩阵：普通/none 回归、三种 appearance、两种 RTT、32/1184 字节有效测试公钥、多 key/padding、非法值与长字段、各导入/编辑/刷新/恢复入口，均不得丢字段后假成功。真实核心 check、受控服务器互通和取消/超时资源分别记录；仅原生解析探针通过不算协议通过。

12. 执行 CORE_LIFECYCLE.md 的 CORE-A01–A06：握手错误回调、挂接/关闭重叠及竞态、重复流的资源回收、固定参数内存测量、上游 WireGuard 完整差异与 AWG 保留、生产 tags 和 Android arm64 构建。每项绑定实际候选 SHA，并分开记录宿主与设备结果。

本次迁移未重新编译或运行 Android 数据面；这些场景均未验证。固定 fork 可用作合法实现前提，不代表已由配方独立重建。


## 安装清理与突发 UDP 内存（2026-11-03）

更新和安装继续使用唯一、有 ownership 标记的事务目录；失败先恢复再清理，恢复失败保留唯一恢复材料。清理分批遍历，避免文件数量决定瞬时列表内存，不新增时间戳备份。UDP 索引达到 1024 项后，在最后一项释放时丢弃空索引的底层空间；小流量仍复用索引。保留分片锁、共享引用计数和旧连接不能删除新连接的规则。测试覆盖大批连接释放、重建及安装成功/失败/恢复/未知目录保护；记录性能与内存实测，不把微基准当作真机 RSS。接口和运行依赖不变。

13. Android CLI 系统路由、auto-detect、显式默认接口、网络策略/类型/fallback、平台客户端各自注入空接口；只有无绑定系统路由保持真实拨号尝试，其余保持暂停。设备暂停不被网络恢复解除。
14. 空接口→Wi-Fi→空接口→蜂窝，包含重复空回调和延迟旧更新；旧上下文取消，恢复触发原重置；race 检查通过。实际 OEM 路由和端到端业务另作设备验收。

## 0.2.5 Tailscale 直连验收

在合并构建中验证普通绑定不受影响。使用 Tailscale 专用绑定检查每包独立的八字节可写前缀、原始内容、批量复用、并发、错误返回及已有前缀。两端隔离并关闭 DERP，保持单一核心进程，在两种默认接口之间往返，逐次核验 UDP 主监听绑定、对端直连地址和端到端 HTTP 响应。保留旧核心的失败对照。

## 0.2.4 严格探测验收

15. 同一固定核心分别启用和不启用 with_lx_probe 构建；MagicNet 的 ARM64 与验收用核心元数据含该标签，无标签版本和未带 expected_status 的调用保持旧 API 与历史行为。
16. 指定真实出站的 HTTPS GET 返回 204 时，HTTP 200 严格结果同时包含 strict_probe=true、expected_status=204、ok=true、http_status=204 和有界 delay；0 ms 可接受。200、重定向和错误 HTTP 状态均返回 ok=false/http_status 原值，不能用“收到响应”或 HEAD 延迟替代成功。
17. 错误证书、连接失败、超时和取消按合同给出失败 reason 与可空的真实 http_status；无无限等待、错误正文读取或私密字段。非法参数返回 400/invalid_request，URL 与响应头边界实际受控。
18. 配置将测试域名路由到另一可用代理，同时指定故障出站：严格结果仍失败；反向对照证明请求经过指定出站。探测前后 selector 值和旧测速历史不变，调用方拒绝缺失严格标记的旧响应。配置 check、主机回环、Android 执行与真实公网结果分别记录，不互相代替。

#472/#473：测试没有 platform interface 的 Tailscale CLI 默认路由切换、eBPF 次级 UDP socket exemption、Clash hook 正常与失败路径、无 cache 的重启回放。真机网络切换结果单独验证。
