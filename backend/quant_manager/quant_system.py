from typing import Dict, List, Optional, Any
from .strategy_manager import StrategyManager
from .portfolio_manager import PortfolioManager
from .backtest_manager import BacktestManager
from trading.broker import Broker
from strategies.base_strategy import TradeSignal


class QuantSystem:
    """量化交易管理系统"""
    
    def __init__(self):
        """
        初始化量化系统
        """
        self.strategy_manager = StrategyManager()  # 策略管理器
        self.portfolio_manager = PortfolioManager()  # 投资组合管理器
        self.backtest_manager = BacktestManager()  # 回测管理器
        # 初始化交易执行引擎，使用合理的默认值
        self.broker = Broker(
            initial_capital=1000000,  # 初始资金100万
            commission=0.0003,  # 佣金费率万分之三
            slippage=0.001  # 滑点千分之一
        )  # 交易执行引擎
        print("初始化量化交易管理系统")
    
    # 策略管理相关方法
    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        列出所有可用策略
        
        Returns:
            策略信息列表
        """
        return self.strategy_manager.list_strategies()
    
    def create_strategy(self, strategy_id: str, strategy_name: str, params: Dict[str, Any] = None):
        """
        创建策略实例
        
        Args:
            strategy_id: 策略唯一标识
            strategy_name: 策略类名
            params: 策略参数
            
        Returns:
            策略实例
        """
        return self.strategy_manager.create_strategy(strategy_id, strategy_name, params)
    
    def start_strategy(self, strategy_id: str) -> bool:
        """
        启动策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 启动是否成功
        """
        return self.strategy_manager.start_strategy(strategy_id)
    
    def stop_strategy(self, strategy_id: str) -> bool:
        """
        停止策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 停止是否成功
        """
        return self.strategy_manager.stop_strategy(strategy_id)
    
    def pause_strategy(self, strategy_id: str) -> bool:
        """
        暂停策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 暂停是否成功
        """
        return self.strategy_manager.pause_strategy(strategy_id)
    
    def resume_strategy(self, strategy_id: str) -> bool:
        """
        恢复策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 恢复是否成功
        """
        return self.strategy_manager.resume_strategy(strategy_id)
    
    def remove_strategy(self, strategy_id: str) -> bool:
        """
        移除策略实例
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 移除是否成功
        """
        return self.strategy_manager.remove_strategy(strategy_id)
    
    def list_strategy_instances(self) -> List[Dict[str, Any]]:
        """
        列出所有策略实例
        
        Returns:
            策略实例信息列表
        """
        return self.strategy_manager.list_strategy_instances()
    
    def get_strategy_status(self, strategy_id: str) -> Optional[str]:
        """
        获取策略状态
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            str: 策略状态
        """
        return self.strategy_manager.get_strategy_status(strategy_id)
    
    def execute_strategy(self, strategy_id: str, bar_data: Dict[str, Any]) -> List[TradeSignal]:
        """
        执行策略，生成交易信号
        
        Args:
            strategy_id: 策略唯一标识
            bar_data: K线数据
            
        Returns:
            List[TradeSignal]: 交易信号列表
        """
        return self.strategy_manager.execute_strategy(strategy_id, bar_data)
    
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
    
    def delete_backtest_task(self, name: str) -> bool:
        """
        删除回测任务
        
        Args:
            name: 任务名称
            
        Returns:
            是否删除成功
        """
        return self.backtest_manager.delete_backtest_task(name)
    
    # 交易执行相关方法
    def execute_trade(self, signal: TradeSignal) -> Dict[str, Any]:
        """
        执行交易
        
        Args:
            signal: 交易信号
            
        Returns:
            Dict[str, Any]: 交易执行结果
        """
        return self.broker.execute_order(
            signal.code,
            signal.signal_type,
            signal.price,
            signal.volume
        )
    
    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """
        获取订单状态
        
        Args:
            order_id: 订单ID
            
        Returns:
            Dict[str, Any]: 订单状态信息
        """
        return self.broker.get_order_status(order_id)
    
    def print_system_info(self):
        """
        打印系统信息
        """
        print("量化交易管理系统信息")
        print("======================")
        strategies = self.list_strategies()
        print(f"可用策略数量: {len(strategies)}")
        print(f"可用策略: {', '.join([s['name'] for s in strategies])}")
        print(f"投资组合数量: {len(self.list_portfolios())}")
        print(f"回测任务数量: {len(self.list_backtest_tasks())}")
        print("======================")