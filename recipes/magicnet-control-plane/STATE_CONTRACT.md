# 文件即状态

.config 持久化用户意图；.state/machines/<domain>.state 是每域唯一 public canonical；其他 journal/PID/owner/cache/probe 只作为恢复与观测输入；.log 是诊断历史。
固定域：service、transparent、subscription、subscription-refresh、selectors、app-policy、supervisors、wifi、hotspot、dns、mcp、tailscale、transactions、overrides、module-update，以及独立 producer 发布的 connectivity。每个文件 schema=1，有界 key=value token，字段分别表达 configured、observed、phase、ownership；不把所有事实挤进 running。

connectivity 的单调截止时间、退避、失败次数、恢复级别和订阅冷却由监督 producer 原子保存。普通 reconcile 不覆盖此域，状态读取不创建文件或发网络请求。开机 token 只用于预算有效性判断，不进入 JSON/MCP/诊断文件。新鲜度未知或重启后旧观测保持 stale/pending；主目标成功才有 online。

任何状态写入必须先 reconcile 外部事实：准确进程身份、接口、cgroup、TC、路由/防火墙。枚举失败 unknown，等待外部条件 pending，旧观测 stale。透明 effective 仅来自可解析且唯一的透明入站；配置缺失、损坏、无匹配或重复时为 unknown，不回填 configured。事务目录存在而 phase 缺失、空或不可读时为 unknown，与机器快照一致。驻留 producer 内部状态变动后主动 publish，不能等退出才发布；普通生命周期写操作结束 reconcile。
每文件 staged/synced 原子替换。跨域先完整计算、stage/sync，再逐个提交；后续替换失败回滚已替换文件。多个 rename 对无锁读者并不同时可见，需要跨域快照使用机器接口，其底层 OS 探测也不是全系统瞬时原子观察。

canonical 不含订阅 URL、SSID/BSSID、selector/node 名、原始 UID、token/secret/password/auth key、原始 reason、完整配置或命令输出。用布尔、计数、规范化 token。
selector 用户选择在 .config/magicnet/selector-selections.json；旧 .state 路径仅迁移输入。替换旧状态入口必须先迁 producer/consumer、补行为回归、确认恢复不依赖，再删除旧路径。
WebUI 展示按钮、对话框、未保存草稿留内存；任何跨 WebUI 生命周期的后台操作必须有设备文件证据并投影到 canonical。
journal 留下旧配置、原资源值和准确 ownership，不代表可以当成第二个公共状态。支持包不导出私密恢复内容。

## 必须区分的事实

保存的意图≠物化配置≠运行指纹≠API ready≠数据面 ready≠真实 App 网络可用。
Tailscale enabled/resumable/logout_pending 与是否在线分开。
module-update accepted/installer exited/staged/reboot_required 与 effective installed version 分开。
网络策略 configured_verified 只表示 setter 后 API readback 一致，不表示 Play Store/DNS/下载可用。

订阅当前已提交来源数、失败候选来源数、source缓存文件数、节点数和套餐记录行数分别是不同事实。subscription_batch_v1 使用机器接口表达同 generation 的多字段视图，不新增第二份 public marker 来让客户端自行拼凑。来源读取失败时，subscription canonical 的 state/source/configured_count 为 unknown token，支持包的 source_mode/configured_count 同样未知，不能发布成零来源成功。service.status 的 subscription.source 为 unknown 而独立服务事实保留；生产者和消费者共同遵守 SUBSCRIPTION_INTERFACE.md 的 C-SUB-008。普通读取不为补状态创建文件或目录。

## 统一目录

运行观测与构建元数据统一在 `.state`，可丢弃缓存和私密命令载荷统一在 `.cache`。WebUI、配置编辑、订阅候选、文件与节点命令都只生成 `.cache` 路径；沿用普通文件、owner/mode、链接、大小和原子发布检查。MCP 通用文件接口拒绝 `.cache`、旧 `.tmp`、旧 `.local/state` 与 `.state/directory-migration`，包含路径别名；迁移后的私密数据不能进入公共状态。旧根只作迁移输入，成功后不再保留第二套消费者路径。

## 独立配置保存

候选及旧配置备份沿用编辑器 8 MiB 上限；从已打开文件描述符最多读取上限加一字节，以检测增长或超限，不能只依赖初始文件尺寸。恰好达到上限仍可保存，超限在事务前失败，配置、备份、标记和密钥均不变。

