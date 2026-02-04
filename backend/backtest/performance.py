import pandas as pd
import numpy as np
from config import RISK_CONFIG

class PerformanceAnalyzer:
    """性能分析器类"""
    
    def __init__(self, equity_curve):
        """初始化性能分析器
        
        Args:
            equity_curve: 权益曲线
        """
        self.equity_curve = equity_curve
        self.risk_free_rate = RISK_CONFIG['risk_free_rate']
    
    def calculate_metrics(self):
        """计算绩效指标
        
        Returns:
            dict: 绩效指标
        """
        # 计算每日收益率
        daily_returns = self.equity_curve['equity'].pct_change().dropna()
        
        # 计算基本指标
        total_return = (self.equity_curve['equity'].iloc[-1] / self.equity_curve['equity'].iloc[0]) - 1
        
        # 计算年化收益率
        days = len(self.equity_curve)
        annualized_return = (1 + total_return) ** (252 / days) - 1
        
        # 计算波动率
        annualized_volatility = daily_returns.std() * np.sqrt(252)
        
        # 计算夏普比率
        sharpe_ratio = (annualized_return - self.risk_free_rate) / annualized_volatility if annualized_volatility > 0 else 0
        
        # 计算最大回撤
        max_drawdown = self.calculate_max_drawdown()
        
        # 计算胜率
        win_rate = self.calculate_win_rate()
        
        # 计算平均盈亏比
        profit_factor = self.calculate_profit_factor()
        
        # 计算索提诺比率
        sortino_ratio = self.calculate_sortino_ratio(daily_returns)
        
        # 计算卡玛比率
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        metrics = {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'annualized_volatility': annualized_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
        }
        
        return metrics
    
    def calculate_max_drawdown(self):
        """计算最大回撤
        
        Returns:
            float: 最大回撤
        """
        equity = self.equity_curve['equity']
        running_max = equity.cummax()
        drawdown = (equity - running_max) / running_max
        max_drawdown = drawdown.min()
        return max_drawdown
    
    def calculate_win_rate(self):
        """计算胜率
        
        Returns:
            float: 胜率
        """
        # 这里简化处理，实际应该从交易记录中计算
        daily_returns = self.equity_curve['equity'].pct_change().dropna()
        winning_days = len(daily_returns[daily_returns > 0])
        total_days = len(daily_returns)
        win_rate = winning_days / total_days if total_days > 0 else 0
        return win_rate
    
    def calculate_profit_factor(self):
        """计算盈亏比
        
        Returns:
            float: 盈亏比
        """
        daily_returns = self.equity_curve['equity'].pct_change().dropna()
        profits = daily_returns[daily_returns > 0].sum()
        losses = abs(daily_returns[daily_returns < 0].sum())
        profit_factor = profits / losses if losses > 0 else 0
        return profit_factor
    
    def calculate_sortino_ratio(self, daily_returns):
        """计算索提诺比率
        
        Args:
            daily_returns: 每日收益率
            
        Returns:
            float: 索提诺比率
        """
        # 计算下行风险
        downside_returns = daily_returns[daily_returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252)
        
        # 计算年化收益率
        total_return = (self.equity_curve['equity'].iloc[-1] / self.equity_curve['equity'].iloc[0]) - 1
        days = len(self.equity_curve)
        annualized_return = (1 + total_return) ** (252 / days) - 1
        
        sortino_ratio = (annualized_return - self.risk_free_rate) / downside_volatility if downside_volatility > 0 else 0
        return sortino_ratio
    
    def get_performance_summary(self):
        """获取性能摘要
        
        Returns:
            str: 性能摘要
        """
        metrics = self.calculate_metrics()
        
        summary = f"""性能摘要
        总收益率: {metrics['total_return']:.2%}
        年化收益率: {metrics['annualized_return']:.2%}
        年化波动率: {metrics['annualized_volatility']:.2%}
        夏普比率: {metrics['sharpe_ratio']:.2f}
        最大回撤: {metrics['max_drawdown']:.2%}
        胜率: {metrics['win_rate']:.2%}
        盈亏比: {metrics['profit_factor']:.2f}
        索提诺比率: {metrics['sortino_ratio']:.2f}
        卡玛比率: {metrics['calmar_ratio']:.2f}
        """
        
        return summary