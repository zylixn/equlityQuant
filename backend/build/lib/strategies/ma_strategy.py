import pandas as pd
from .base_strategy import BaseStrategy
from config import STRATEGY_CONFIG

class MAStrategy(BaseStrategy):
    """移动平均线策略"""
    
    def __init__(self, short_window=None, long_window=None):
        """初始化移动平均线策略
        
        Args:
            short_window: 短期移动平均线窗口
            long_window: 长期移动平均线窗口
        """
        super().__init__(name="Moving Average Strategy")
        
        # 如果没有提供参数，使用配置文件中的默认值
        self.short_window = short_window or STRATEGY_CONFIG['ma_strategy']['short_window']
        self.long_window = long_window or STRATEGY_CONFIG['ma_strategy']['long_window']
        
        print(f"初始化移动平均线策略: 短期窗口={self.short_window}, 长期窗口={self.long_window}")
    
    def generate_signals(self, data):
        """生成交易信号
        
        Args:
            data: 股票数据
            
        Returns:
            pd.DataFrame: 包含交易信号的数据
        """
        # 复制数据
        signals = data.copy()
        
        # 计算移动平均线
        signals['short_ma'] = signals['close'].rolling(window=self.short_window).mean()
        signals['long_ma'] = signals['close'].rolling(window=self.long_window).mean()
        
        # 生成信号
        signals['signal'] = 0  # 默认持有
        
        # 金叉信号（短期均线上穿长期均线）
        signals.loc[signals['short_ma'] > signals['long_ma'], 'signal'] = 1
        
        # 死叉信号（短期均线下穿长期均线）
        signals.loc[signals['short_ma'] < signals['long_ma'], 'signal'] = -1
        
        # 计算信号变化
        signals['signal_change'] = signals['signal'].diff()
        
        return signals
    
    def on_bar(self, bar):
        """处理每根K线
        
        Args:
            bar: 当前K线数据
            
        Returns:
            dict: 交易信号
        """
        # 检查是否有足够的数据计算移动平均线
        if len(bar) < max(self.short_window, self.long_window):
            return {'signal': 0, 'quantity': 0}
        
        # 计算移动平均线
        short_ma = bar['close'].tail(self.short_window).mean()
        long_ma = bar['close'].tail(self.long_window).mean()
        
        # 生成信号
        if short_ma > long_ma:
            # 金叉，买入信号
            signal = 1
        elif short_ma < long_ma:
            # 死叉，卖出信号
            signal = -1
        else:
            # 持有
            signal = 0
        
        # 计算交易量（这里简化处理，实际应该根据资金管理策略确定）
        quantity = 100  # 假设每次交易100股
        
        # 更新持仓
        if signal == 1 and self.position <= 0:
            self.position += quantity
            self.trades.append({
                'type': 'buy',
                'price': bar['close'].iloc[-1],
                'quantity': quantity,
                'timestamp': bar.index[-1]
            })
        elif signal == -1 and self.position >= 0:
            self.position -= quantity
            self.trades.append({
                'type': 'sell',
                'price': bar['close'].iloc[-1],
                'quantity': quantity,
                'timestamp': bar.index[-1]
            })
        
        return {'signal': signal, 'quantity': quantity}