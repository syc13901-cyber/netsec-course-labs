# 网络流量的入侵检测：流特征字典

## 元数据和标签

| 字段 | 含义 | 入模 |
|---|---|---|
| `sample_id` | `PCAP绝对路径::flow_id` | 否 |
| `flow_id` | 规范化五元组 | 否 |
| `source_pcap` | 来源 PCAP | 否 |
| `attack_type` | normal、attack 或攻击子目录名 | 否 |
| `label` | 0 正常、1 攻击 | 目标 |

## 模型特征

| 字段组 | 定义 |
|---|---|
| `protocol` | TCP 或 UDP |
| `duration` | 最后包与首包时间差，秒 |
| `forward_packets`、`backward_packets` | 相对流首包方向的包数 |
| `forward_bytes`、`backward_bytes`、`total_bytes` | IP 层包长之和 |
| `*_packet_mean`、`packet_length_std` | 包长统计 |
| `iat_mean`、`iat_std`、分方向 IAT | 到达间隔统计 |
| `bytes_per_second`、`packets_per_second` | 速率统计 |
| `forward_backward_packet_ratio` | 方向包数比 |
| `syn_count`、`ack_count`、`rst_count`、`fin_count`、`psh_count` | TCP 标志次数；UDP 为 0 |

“forward”由该流在当前 PCAP 中首次出现的数据包决定。训练和测试必须使用同一实现。

