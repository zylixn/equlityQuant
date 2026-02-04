import pandas as pd
from typing import Dict, List, Optional, Tuple
from backtest.backtester import Backtester
from backtest.performance import PerformanceAnalyzer
from data.data_fetcher import DataFetcher
from data.data_processor import DataProcessor
from .strategy_manager import StrategyManager


class PortfolioManager:
    """组合管理类"""
    
    def __init__(self):
        """
        初始化组合管理器
        """
        self.strategy_manager = StrategyManager()
        self.portfolios: Dict[str, Dict] = {}
        self.backtest_results: Dict[str, pd.DataFrame] = {}
        self.performance_metrics: Dict[str, Dict] = {}
    
    def create_portfolio(self, name: str, strategy_configs: List[Dict], initial_cash: float = 100000):
        """
        创建投资组合
        
        Args:
            name: 组合名称
            strategy_configs: 策略配置列表，每个配置包含策略名称和参数
            initial_cash: 初始资金
        """
        strategies = []
        for config in strategy_configs:
            strategy_name = config.get('strategy_name')
            params = config.get('params', {})
            strategy = self.strategy_manager.create_strategy(strategy_name, **params)
            if strategy:
                strategies.append(strategy)
        
        self.portfolios[name] = {
            'strategies': strategies,
            'initial_cash': initial_cash,
            'strategy_configs': strategy_configs
        }
        print(f"创建投资组合: {name}，包含 {len(strategies)} 个策略")
    
    def run_portfolio_backtest(self, name: str, symbol: str, start_date: str, end_date: str):
        """
        运行投资组合回测
        
        Args:
            name: 组合名称
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        """
        if name not in self.portfolios:
            print(f"组合 {name} 不存在")
            return
        
        portfolio = self.portfolios[name]
        strategies = portfolio['strategies']
        initial_cash = portfolio['initial_cash']
        
        # 获取数据
        fetcher = DataFetcher()
        data = fetcher.get_stock_data(symbol, start_date, end_date)
        
        # 如果获取数据失败，使用示例数据
        if data.empty:
            print("无法获取真实数据，使用示例数据进行测试...")
            data = fetcher.get_sample_data(start_date, end_date)
        
        # 处理数据
        processor = DataProcessor()
        processed_data = processor.prepare_backtest_data(data)
        
        # 运行每个策略的回测
        results = {}
        metrics = {}
        
        for i, strategy in enumerate(strategies):
            strategy_name = strategy.__class__.__name__
            print(f"运行策略: {strategy_name}")
            
            backtester = Backtester(strategy=strategy, initial_capital=initial_cash)
            result = backtester.run_backtest(processed_data)
            
            analyzer = PerformanceAnalyzer(backtester.equity_curve)
            metric = analyzer.calculate_metrics()
            
            results[strategy_name] = result
            metrics[strategy_name] = metric
        
        # 保存结果
        self.backtest_results[name] = results
        self.performance_metrics[name] = metrics
        
        print(f"投资组合 {name} 回测完成")
    
    def get_portfolio_results(self, name: str) -> Optional[Dict]:
        """
        获取投资组合回测结果
        
        Args:
            name: 组合名称
            
        Returns:
            回测结果字典
        """
        return self.backtest_results.get(name)
    
    def get_portfolio_metrics(self, name: str) -> Optional[Dict]:
        """
        获取投资组合绩效指标
        
        Args:
            name: 组合名称
            
        Returns:
            绩效指标字典
        """
        return self.performance_metrics.get(name)
    
    def list_portfolios(self) -> List[str]:
        """
        列出所有投资组合
        
        Returns:
            投资组合名称列表
        """
        return list(self.portfolios.keys())
    
    def compare_strategies(self, portfolio_name: str) -> pd.DataFrame:
        """
        比较投资组合中的策略表现
        
        Args:
            portfolio_name: 组合名称
            
        Returns:
            策略比较DataFrame
        """
        metrics = self.get_portfolio_metrics(portfolio_name)
        if not metrics:
            print(f"组合 {portfolio_name} 没有回测结果")
            return pd.DataFrame()
        
        # 创建比较表格
        comparison_data = []
        for strategy_name, metric in metrics.items():
            row = {'Strategy': strategy_name}
            row.update(metric)
            comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)