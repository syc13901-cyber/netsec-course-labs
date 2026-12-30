# 网络流量的入侵检测——学生版

本版本包含从 USTC-TFC2016 选取的 8+8 类完整流数据和 6 个 TODO 的学生 Notebook，不包含教师答案。

## 从环境配置开始运行

实验开始前，计算机已经安装 Python 3.12.10，但还没有创建虚拟环境。下面将在当前项目中创建 `.venv`，并把实验依赖安装到该虚拟环境中。

### 1. 配置实验环境

进入 `student_version` 文件夹，在文件资源管理器地址栏输入 `cmd` 并按 Enter，在打开的 CMD 窗口中执行：

```cmd
py -3.12 --version
setup_env.bat
```

第一条命令应显示 `Python 3.12.10`。这里使用 `py -3.12` 是为了避免系统中其他 Python 版本干扰。`setup_env.bat` 会创建 `.venv`、安装依赖并注册 Jupyter 内核，首次运行需要联网。

### 2. 启动实验

环境安装完成后执行：

```cmd
.venv\Scripts\python.exe -m jupyter lab
```

在浏览器中打开 `notebooks/student_lab.ipynb`，确认右上角内核为 `Python 3.12 (IDS Lab)`。完成 TODO 1–4 后运行一次“准备训练/测试流表”；随后完成 TODO 5 即可查看规则检测器结果，完成 TODO 6 即可查看 MLP 结果，两种模型可以分开完成和运行。

### 3. 以后继续实验

以后不需要重新安装环境。在 `student_version` 文件夹中直接执行：

```cmd
.venv\Scripts\python.exe -m jupyter lab
```

如果依赖安装中断，重新运行 `setup_env.bat` 即可。本实验只读取已有 PCAP，不需要安装 Npcap 或 Wireshark。

## 实验数据规模

- 8 个正常应用类别、8 个恶意软件家族；
- 32 个训练/测试 PCAP，共 937,350,199 字节（约 0.873 GiB）；
- 390,741 条 IPv4 TCP/UDP 流；
- 训练流 293,048 条，测试流 97,693 条；
- 共 3,536,786 个原始数据包；
- 保留类别使用全部流，不做采样；排除 SMB、Weibo、Tinba、Zeus；
- 不提供预提取特征 CSV。

首次完整运行需要读取约 0.87 GiB PCAP，请勿在特征提取完成后无意中重复执行相同单元。
