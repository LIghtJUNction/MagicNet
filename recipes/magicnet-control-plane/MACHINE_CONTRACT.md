# schema-1 机器合同

成功：schema=1、ok=true、command 为规范化命令名、data 为对象。失败：schema=1、ok=false、command、error.code、error.message；退出非零。输出前后不得有 banner、进度或第二个 JSON。重复 --json、未知命令/尾随参数必须是结构化失败。

service.status 分开报告受控进程 running/stopped/unknown、API.ready、readiness.dataplane 和 readiness.overall；仅两者已证实正常才整体 ready。生命周期包括 stopped/unknown/reconfiguring/ready/not_ready/running_unknown。前端不得自行按 PID 推断绿色状态。有效配置缺失、坏 JSON、无透明入站或存在多个 TUN/eBPF 入站时，transparent 的 effective_type/effective_mode 为 unknown，保留独立 configured_mode；不从配置意图推断实际模式。事务目录存在而 phase 缺失、空或不可读时 transition 为 unknown，目录不存在才表示无事务。该判断与 canonical 一致，schema 和命令集合保持。
tun 核对 sysfs magicnet0，并在 auto_route 启用时按有效配置读取必要 RPDB/FIB 证据，未知不当 ready；ebpf 刷新活动程序并检查当前进程的 cgroup/TC attachment，不拿能力探测冒充实际挂载。
hybrid 无下游时 local 可 ready，shared_tc=pending、shared_ready=false；配置了下游则必须全部验证。shared-only 缺下游不能 ready。local/shared 信号未知用 null，旧版本能力未协商不猜测。

## 本地 Zashboard 资源

features 新增 local_zashboard_readiness，service.status.data.api 新增 webui_ready:boolean；固定 .config/sing-box/zashboard/index.html 的文件元数据表明为文件时 true，缺失、非文件或元数据错误时 false。人类 webui status 的 local_ready 共用判断。不读取正文、不创建 .state/父目录、不启动服务或下载。

api.ready、dataplane、overall、lifecycle 的原语义保持：核心停止但文件存在可为 true，API 正常但文件缺失为 false；该信号不表示面板完整性或公网连通性。旧 CLI 字段缺省由 webui 的只读校验回退处理。保留 schema=1、命令目录与披露边界，不返回入口正文、凭据或设备身份。

## 0.2.5 增量：联网与诊断

`connectivity.status` 以及 `service.status.data.connectivity` 返回同一缓存观测，状态为 unknown/pending/online/degraded/offline/paused/stale；`target` 固定 Google HTTPS 204 端点，`path=selected_proxy`；`mixed_path=mixed_proxy` 独立说明 mixed 数据面。字段含 reason/primary_reason、warning、checked_at/next_check_at/retry_in_seconds、失败/探测计数、退避、HTTP/延迟、辅助结果和最近动作。未知数值为 null；用户停止后 paused，不借 PID 或辅助成功声称 Google 在线。读取零写入、零外网探测。

`support.export` 无参数，成功 data 为 `{path,bytes}`，失败 `support.export_failed`。commands/mutation_commands 均显式列入，`support_export={requires_write:true,state_effect:"export-only",fresh_network_probe:false}`；导出只写报告，幂等/并发/失败语义见 DIAGNOSTIC_CONTRACT.md。capabilities 另增加 low_frequency_connectivity 特性。下文稳定快照保留历史证据，不代表新增接口已包含在旧版本。

## 私密边界

sub.status 只返回来源类型、计数、事务/刷新状态、reason 是否存在与合计；wifi.status 只有匹配/连接事实和名单计数。
sub.inspect 才含 URL、User-Agent、过滤器和提供者用量；wifi.inspect 才含 SSID/BSSID 编辑值。明确用户请求后安静读取，不能附到通用诊断、命令捕获或报错文本。
network-access.inspect 的包身份/候选也是私密。状态不返回原始 UID、节点名、凭据或失败原文。
用量按 URL 的摘要关联，不按列表位置；待提交事务不展示新用量；generation 或 URL 改变时拒绝混合快照。

