# 网络流量的入侵检测：学生操作说明

## 实验目标

从训练和测试 PCAP 中完成：流聚合、统计特征提取、规则检测、MLP 训练、测试集评价。项目不会提供预提取 CSV。

前四个 TODO 采用关键代码填空：TODO 1 生成 PCAP 标签清单；TODO 2 只负责把一份 PCAP 聚合为流；TODO 3 只负责从一条已聚合的流计算统计特征；TODO 4 汇总所有 PCAP，构建带标签的训练或测试流表。五元组和 PCAP 读取辅助函数已经给出，不需要修改。

代码单元中以 `【学生填写开始】` 和 `【学生填写结束】` 标出的区域就是填空位置，请用正确代码替换 `...`。完成全部填空后，再删除该函数开头的 `NotImplementedError`。

## 操作步骤

1. 按项目根目录 `README.md` 中的步骤创建 `.venv` 并安装依赖。
2. 确认项目中已包含 `data/train` 和 `data/test` 下的 USTC-TFC2016 实验 PCAP。
3. 在 CMD 中运行 `.venv\Scripts\python.exe -m jupyter lab`。
4. 打开 `notebooks/student_lab.ipynb`，选择 `Python 3.12 (IDS Lab)`。
5. 按顺序完成 TODO 1–6，不修改函数名称、参数或返回值。
6. TODO 1–4 每完成一个，都立即运行其下方的“运行并检查”单元；看到 `TODO N 检查通过` 后再继续。
7. 执行 Restart Kernel and Run All。
8. 完成 TODO 1–4 后只提取一次训练/测试流表；完成 TODO 5 即可单独查看规则检测器结果，完成 TODO 6 即可单独查看 MLP 结果。

组流统一采用以下标准：只在同一 PCAP 内聚合；同一协议和同一对 IP/端口归为一条流；首包方向记为 forward；不按超时或 SYN/FIN 再拆分；重传包按实际捕获次数计数。

TODO 5 和 TODO 6 中的模型结构属于参考设计提示，不是唯一答案。学生可以选择其他合理的规则、阈值或 MLP 超参数，但必须保持函数接口不变，避免使用测试集调参，并说明设计依据。

数据包含 8 个正常应用和 8 个恶意家族，但本实验的目标变量仍是 `0=正常、1=攻击` 的二分类标签。SMB、Weibo、Tinba 和 Zeus 未纳入本实验；其余 16 类使用全部流，不做采样。

实验 PCAP 共约 0.873 GiB，首次特征提取和 MLP 训练仍需一定时间。运行过程中不要重复执行已经完成的特征提取单元。

## 提交前检查

- Notebook 中没有 `NotImplementedError`。
- 训练/测试流表都由 PCAP 实际生成，而不是读取外部 CSV。
- 标签字段、`flow_id`、`source_pcap` 没有进入模型特征。
- 预处理和 MLP 被保存在同一个 Pipeline 中。
- 报告 Precision、Recall、F1 和 FPR，不只报告 Accuracy。

