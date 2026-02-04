from typing import Dict, List, Optional
from .strategy_manager import StrategyManager
from .portfolio_manager import PortfolioManager
from .backtest_manager import BacktestManager


class QuantSystem:
    """量化交易管理系统"""
    
    def __init__(self):
        """
        初始化量化系统
        """
        self.strategy_manager = StrategyManager()
        self.portfolio_manager = PortfolioManager()
        self.backtest_manager = BacktestManager()
        print("初始化量化交易管理系统")
    
    # 策略管理相关方法
    def list_strategies(self) -> List[str]:
        """
        列出所有可用策略
        
        Returns:
            策略名称列表
        """
        return self.strategy_manager.list_strategies()
    
    def create_strategy(self, name: str, **kwargs):
        """
        创建策略实例
        
        Args:
            name: 策略名称
            **kwargs: 策略参数
            
        Returns:
            策略实例
        """
        return self.strategy_manager.create_strategy(name, **kwargs)
    
    # 组合管理相关方法
    def create_portfolio(self, name: str, strategy_configs: List[Dict], initial_cash: float = 100000):
        """
        创建投资组合
        
        Args:
            name: 组合名称
            strategy_configs: 策略配置列表
            initial_cash: 初始资金
        """
        self.portfolio_manager.create_portfolio(name, strategy_configs, initial_cash)
    
    def run_portfolio_backtest(self, name: str, symbol: str, start_date: str, end_date: str):
        """
        运行投资组合回测
        
        Args:
            name: 组合名称
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        """
        self.portfolio_manager.run_portfolio_backtest(name, symbol, start_date, end_date)
    
    def get_portfolio_metrics(self, name: str) -> Optional[Dict]:
        """
        获取投资组合绩效指标
        
        Args:
            name: 组合名称
            
        Returns:
            绩效指标字典
        """
        return self.portfolio_manager.get_portfolio_metrics(name)
    
    def list_portfolios(self) -> List[str]:
        """
        列出所有投资组合
        
        Returns:
            投资组合名称列表
        """
        return self.portfolio_manager.list_portfolios()
    
    def compare_portfolio_strategies(self, name: str):
        """
        比较投资组合中的策略表现
        
        Args:
            name: 组合名称
        """
        return self.portfolio_manager.compare_strategies(name)
    
    # 回测管理相关方法
    def create_backtest_task(self, name: str, strategy_name: str, strategy_params: Dict, 
                           symbol: str, start_date: str, end_date: str, initial_cash: float = 100000):
        """
        创建回测任务
        
        Args:
            name: 任务名称
            strategy_name: 策略名称
            strategy_params: 策略参数
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            initial_cash: 初始资金
        """
        self.backtest_manager.create_backtest_task(
            name, strategy_name, strategy_params, symbol, start_date, end_date, initial_cash
        )
    
    def run_backtest_task(self, name: str):
        """
        运行回测任务
        
        Args:
            name: 任务名称
        """
        return self.backtest_manager.run_backtest_task(name)
    
    def get_backtest_task_status(self, name: str) -> Optional[str]:
        """
        获取回测任务状态
        
        Args:
            name: 任务名称
            
        Returns:
            任务状态
        """
        return self.backtest_manager.get_backtest_task_status(name)
    
    def list_backtest_tasks(self) -> List[Dict]:
        """
        列出所有回测任务
        
        Returns:
            回测任务列表
        """
        return self.backtest_manager.list_backtest_tasks()
    
    def load_backtest_result(self, name: str):
        """
        加载回测结果
        
        Args:
            name: 任务名称
        """
        return self.backtest_manager.load_backtest_result(name)
    
    def print_system_info(self):
        """
        打印系统信息
        """
        print("量化交易管理系统信息")
        print("======================")
        print(f"可用策略数量: {len(self.list_strategies())}")
        print(f"可用策略: {', '.join(self.list_strategies())}")
        print(f"投资组合数量: {len(self.list_portfolios())}")
        print(f"回测任务数量: {len(self.list_backtest_tasks())}")
        print("======================")