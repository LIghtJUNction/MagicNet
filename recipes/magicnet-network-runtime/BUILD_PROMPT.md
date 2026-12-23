# Android 网络运行时

依赖 engine 提供 sing-box/check/Clash API/TUN/eBPF，依赖 policy 提供默认配置、selector 和本地规则数据。先结构化生成候选配置，再 sing-box check，最后在串行、有截止时间的生命周期事务里生效。集成验收：两种数据面、业务策略、订阅来源、API 与公共状态一致，失败恢复旧有效状态。

必须完整阅读 [SUBSCRIPTION_CONTRACT.md](SUBSCRIPTION_CONTRACT.md)、[LIFECYCLE_CONTRACT.md](LIFECYCLE_CONTRACT.md) 与 [ACCEPTANCE.md](ACCEPTANCE.md)。runtime 0.1.1 从固定 v1.8.0 源码补齐订阅端到端合同，包含 #426 多源反馈、URL 身份统一、同名不同节点、逐源转换完整性和批次诊断；0.1.2 补齐 #429、#430 暴露的命令预算、服务交接和 PID 范围要求。

0.1.3 增加实际引用目标与冲突 tag 的对应检查、逐来源原生已知数量下界和网络策略部分恢复的完整基线。保留 LIFE-A01–A07；新增 SUB-A19–A20，不将数量下界等同于完整字段语义，也不因原生格式未知而拒绝受支持转换器。

## 生命周期与所有权

路由 ownership 与清理新增遵守 LIFE-011：完整 RPDB 观测和内核数值表过滤相互核验，保留重复计数及外部同优先级占位；只有身份明确的 lookup 才归一化。命名变化和数字外观别名不得改变数值目标。首次删除前未知须保留 ledger、返回失败且零写入；删除中途观测失败停止后续并保留 ledger，不回滚已完成的明确归属删除。prepared 基线须有 `rule_table_format=verified-2022`；旧基线仅在核心停止且无 TUN 路由时由 `state_begin` 重建。active schema 2 保持兼容，旧漏记规则不得自动追认。

显式停止按 LIFE-012 先完整读取三类维护身份，任一未知时零静止动作；身份明确后在等待配置锁前静止自有 hotspot 周期循环，新增步骤不强杀已执行 reconcile；原事务协议保持。quiesce/拿锁失败先 try 共享配置锁，持有 guard 后逐项核验核心/归属，再按此前确认运行的 kernel watchdog、hotspot watchdog、fswatch 集合恢复；锁忙或 I/O 未知须保留原错误并标明 restoration deferred，不新建后台任务或继续争锁；未知或原停止状态不补启，恢复失败不能掩盖原错误。分别验收锁等待、核心退出和网络恢复，不用配方收录代替设备耗时改进。

从 runtime 0.1.20 延续的只读 TUN 投影必须在既有 paused/unknown/stale 前置判断后，核对未过期 present/missing 缓存的单一已归属 PID 与实时启动时间；不同代际、PID 复用、多核心或不可读显示 unknown。not_required 不要求启动代际核对。读取不探测网络或路由、不重扫归属、不改 canonical、失败计数或恢复预算；公共 JSON 不增加进程标识。CON-A08 同时覆盖真实 connectivity.status 与 service.status 消费链。

runtime 0.1.18 按 CON-005/CON-A08 先检查 FIB 路由目的前缀是否与静态排除后的必要范围相交，再评估流量条件。无关或已排除区间内的条件路由不改变完整与明确缺失结论；相交范围内的非零 `tos` / `dsfield`、无法解析的值及缺值均保持未知，不计作无条件 TUN 覆盖；明确数值零保留默认匹配。健康检查、机器 readiness 与 watchdog 共用观察器，未知清除连续缺失且零恢复，独立联网观测及既有预算保留。

