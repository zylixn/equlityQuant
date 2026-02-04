import pandas as pd
from .base_strategy import BaseStrategy
from config import STRATEGY_CONFIG

class RSIStrategy(BaseStrategy):
    """RSI策略"""
    
    def __init__(self, period=None, overbought=None, oversold=None):
        """初始化RSI策略
        
        Args:
            period: RSI计算周期
            overbought: 超买阈值
            oversold: 超卖阈值
        """
        super().__init__(name="RSI Strategy")
        
        # 如果没有提供参数，使用配置文件中的默认值
        self.period = period or STRATEGY_CONFIG['rsi_strategy']['period']
        self.overbought = overbought or STRATEGY_CONFIG['rsi_strategy']['overbought']
        self.oversold = oversold or STRATEGY_CONFIG['rsi_strategy']['oversold']
        
        print(f"初始化RSI策略: 周期={self.period}, 超买阈值={self.overbought}, 超卖阈值={self.oversold}")
    
    def _calculate_rsi(self, prices, period):
        """
        计算RSI指标
        
        Args:
            prices: 价格序列
            period: 计算周期
            
        Returns:
            rsi: RSI序列
        """
        delta = prices.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def generate_signals(self, data):
        """生成交易信号
        
        Args:
            data: 股票数据
            
        Returns:
            pd.DataFrame: 包含交易信号的数据
        """
        # 复制数据
        signals = data.copy()
        
        # 计算RSI
        signals['rsi'] = self._calculate_rsi(signals['close'], self.period)
        
        # 生成信号
        signals['signal'] = 0  # 默认持有
        
        # 超卖信号（RSI低于超卖阈值）
        signals.loc[signals['rsi'] < self.oversold, 'signal'] = 1
        
        # 超买信号（RSI高于超买阈值）
        signals.loc[signals['rsi'] > self.overbought, 'signal'] = -1
        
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
        # 检查是否有足够的数据计算RSI
        if len(bar) < self.period:
            return {'signal': 0, 'quantity': 0}
        
        # 计算RSI
        rsi = self._calculate_rsi(bar['close'], self.period).iloc[-1]
        
        # 生成信号
        if rsi < self.oversold:
            # 超卖，买入信号
            signal = 1
        elif rsi > self.overbought:
            # 超买，卖出信号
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