# 血袋历史轨迹回放查询系统

## 项目概述

血袋历史轨迹回放查询系统 — 输入血袋编号，输出从献血到输注的完整链路时间线，辅助输血科在发生输血反应时快速追溯。

## 核心功能

- **数据模拟**：生成献血者、血袋、患者、输血事件的模拟数据
- **图数据库**：内存图数据库建模血袋流转链路
- **轨迹查询**：给定血袋编号，沿图遍历出完整的献血→制备→配血→输血→反应链路
- **异常检测**：温度超标、过期出库、血型不合、配血未完成等异常场景识别
- **CLI 彩色报告**：基于 Rich 库的时间线输出
- **HTML 可视化**：甘特图时间线、关系网络图、异常看板

## 快速开始

### 安装

```bash
pip install -e .
```

### 生成模拟数据

```bash
python -m blood_bag_trace_player generate-data --bags 10 --output data/sample_dataset.json
```

### 查询血袋轨迹

```bash
python -m blood_bag_trace_player trace BAG-001
```

### 查询所有异常

```bash
python -m blood_bag_trace_player query-anomalies
```

### 交互模式

```bash
python -m blood_bag_trace_player interactive
```

### 导出 HTML 报告

```bash
python -m blood_bag_trace_player export-html --bag-id BAG-001 --output ./output
```

## 命令说明

| 命令 | 说明 |
|------|------|
| `trace` | 查询指定血袋编号的完整轨迹 |
| `query-patient` | 查询某患者的所有输血历史 |
| `query-anomalies` | 查询所有异常 |
| `generate-data` | 生成模拟数据集 |
| `export-html` | 导出 HTML 报告 |
| `interactive` | 交互式查询界面 |

## 输出解释

### 时间线格式

- 每行包含：时间戳、节点类型、内容、状态
- 异常节点用红色/黄色标注

### 异常类型

- `TEMPERATURE` - 温度超标
- `EXPIRY` - 过期出库
- `BLOOD_TYPE_MISMATCH` - 血型不合
- `CROSS_MATCH_INCOMPLETE` - 配血未完成
- `REACTION_DELAY` - 反应记录延迟

## 数据格式

详见 `data/sample_dataset.json`，包含以下字段：

- `donors` - 献血者列表
- `bags` - 血袋列表
- `patients` - 患者列表
- `transfusion_events` - 输血事件列表
- `storage_logs` - 储存温度日志

## 项目结构

```
blood-bag-trace-player/
├── src/
│   ├── models/          # 数据模型
│   ├── simulator/       # 数据模拟器
│   ├── graphdb/         # 图数据库
│   ├── rules/           # 异常检测规则
│   ├── query/           # 查询接口
│   ├── cli/             # CLI 命令
│   ├── visualization/   # HTML 可视化
│   └── utils/           # 工具函数
├── data/                # 示例数据
└── tests/               # 测试
```

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |