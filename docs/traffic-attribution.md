# 离线流量归因检查

本地进入 MagicNet（含 TUN/auto_redirect）和最终出站是两个维度。
国内业务经过本地转发后仍可能直连；TUN 字节增长不能证明经过代理节点，
也不能解释 5G 上传慢。未知出站不按代理或直连处理。

核对基线：根仓库 `6b101c2dffa00c701748b1ff96e84508d3cb603a`，
固定 Android 源码 `3192a0f6b03e64a6fc1b0811e9d0c3d5ebce269e`。
源码 `connectivity.rs`、`connectivity_selected.rs` 和 `connectivity_tun.rs`
已区分选中代理探针、mixed 入口和 TUN 路由观测；它们不是应用上传路径或吞吐证明。
`webui/src/composables/issueDrafts.ts` 的连接摘要保留受限链路信息，
并非本工具的无标识聚合输入。根仓库此前没有该离线入口。

## 复现入口

在根仓库运行（仅使用合成计数，无网络请求）：

```sh
python3 scripts/traffic-attribution.py < docs/evidence/traffic-attribution-synthetic.json
python3 scripts/test-traffic-attribution.py
```

合成样本预期：本地转发 4 条连接、上传 1000 字节；国内直连 3 条/900 字节，
代理 1 条/100 字节，未知 1 条/50 字节。总上传为 1050 字节。
本地转发与出站是同一批观察的不同投影，不相加；独立的 TUN 1000000 字节
也不加入出站总量。报告 `egress_evidence=partial`、`upload_slow_cause=unknown`。

## 输入边界

工具只从 stdin 读取一个最多 64 KiB 的 JSON：`schema=1`、`tun_bytes`
（非负整数或 null）和 `samples` 数组。每行必须是已经去除标识的聚合桶：

| 字段 | 允许值 |
| --- | --- |
| `local_path` | `forwarded` / `bypassed` / `unknown` |
| `egress` | `domestic_direct` / `other_direct` / `proxy` / `unknown` |
| `connections` | 正整数 |
| `upload_bytes`、`download_bytes` | 非负整数 |

计数和总计上限均为 `2^53-1`；重复 JSON 字段、重复桶、未知字段、无效枚举、
超限或非整数输入失败关闭，stdout 无报告，stderr 仅固定错误码。
无域名、IP、UID、包名、节点名称或凭证字段；不要把原始配置、API 响应或连接日志传给它。

此工具不采集数据，不连接设备/API，不解析域名或 IP，不探测公网、不测速、
不读取配置、不改变路由。调用者必须先在可信采集侧完成去标识和归因，
只传同一观测窗口内互斥的桶；不能累加多次快照中的同一连接。
`domestic_direct` 需要直连出口与国内目的地的独立证据，代理需要实际出站证据；
不能由应用名称、入站、TUN 计数或 selector 名称推导。证据不足传 `unknown`。
没有生产采集适配器；本工具不会替调用者校验聚合标签是否符合真实链路。

输出范围恒为 `supplied_aggregates_only`，不证明完整流量覆盖。
空 samples（即使 TUN 非零）返回 `egress_evidence=unknown`；零计数桶只是没有提供
该类观察，不证明设备没有该类流量。有未知桶返回 partial，其他非空输入返回
supplied，均只表示输入证据覆盖。没有时间窗口/负载/无线信号与真实上传实验，
不能判定节点性能、运营商限制、绕行或慢速根因。

本次仅根仓库工具和合成回归；Android CLI、WebUI、真实 B 站/抖音路径、
5G 上传性能及物理设备均未验证，固定子模块和产品配方未变更。