sub.status / sub.inspect 对 URL 与本地来源采用 C-SUB-008 的同一有界、零写入观测；坏编码、NUL、链接、非普通文件、超限或 I/O 错误返回非零结构化失败，不能吞成零来源。service.status 的订阅来源观测失败用 subscription.source=unknown 表达，同时保留独立进程/API/数据面结果。错误与支持包不泄露私密输入，读取缺失路径不创建父目录。

## override 写协议

对象遵守 JSON Merge Patch：对象递归 merge，数组整体替换，null 删除，空对象 reset。
status 脱敏；inspect 读私密 patch/revision；preview-file 仅校验并给脱敏变化摘要；set-file/reset-file 需要 expected_revision；apply-file/apply 激活已保存版本。payload 经有界私密文件传递。
相同意图重复写不递增版本；stale 不同写 override.conflict；锁到期 override.busy。保护管理入站、API、hotspot selector、自动来源规则和 cache-file 等受控值。
.config/magicnet/config-override.json 保存草稿，config-override-active.json 保存选中意图。checkpoint 先去掉上次 patch，再应用当前 patch，保留新订阅与其他写者的新 base。
保存与运行分开；验证失败零写入。激活失败仅在 revision/内容证明归属时恢复 config/checkpoint，遇外部冲突报 override.rollback_conflict；保存意图仍 pending，失败版本不自动死循环重试。显式停止的核心保持停止。

## 多来源精确合同与增量能力

订阅字段、旧入口、公共/私密边界及本轮新增 subscription_batch_v1 的完整定义见 [SUBSCRIPTION_INTERFACE.md](SUBSCRIPTION_INTERFACE.md)。下列快照是旧实现的观察证据，不含该新增 feature；重建必须添加并实际协商它。保持 schema=1，旧字段语义不变，不增加未经设计的机器写入口。

## 稳定能力快照

下列 JSON 是本次运行固定源码的 release CLI 得到的完整公共 capabilities，不是手写假定。重建者必须实现这些能力或给出显式版本迁移，不能静默删除例外写接口。

~~~json
{
  "command": "machine.capabilities",
  "data": {
    "commands": [
      "app.inspect",
      "service.status",
      "core.status",
      "supervisor.status",
      "transparent.status",
      "dns.status",
      "network.status",
      "network.preflight",
      "network-access.status",
      "network-access.inspect",
      "network-access.check",
      "network-access.repair",
      "network-access.reapply",
      "network-access.rollback",
      "sub.status",
      "sub.inspect",
      "wifi.status",
      "wifi.inspect",
      "hotspot.status",
      "machine.capabilities",
      "tailscale.status",
      "override.status",
      "override.inspect",
      "override.preview",
      "override.set",
      "override.reset",
      "override.apply",
      "module-update.status",
      "module-update.check",
      "module-update.install"
    ],
    "features": [
      "versioned_envelope",
      "structured_errors",
      "redacted_status",
      "configured_effective_split",
      "privacy_safe_network_identifiers",
      "readiness_signals",
      "transparent_plane_readiness",
      "dns_capture_preflight",
      "additive_routing_overlay",
      "app_catalog_system_flag"
    ],
    "json_flag_positions": [
      "prefix",
      "suffix"
    ],
    "machine_schema": 1,
    "module_update_install": "detached-worker-staged-reboot-required",
    "module_update_source": "official-stable-github-release",
    "mutation_commands": [
      "override.preview",
      "override.set",
      "override.reset",
      "override.apply",
      "network-access.repair",
      "network-access.reapply",
      "network-access.rollback",
      "module-update.check",
      "module-update.install"
    ],
    "network_access_confirmation": "candidate-and-confirm-flag",
    "override_input": "private-payload-file",
    "override_patch_format": "json-merge-patch",
    "private_commands": [
      "sub.inspect",
      "wifi.inspect",
      "override.inspect",
      "network-access.inspect",
      "app.inspect"
    ],
    "read_only": false,
    "routing_overlay_key": "$magicnet_routing",
    "routing_overlay_schema": 1
  },
  "ok": true,
  "schema": 1
}
~~~