runtime 0.1.9 增加 CON-005/CON-A08–A09：独立观察 TUN 自动路由，以双确认、启动宽限、共享冷却和每次开机预算约束标准核心重启；Google 结果保持独立。固定 Android/KernelSU 模拟器必须主动丢失自有规则并验证真实应用流量恢复，日常回归不依赖物理手机。

CON-A09 使用一次性 x86_64 AVD 的受控模拟蜂窝夹具：先验证模拟器身份、adb 控制链路并保存 Wi-Fi 启用状态，通过 Android 服务临时关闭 Wi-Fi，再有界取得连续两次相同的单 eth0 netd/RPDB/出口基线。准备完整后才注入 RPDB 丢失及移动数据关闭/开启；后者先核对唯一默认 phone/数据订阅与当前 WWAN/eth0 连接的归属，再通过 `cmd phone data` 控制。关闭后须证明用户/有效数据均关闭、当前精确连接为空、接口 DOWN、旧 netd 网络消失；仅原逐应用 UID 元数据可精确迁移到 UNREACHABLE，恢复后返回。独立延迟 enable guard 和 finally 负责失败及主机中断后的恢复；三阶段 `cellular_lifecycle` 缺失、超时或畸形均失败。恢复仍须通过路由、就绪和同应用 UID TCP 实测。finally 恢复并核对原 Wi-Fi 启用布尔值；报告缺少夹具准备或恢复证据不能通过。此场景的模拟蜂窝重连证据不覆盖 Wi-Fi 切换恢复。

CON-A09 的恢复证据须涵盖 Android netd 的逐应用 UID 规则：只有物理网络身份、已知权限、接口/FIB、允许范围、逐应用优先级/范围和其他网络均不变时，才从元数据精确派生 selectors 并接受 netId 变化。全局规则按 NONE/NETWORK/SYSTEM 的实际权限核对 mark/mask；NETWORK/SYSTEM 禁止出现全局 23000 规则，逐应用规则遵守其独立的 mark/mask。规则完整字段和重复次数逐项匹配，采集器与独立报告门禁分别验证，剩余规则保持一致；缺项或无法解析仍失败。生产恢复预算、机器接口及证据 schema=1 保持现有合同。

runtime 0.1.6 增加 [CONNECTIVITY_CONTRACT.md](CONNECTIVITY_CONTRACT.md)，须完整阅读并执行 CON-A01–A06。复用现有监督，在核心运行且归属明确时进行低频 Google 检查；持久化退避、差异探测、路由/DNS恢复、事务性订阅更新及重启都有有界条件。普通状态和诊断不触发探测，不改用户停止意图，不增加第二套订阅/生命周期状态机。

runtime 0.1.7 增加 LIFE-006/LIFE-A11。模块与框架两层锁必须使用不同私有文件并按固定顺序获取，不能让父进程持锁等待再次获取同一锁的子进程。用真实固定 kamfw 执行监督器并发、重复启动和停止集成验收，验证长驻 watcher 不持有模块控制锁。同时执行CON-004/CON-A07：正式模块自带受管HTTPS执行器和信任根，在无系统curl的Android中验证真实能力与有界探测；缺执行器与网络失败分开报告。

启动、ensure、停止、重启、supervisor、开机入口与卸载使用同一归属模型。PID 不是充分身份证据，必须核对可执行文件/命令/启动身份与模块所有权；未知不杀进程；toggle 同样拒绝启停并保留 watchdog 意图。透明 effective 仅取可解析且唯一的实际透明入站，配置缺失/损坏/无匹配/重复为 unknown；事务目录存在但 phase 缺失/空/不可读也为 unknown，按 LIFE-008 与机器/canonical 共享判断。先优雅停止，超时按所有权安全升级，记录失败；无关进程/iptables/路由不能被 flush。

Wi-Fi watcher 已确认退出或处于僵尸状态时按 stopped 处理；存活但身份不可读仍为 unknown。读取 cmdline 失败后重新核对存活状态，避免把恰在读取间隙退出的进程留成永久未知。

