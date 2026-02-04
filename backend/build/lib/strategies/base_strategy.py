from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, name):
        """初始化策略
        
        Args:
            name: 策略名称
        """
        self.name = name
        self.position = 0  # 当前持仓
        self.trades = []  # 交易记录
    
    @abstractmethod
    def generate_signals(self, data):
        """生成交易信号
        
        Args:
            data: 股票数据
            
        Returns:
            pd.DataFrame: 包含交易信号的数据
        """
        pass
    
    @abstractmethod
    def on_bar(self, bar):
        """处理每根K线
        
        Args:
            bar: 当前K线数据
            
        Returns:
            dict: 交易信号，包含'signal'（-1: 卖出, 0: 持有, 1: 买入）和'quantity'（交易量）
        """
        pass
    
    def get_trades(self):
        """获取交易记录
        
        Returns:
            list: 交易记录
        """
        return self.trades
    
    def get_position(self):
        """获取当前持仓
        
        Returns:
            int: 当前持仓
        """
        return self.position
    
    def reset(self):
        """重置策略状态"""
        self.position = 0
        self.trades = []