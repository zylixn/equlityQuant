from abc import ABC, abstractmethod
from datetime import datetime

class TradeSignal:
    """交易信号类"""
    def __init__(self, code, signal_type, price, volume, timestamp=None):
        """
        Args:
            code: 股票代码
            signal_type: 信号类型 BUY/SELL/COVER/SHORT（多/空/平多/平空）
            price: 委托价格
            volume: 委托数量
            timestamp: 信号生成时间
        """
        self.code = code
        self.signal_type = signal_type
        self.price = price
        self.volume = volume
        self.timestamp = timestamp or datetime.now()

class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, strategy_id, params, capital=100000):
        """初始化策略
        
        Args:
            strategy_id: 唯一策略ID
            params: 策略参数（如均线周期、止损比例）
            capital: 初始资金
        """
        self.strategy_id = strategy_id
        self.name = strategy_id  # 使用策略ID作为名称
        self.params = params
        self.capital = capital
        self.positions = {}  # 持仓字典 {股票代码: 持仓数量/成本/市值}
        self.trade_records = []  # 交易记录
    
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
    def on_bar(self, bar_data):
        """
        K线数据回调（核心方法）
        
        Args:
            bar_data: 标准化K线数据（含代码/时间/开高低收/成交量等）
            
        Returns:
            list[TradeSignal]: 交易信号列表
        """
        pass
    
    def on_order_feedback(self, order_feedback):
        """委托反馈回调
        
        Args:
            order_feedback: 委托反馈信息
        """
        # 更新持仓、交易记录
        pass
    
    def get_performance(self):
        """获取策略绩效指标
        
        Returns:
            dict: 绩效指标
        """
        pass
    
    def get_trades(self):
        """获取交易记录
        
        Returns:
            list: 交易记录
        """
        return self.trade_records
    
    def get_positions(self):
        """获取当前持仓
        
        Returns:
            dict: 当前持仓
        """
        return self.positions
    
    def reset(self):
        """重置策略状态"""
        self.positions = {}
        self.trade_records = []