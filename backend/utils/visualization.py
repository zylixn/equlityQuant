import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

class Visualization:
    """可视化类"""
    
    def __init__(self):
        """初始化可视化"""
        sns.set_style("whitegrid")
        plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
        plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
    
    def plot_equity_curve(self, equity_curve, title="Equity Curve"):
        """绘制权益曲线
        
        Args:
            equity_curve: 权益曲线数据
            title: 图表标题
        """
        plt.figure(figsize=(12, 6))
        plt.plot(equity_curve.index, equity_curve['equity'], label='Equity')
        plt.title(title)
        plt.xlabel('Date')
        plt.ylabel('Equity')
        plt.legend()
        plt.show()
    
    def plot_drawdown(self, equity_curve, title="Drawdown"):
        """绘制回撤曲线
        
        Args:
            equity_curve: 权益曲线数据
            title: 图表标题
        """
        # 计算回撤
        equity = equity_curve['equity']
        running_max = equity.cummax()
        drawdown = (equity - running_max) / running_max
        
        plt.figure(figsize=(12, 6))
        plt.fill_between(drawdown.index, drawdown * 100, 0, color='red', alpha=0.3)
        plt.title(title)
        plt.xlabel('Date')
        plt.ylabel('Drawdown (%)')
        plt.show()
    
    def plot_returns(self, returns, title="Daily Returns"):
        """绘制收益率曲线
        
        Args:
            returns: 收益率数据
            title: 图表标题
        """
        plt.figure(figsize=(12, 6))
        plt.plot(returns.index, returns * 100, label='Daily Return')
        plt.title(title)
        plt.xlabel('Date')
        plt.ylabel('Return (%)')
        plt.legend()
        plt.show()
    
    def plot_position(self, equity_curve, title="Position"):
        """绘制持仓曲线
        
        Args:
            equity_curve: 权益曲线数据
            title: 图表标题
        """
        plt.figure(figsize=(12, 6))
        plt.plot(equity_curve.index, equity_curve['position'], label='Position')
        plt.title(title)
        plt.xlabel('Date')
        plt.ylabel('Position')
        plt.legend()
        plt.show()
    
    def plot_performance_metrics(self, metrics, title="Performance Metrics"):
        """绘制绩效指标
        
        Args:
            metrics: 绩效指标字典
            title: 图表标题
        """
        # 准备数据
        metric_names = list(metrics.keys())
        metric_values = list(metrics.values())
        
        # 格式化指标名称
        formatted_names = []
        for name in metric_names:
            # 将下划线替换为空格，并首字母大写
            formatted_name = ' '.join(word.capitalize() for word in name.split('_'))
            formatted_names.append(formatted_name)
        
        # 绘制条形图
        plt.figure(figsize=(12, 6))
        plt.bar(formatted_names, metric_values)
        plt.title(title)
        plt.xlabel('Metric')
        plt.ylabel('Value')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()
    
    def plot_correlation_heatmap(self, data, title="Correlation Heatmap"):
        """绘制相关性热图
        
        Args:
            data: 数据框
            title: 图表标题
        """
        # 计算相关性矩阵
        correlation_matrix = data.corr()
        
        # 绘制热图
        plt.figure(figsize=(12, 10))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
        plt.title(title)
        plt.tight_layout()
        plt.show()