独立配置保存将 `.config/sing-box/` 下的 `config.json`、旧配置的 `config.json.bak`、`standalone-config` 及本次变化的 `tailscale-auth.json` 放入同一现有事务。候选校验通过后先预检全部目标，再暂存、同步和逐项替换；预检拒绝任一目标时不提交配置或密钥。后续替换失败按逆序回滚已替换项，并报告回滚或清理错误；全部替换完成后的清理失败保留已提交事实。

事务始终使用候选校验时绑定的目录身份。打开全部目标目录后核对设备号与 inode，任一不符即在暂存前拒绝；提交继续使用这些已核验的目录句柄，不能重新按路径写入替代目录。

备份保留旧配置的原始字节，包括无效 UTF-8；旧配置不存在时不虚构备份。配置、备份、标记和 keys 的私密输出均保持 0600。

## 联网路径与选择补偿（0.2.12）

connectivity 仍是唯一联网 canonical 域，同一 producer 分别发布当前所选代理与 mixed 数据面的真实结果；候选验证、选择已保存和修复动作完成不能替代新网络证据。人工 check 可更新观测与探测计划，但不得清空共享动作冷却、订阅刷新间隔或同次开机的 TUN 恢复次数。内部请求代次、手动节流时间与 probe_path 语义标记不进入公开 JSON。旧 mixed 缓存缺少严格路径标记时读作 unknown，由 producer 安排立即到期的新探测，同时保留已保存的动作/刷新冷却、TUN 次数与其他恢复预算。普通 reconcile 和状态读取不改此预算。

选择变更保留旧运行值与旧保存值，在现有配置锁内复核后先 checked 保存，再 PUT 与读回；保存失败不改变运行态。失败补偿恢复两种旧值，原缺省项保持缺省；遇到外部选择不得覆盖，返回 rollback_conflict 并保留实际差异。多个组按有补偿的顺序批次处理，不声称跨文件和运行 API 的瞬时原子性。不得将私密节点或组名复制到公共 connectivity token。

## network-access-auto 独立状态域

在既有域上增补 .state/machines/network-access-auto.state，由分钟 connectivity watchdog 的到期检查及明确确认的配置写发布。普通 reconcile、机器读取、WebUI 刷新与 MCP 不重写该文件，也不为缺失状态创建父目录。每文件有界 4 KiB、完整 key=value、原子替换，拒绝重复/未知/缺失键和不安全文件。

| 必需字段 | 合同 |
| --- | --- |
| schema、domain | 固定 1 与 network-access-auto。 |
| boot | 当前开机 token，仅内部判断旧计划是否有效，不进入公开 DTO/MCP/诊断。 |
| phase | 沿用自动 DTO 的 waiting/clear/repaired/partial/unknown/disabled。 |
| step | 0..4，对应 schedule_seconds 的当前索引。 |
| clear_armed | 0/1；一次 clear 观察允许下一次发现限制时重置到 step=0，随后消耗该标记；持续限制不重复重置，unknown 不触发重置。 |
| scheduled_uptime、next_uptime | 非负单调秒数；waiting/disabled 的差为 0，其余阶段的差严格等于 schedule_seconds[step]。 |
| last_checked_at | Unix 秒；尚未检查使用 none，机器投影为 null。 |
| checked_provider_count、restricted_count、repaired_count、skipped_count | 非负整数，repaired_count≤restricted_count。 |
| scan_cursor | 非负 u64 轮转位置，用于 provider、候选及 prepared 对账；跨有效配置变更和 boot 保留，递增可回绕。 |

配置意图单独保存在 .config/magicnet/network-access-auto.conf，完整字段为 schema=1、enabled=1/0，同样有界 4 KiB。缺失意图默认开启；损坏意图保持未知，不据此启用恢复。canonical 缺失时可只读投影 waiting，损坏时保持 unknown，不将坏数据改写成空白成功状态。私密 .state/network-access-recovery journal 仍单独保存原身份与回滚证据，不成为第二份公共事实源。

启用后的首次检查在现有分钟 watchdog 到期时执行；新 boot 或失效的 uptime 基线重置退避，scan_cursor 与历史 journal 继续保留。每轮先保存 unknown、递增后的 cursor 和下一 deadline，再进入有界扫描，完成后更新结果计数。崩溃/超时也消耗已预留的时隙；未到期 tick 与有效同 boot 的相同 on 不改文件、步进或期限。

next_check_seconds 由当前 boot 的单调期限计算，不能用墙上时钟推动退避。last_checked_at 仅供展示；boot、step、clear_armed、uptime 和 cursor 不进入公开自动 DTO。实际身份修复、主动回滚优先级、共同预算和并发错误见 [MACHINE_CONTRACT.md](MACHINE_CONTRACT.md)。
