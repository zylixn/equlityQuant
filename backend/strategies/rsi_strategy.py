import pandas as pd
from .base_strategy import BaseStrategy, TradeSignal
from config import STRATEGY_CONFIG

class RSIStrategy(BaseStrategy):
    """RSI策略"""
    
    def __init__(self, strategy_id, params=None):
        """初始化RSI策略
        
        Args:
            strategy_id: 唯一策略ID
            params: 策略参数
        """
        # 默认参数
        default_params = {
            'period': STRATEGY_CONFIG['rsi_strategy']['period'],
            'overbought': STRATEGY_CONFIG['rsi_strategy']['overbought'],
            'oversold': STRATEGY_CONFIG['rsi_strategy']['oversold']
        }
        
        # 如果没有提供参数，使用默认值
        if params is None:
            params = default_params
        else:
            # 合并参数，使用默认值填充缺失项
            for key, value in default_params.items():
                if key not in params:
                    params[key] = value
        
        super().__init__(strategy_id=strategy_id, params=params)
        
        # 提取参数
        self.period = params['period']
        self.overbought = params['overbought']
        self.oversold = params['oversold']
        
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
    
    def on_bar(self, bar_data):
        """
        K线数据回调（核心方法）
        
        Args:
            bar_data: 标准化K线数据（含代码/时间/开高低收/成交量等）
            
        Returns:
            list[TradeSignal]: 交易信号列表
        """
        signals = []
        
        # 检查是否有足够的数据计算RSI
        if len(bar_data) < self.period:
            return signals
        
        # 假设bar_data包含单只股票的数据，提取股票代码
        code = bar_data.get('code', 'unknown')
        
        # 计算RSI
        rsi = self._calculate_rsi(bar_data['close'], self.period).iloc[-1]
        
        # 获取当前价格
        current_price = bar_data['close'].iloc[-1]
        
        # 计算交易量（这里简化处理，实际应该根据资金管理策略确定）
        quantity = 100  # 假设每次交易100股
        
        # 生成信号
        if rsi < self.oversold:
            # 超卖，买入信号
            signal_type = 'BUY'
        elif rsi > self.overbought:
            # 超买，卖出信号
            signal_type = 'SELL'
        else:
            # 持有，不生成信号
            return signals
        
        # 创建交易信号
        signal = TradeSignal(
            code=code,
            signal_type=signal_type,
            price=current_price,
            volume=quantity
        )
        signals.append(signal)
        
        # 更新持仓
        if signal_type == 'BUY':
            if code not in self.positions or self.positions[code]['quantity'] <= 0:
                self.positions[code] = {
                    'quantity': quantity,
                    'cost': current_price,
                    'market_value': current_price * quantity
                }
                self.trade_records.append({
                    'type': 'buy',
                    'price': current_price,
                    'quantity': quantity,
                    'timestamp': bar_data.index[-1],
                    'code': code
                })
        elif signal_type == 'SELL':
            if code in self.positions and self.positions[code]['quantity'] > 0:
                self.positions[code]['quantity'] -= quantity
                if self.positions[code]['quantity'] <= 0:
                    del self.positions[code]
                self.trade_records.append({
                    'type': 'sell',
                    'price': current_price,
                    'quantity': quantity,
                    'timestamp': bar_data.index[-1],
                    'code': code
                })
        
        return signals