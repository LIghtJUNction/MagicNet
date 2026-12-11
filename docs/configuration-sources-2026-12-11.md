# 配置来源、复写与模块精简验收 — 2026-12-11

功能实现基线：`LIghtJUNction/magicnet-android@0671f147189b8214f6468a22be4a8f7fc79866e7`，tree `d6f810664431c1c22592aaa529daab2ce4f67553`。
配方：magicnet 0.3.50，M97。没有新运行依赖或后台进程。

最终发行验证点：ce29e39daebca24db97c9f9dd72b898fb9f79b91，tree 0c1f561846f3518f43b957497fb71df6802fca59；软件 **v1.9.10 / 10628**。后续提交补齐了真实测试依赖和间接回调的局部 ShellCheck 标注。

## 交付行为

默认选择 MagicNet 配置，安装模块后填写订阅链接即可走既有导入与启用流程。订阅页可改选一个来源的完整 sing-box 配置；节点列表与 Clash 订阅仍使用默认模式。保存选择、已提交的基础、核心运行与真实联网分别呈现。

供方 DNS、业务规则和策略组保留；Android 入口、本地管理 API、DNS socket 防回环仍由模块适配。旧 app UID/package 筛选、DNS bypass、默认热点 watcher 和热点选择重播不会混进供方策略。必要 routing mark 继承供方 default_mark 并保留低位。

配置复写复用既有 JSON Merge Patch 编辑器。完整来源导入会重基，停机 preview/reset 与下次启动也按新基础；订阅失败与中断恢复 config、work、source marker 和 override checkpoint。升级保留来源/复写，切回 MagicNet 使用发行包干净模板。

eCapture 的 CLI、MCP、WebUI、下载钩子和专属实现已移除；构建清除旧载荷并拒绝污染包，升级仅清除自有二进制、版本文件和缓存，保留用户日志。

## 本地主机与模拟验证

| 检查 | 已观察结果 |
| --- | --- |
| Rust workspace 全 targets/features 测试 | 本轮完整执行退出 0；最终追加来源 mark 的 8 项测试与 Clippy 再次通过 |
| 来源/复写/命令所有权 | 覆盖默认、未知来源、事务 pending、多来源拒绝、provider 同名 hotspot、停机重基/reset、实际 localhost selector replay |
| 新 provider runtime / subscription fixtures | 运行真实生成、CLI、override 和 journal 代码；双向切换、停机导入与两处失败注入恢复通过 |
| 模式历史缓存反例 | 临时撤销修复时，fixture 确实因旧 include_uid 残留失败；正式逻辑通过 |
| 升级刷新 | provider 保真、MagicNet 模板重建、相反待应用意图、失败保留旧配置通过 |
| DNS 与生命周期 | output order 15 项、fastpath 6 项，以及 DNS profile、热点/看门狗、订阅 baseline/transaction/lifecycle、启动阶段、fingerprint、空配置恢复、Android UTF-8 回归通过 |
| WebUI | 418/418 tests、vue-tsc、生产构建通过；已有大于 500 kB chunk 提示仍存在 |
| 浏览器交互 | 6 视口 × 3 场景 = 18/18 通过；手机及桌面 PNG 检查可读性与等待应用状态 |
| 退役组件 | 4 项组件/安装器门禁、2 项固定工具输入检查、6 组件/10 ZIP/100 条目清理检查通过 |
| 源码检查 | 项目 ShellCheck、source sanity、暂存 diff 检查通过；全部 107 个暂存 Rust 文件解析通过 |
| 配方 | check、pack、归档检查和完整 build 提示词通过；8 包、62 份 Markdown |

新订阅业务 fixture 使用真实产品函数，核心进程、网络和 Android 副作用由有界模拟替代；其中 core check 不替代真实 sing-box 协议检查。未在用户手机安装本轮版本，未使用真实订阅或把主机 curl 当 Android 应用成功。

主机两项环境限制单独保留：transparent-mode 的 mksh 子项因未安装 mksh 未完成；service-selectors 的最终真核检查遇到 PATH 内非仓库 fork 不支持 lazy_start。未把这两项记录为通过。精确发行源码随后已通过下列远端完整构建与 Android 门禁。

## 宣传片

[One link 媒体发行](https://github.com/LIghtJUNction/MagicNet/releases/tag/promo-2026-12-11-one-link-v1) 提供 14 秒静音 1080p MP4 与 1200×675 GIF。MP4 432,857 B，GIF 1,108,363 B；附件大小和 SHA-256 与完整解码的本地文件一致。媒体发行不占软件 latest。

文字是操作示意，安装/root 前提明确；动画时长不代表导入速度。已检查全部解码帧及手机字号，在线发布页与附件已回读；浏览器预览策略阻止本次正常速度播放检查，因此不把逐帧检查冒称完整播放验收。四种 README 替换旧片并保留四张功能横幅，Git 仅新增文本渲染源码。


## 最终远端发行验证

以下结论都来自最终源码 ce29e39daebca24db97c9f9dd72b898fb9f79b91；此前被取消的运行未计作通过。

| 检查 | 最终结果 |
| --- | --- |
| [Code Quality](https://github.com/LIghtJUNction/magicnet-android/actions/runs/48725769417) | 六组检查与汇总门禁全部 success；包括 shell 完整回归及 WebUI 移动端交互 |
| [Android Acceptance](https://github.com/LIghtJUNction/magicnet-android/actions/runs/48725769473) | Android 15 / KernelSU 模拟器生命周期、必需运行证据及 Simulation Gate 全部 success |
| [正式发布](https://github.com/LIghtJUNction/MagicNet/actions/runs/48725896018) | 构建、Rust、shell、三组浏览器测试、Android、发布与公开发行验证全部 success |
| 公开资产 | build-source 记录源码 ce29e39d 与配方快照 b80c113ff6c82353dcbbe487dac9d393c68361c1；元数据文件 SHA-256、附件摘要、组件大小一致 |
| 更新索引 | latest 为 v1.9.10 / 10628；main/update.json 与发行附件相同；三个联网安装包别名摘要一致 |
| 瘦身 | full ZIP 从 61,608,024 B 降到 52,930,205 B，减少 8,677,819 B（14.086%）；9 个组件均无 eCapture |

运行证据中的 Android 环境为模拟器。本轮未在用户手机安装新版本或使用其真实订阅。媒体仍作为独立 Release 附件，未进入 Git 二进制或模块载荷。
