import pandas as pd
from .base_strategy import BaseStrategy, TradeSignal
from config import STRATEGY_CONFIG

class MAStrategy(BaseStrategy):
    """移动平均线策略"""
    
    def __init__(self, strategy_id, params=None):
        """初始化移动平均线策略
        
        Args:
            strategy_id: 唯一策略ID
            params: 策略参数
        """
        # 默认参数
        default_params = {
            'short_window': STRATEGY_CONFIG['ma_strategy']['short_window'],
            'long_window': STRATEGY_CONFIG['ma_strategy']['long_window']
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
        self.short_window = params['short_window']
        self.long_window = params['long_window']
        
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
    
    def on_bar(self, bar_data):
        """
        K线数据回调（核心方法）
        
        Args:
            bar_data: 标准化K线数据（含代码/时间/开高低收/成交量等）
            
        Returns:
            list[TradeSignal]: 交易信号列表
        """
        signals = []
        
        # 检查是否有足够的数据计算移动平均线
        if len(bar_data) < max(self.short_window, self.long_window):
            return signals
        
        # 假设bar_data包含单只股票的数据，提取股票代码
        code = bar_data.get('code', 'unknown')
        
        # 计算移动平均线
        short_ma = bar_data['close'].tail(self.short_window).mean()
        long_ma = bar_data['close'].tail(self.long_window).mean()
        
        # 获取当前价格
        current_price = bar_data['close'].iloc[-1]
        
        # 计算交易量（这里简化处理，实际应该根据资金管理策略确定）
        quantity = 100  # 假设每次交易100股
        
        # 生成信号
        if short_ma > long_ma:
            # 金叉，买入信号
            signal_type = 'BUY'
        elif short_ma < long_ma:
            # 死叉，卖出信号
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