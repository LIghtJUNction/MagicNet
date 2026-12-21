# 实现与发行验证

## 2026-12-22 首次使用与应用类型

源码 `c7ca3d9aa897b511732f92ac237bc0bbad3be845`。本地 WebUI 单测 421 项、类型检查、生产构建及 36 项 Java 桥接测试通过。模拟桥验证了应用分类、跨类选择、取消、写入失败后重试及策略回读。Android 16 真机用新编译的只读目录桥与系统包管理器逐项比对，符合原有包名规则的条目分类一致。未安装或启停设备模块。

核心更新到 `4899fb136d3932a4bdc92a6a93bd628424e8067f`。Linux 主机运行 `scripts/test-tailscale-direct.sh`，以两个独立网络命名空间和本地控制服务验证直连。旧版 `2929b06a` 可切换监听接口，但首次直连因预留长度错误失败。新版在无 DERP、无外网条件下，保持同一 PID 通过 Wi-Fi、蜂窝、Wi-Fi 三个模拟阶段。每阶段均验证主 UDP 套接字绑定、对端报告的直连地址及独立 HTTP 请求。执行发送缓冲区并发检测、netmon、eBPF 保护与 Android ARM64 编译测试。尚未在物理 Android 上切换真实蜂窝网络。

## 2026-12-11 公网订阅重试

[实现 #15](https://github.com/LIghtJUNction/magicnet-android/pull/15) 合入 `e375159efd38085ae75654fe42dee1973a725faf`，沿用 v1.9.7 的 AliDNS 引导解析。宿主下载策略测试通过，真实回环套接字配合模拟进程归属和下载器，检查单次重试、双栈地址固定、其他进程占用和 HTTP 错误。另有 9 项引导解析和 10 项网络测试通过。未在真机上复现直连受阻的场景。

## 2026-11-30 订阅 404/410

源码 `dd003f9467659b31f72476c50c59326c1c71a79f`。宿主下载策略覆盖 404/410 单次请求、同源缓存保留和临时失败降级，订阅生命周期和事务原子性/恢复测试通过。

PHK110 / Android 16 / v1.9.3 的原更新日志记录 HTTP 404 后从缓存导入，用时约 175 秒。四种请求标识均收到 HTTP 404。核对已安装下载脚本与源码原件的摘要后，仅替换该脚本。真机 `cli sub update-all` 约 19 秒退出 1，阶段为 fetch，事务与锁均已回收。配置及 URL 摘要一致，服务维持停止。停服后设备直连 HTTPS 有成功响应，原代理节点测速未通过。此记录覆盖文件级补丁与真机下载失败路径，完整发行包及代理联网另行验证。

## 2026-11-26：依赖更新与首页快捷入口的整合验收

整合源码为 `d35ccffba60d8db84f7dc75f93904413b40d0369`。其中规则、Cargo 和 WebUI 依赖来自 `97543ae8`；停止确认及测试夹具来自 `ae5bb87c`；首页的节点切换和订阅管理入口与已发行的 v1.9.3 行为一致。以下为宿主与浏览器检查，完整 Android 安装另行验收。

- 规则发行归档和 manifest 的 SHA-256 与源码固定值一致。全部 116 个 SRS 的大小与摘要均通过检查；生产预打包钩子按固定模板安装 54 个文件，逐一核对了 54 个状态标记。
- 在未修复基线上，320px 中文首页缺少可见的「切换节点」按钮。应用相同的五个 WebUI 文件后，320、360、390、430px 四种宽度的 20 项 Chromium 回归全部通过，另有 44 项状态和并发用例通过。


更新日期：2026-11-26（Asia/Taipei）。历史文档整理基准为主仓 [`5094b8ad`](https://github.com/LIghtJUNction/MagicNet/commit/5094b8adffddd89547b5d198fcbf998546914842)；以下每组结果均绑定自己的源码与运行记录，历史结果不自动延伸到当前候选。

## 配方 0.3.40 的验收范围

公开的 Android 包为 [v1.9.3 / 10621](../../docs/releases/v1.9.3.md)，发布源码为 `a27f2889d236d2ffa36e1970a4d9f9e1a4baab1b`。当前维护源码与树见 [DEPENDENCIES.md](DEPENDENCIES.md)。以下规则和依赖结果属于单独测试的源码候选。

主仓本地提交 `9ee3d620` 将 11 月 20 日的依赖回归绑定到源码 `97543ae821ce41c6024b300e65148542f2f35627`。该记录报告校验 116 个 SRS，生产钩子安装模板引用的 54 个规则，20 项规则安装和 3 项下载重试测试通过。Rust CLI 931 项通过、1 项忽略。npm 干净安装、Bun 冻结锁安装、399 项 WebUI 测试、类型检查与生产构建通过。最终整合提交仍需独立的 Android 安装和发布验收。

## 2026-11-20 反馈迭代的版本与证据范围

| 对象 | 固定版本与范围 |
| --- | --- |
| 当日主仓配方 | MagicNet `0.3.37` / web-console `0.2.14` / control-plane `0.2.15` / network-runtime `0.1.21` |
| 当日 gitlink | [`edf2d9926e9a71000667596c9f80edd547e96363`](https://github.com/LIghtJUNction/magicnet-android/commit/edf2d9926e9a71000667596c9f80edd547e96363)，tree `694aa5b7a661c4e237c89762d12061c9062610fa` |
| 固定核心 | `3a155d21872b22e6b9b75326c98d11f7ff159a2e` / `1.15.0-alpha.13` |
| 当日公开稳定版 | [v1.9.2 / 10620](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.2)，源码 `bd7e33f6234eeac3894b846eba30745104bbaa2c` |
| 11-20 手机基线 | 模块元数据 v1.9.1 / 10619；安装文件组合的单一源码身份为 not_claimed |
| 11-20 ARM64 候选 | 2262512 字节 CLI，SHA-256 `424ab31f1d635b649d954866d1c1c5569aa8c4a30890085ff7c7e53c838583c2`；CLI 与 lifecycle/network 两份脚本的文件级替换，元数据保持 v1.9.1 |

11 月 20 日的维护源码包含当时稳定版之后的路由身份、DNS 安装和生命周期修复，当日 update.json 指向 v1.9.2。候选文件级后测与完整发行包安装验收分别记录；本节不把旧元数据当作候选源码证明。详细范围见[反馈迭代报告](../../docs/feedback-iteration-2026-11-20.md)与[结构化证据](../../docs/evidence/feedback-iteration-2026-11-20.json)。

## 2026-11-20：反馈驱动的路由、DNS 与生命周期迭代

源码分三次推送：`862239b` 修正数值路由表身份及旧 prepared 基线迁移；`49d3c63` 删除 DNS 新空链 flush 和同次安装中的重复跳转扫描；`edf2d99` 暂停停止前的自有热点周期提交，并为已确认运行核心增加保守 start/ensure 快路。路由身份未知保持 ledger；停止失败恢复先 try 共享配置锁，锁忙/I/O 未知保持 restoration deferred；快路继续 bootstrap/disruptive 复核、维护幂等与 cgroup 脱离。

已完成的宿主与隔离内核验证分别为：路由所有权 66 项（其中别名 8 项与迁移 1 项另在 BusyBox 通过，不重复计数）、boot 分派 6 项、隔离 Linux netns；DNS 顺序/故障 15 项和快路 6 项；Rust service 定向模块 44 通过、1 项既有 Android mksh 专用 fixture ignored。它们覆盖相应分支，不代表全项目 Rust 测试、所有 Android OEM 或公网长时间稳定性。

同设备基线为热 start 2844/5061/2488 ms（PID 均不变）、ensure 2538 ms、stop 19698/15571 ms、cold start 37065/35712 ms。两次停止后 TUN 规则均为 0、普通应用国内 HTTPS 200，重新启动后 Google 严格 HTTPS 204；启动分段观察中 network-ready 为 6640 ms、core-launch 为 5810 ms。候选重复 start 为 2952/479/544 ms，ensure 为 373/313/2507 ms，核心身份均保持；stop 为 16342/16915 ms，cold start 为 34695/34193 ms，部署后的首次 cold start 34419 ms 单列。停止后两族 TUN 规则均为 0、普通应用国内 HTTPS 200，候选双站点严格 204 通过。热调用仍有慢样本，停止没有稳定提速证据，冷启动仍约 34–35 秒。

验收期间的节点 27→25 对应到已记录的 WebUI apply_subscription_filter 成功操作及来源刷新；新增第 7 条过滤精确匹配 2 个 VMess，保留当前 25 SS 与过滤设置，不指认具体操作者。普通 start 均为 cached skip，三组隔离实际 cached 分支均退出 0、配置字节不变且无 replay/refresh。25 个共有节点的 server 变化与同次源更新相符，但缺少响应前后对照，不能精确归因。未变的 24 份文件仅属于 config/magicnet 与 env，前后性能不称严格同配置 A/B。

该次单来源订阅刷新成功仍耗 225 秒，native 48 / import 25 / skip 23，converter failed 后原生回退成功。134 秒是整个 convert 与 native fallback 阶段，不是 converter 超时；单次 file 调用默认名义预算 12 秒加 1 秒 TERM 宽限。现有 failed 原因未细分，多遍原生解析/校验仍需计时定位；未删除完整性门或修改生产订阅策略，225 秒更新列为本轮未修重点。

三轮基线蜂窝重连在 5666/6382/6647 ms、候选额外一轮在 6649 ms 的轮询窗口内观察到双站点严格 HTTPS 204。各轮前后核心身份与两族各 2 条自有规则保持，候选前后 route present、warning=false，health 退出 0；#436 保持 NOT_REPRODUCED/open。窗口不是准确恢复时延，不覆盖真实 Wi-Fi 切换或实际规则丢失后的恢复，历史 NOT_VERIFIED 继续保留。

结束时三类维护进程 3/3 自有，app_cgroup、unknown、unavailable 均为 0；core、overall/dataplane readiness 为 true，fswatch running，TUN present、warning=false、当前恢复计数 0。探针 APK 卸载退出 0 且已确认不存在，7 个自有临时路径清理完成。主仓 test-check-recipes.py 19、test-release.py 18、test-release-plan.py 42 项通过，check-workflows.sh/actionlint 退出 0；完整配方闭包已在主仓集成 HEAD 上通过 check → pack → archive check → build，包含 8 个包与 62 份 Markdown，固定源码与公开版本索引一致。

## 2026-11-19：导航布局本机验证

ssmcp 执行已恢复。本轮源码先推送 `4110fc9` 补充布局观察与深链接回归，再以 `75da8b3` 修复减少动态效果样式引入的侧栏高度过渡、实际滚动容器观察缺口和小数像素裁切。最终受测 tree 为 `c12d49b393ee718d2f2340dcabec93db517396cb`，与 GitHub tree 一致。

开发机首次定向 78 项为 74 通过、2 跳过、2 失败；最终相同测试组为 76 通过、2 跳过、0 失败，覆盖六种视口。类型检查和生产构建通过。两个失败及前后几何数据保留，未降低完整可见性、正文位置或焦点断言。后续提交遵循本机验收约定，未等待远程自动 CI。复现、真实截图与范围见[导航报告](../../docs/navigation-2026-11-19.md)及[结构化证据](../../docs/evidence/navigation-2026-11-19.json)。浏览器预览不代表设备桥接、模块安装或网络验收。

## 2026-11-19：订阅恢复与全部手机页面迭代

源码依次推送节点标签/空列表修复 `920ec2be`、Android awk 与旧 SS 回退修复 `43e0de3e`、首页导航 `1731973d`、工具构建失败传播 `87ce1596`、全部页面 `a5062e1c`、手机交互断言 `adbfe716`、长页滚动前置和翻译标签定位 `6c71b1a3`。配方以 M79–M83 固化这些要求。

真实订阅经过原有用户筛选后恢复为 27 个节点（25 Shadowsocks、2 VMess），当前配置与 CLI 节点标签集合一致。先前只有 2 个节点的直接原因是外部转换遗漏旧 SS，加上 Android awk 解析错误令回退失败。保留订阅链接和筛选意图，不以放宽筛选增加数量。

WebUI 单元测试 399 项、类型检查和生产构建通过。390/430 手机宽度的两种主题与交互共 62 项通过；360 完整批次首次 143 项通过、6 项旧定位失败。修正当前输出、菜单和就绪提示定位后，对应 4 文件 15 项全部通过。两个批次按原始结果分别记录，不宣称首次完整批次零失败。14 页浅色与深色截图已逐页复查。

#436 真机受控删除了 2 条本模块自有 IPv4 捕获规则，健康检查和 readiness 均识别缺失，后台记录 1 次恢复尝试。故障阶段同一普通应用仍可完成两目标严格 HTTPS 204，因此应用断网没有被复现；约 91.93 秒后测试因配置变化守卫终止，严格结果保持 `NOT_VERIFIED`。后续独立只读观察确认核心重启、自有规则与就绪恢复、同一应用两目标 HTTPS 成功。配置差异仅有 selector 标记与出站定义顺序；标记已定位到固定框架正常启动的标准化代码，27 个真实节点参数未变；其他规则变化尚未完全归因，OEM 自然触发原因仍未确定。此观察不替代完整故障恢复验收。

源码 `adbfe716` 的 [CI 构建](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44356085246) 已通过，包含 package smoke、package install smoke 和完整包 smoke；该 push 构建沿用源码元数据 v1.8.5 / 10613，不等同计划中的 v1.9.1 真机候选。[同提交的浏览器 CI](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44356085163) 记录 884 通过、5 失败、5 跳过：1 个手机与 1 个桌面用例的长页前置不成立，2 个翻译标签受新增提示文本影响，另有 1 个桌面直链导航可见性失败。`6c71b1a3` 修正前两类测试前置，保留原断言，CI 结果需另行回读。

当时，本地 v1.9.1 完整模块包已启动并进入 OpenSSL 编译，随后开发机 ssmcp 会话更换，执行接口对最小请求也返回 `INVALID_ARGUMENT`。该快照无法回读本地最终构建、安装新版或完成临时测试 APK 清理，因此当时上述项目保持未验证；后续恢复执行后的记录单独绑定新证据。此前已装到手机的 CLI/WebUI 为 `1731973d`，73 个文件哈希通过；该记录不覆盖后续全部页面改版。公开稳定版保持原身份。

## 节点列表与界面修复

2026-11-18，本轮源码固定为 [`fa0de2e1`](https://github.com/LIghtJUNction/magicnet-android/commit/fa0de2e137b9f54d31628b5d899001fb11be8a13)，配方集成为 `09256c46`。节点列表改读当前已提交配置，停止优先读取遗留 tags.txt；合法空出站不再复活旧缓存。代理分组页返回时刷新，并丢弃离开页面后的旧响应。共享界面同步调整留白、层级、导航、按钮与深色样式。

节点测试 9 项、诊断导出测试 3 项、WebUI 单元测试 399 项以及类型检查、构建通过；代理页浏览器执行 10 项通过，界面导航与版式执行合计 64 项通过、1 项按视口条件跳过。浏览器批次不合并为去重测试数。完整配方检查通过 8 包 / 62 份 Markdown。失败复现、截图、提交和范围限制见[报告](../../docs/node-filter-ui-2026-11-18.md)与[JSON 证据](../../docs/evidence/node-filter-ui-2026-11-18.json)。

最终源码 CI 在 2026-11-18 20:24:52（Asia/Taipei）快照中，Code Quality 已 success，其余三项仍 in_progress；运行中不计为通过。本轮未安装手机或发布新版本，以下 v1.9.1 真机证据仍仅适用于 `5169e071`。Issue #436 的 OEM 路由丢失触发原因仍待受控真机证据。

## 当前 main 的并发迭代

`2a7dcddd` 修复无关目的范围的条件路由污染 TUN 证据，以及排队手动检查阻止核心退出后的后台清理；相交范围中的未知条件仍为 unknown，手动命令自身不执行清理。修改前失败、修改后通过的用例及 83 项源码 / 79 项配方与发布工具检查见[范围与恢复边界报告](../../docs/network-recovery-boundaries-2026-11-18.md)。

随后热点观察改为核对配置所需的 IPv4 路由范围，`6d67ce0d` 恢复规范表号参数；`a9746751` 将未过期 TUN 缓存绑定当前核心 PID/starttime，身份不符或不可读时显示 unknown。78 项源码与 19 项配方检查器测试、完整主机 fake Magisk 流程、Clippy、fmt、actionlint 和 8 包 / 62 份 Markdown 配方流程通过，详见[报告](../../docs/tun-generation-hotspot-gate-2026-11-18.md)与[JSON 证据](../../docs/evidence/tun-generation-hotspot-gate-2026-11-18.json)。

以下为 `a9746751` 在 **2026-11-18 11:41 UTC** 读取的 CI 快照；后续状态见各运行链接，运行中不计为通过。

| 工作流 | 快照状态 |
| --- | --- |
| [Network Regression Evidence](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44293729835) | success |
| [Code Quality](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44293729890) | failure，另行定位 |
| [Build MagicNet source](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44293729943) | success |
| [Android KernelSU Acceptance](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44293729877) | in_progress |

较早 `2a7dcddd` 的 [Build](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44286014957)、[Quality](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44286015161)、[Network](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44286015133) 已 success，[Android](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44286015001) 为 cancelled。主仓配方集成 `896c8134` 的 [Recipe checks](https://github.com/LIghtJUNction/MagicNet/actions/runs/44295084605) 已 success；这些状态按 11:33 UTC 读取结果记录。

## 诊断隐私测试修复

后续主分支 [c2ccbd3e](https://github.com/LIghtJUNction/magicnet-android/commit/c2ccbd3e03e4757a88fc342018449676a22ca224) 仅修改诊断导出测试。旧断言把数字 UID 在整份报告中匹配，合法系统计数含相同数字也会报泄露；受控样本已复现这一误报。修复保留独特私密字符串的全文检查，严格断言 exclude_uid 为 present/count 投影，并在同一报告保留值为 10112 的公开 MTU 正例。严格 JSON 相等仍拒绝原 UID 数组及额外字段。

该提交的 [Code Quality](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44298081441) 与 [Network Regression](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44298081591) 已 success。生产代码与运行脚本相对 a9746751 未变；a9746751 的 [Android](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44293729877) 后续已 success，其较早 quality 失败快照仍保留。v1.9.1 发布身份继续固定 5169e071。

## 正式 v1.9.1 / 10619

[正式发布运行 44281871820](https://github.com/LIghtJUNction/MagicNet/actions/runs/44281871820) 固定主仓 `6b5524d3a64cbcaa13d8a383075d7eeaa32a22a2` 与源码 `5169e071`，不可变发布配方快照为 `d9f6f1546f519d1b1ccbe4ba505936506ff3a9ab`；attempt 2 最终 success。公开版本于 2026-11-18 11:22:48 UTC 发布。

同一源码的首轮 [Code Quality](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44280408002)、[Build](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44280408154)、[Network](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44280407987) 和 [Android](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44280408107) 均 success。

WebUI 实际通过 **399 项单元测试、typecheck、build，以及 865 项浏览器测试**；另有 **5 项既有视口条件跳过，0 失败**。浏览器覆盖手机、横屏和桌面；跳过项不计为通过。

正式 Android 首轮在故障注入前失败：UDP 基线 `baseline_app_not_captured`，5 秒超时、accepted=0；当时未删除路由规则、未执行恢复 tick。此失败保留于[首轮 artifact](https://github.com/LIghtJUNction/MagicNet/actions/runs/44281871820/artifacts/14418092905)，首轮未通过发布门禁。

保持源码、测试断言和超时不变，仅定向重跑失败的 Android job **一次**。第二次 **13/13 阶段、5/5 重启通过**；UDP 基线 6 ms / accepted=1，路由缺失被观察后在一次有界恢复内回到 present，应用连通性和上行重连验证通过，夹具恢复完成。随后 verify 与 publish 通过，见[第二次 artifact](https://github.com/LIghtJUNction/MagicNet/actions/runs/44281871820/artifacts/14421184121)。

同源码 source Android 首轮也通过，UDP 基线 7 ms / accepted=1，见[对照 artifact](https://github.com/LIghtJUNction/magicnet-android/actions/runs/44280408107/artifacts/14418811244)。重跑成功没有确定正式首轮 UDP 超时的根因；两次结果均保留。

公开 [MagicNet-full.zip](https://github.com/LIghtJUNction/MagicNet/releases/download/v1.9.1/MagicNet-full.zip) 为 **61,429,074 字节**，SHA-256：
`a3a6fae7c3959bdd40cbec8abd554337d289fbeca4da15c816dba48b76e6120a`。无认证实际下载的 HTTP、SHA256、364 文件 CRC 与来源核对见[公开下载证据](../../docs/evidence/publication-verification-v1.9.1.json)。

## 一台 ARM64 手机的验收候选

本节对应源码 `5169e071` 的本地 `v1.9.1 / 10619` 构建。已核对 CLI/core 哈希与构建记录一致；未将该本地 ZIP 与公开发布 ZIP 宣称为逐字节相同。

| 验收项 | 已观察结果 |
| --- | --- |
| 升级与配置 | 版本生效，原有配置保留 |
| 真实订阅与普通应用 UID | Google / Cloudflare HTTPS 返回 204；新鲜 strict/selected 与 mixed 观察 online，TUN 为 present |
| 导航 | 14 页导航已在手机检查 |
| Zashboard | 首屏按钮物理点击成功，Chrome 打开回环面板并携带 hostname/port；页面中的 3 个节点与本地 API 数据匹配，未公开名称 |
| 蜂窝中断 / 恢复 | 断开 10 秒后恢复，180 秒 / 13 次状态采样保持 TUN present；末尾应用两目标 204，但严格探测 degraded，因此整项保留 needs_review |

手机最初一次 Cloudflare 请求 connect timeout，随后同一普通应用 UID 使用默认与 IPv4 请求均返回 204（约 0.95 s / 0.84 s），未更换节点。该暂态失败的原因尚未确定。

前两次蜂窝实验因后台 Chrome UID 的 DNS 基线失败而在断网前中止；补充 INET 组无效。仅恢复 Chrome 前台、无 root 目标预热后，同命令取得两目标 204，说明该 UID 探针受前后台状态影响，具体系统策略未确定。最终实验在每组应用探针前确认 Chrome 前台。断网与 180 秒观察完成，末尾 Google / Cloudflare 分别为 204（1.39 s / 0.45 s），网络设置复原；严格所选代理探测为 degraded / endpoint_specific、mixed 为 online，原始 outcome 保持 needs_review。未观测到 TUN 规则丢失或自动恢复，不将此结果写为 #436 已修复。详见[本轮报告](../../docs/releases/v1.9.1.md)和[脱敏设备证据](../../docs/evidence/magicnet-v1.9.1-device.json)。

19:48（Asia/Taipei）只读回查时，所选代理与 mixed 均为 online、warning=false，TUN 为 present，网络开关保持原值。此回查单独保留在证据中，原蜂窝实验的 needs_review 结论不变。Zashboard 请求 [#457](https://github.com/LIghtJUNction/MagicNet/issues/457) 已按已发布功能与真机结果关闭为 completed。

跨 OEM、最低 Android/WebView 版本、长期运行、持续性能与耗电仍未覆盖。[#436](https://github.com/LIghtJUNction/MagicNet/issues/436) 的换网触发根因和真机实际丢规则后的恢复仍开放；模拟器故障注入与本次未触发规则丢失的手机重连分别计证据。

## 历史记录与复查

压缩前的全部日期记录、旧版本、失败、计数、哈希和历史索引保存在[固定基准全文](https://github.com/LIghtJUNction/MagicNet/blob/5094b8adffddd89547b5d198fcbf998546914842/recipes/magicnet/VERIFICATION.md)。该链接指向不可变提交，旧记录中的“当前”仅表示当时的状态。

实现与发布操作见[源码构建指南](../../generated/magicnet-android/docs/build.md)、[发布指南](../../docs/releasing.md)和 [v1.9.1 说明](../../docs/releases/v1.9.1.md)；配方来源与许可见 [PROVENANCE](PROVENANCE.md)。各并发修复的精确源码复查命令保留在上方报告中。

主仓基本复查：

```bash
python3 scripts/check-recipes.py
python3 scripts/test-release.py
python3 scripts/test-release-plan.py
python3 scripts/test-check-recipes.py
bash scripts/check-workflows.sh
```

## 2026-11-24 — #460 stop completion and stale service observations

Reporter evidence is limited to v1.9.3 and “stop then refresh still running”; no device environment was inferred. Source changes are reviewed separately in LIghtJUNction/magicnet-android PR #13. Reproduced client defects: successful launcher exit ignored failed/running post-stop observations; same-owner older status responses could overwrite newer stopped observations. No claim that these explain all device-side failure or restart cases.

Baseline production functions failed the three added negative regression cases. Fixed WebUI full `npm run check`: 403 tests passed, typecheck and Vite production build passed. Two final controls additionally verify unknown -> stopped reconciliation and nonzero command exit despite stopped observation; focused suite 33/33 passed. Mock device I/O only; no Android device/WebView, real traffic, user computer, private subscription or production service used. Device-side stop/restart diagnosis and reload recovery remain unverified.

Recipe validation passed: `recipkg check`, pack, archive check and complete Chinese prompt generation; archive contained 8 packages / 62 UTF-8 Markdown files. Recipe pin regression suite 19/19, release validation suite 18/18, release-plan suite 42/42 passed. No release or deployment was invoked. Source PR #13 CI was still running when this record was written.


2026-11-25: Source candidate `1078f7802a10faea49d55baefab704bb9587b710` adds an independent test-only smoke model correction. Baseline and original tested merge both reproduced the missing route for legal `table ' 2022'`; new regression failed before the model correction, then 23 kernel-model tests passed. The model now normalizes the numeric table token, filters table-specific rule queries and retains live-core/unscoped-flush rejection. Production routes and lifecycle scripts are untouched. Exact production readiness in the mock changes from exit 1 to 0, with absent-core negative control still exit 1. Hosted CI for this candidate is pending; no claim of full artifact acceptance.


Source `ad77c2bb8825840a65632c4b07fe55c33b487db5` independently corrects test-only Kamfw instance enumeration. An 8-second Ubuntu 26.04 process sampler captured 22 distinct multiple-PID sets: live shell descendants shared the loop argv with their parent. These snapshots establish a reproduced false instance count mechanism, not the identities of the historic hosted PIDs. mksh 59c-43 matches the failed job log; container BusyBox is 1:1.37.0-7ubuntu1 (historic hosted version was not logged), kernel is the cloud host 6.18.57 rather than the hosted 7.0.0-1020-azure. Bounded unchanged test repetition passed 10/10; corrected suite passed 4/4 across all four shells and both backends. A deterministic inventory regression fails against the old enumerator and passes fixed; two independent live service trees remain two instances, and an orphan remains visible after its parent exits. No lifecycle or signaling code changed. Latest hosted CI remains pending.

## 2026-12-02 — #463 订阅策略组导入

Android 源码 `8710b9d537bd55979de7eabb0cbcc39c32790e4c` 增加默认关闭的策略组保留设置。宿主合成 Clash 配置覆盖组名、节点顺序、组间引用、HTTP 测速地址、订阅路由不导入、坏成员失败及关闭后的移除。候选由同一固定版本的 Linux sing-box 核心执行配置校验，并通过代理链重建。更新配置的宿主检查使用合成数据，未连接服务商。

Rust CLI 测试最终通过 926 个单元测试及 96 个集成测试，1 个现有测试跳过。高并发首轮出现已有生命周期和管道夹具的间歇失败，降为四线程后整套通过。Clippy、WebUI 407 个单元测试、类型检查、生产构建与六种视口上的 66 个相关浏览器用例通过。WebUI 设备命令使用模拟桥接。未进行 Android 真机验收或发行新安装包。

## 2026-12-02 — 节点与订阅操作简化

Android 源码 `84e675410cbbcd8dc4dc280af506af3e419de0f0`。WebUI 本地 401 项单元测试、类型检查和生产构建通过。六种视口共 78 个浏览器用例通过，覆盖直接选节点、核心回读、特殊名称、展开测速工具、设置回读与单次订阅刷新投递。浏览器使用模拟桥接。

[v1.9.5 / 10623](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.5) 已于 2026-12-02 10:12 UTC 公开为稳定版。[发布任务 46850101546](https://github.com/LIghtJUNction/MagicNet/actions/runs/46850101546) 首次运行成功，完整发布质量门禁、Android 15／KernelSU x86_64 验收、资产校验和索引同步通过。版本标签指向快照 `444bf510e165d8e5881246bfa9df87549ecc2856`。公开的 20 项资产均已上传，服务器摘要与下载的 SHA256SUMS 一致，来源元数据对应上述 Android 源码；发行 update.json 与主线稳定索引内容一致。本机下载核对的是发行元数据和清单，安装包的完整字节由发布门禁验证。未进行物理设备部署。

## M90 候选恢复续查

Android 源码 `e30968abb4a9a6cce9c3746d0a82f8879fd13058`。CLI 测试及 Clippy 通过。独立 CLI 进程夹具验证前三个同组候选均失败时保留旧选择，下一次恢复从第四个继续，严格双目标和 mixed 复验通过后切换。夹具使用受控的核心 API 与网络响应。

## M91 订阅节点专用引导 DNS

Android 源码 `465457bbb72e98abd9f0133beb189efb1d6161b5`。主机 DNS 配置、真实 sing-box 检查、文件权限与订阅下载测试通过。PHK110 隔离核心验证同源八个节点均通过双 HTTPS 204。真机配置应用后撤销临时出站覆盖，并激活原订阅节点，25 个出站使用按后缀匹配的解析器，mixed 代理双探测通过。首次禁止缓存的真实订阅更新在源站返回 HTTP 522 时退出，保留既有配置。

真机正常停止并重启核心后复核了新的核心身份、25 个节点的专用解析、已选订阅节点及普通应用 HTTPS。Google 与 Cloudflare 为 204，百度为 200。撤掉的出站覆盖没有复现。无缓存实测遇到提供方 522 后保留既有节点，重验普通应用仍通过，未取得可导入的新一代远程内容。正式发布运行 [47076192821](https://github.com/LIghtJUNction/MagicNet/actions/runs/47076192821) 在启动前被 GitHub 账单锁阻止。

## 主仓源码入口整理

移除两个独立候选的子模块登记及配方入口。主仓 `generated/` 只跟踪 `magicnet-android` 的固定提交。Recipkg check、归档检查和完整 build prompt 核对通过，闭包仍为八包与 62 个 Markdown 文件。

## 2026-12-09 省电配置试用

实现固定到 `b2510c8a4fa6a8dd8ef3b4140ced0be197029370`，沿用 sing-box
`3a155d21872b22e6b9b75326c98d11f7ff159a2e`。主/链式受管自动组由 3 分钟
改为 10 分钟，配置扫描由 15 秒改为 60 秒。说明见
[省电配置](../../generated/magicnet-android/docs/power-saving.md)。

开发机从固定源码和已有缓存构建同版 Linux 核心；service-selectors、singbox-chain、
anthropic-routing 三组回归通过，包含真实核心校验和本地实际转发。新增覆盖旧 3 分钟
缓存离线就绪、非法周期拒绝、受管组迁移、自定义组与选择保留。五个生产 Shell 文件
的针对性 ShellCheck 和 diff 检查通过。

真实 fswatch 集成中，Bash/sh 与 util-linux/BusyBox 的四种组合，以及 BusyBox shell
配合 BusyBox backend 均通过。该主机的 standalone BusyBox shell 会将裸 `flock`
解析为内部 applet，强制 util-linux backend 的组合因此拒绝 `-E`；该组合未通过。
主机缺少 mksh，要求 mksh 的完整 lifecycle 脚本未执行。设备使用实际自带 Shell 和
已安装框架完成启动及 60 秒 worker 间隔回读，宿主环境限制与设备结果分别记录。

一台 Android root/arm64 手机在已安装的 v1.9.6 / 10624 上应用了五个文本脚本补丁。
应用前以设备核心校验私密候选，再调用现有 `cli config apply` 与监督器入口。
实际主自动组为 10m/10m、25 个成员，四个 AI 自动组继续 10m/10m；
懒启动保持启用，运行中的配置监视器为 60 秒。核心已重新加载，
overall/dataplane readiness 均为 true；严格联网检查主目标 HTTP 204，
secondary 和 mixed 路径均 online。订阅、已保存选择及覆写内容保持。

主仓完成 check → pack → 归档 check → build，8 个包、62 份 Markdown 的闭包与完整提示词通过校验；固定源码、三语 README 和复用工作流一致。

本轮公开 Release 和 update.json 仍为 v1.9.6，设备使用上述文本配置补丁；
源码默认值、配方与固定工作流同步供后续正式构建使用。手机检查时接电，
本轮没有断电长时间续航对照。240→60 次/小时扫描与 20→6 轮/小时测速
是持续运行时的调度频率计算；电池改善百分比需独立续航对照。

2026-12-09 07:50 CST：源仓构建 [48185482704](https://github.com/LIghtJUNction/magicnet-android/actions/runs/48185482704) 的 fake-magisk-smoke.sh 第 1251 行仍断言旧 3m 周期。提交 `614a8feaeac41d8c1addc7604fbcdf08d6fd4fdc` 仅同步该断言为 10m；使用真实生成及归一化函数输出的合成 VLESS 配置执行完整 jq 断言，旧版退出 1、新版退出 0。bash -n 和 diff 检查通过。完整打包 smoke 尚未复验；无设备配置变更。


## 2026-12-09 订阅 DNS 与失败恢复（#464，发布前）

实现固定到 [`a76cc0eaf7b8039c570701a88d983a5cf6c53a9b`](https://github.com/LIghtJUNction/magicnet-android/commit/a76cc0eaf7b8039c570701a88d983a5cf6c53a9b)。普通公网 HTTPS 来源的系统解析最多使用 3 秒；失败或地址集合不合格时，在原 DNS 与来源总预算内使用固定 AliDNS HTTPS 引导解析。A 与 AAAA 整组校验、原主机 TLS、逐跳授权和完整事务保留。安全清空信任策略后可回到默认公网路径，显式可信内网路径保持原解析。

开发机最终通过 10 项真实 HTTPS 网络回归、9 组引导解析回归和 15 项可信来源回归，以及订阅用量脚本；最终源码文本检查覆盖 869 个跟踪文件。引导夹具使用实际 TLS 请求，覆盖系统解析失败与特殊地址、完整 A/AAAA、TLS 拒绝、预算和隐私边界、清空与异常信任文件；这些结果验证的是受控宿主网络条件。另以原始 Location authority 覆盖用户名、用户名密码和 scheme-relative userinfo 拒绝，并保留路径中的合法 @；原始响应头未作为公开证据保存。

WebUI 的 subscription-failure、subscription-state、i18n 三组单元测试合计 13 项通过。subscription-recovery 与 subscription-sources 的失败场景分别在 320px 窄屏和桌面运行，共 8 项 Playwright 回归通过：读取失败保留草稿、下载阶段说明与来源编辑、重试当前 URL 草稿及空草稿禁用、本地失败重新选择文件。npm run typecheck 与生产构建通过；构建保留既有 bundle 体积提示。

发行快照改为 release-run-<run_id> 辅助标签，准备发布不增加分支。scripts/test-release-plan.py 的 43 项宿主回归通过，包括远程分支集合保持、恢复身份检查及拒绝普通快进改写已有标签。业务配方升级为 magicnet 0.3.47、runtime 0.1.27、control 0.2.17、webui 0.2.19、delivery 0.2.14；首次完整 check、pack、归档 check 与提示词 build 通过，闭包为 8 个包、62 份 Markdown，LOCK 在打包时重新生成。最终 gitlink 提交后的活动固定点校验已通过。

本轮没有复现反馈者的原始订阅和设备环境，也没有新增物理手机或 Android WebView 验收。上述浏览器与真实 TLS 宿主结果不替代设备证据；正式发布的质量、构建、Android 和资产报告按同一固定源码独立核对。发布前稳定入口仍指向 v1.9.6，v1.9.7 的软件身份与稳定索引由正式发布事务推进。

## 2026-12-10 订阅导入修复正式发布（v1.9.7）

[v1.9.7 / 10625](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.7) 已正式发布。实现固定到 `faf48e5e18f9745c29c96b6d8b66cb29d5c3f1f0`，发行配方快照为 `f600af416ce572dd2933874d24bf1e521bfc0b99`。[发布运行 48329846593](https://github.com/LIghtJUNction/MagicNet/actions/runs/48329846593) 的构建、完整质量检查、Android Simulation Gate、资产验证和发布均成功。

最终源码保留分阶段失败说明、当前草稿重试和本地文件重新选择，并仅在已有配置时提示“当前仍保留原有配置”。开发机复核通过 12 个浅色/深色与六视口组合、8 个失败恢复场景和 13 项相关单元测试，类型检查及生产构建通过。正式质量检查中的 rust-fmt、rust-clippy、rust-test、Shell、组件、webui-check 和全量 webui-browser 均通过；Android 15 / KernelSU / x86_64 模拟器验收通过。验证范围为受控网络、浏览器和 Android 模拟器。

发布后独立核对了 20 个已上传资产：SHA256SUMS 的 19 条记录与相应资产的 GitHub SHA-256 digest 完全一致；清单自身及 build-source.json、发布 update.json 的内容摘要也与 API 一致。build-source.json 的源码、配方、版本和版本码与正式标签一致，普通安装包、离线完整包及 latest 入口均指向 v1.9.7。

主线三语 README 与稳定 update.json 已同步 v1.9.7 / 10625；最终固定点检查使用同一源码，配方闭包保持 8 个包、62 份 Markdown。

## 2026-12-11 WebUI 日常操作与动效

在 light 的 main 工作区验证前端，源码基于 ab13b4a2，包含本轮前已存在的工作区改动。403 项单元测试、Vue 类型检查和 Vite 生产构建通过。入口脚本约 615 kB，gzip 后约 198 kB，构建仍提示分块超过 500 kB。未增加运行依赖。

Chromium 以模拟桥覆盖 320、360、390、430、844×390、1280×900。14 页浅深布局及同组交互共 186 项通过。合并统计两批最终浏览器用例，415 项直接通过，7 项按设备条件跳过。桌面动效中间帧有 1 项在读取变换时已错过过渡类。把取样移到动画事件中，在第 75 毫秒检查缩放比例严格介于 0.6 与 1 之间，六种视口各重跑三次，18 次均通过。重跑与布局子集不重复计入总数。

应用菜单在 320、360、390、430、640、844、900、1180、1280 像素下分别切换中文、英文和俄文，27 组均未越过视口左右边缘。节点切换覆盖延迟回读、不匹配、成功、无障碍状态和减少动效。预览使用合成服务、节点、流量和应用数据。未在 Android WebView 验证真实服务或流量，未发布安装包。

## 2026-12-11 回环开关与单层导航

反馈后的第二轮改版在 light 的 main 工作区完成。首屏以回环控制服务，底栏或侧栏直达节点和订阅。首次回归发现代理组计数进入了标题的读屏名称，桌面首次配置区也超出了视口。拆分标题和计数、调整可用高度后，两项均通过。另有用例检查切换节点时的行位置、等待标记与核心回读，以及单个应用的展开操作不会勾选该应用。

最终构建通过 403 项单元测试和 Vue 类型检查。入口脚本 615.09 kB，gzip 后 198.12 kB，仍有超过 500 kB 的构建提示。Chromium 分三批完成，核心操作 81 项通过、3 项跳过，六个视口的 14 页明暗主题及同组交互 186 项通过，其他导航、订阅与移动交互 149 项通过、4 项跳过。合计 416 项通过、7 项按设备条件跳过。

另在中、英、俄三种语言下检查 320、390、844 和 1280 像素宽度的运行界面，以及 320 像素宽度的首次设置。15 组均无横向溢出，开关完整可见，静止时没有运行的动画，点按运行信息后焦点到达详情区。录屏使用模拟桥和合成数据。尚未在 Android WebView 或真实网络下验证。


## 2026-12-11 全部页面与切换动效

本轮保留回环主体的位置，只让缺口两端的 23 条线收拢。手机应用列表勾选首行前后，行顶端距离视口顶部均为 368 CSS 像素。390 像素宽的录屏覆盖 14 页，正常状态下 13 个内页标题顶端均为 89 CSS 像素。切换期间没有采到正文完全空白的渲染帧。回到概览后，静止时运行的动画数为 0。开启减少动态效果时，开关与主题直接更新。

403 项单元测试、Vue 类型检查与生产构建通过。入口脚本 616.20 kB，gzip 后 198.55 kB，构建仍有超过 500 kB 的提示。Chromium 六个视口的明暗主题与交互检查 186 项通过。另在 320、390 和桌面运行 390 项操作测试，初次有两项发现网络恢复后缺少明确的 Google 状态。将恢复提示放回延迟指标后，相关 12 项通过。最后再跑概览、导航、应用与恢复等 99 项，94 项通过、5 项按设备条件跳过。不同批次重复用例只计一次，合计 569 项通过、7 项跳过。

另外检查深色 320 像素宽的中文、英文和俄文页面，42 组均无横向溢出。链式代理已存配置、读取失败和未保存草稿均保留编辑区，空白配置能进入订阅。快速切页时，延迟完成的旧请求没有覆盖新选择。录屏使用模拟桥和合成数据，未在 Android WebView 或真实网络下验证。

## 2026-12-11 配置来源、复写与 eCapture 退役（M97）

实现 `0671f147189b8214f6468a22be4a8f7fc79866e7`。默认 MagicNet/单来源完整 sing-box provider 切换、复写代际重基、停机导入、故障恢复、升级保真与退役载荷清理已补实际代码夹具；本地主机 Rust/Clippy、ShellCheck、418 项 WebUI 测试与 18 项六视口交互通过。媒体附件已发布，逐帧与手机字号检查通过，正常速度在线播放检查受浏览器预览限制。实际范围、错误反例、两个宿主环境限制与远端发行门禁的区别见[本轮验收记录](../../docs/configuration-sources-2026-12-11.md)，未宣称真机已安装或真实应用联网已验证。

## 2026-12-21 Issue #472/#473

固定 sing-box testing 2929b06ab6704ee82b041f42e8d884c8e08841a5、独立实现 6c35cb625d2ca11a3ca282fdb18ec40ef790dfc7。宿主 Rust selector 回归、Clash/Tailscale Go 包回归与真实本地 Clash API 错误路径/无缓存重启回放已通过；新增 CI 门禁复测对应固定源码。未在物理 Android/Tailnet 实测蜂窝-Wi-Fi 切换或重启，不把模拟/宿主结果说成真机证明。