## 应用名称与增量分流能力

`--json app inspect`（规范命令 `app.inspect`）是显式私密只读接口，返回 `data.schema=1`、`scope="owner_user"` 和有界 `packages`，每项包含 `packageName`、`appLabel` 和布尔值 `isSystem`。`FLAG_SYSTEM` 或 `FLAG_UPDATED_SYSTEM_APP` 任一置位归为系统应用。旧桥缺少此字段时保留未知类型，只在全部应用中显示。非布尔值拒绝。清单限制为最大 4096 项、总输出 512 KiB、等待 15 秒。标签可回退包名；主用户范围不能冒充全部 Android 用户/工作资料。桥接缺失、不安全、不可用或输出无效分别用 `app.catalog_unsupported|catalog_unsafe|catalog_unavailable|catalog_invalid`，不得把未知当空清单成功。WebUI 只有在明确旧版/桥接不可用错误时回退包名读取，不把坏 JSON 当成功；清单不进入通用输出/诊断。

capabilities 的 commands/private_commands 包含 `app.inspect`；features 增加 `additive_routing_overlay` 和 `app_catalog_system_flag`（客户端仍须逐项检查可选字段）；`routing_overlay_key="$magicnet_routing"`、`routing_overlay_schema=1`，普通 `override_patch_format` 仍为 `json-merge-patch`。新增的结构化扩展与归属/回滚语义见路由配方；原始数组仍具有 Merge Patch 的整段替换语义，不把它冒充增量编辑。

## 原生 TUN 栈

`machine.capabilities.data.features` 增加 `native_tun_stack`。`network.status.data.effective.stack=default` 表示 TUN 配置省略已弃用的 `stack` 字段，由 sing-box 1.15 使用原生 sing-tun 栈；显式旧值仍如实报告，缺少 TUN 为 unavailable，非法字段为 unknown。该值来自有效配置，不代替进程/API/数据面的 readiness。WebUI 与 MCP 消费者接受新 token，不从 token 推断联网成功；schema-1 和命令集合不变。

## TUN 实时路由证据（0.2.7）

service.status.readiness.dataplane 与 transparent.status.dataplane_ready 在核心运行时复用 health 的 TUN 观测。接口存在且有效配置的 auto_route 必需 RPDB/FIB 证据完整才为 true；任一必要项已知缺失为 false（即使另项未知），无已知缺失而观测或配置不可确定时为 null，并由既有 overall/lifecycle 组合传播。无新增 schema 字段或公开原始路由标识。检查只读且有界；关闭 auto_route 时不要求自动生成的规则，eBPF 与 stopped/unknown 语义保持。该信号证明必要内核资源，不承诺公网或任意 App UID 的真实连接成功。

## TUN 恢复观察（0.2.8）

connectivity.status 和 service.status.data.connectivity 增加 `tun_auto_route`：status 为 not_required/pending/present/missing/unknown/paused/stale；warning 为布尔；checked_at、next_check_at、last_recovery_at 和 retry_in_seconds 缺测为 null；已有时间/间隔及 consecutive_failures、recovery_attempts、recovery_limit 为有界非负数；recovery_status 为 none/pending/ok/failed/busy/cooldown/exhausted。capabilities 声明 bounded_tun_auto_route_recovery；诊断保留这些规范字段，不携带 PID、boot 或规则。原 schema-1 和命令目录兼容，当前所选代理和 mixed 数据面状态不被 TUN 路由结论替换。恢复条件与预算以 runtime/CONNECTIVITY_CONTRACT 的 CON-005 为准。

## 所选代理与 mixed 数据面（0.2.12）

