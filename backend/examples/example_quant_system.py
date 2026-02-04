import sys
import os

# 添加项目根目录到Python搜索路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quant_manager.quant_system import QuantSystem


def main():
    """量化管理系统使用示例"""
    # 初始化量化系统
    quant_system = QuantSystem()
    
    # 打印系统信息
    quant_system.print_system_info()
    
    print("\n=== 1. 回测管理示例 ===")
    
    # 创建回测任务 - MA策略
    quant_system.create_backtest_task(
        name="MA_strategy_test",
        strategy_name="MAStrategy",
        strategy_params={"short_window": 10, "long_window": 20},
        symbol="AAPL",
        start_date="2020-01-01",
        end_date="2023-01-01",
        initial_cash=100000
    )
    
    # 创建回测任务 - RSI策略
    quant_system.create_backtest_task(
        name="RSI_strategy_test",
        strategy_name="RSIStrategy",
        strategy_params={"period": 14, "overbought": 70, "oversold": 30},
        symbol="AAPL",
        start_date="2020-01-01",
        end_date="2023-01-01",
        initial_cash=100000
    )
    
    # 运行回测任务
    print("\n运行MA策略回测...")
    ma_result = quant_system.run_backtest_task("MA_strategy_test")
    
    print("\n运行RSI策略回测...")
    rsi_result = quant_system.run_backtest_task("RSI_strategy_test")
    
    # 查看回测任务状态
    print("\n回测任务状态:")
    tasks = quant_system.list_backtest_tasks()
    for task in tasks:
        print(f"任务: {task['name']}, 状态: {task['status']}")
    
    print("\n=== 2. 投资组合管理示例 ===")
    
    # 创建投资组合
    portfolio_strategies = [
        {
            "strategy_name": "MAStrategy",
            "params": {"short_window": 10, "long_window": 20},
            "weight": 0.5
        },
        {
            "strategy_name": "RSIStrategy",
            "params": {"period": 14, "overbought": 70, "oversold": 30},
            "weight": 0.5
        }
    ]
    
    quant_system.create_portfolio(
        name="mixed_strategy_portfolio",
        strategy_configs=portfolio_strategies,
        initial_cash=200000
    )
    
    # 运行投资组合回测
    print("\n运行投资组合回测...")
    quant_system.run_portfolio_backtest(
        name="mixed_strategy_portfolio",
        symbol="AAPL",
        start_date="2020-01-01",
        end_date="2023-01-01"
    )
    
    # 获取投资组合绩效
    print("\n投资组合绩效:")
    portfolio_metrics = quant_system.get_portfolio_metrics("mixed_strategy_portfolio")
    if portfolio_metrics:
        for strategy_name, metrics in portfolio_metrics.items():
            print(f"\n{strategy_name} 策略:")
            print(f"  总回报率: {metrics.get('total_return', 0):.2%}")
            print(f"  年化回报率: {metrics.get('annualized_return', 0):.2%}")
            print(f"  夏普比率: {metrics.get('sharpe_ratio', 0):.2f}")
            print(f"  最大回撤: {metrics.get('max_drawdown', 0):.2%}")
    else:
        print("未获取到投资组合绩效数据")
    
    # 比较策略表现
    print("\n策略表现比较:")
    comparison = quant_system.compare_portfolio_strategies("mixed_strategy_portfolio")
    if not comparison.empty:
        for _, row in comparison.iterrows():
            strategy_name = row['Strategy']
            print(f"\n{strategy_name}:")
            print(f"  总回报率: {row.get('total_return', 0):.2%}")
            print(f"  年化回报率: {row.get('annualized_return', 0):.2%}")
            print(f"  夏普比率: {row.get('sharpe_ratio', 0):.2f}")
            print(f"  最大回撤: {row.get('max_drawdown', 0):.2%}")
    
    print("\n=== 3. 策略管理示例 ===")
    
    # 列出所有策略
    print("\n可用策略:")
    strategies = quant_system.list_strategies()
    for strategy in strategies:
        print(f"- {strategy}")
    
    print("\n量化管理系统示例运行完成！")


if __name__ == "__main__":
    main()