connectivity 与 Wi-Fi watcher 各自的 start/stop 按 LIFE-009 共享同一生命周期互斥。停止必须等待已进入启动临界区的调用完成，再核验并停止其发布的监督循环；重复启动保留健康 PID，并发启动只留一份循环。争锁有界，长期监督进程不继承控制锁。

runtime 0.1.15 按 CON-006/LIFE-010 处理核心已退出而监督循环仍在运行的情况。watchdog 不能只发布 paused 后留下指向无人监听端口的 DNS 捕获或自有热点路由；须尝试取得既有配置/生命周期锁，再次确认核心已停止、模块仍启用且未收到停止请求，才复用停止后的幂等清理。只处理已有 ownership 证据覆盖的 DNS、guard、路由和热点 offload，不启动核心、不探测公网、不改用户配置。锁忙、身份未知或新核心已启动时零清理；失败保留恢复证据，由后续既有 tick 重试。机器 schema 与 canonical 状态域保持不变。人工 check 自身不执行停机清理，待处理的观测请求不阻止后续后台 tick 按同一锁与归属合同清理。

config apply 对有效配置和规则指纹无变化时不重启；transparent apply 显式重建当前数据面。状态读取无写；写生命周期完成 publish/reconcile。
周期 hotspot reconcile 使用非阻塞争锁，繁忙时无副作用跳过，不发布当前 owner 的状态；I/O/锁错误仍报告失败。实际尝试后，无论成功或失败都发布新的规范化观测。显式 service start|stop|restart 的锁获取有界等待，保留 startup/disabled/owner/事务恢复检查；参考实现只把服务操作锁预算从 2 秒扩为 10 秒，其他配置操作仍为 2 秒，该预算不代表完整操作耗时。
模式切换只收 tun|ebpf，先校验候选、记录旧配置和资源、停自有核心、启动并验证目标，再提交。任一步失败可回滚字节与 owned 资源；中断 journal 保留并可恢复。不声称多个 OS 资源更新同时原子。

## 订阅

URL 来源每行一个，最多五个；默认要求公网 HTTPS，显式授权的本地 HTTP/HTTPS 来源遵守 SUB-016；与本地文件来源互斥。完整定义和来源证据以 SUBSCRIPTION_CONTRACT.md 的 SUB-001–SUB-019 为准；所有入口统一规范化、去重与缓存身份，同一主机的不同 path/query 不能误并。支持 sing-box JSON、Clash/Mihomo YAML、base64 与分享链接/文本；原生 VLESS/VMess/Trojan/SS/SOCKS/Hysteria2/AnyTLS/TUIC；复杂 TLS/transport、别名、块标量与转义需要完整转换器，缺转换器明确拒绝，不猜内容。VLESS encryption 必须遵循 engine 的完整字段合同，不能静默剥离，也不能用短字段限制截断长密钥。
下载每次请求、重试和跳转均验证 URL/TLS、全部解析地址与下载链边界，并钉选已核对的数值 IP，防 DNS rebinding。公网链保持 HTTPS/public；受信任链限定同一 scheme、主机、端口，全部地址须属于该 origin 的明确 CIDR，公网跳转不能借信任清单升权。用受控路径，不读用户 curl 配置或危险 loader/proxy 环境。IPv4-mapped 解析结果按嵌入 IPv4 校验并钉选。未配置 UA 时，默认标识遇 HTTP 403 在同一预算内改用 `clash.meta` 重试一次，不落盘、不覆盖用户 UA（#434，SUB-A21）。

runtime 0.1.13 的私密 `.config/sing-box/subscription-trust.list` 仅由设备 CLI 明确管理，按 SUB-016 限定 origin、本地 CIDR 与可选 literal loopback SOCKS5；缺失或空清单保持默认拒绝 HTTP/本地地址。CLI、WebUI、安装向导和定时刷新共用授权，界面接受 HTTP 语法不产生授权。复用现有受管 curl、锁与事务；信任更新不下载、不重启。升级保留设备已有授权和订阅历史，发布包不携带构建机授权；历史结果与当前运行证据分别报告。

