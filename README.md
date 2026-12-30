# 网络安全技术 · 课程实验合集

《网络空间安全技术》课程的两个实验归档。两个实验均使用本地数据，离线运行。

| 目录 | 实验 | 主要内容 |
| --- | --- | --- |
| [`ml-waf-lab/`](ml-waf-lab/) | 基于机器学习算法的 WAF 技术研究 | CSIC 2010 HTTP 请求教学子集；人工规则、字符 TF-IDF + 逻辑回归、TF-IDF + SVD + 孤立森林三种检测方法；请求整理、阈值选择与 ALLOW/BLOCK 决策 |
| [`ids-traffic-lab/`](ids-traffic-lab/) | 网络流量的入侵检测 | USTC-TFC2016 选定 8 个正常应用类 + 8 个恶意软件家族；从 PCAP 提取流特征；规则检测器与 MLP 二分类器 |

## 1. 机器学习 WAF 实验（`ml-waf-lab/`）

- 打开 `ML_WAF_Student.ipynb` 查看/运行全部代码与结果；`lab_utils/` 为教师提供的预处理与支持代码，`data/` 为固定教学子集（训练 9,000 / 验证 3,000 / 测试 3,000 条）。
- `results/` 保存三种检测器在同一测试集上的比较、阈值、误报/漏报样例与特征权重；`tools/check_environment.py` 用于环境自检。
- 环境：按 `requirements.txt` 安装（Python 3.12）。Windows 下可双击 `启动实验.bat` 启动 Jupyter。
- 数据说明见 `data/DATA_CARD.md`。

## 2. 网络流量入侵检测实验（`ids-traffic-lab/`）

- 入口为 `notebooks/student_lab.ipynb`；`docs/` 提供学生指南与数据字典；`artifacts/` 为训练好的 `mlp_pipeline.joblib`、规则阈值与测试集预测结果。
- 数据为 32 个训练/测试 PCAP（约 0.873 GiB，390,741 条 IPv4 TCP/UDP 流），标签方案与来源见 `data/README.md` 与 `data/ustc_tfc2016_manifest.json`。
- 环境：在 `ids-traffic-lab/` 下运行 `setup_env.bat` 创建 `.venv` 并注册 Jupyter 内核 `Python 3.12 (IDS Lab)`，再执行 `.venv\Scripts\python.exe -m jupyter lab`。
- 数据许可：USTC-TFC2016，Mozilla Public License 2.0（见 `data/USTC-TFC2016-LICENSE.txt`）。

## Git LFS 说明

GitHub 单文件上限为 100 MiB。本仓库仅有一个超出该限制的原始数据文件使用 Git LFS：

`ids-traffic-lab/data/train/attack/Nsis-ay/Nsis-ay.pcap`（约 213 MiB）

克隆前请先安装 Git LFS（<https://git-lfs.com>），然后：

```powershell
git lfs install
git clone https://github.com/syc13901-cyber/netsec-course-labs.git
```

其余文件均保存在普通 Git 对象中。仓库不包含各实验的 `.venv`、`__pycache__`、`.ipynb_checkpoints` 等本机环境/缓存。