connectivity.status 与 service.status.data.connectivity 使用同一缓存状态。`path=selected_proxy` 表示 proxy 组当前所选出站的严格双目标结果；新增 `mixed_path=mixed_proxy`、`mixed_status`（online/failed/unknown/not_run）和 `mixed_reason`（规范 probe reason），单独报告 mixed 数据面。路径、原因、HTTP 状态与检查时间不能混用；未知值保持 null/unknown，具有正确路径语义的过期缓存保持 stale/pending。缺少严格 probe_path 标记的旧 mixed 缓存即使原为新鲜 online，也必须呈现 unknown 并等待立即到期的新探测，不能作为 selected_proxy 成功。当前代理成功而 mixed 失败时为 degraded/mixed_path_failed，不显示全部在线。

reason 新增 probe_unsupported、selection_changed、mixed_path_failed；核心严格能力标记缺失或旧 delay 响应为 unknown/probe_unsupported，API 不可用为 unknown/probe_unavailable，畸形响应为 unknown/probe_invalid，均不能触发恢复。私有选择变更请求待处理时只读状态可显示 pending/selection_changed，不额外发探测。last_action 新增 failover，action_status 新增 conflict、rollback_failed，分别保留实际动作与补偿结果。

capabilities 声明 strict_selected_proxy_probe、bounded_selector_failover、manual_connectivity_check。公共状态继续脱敏，不加入节点名称、订阅地址、认证信息、PID 或开机身份；内部 request_generation/manual_checked_uptime 不进入机器 JSON。原 schema=1 和机器命令边界保持；人类 connectivity check 不自动加入 commands/mutation_commands，`--json connectivity check` 或其他未设计的机器写操作必须结构化拒绝。读取、health、MCP 和导出零新公网探测、零自动选择变更。

## Play/GMS 自动恢复增量

本节为 schema-1 的增量，前文能力 JSON 保留为历史快照。capabilities.commands 与 mutation_commands 增加 network-access.automatic，features 增加 automatic_google_network_recovery，并声明 network_access_automatic_confirmation=on-or-off-and-confirm-flag。该命令族的无参数读取仍只读。

| CLI 参数 | 行为 |
| --- | --- |
| --json network-access automatic | 只读本地配置与保存状态，不创建目录/文件，不探测策略、不发网络请求、不运行修复或改变计划。 |
| --json network-access automatic on --confirm | root 明确开启未来自动尝试，写入并读回意图。 |
| --json network-access automatic off --confirm | root 明确停止未来自动尝试，保留已完成修复及全部历史 journal。 |

成功 envelope 的 command 均为 network-access.automatic。data 字段如下；读取未知值不能补造成功。

| 字段 | 类型与语义 |
| --- | --- |
| enabled | boolean 或 null；缺配置默认 true，损坏配置为 null。 |
| phase | waiting / clear / repaired / partial / unknown / disabled；clear 仅证明本次已检查的策略正常。 |
| next_check_seconds | 非负整数或 null，当前到下一计划的剩余秒数；到期为 0。 |
| last_checked_at | Unix 秒或 null，记录实际检查开始时间。 |
| checked_provider_count、restricted_count、repaired_count、skipped_count | 非负整数；repaired_count 不大于 restricted_count。 |
| schedule_seconds | 固定为 [60,300,900,3600,21600]。 |

自动白名单精确为 com.android.vending、com.google.android.gms、com.google.android.gsf、com.google.android.gsf.login、com.google.android.configupdater。完整共享 UID 包集合必须非空且全部属于该集合，拒绝前缀匹配、不完整身份和系统/SDK sandbox/isolated 身份。已知策略变换为 android 的 1→0、5→4，oplus 的 1/2/4→0，huawei 的 1..7→0，以及 samsung_wifi、samsung_mobile、miui_wifi、miui_mobile_0、miui_mobile_1 的 1→0；未知值不写。MIUI 仅处理无共享歧义的单包普通 Wi-Fi 和 SIM 0/1 规则，不处理临时规则。Vivo/iQOO 私有策略未适配。

