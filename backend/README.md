# 股票交易系统

这是一个使用Python实现的股票交易系统，包含以下功能：

- 数据获取：从API获取股票历史数据
- 策略实现：支持多种交易策略
- 回测系统：测试策略在历史数据上的表现
- 交易执行：模拟交易执行
- 风险管理：风险控制和资金管理
- 性能评估：评估策略表现
- 数据存储：存储数据和结果
- 可视化：展示结果和数据

## 项目结构

```
equityQuant/
├── README.md
├── requirements.txt
├── config.py
├── data/
│   ├── __init__.py
│   ├── data_fetcher.py
│   └── data_processor.py
├── strategies/
│   ├── __init__.py
│   ├── base_strategy.py
│   ├── ma_strategy.py
│   └── rsi_strategy.py
├── backtest/
│   ├── __init__.py
│   ├── backtester.py
│   └── performance.py
├── trading/
│   ├── __init__.py
│   ├── order.py
│   └── broker.py
├── risk/
│   ├── __init__.py
│   └── risk_manager.py
├── utils/
│   ├── __init__.py
│   └── visualization.py
└── examples/
    └── example_usage.py
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用示例

详见 `examples/example_usage.py` 文件。