候选来源、完整 JSON 节点数组、合并配置、selector 选择、用量和 journal 同属一事务。jq 结构化合并，禁止用 AWK/正则改 JSON。空/不合格组 fail-closed；节点命名碰撞不覆盖受控服务 selector。
逐源转换完整性先于跨源合并：同名不同端点保留，真正重复可合并并保留来源；不能用去重后的总数与去重前原始条数比较而误拒多源，也不能为避免拒绝而放过丢字段。任一来源获取失败且无同身份缓存，或无法完整转换，整批保留旧代。新增批次状态采用 control 的 SUBSCRIPTION_INTERFACE.md / subscription_batch_v1，区分本次候选与旧已保存配置，不能只报旧 configured_count。
引用只阻断无法确认目标的实际冲突，指向无关 `base` 的 detour 不能阻碍两个异端点 `HK` 保留；允许的重命名与同源引用重写按 SUB-007。每个有可靠原生数量的来源，在用户过滤和跨源合并前，按一致的有效节点计数与完全重复折叠语义独立校验转换数量下界；同源完全重复可折叠，其他来源不能补数。未知格式允许转换，未知计数不能公开为已确认零；数量通过仍需独立验证字段语义。
VMess WebSocket 独立保留 server、Host、SNI、path；SOCKS 用户名/密码同时有效。失败/中断保留旧源、配置、选择及恢复证据。URL→本地→URL 同样原子；本地内容不上传公共服务。
原生节点计数与构建须显式处理单节点解析失败，在 POSIX sh/dash、Bash 和 Android BusyBox 下保持相同失败语义；不能因 set -e 提前退出而把已知的语义不完整误报成计数设施错误，也不能让其他有效节点掩盖不完整来源。
URL 规范化清单、来源索引或缓存映射写入失败时立即停止该批次；先退出读取循环，再统一清理本次临时文件，保留旧有效配置，不能继续提交部分来源。
结构化 jq 表达式至少覆盖 CI 的 jq 1.7.1 与当前开发机版本；reduce 结果继续绑定变量时显式括起完整表达式，避免只在新版解释器中可解析而使整批合并失败。
订阅应用和刷新使用单独、有上限的整次命令预算，覆盖最多五源串行获取（含每源重试/跳转）、逐源转换、候选校验、激活与失败清理；不能在各来源仍处于允许预算内时，被普通命令的 180 秒默认值提前终止。实现交付须说明默认总预算与各阶段上限的关系，保留显式超时覆盖的合法范围和优先级；较短覆盖触发原有中止/恢复，不忽略覆盖、不关闭截止时间，也不把订阅预算传播给长期核心或守护。控制器异常退出后的孤儿清理等待须独立有界，不能随订阅总预算一起延长。
周期 off/12/24/48/72 小时，单 refresh owner；超时、信号、并发 updater 和旧 PID 不生成重复驻留任务。订阅刷新不刷新上游业务分类数据。

## 应用、Wi-Fi、热点和 DNS

热点的 IPv4 FIB 覆盖必须来自有界读取的唯一有效 tun-in，而非仅寻找 default 或两条 /1。按 route_address（缺省全族）减静态 route_exclude_address 计算必要范围，复用普通 TUN 的区间、条件及竞争路由观察。合法分段覆盖可 active；必要路由缺失、linkdown 或全 IPv4 排除为 pending；相交的非零/未知 TOS/DS、源地址、多路径或竞争路由为 unknown，排除范围内条件不干扰结果。配置缺失/损坏/多义、非 tun、非 magicnet0、非固定数字表 2022 或动态范围无法观察保持 unknown。原有 RPDB、FORWARD、内部 peer 回程证据继续必需，已知 RPDB/FORWARD 缺失优先 pending。向 ip 传递的独立表参数必须按 LIFE-011 选择数值 2022，数字外观名称不能劫持查询；参数字节与实际解析必须由严格夹具及 Android 对照验证。只读状态不改配置/归属记录、不发公网请求，机器与 canonical 使用同一结果；eBPF shared 路径保持独立。

包身份在当前 Android 所有用户中解析，支持共享 UID、卸载重装；proxy/direct/bypass 语义按根行为保留。bypass 同时从两种数据面和 DNS 捕获排除；netd UID 0 代发 DNS 的设备保守保留 bypass 边界，不能谎称所有 DNS 必被代理。
Wi-Fi 读取失败不是空名单，64 KiB 有界并验证普通文件；非法/过大编辑保留旧文件且不切模式。后台轮询状态改变主动发布。
热点 TUN 按已确认下游配置 owned IPv4 路由，代理时保存并关闭 tether offload；eBPF hybrid 仅挂真实下游 TC，无下游 pending。disable、核心停止、卸载恢复原设置，仅删除 journal 里能证明是自己创建的资源。
物理出口 DNS/DoT 的 53/853 保护默认关闭，只有显式 MAGIC_DNS_LEAK_GUARD=1 且规则成功安装才生效，且须与旁路语义一致；浏览器 DoH、外部 VPN 和 OEM 通路另有边界。捕获接口按实际 route 观察，不写死 wlan0。
网络 prefer_ipv4/prefer_ipv6/ipv4_only、MTU 1280–1500、UDP 1m/3m/5m/10m/15m/30m；配置/实际值分层。TUN CIDR 要为派生 DNS 地址留空间，172.20.0.1/30 合法、.2/.3 不合法；fd12::2/126 合法、::3 不合法。默认值不证明与另一 VPN 无冲突。

## Tailscale 与 WARP

userspace endpoint system_interface=false，不创建第二个 Android TUN；显式用户配置后才启用。auth_key 提取到 0600 私密 sidecar，只在核心读取时注入，随后从可编辑配置移除，支持包排除。
路由仅把实际 peers/accepted routes/MagicDNS 引向 Tailnet，不能把整个 100.64.0.0/10 与 fd7a:115c:a1e0::/48 一概当成 Tailnet；在 LAN 前用 preferred_by:tailscale 和显式 ts.net DNS。
disable 保留身份与可恢复设置；enable 检查 revision；logout 先确认核心停止，删自有身份与 key，不删自定义目录或云账号。失败保持 disabled/logout-pending，不自动重新登录；原本停止的核心保持停止。WARP 导入、启停与 rule/global 按显式控制，不覆盖无关 endpoint。

## Android 网络限制恢复

只经已存在 provider 的能力证据识别 AOSP/Oplus 等支持情况，不按品牌猜成功。status/inspect/check 只读；repair/reapply/rollback 必须使用完整身份/原策略摘要候选并显式 --confirm。
写前重新读取全部共享包/用户/策略；私密 0700 目录和 0600 journal 先原子持久化并 sync，再调用 setter/readback；最多 128 身份、每 record 64 KiB。prepared/applied/rollback_prepared/rolled_back 区分；超时和响应丢失保留证据。相同重复无副作用，第三方变更拒绝覆盖；限制回来必须新的显式 reapply，不后台反复清除。
repair/reapply 与 rollback 部分成功后，journal 继续保留整个已确认 UID/包身份集合及每项原策略，另记每项执行与回读进度。不能把“本次剩余待处理子集”写回成完整原始基线；setter 忽略写入、写后回应丢失或回滚中断仍可按读回恢复。第三方策略位或共享包身份变化明确冲突；全部项恢复前不报告 rolled_back，冲突或超时不丢原策略。
不关闭厂商控制器，不放松 SELinux，不加 ALLOW_MULTI；API 配置回读成功不是 DNS/Play 成功。

## 0.1.5 目录与锁所有权

状态只写 `.state`，临时文件与缓存只写私密 `.cache`；旧目录在安装或运行入口按固定映射幂等迁移。迁移复用现有配置锁，不能在未持锁时移动其他写者的数据。配置锁按 LIFE-005 绑定实际执行临界区的进程。TUN 生成器从受管入站及恢复快照移除 `stack`，不改变模式、MTU、UDP 超时和应用分流。

## 0.1.8 订阅重启后的监督恢复

按 SUB-011、SUB-012 与 LIFE-007 恢复完整的已配置维护集合：connectivity、计划 refresh、wifi-policy、hotspot watchdog 与原先活动的 fswatch。初始 journal 恢复、激活、回滚和信号清理在配置锁内仅记录恢复意图，锁释放后再启动 worker；订阅更新 wrapper 保留其 update owner 直至恢复结束。独立 common 入口不获取 update owner，继承外层锁/恢复上下文时按 LIFE-007 返回 2 并保留原状态。fswatch 关闭不能跳过其余维护，stopped/unknown 核心不能据此派生 worker。

订阅重启把 worker 停止与热点路由清理分开。仅热点路由清理未完成时保留归属证据并明确警告，交由既有 post-start 和 watcher 重试；热点是否就绪继续单独判断。真正 worker 停止失败、未知身份和 DNS 清理失败继续阻断启动。orphan 先筛对应 loop/worker 命令，再按精确 PID/argv 身份授权；不把无关 CLI 的不可读身份当成该目标未知，也不把真实目标未知当成已停止。

## 系统证书禁用

实现 [CERTIFICATE_POLICY.md](CERTIFICATE_POLICY.md)：默认关闭的 user-0 系统 CA 禁用策略（缺少 enabled 等同 false，开机 apply 直接返回、不改证书或广播；只有显式 disable 才启用），精确 SHA-256/完整主体和大小写无关字面关键词匹配；禁用、恢复、预览与开机重应用。仅恢复自身 ownership，卸载恢复，不注入 CA。

## 0.1.16 当前代理的真实联网与候选恢复

按 CONNECTIVITY_CONTRACT 的 CON-007–008，proxy 组当前所选代理必须通过核心严格 GET/204 双目标验证，mixed 数据面另行记录，禁止由 network-test 路由组或旧 HEAD 延迟结果代替。严格能力标记缺失时报告不可用，不判成功、不触发节点恢复。

持续故障按 CON-007 和 CON-A12 续查同组候选。每轮最多三个，从上次完成双探测的位置继续，同次开机跨进程保留进度，恢复后重置。

按 CON-009 在管理配置时支持特定节点域名的 TCP 引导解析。应用 DNS、出站集合与订阅源各自沿用原流程。配置应用、订阅候选与冷启动走同一生成步骤。

自动恢复最多验证三个同组已有真实代理候选，双目标通过后在现有配置锁内重查、checked 保存、运行时 PUT 与双读回，立即复验真实路径。任何失败补偿旧运行值与旧保存值，外部新选择不覆盖并报告 rollback_conflict；原缺省值不变成新持久意图。跨组变更使用有补偿的顺序批次。

人工 connectivity check 和切换即时检查提供新观测，保持单 producer 与停止优先级；人工 check 仅探测，10 秒节流，不执行恢复，也不清空动作/刷新冷却或 TUN 次数。status、health、MCP 与导出继续零公网请求；无新常驻服务、运行依赖或机器写入口。

## 运行中服务与 DNS 安装成本

start/ensure 按 LIFE-013 在共享配置锁内确认精确自有核心存活、停用/移除和恢复入口均不存在、相关元数据明确且无 disruptive 请求，才允许快路。start 保留原取锁协议；ensure 只 try 锁，忙或 I/O 未知回原 shell。保留 bootstrap 和其后的 disruptive 二次判断；start 快路沿用幂等维护启动与原 cgroup 脱离，ensure 快路不补启维护进程，冷启动与不确定条件保持原命令。

DNS capture 按 LIFE-014 在同一次重建中只完整 detach 一次，新建空链免重复 flush，已有链仍先 detach 再 flush。所有规则成功后才挂接，通用入口的清理前置、失败清理、外部规则和重试幂等保持。性能验收绑定同一设备/配置/产物，分别记录调用数、阶段耗时、核心身份、维护进程和普通应用网络。

## 0.1.26 默认省电调度

按 SUB-018、LIFE-015 与 SUB-A27/LIFE-A25，统一受管自动组的 10 分钟测速默认值，
保留旧有效 3 分钟缓存的只读就绪判定，并将配置目录默认扫描间隔设为 60 秒。
更新复用现有生成、校验、生命周期与配置覆盖入口；schema=1、公共字段、依赖及
进程集合保持。显式应用、手动测速、故障退避与本地 TUN 恢复继续按原合同执行。

## 0.1.27 普通公网订阅的引导解析

SUB-019 在默认公网 HTTPS 下载链中提供有界解析回退：先给系统解析最多 3 秒，失败或整组地址不合格时，在同一 DNS 截止时间内通过固定且校验证书的 AliDNS HTTPS 请求 A 和 AAAA。两类结果全部通过格式、问题身份和公网地址检查后才输出固定连接地址；任一必要响应不可信或预算耗尽即失败，不能只保留有效 A 而忽略危险 AAAA。沿用现有 IPv6 引导选择，不使用环境代理或用户 curl 配置，DNS 请求只含主机名和查询类型。

缺失信任清单或安全确认已清空的普通零字节文件使用默认公网路径；最终路径必须为可读、非 symlink 普通文件，且现有 check-source 对当前 scheme/host/port 的安全读取成功。其他路径继续由原 Rust 信任读取和授权校验处理，不把目录、symlink 或不可读文件当成未配置。显式信任来源沿用原解析与 CIDR/同源约束，不发送内网名称到公网 DNS。所有下载继续保留 TLS、全地址钉选、重试与逐跳验证；原始 Location 的 authority 含 userinfo 时拒绝，不能依赖可能省略凭据的 curl redirect_url。

## 0.1.28 受管订阅重试

按 SUB-020 处理直连传输失败。只用已验证地址和当前模块持有的受管回环监听，整个下载共用一个截止时间。保持原有 HTTP 状态处理与可信来源策略。

## 0.1.30 配置来源

按 SUB-021 在现有订阅事务内选择 MagicNet 或 provider 基础，默认不变。provider 跳过默认业务策略生成，仅保留 Android 入口、本地管理与 DNS 防回环适配；不改上游共享启动器。复写在设备适配之后应用，完整基础导入必须重基 checkpoint，失败恢复该 checkpoint。配置更新、启动、停机导入及安装迁移遵守同一来源语义。

## 单源订阅转换

旧式 ss:// 整段 Base64 地址批量转换为 SIP002，保留名称与认证内容。单源转换通过校验且去重后数量覆盖原始条数时，跳过逐条重复解析。数量不足时按原生解析结果核对，多源继续逐源校验。验证旧格式与 VMess 混合输入、重复项、过滤和转换失败回退。

Tailscale CLI endpoint 即使无 app platform interface，也使用网络监控器的默认路由与接口快照；接口变化通知 netmon，停止时取消注册。保留 eBPF socket exemption 和既有 TUN/ebpf 模式。Android Wi-Fi/蜂窝双向切换真机验收需证明同一核心进程内 UDP 重新绑定与直连恢复。

本地 WireGuard 仅支持标准一 Interface、一 Peer、IPv4 全隧道及可选 IPv6 全隧道，明确拒绝脚本、分流路由、未知字段及多 peer。DNS 信息保留但运行 DNS 由 MagicNet 策略管理。保存 0600，默认禁用；仅生成配置模式按已保存的 profile 精确验证专属标签，配置冲突前置拒绝，provider 模式保留。显式启用支持空模板独立来源；失败回滚，独立唯一来源禁用安全停止。
