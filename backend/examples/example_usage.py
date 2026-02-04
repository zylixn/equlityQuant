# 示例使用文件

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.data_fetcher import DataFetcher
from data.data_processor import DataProcessor
from strategies.ma_strategy import MAStrategy
from strategies.rsi_strategy import RSIStrategy
from backtest.backtester import Backtester
from utils.visualization import Visualization

# 示例1：使用移动平均线策略回测
print("示例1：使用移动平均线策略回测")
print("=" * 60)

# 1. 获取数据
fetcher = DataFetcher()
data = fetcher.get_stock_data('AAPL', '2020-01-01', '2023-12-31')

# 如果获取数据失败，使用示例数据
if data.empty:
    print("无法获取真实数据，使用示例数据进行测试...")
    data = fetcher.get_sample_data('2020-01-01', '2023-12-31')

# 2. 处理数据
processor = DataProcessor()
processed_data = processor.prepare_backtest_data(data)

# 3. 初始化策略
ma_strategy = MAStrategy(short_window=20, long_window=50)

# 4. 运行回测
backtester = Backtester(ma_strategy)
results = backtester.run_backtest(processed_data)

# 5. 查看回测结果
print("回测结果:")
for key, value in results.items():
    if isinstance(value, float):
        print(f"{key}: {value:.4f}")
    else:
        print(f"{key}: {value}")

# 6. 可视化结果
visualizer = Visualization()
visualizer.plot_equity_curve(backtester.equity_curve, title="Equity Curve - MA Strategy")
visualizer.plot_drawdown(backtester.equity_curve, title="Drawdown - MA Strategy")

# 计算每日收益率
returns = backtester.equity_curve['equity'].pct_change().dropna()
visualizer.plot_returns(returns, title="Daily Returns - MA Strategy")

visualizer.plot_position(backtester.equity_curve, title="Position - MA Strategy")

# 示例2：使用RSI策略回测
print("\n示例2：使用RSI策略回测")
print("=" * 60)

# 1. 初始化策略
rsi_strategy = RSIStrategy(period=14, overbought=70, oversold=30)

# 2. 运行回测
backtester2 = Backtester(rsi_strategy)
results2 = backtester2.run_backtest(processed_data)

# 3. 查看回测结果
print("回测结果:")
for key, value in results2.items():
    if isinstance(value, float):
        print(f"{key}: {value:.4f}")
    else:
        print(f"{key}: {value}")

# 4. 可视化结果
visualizer.plot_equity_curve(backtester2.equity_curve, title="Equity Curve - RSI Strategy")
visualizer.plot_drawdown(backtester2.equity_curve, title="Drawdown - RSI Strategy")

# 计算每日收益率
returns2 = backtester2.equity_curve['equity'].pct_change().dropna()
visualizer.plot_returns(returns2, title="Daily Returns - RSI Strategy")

visualizer.plot_position(backtester2.equity_curve, title="Position - RSI Strategy")

# 示例3：比较两个策略的表现
print("\n示例3：比较两个策略的表现")
print("=" * 60)

# 提取关键指标进行比较
metrics = {
    'MA Strategy': {
        'Total Return': results['total_return'],
        'Annualized Return': results['annualized_return'],
        'Sharpe Ratio': results['sharpe_ratio'],
        'Max Drawdown': results['max_drawdown'],
    },
    'RSI Strategy': {
        'Total Return': results2['total_return'],
        'Annualized Return': results2['annualized_return'],
        'Sharpe Ratio': results2['sharpe_ratio'],
        'Max Drawdown': results2['max_drawdown'],
    }
}

print("策略表现比较:")
for strategy, metrics in metrics.items():
    print(f"\n{strategy}:")
    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")

print("\n示例完成！")