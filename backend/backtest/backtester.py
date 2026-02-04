import pandas as pd
import numpy as np
from config import BACKTEST_CONFIG
from trading.broker import Broker
from risk.risk_manager import RiskManager

class Backtester:
    """回测器类"""
    
    def __init__(self, strategy, initial_capital=None, commission=None, slippage=None):
        """初始化回测器
        
        Args:
            strategy: 交易策略
            initial_capital: 初始资金
            commission: 佣金费率
            slippage: 滑点
        """
        self.strategy = strategy
        self.initial_capital = initial_capital or BACKTEST_CONFIG['initial_capital']
        self.commission = commission or BACKTEST_CONFIG['commission']
        self.slippage = slippage or BACKTEST_CONFIG['slippage']
        
        # 初始化 broker
        self.broker = Broker(
            initial_capital=self.initial_capital,
            commission=self.commission,
            slippage=self.slippage
        )
        
        # 初始化风险管理
        self.risk_manager = RiskManager()
        
        # 回测结果
        self.results = None
        self.equity_curve = None
    
    def run_backtest(self, data):
        """运行回测
        
        Args:
            data: 股票数据
            
        Returns:
            dict: 回测结果
        """
        print(f"开始回测策略: {self.strategy.name}")
        print(f"初始资金: {self.initial_capital}")
        print(f"回测期间: {data.index[0]} 到 {data.index[-1]}")
        
        # 重置策略
        self.strategy.reset()
        
        # 重置 broker
        self.broker.reset()
        
        # 准备回测数据
        signals = self.strategy.generate_signals(data)
        
        # 模拟交易
        equity = [self.initial_capital]
        positions = [0]
        cash = [self.initial_capital]
        
        for i in range(len(data)):
            # 获取当前数据
            current_data = data.iloc[:i+1]
            # 处理signals是列表的情况
            current_signal = signals[i] if i < len(signals) else None
            
            # 生成交易信号
            signal = self.strategy.on_bar(current_data)
            
            # 确保signal是有效的字典
            if signal is None:
                signal = {'signal': 0, 'quantity': 0}
            
            # 风险管理
            if signal['signal'] != 0:
                # 检查风险
                risk_ok = self.risk_manager.check_risk(
                    capital=self.broker.get_capital(),
                    position=self.broker.get_position(),
                    signal=signal
                )
                
                if not risk_ok:
                    # 风险不通过，跳过交易
                    signal['signal'] = 0
            
            # 执行交易
            if signal['signal'] != 0:
                price = data.iloc[i]['close']
                if signal['signal'] == 1:
                    # 买入
                    self.broker.buy(price, signal['quantity'])
                elif signal['signal'] == -1:
                    # 卖出
                    self.broker.sell(price, signal['quantity'])
            
            # 计算当前权益
            current_price = data.iloc[i]['close']
            # 确保current_price是Python原生类型
            if isinstance(current_price, (np.integer, np.floating)):
                current_price = float(current_price)
            current_position = self.broker.get_position()
            current_cash = self.broker.get_capital()
            current_equity = current_cash + current_position * current_price
            
            # 更新回测结果
            equity.append(current_equity)
            positions.append(current_position)
            cash.append(current_cash)
        
        # 构建回测结果
        self.results = {
            'strategy': self.strategy.name,
            'initial_capital': self.initial_capital,
            'final_equity': equity[-1],
            'total_return': (equity[-1] - self.initial_capital) / self.initial_capital,
            'trades': self.strategy.get_trades(),
            'num_trades': len(self.strategy.get_trades()),
        }
        
        # 构建权益曲线
        self.equity_curve = pd.DataFrame({
            'date': data.index,
            'equity': equity[1:],
            'position': positions[1:],
            'cash': cash[1:]
        })
        self.equity_curve.set_index('date', inplace=True)
        
        # 计算绩效指标
        from backtest.performance import PerformanceAnalyzer
        analyzer = PerformanceAnalyzer(self.equity_curve)
        performance_metrics = analyzer.calculate_metrics()
        
        # 合并结果
        self.results.update(performance_metrics)
        
        # 转换numpy类型为Python原生类型
        def convert_numpy_types(obj):
            import numpy as np
            if isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_numpy_types(item) for item in obj]
            elif hasattr(obj, 'tolist'):
                return obj.tolist()
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.bool_):
                return bool(obj)
            else:
                return obj
        
        # 应用类型转换
        self.results = convert_numpy_types(self.results)
        
        print(f"回测完成: {self.strategy.name}")
        print(f"最终权益: {self.results['final_equity']:.2f}")
        print(f"总收益率: {self.results['total_return']:.2%}")
        print(f"交易次数: {self.results['num_trades']}")
        
        return self.results
    
    def get_results(self):
        """获取回测结果
        
        Returns:
            dict: 回测结果
        """
        return self.results
    
    def get_equity_curve(self):
        """获取权益曲线
        
        Returns:
            pd.DataFrame: 权益曲线
        """
        return self.equity_curve
    
    def plot_equity_curve(self):
        """绘制权益曲线"""
        import matplotlib.pyplot as plt
        import seaborn as sns
        
        sns.set_style("whitegrid")
        plt.figure(figsize=(12, 6))
        
        # 绘制权益曲线
        plt.plot(self.equity_curve.index, self.equity_curve['equity'], label='Equity')
        
        # 绘制初始资金线
        plt.axhline(y=self.initial_capital, color='r', linestyle='--', label='Initial Capital')
        
        plt.title(f"Equity Curve - {self.strategy.name}")
        plt.xlabel('Date')
        plt.ylabel('Equity')
        plt.legend()
        plt.show()