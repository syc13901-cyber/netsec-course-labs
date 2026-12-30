# USTC-TFC2016 选定 8+8 类数据说明

本目录包含从 USTC-TFC2016 原始 PCAP 的 8 个正常类和 8 个恶意类划分得到的训练集和测试集，不包含任何预提取特征 CSV。

## 数据规模

- 正常应用：BitTorrent、Facetime、FTP、Gmail、MySQL、Outlook、Skype、WorldOfWarcraft。
- 恶意家族：Cridex、Geodo、Htbot、Miuref、Neris、Nsis-ay、Shifu、Virut。
- 排除类别：正常 SMB、Weibo；恶意 Tinba、Zeus。
- 保留的 16 类使用全部 390,741 条 IPv4 TCP/UDP 流，不做抽样或长流过滤。
- 训练集包含 293,048 条流，测试集包含 97,693 条流。
- 输出中共 3,536,786 个原始数据包，32 个 PCAP 合计 937,350,199 字节（约 0.873 GiB）。
- 划分单位是规范化双向 IPv4 TCP/UDP 五元组，同一类别的训练和测试流无重叠。
- 非 IPv4 TCP/UDP 包保留在训练 PCAP 中，但特征提取器会忽略它们。

## 目录标签方案

```text
data/train/normal/<应用类别>/<类别>.pcap
data/train/attack/<恶意家族>/<类别>.pcap
data/test/normal/<应用类别>/<类别>.pcap
data/test/attack/<恶意家族>/<类别>.pcap
```

- `normal` 自动映射为 `label=0`。
- `attack` 自动映射为 `label=1`。
- `attack` 下一级子目录名用于 `attack_type`，当前 MLP 仍做正常/攻击二分类。
- `.pcap` 和 `.pcapng` 都会被递归发现。
- 学生必须从这些 PCAP 现场提取特征，不能读取预生成特征表。

## 数据清单

`ustc_tfc2016_manifest.json` 保存划分参数、每类来源、包数、流数和 SHA-256。它不是训练数据表，也不能代替从 PCAP 提取特征。数据生成与完整性验证工具只保留在教师版中。

## 来源和许可

数据来源为 [USTC-TFC2016 GitHub 镜像](https://github.com/davidyslu/USTC-TFC2016)，仓库包含 Mozilla Public License 2.0。课堂分发前仍应按所在单位要求确认数据许可和引用方式。