每轮扫描共用一个 30 秒 deadline，库存、所有适配器命令、事务检查和写后读回均受剩余时间限制。每轮最多 8 次实际恢复尝试；明确回滚身份的跳过不消耗 attempt。持久 scan_cursor 轮转 provider 和候选，prepared 收尾最多检查 2 条并同样轮转。prepared 已应用值只对账收尾；原限制仍在时由正常候选重新核验身份与策略；rollback_prepared/rolled_back 身份保持跳过。

配置写和 tick 共用非阻塞调度锁，实际修改复用既有恢复事务锁。锁内复核 enabled 与到期条件，保护每身份完整 journal、原策略及写后读回；互斥仅保护 MagicNet 写者，Binder 不提供原子 CAS；检测到第三方策略冲突即拒绝。同次开机且状态有效时，重复相同设置返回当前 DTO，尤其相同 on 不重置计时、step 或 cursor。关闭不自动回滚，重新开启不抹去用户回滚记录。

缺确认、未知值和多余参数为 invalid_request；非 root 为 permission_denied；锁竞争为 recovery_busy。读状态时，合法开启但 canonical 损坏返回 unknown，明确关闭保持 disabled；坏配置返回 enabled=null、phase=unknown。自动 producer 遇损坏记录不自作修复或清空预算。显式配置写失败沿用 automatic_config_invalid、automatic_state_invalid、automatic_io 或 automatic_clock_unavailable 等规范错误，非零退出且不暴露设备异常原文。

公共 DTO 仅包含上述布尔、阶段、计数、时间和间隔，不加入 UID、包清单、candidate、boot、cursor 或 journal。身份仍通过原显式私密 inspect 读取。内部持久化与损坏校验以 [STATE_CONTRACT.md](STATE_CONTRACT.md) 为准。

## 配置来源增量（0.2.19）

C-SUB-011 的 `subscription_config_source` 能力、两种来源及完整 sing-box 格式声明为可协商新增字段。公共 `sub.status.configuration` 仅含来源 token，私密 inspector 使用相同字段另附编辑数据；canonical 投影到原 subscription 域。意图、已提交基础、运行证据分开，`null|unknown` 不能补成成功；不新增 JSON 写命令。

## module-update 的 curl 许可证兼容

module-update 归档预检须与 Go 安装器共同执行 delivery 的许可证路径和组件归属规则：仅 bin-curl 清单可声明 licenses/curl/ 内安全普通文件。合法许可证项不得被旧目录白名单误拒绝；非法归属、路径、链接、类型、大小或哈希仍返回既有规范失败，不能跳过校验继续安装。

沿用现有命令、DTO、错误码和状态阶段。验证失败保留当前代码和配置；通过预检后，完成 manager staging 核验才报告 reboot_required。旧内置更新器拒绝合法官方包时，可通过 KernelSU 管理器升级官方完整包，沿用原安装与重启状态语义。

## 自动恢复状态的时钟条件

已启用自动恢复但无法读取本次启动的时钟时，`network-access.automatic` 返回 `enabled=true`、`phase=unknown`。`last_checked_at` 和 `next_check_seconds` 为 `null`，四项计数为零，`schedule_seconds` 保持不变。明确关闭时仍返回 `disabled`。只读查询不改写持久状态。

Clash selector hook 为私有内部入口（有界 stdin JSON、复用 checked store），不增加 schema=1 公共机器命令或权限；canonical selectors 只更新有效性/计数，不披露 tag。CLI 事务的 transient 标记仅供 loopback 使用。

## WireGuard 本地配置

wireguard.status 通过 schema=1 和 capabilities 公告。data 包括 configured、enabled（持久意图）、source（magicnet/provider/null）、materialized（当前配置与精确自有 profile 匹配 true/false/null）、effective（仅单个模块自有活核心本地节点目录实际可用 true；确认停止或标签缺失 false；观测不足 null）。保持私钥/peer/配置正文不披露；可用态不等于握手或流量路径。
