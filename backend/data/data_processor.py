import pandas as pd
import numpy as np

class DataProcessor:
    """数据处理类"""
    
    def __init__(self):
        """初始化数据处理器"""
        pass
    
    def calculate_indicators(self, data):
        """计算常用技术指标
        
        Args:
            data: 股票历史数据
            
        Returns:
            pd.DataFrame: 包含技术指标的数据
        """
        # 复制数据，避免修改原始数据
        processed_data = data.copy()
        
        # 计算收益率
        processed_data['return'] = processed_data['close'].pct_change()
        
        # 计算移动平均线
        processed_data['ma20'] = processed_data['close'].rolling(window=20).mean()
        processed_data['ma50'] = processed_data['close'].rolling(window=50).mean()
        processed_data['ma200'] = processed_data['close'].rolling(window=200).mean()
        
        # 计算MACD
        processed_data = self._calculate_macd(processed_data, fast=12, slow=26, signal=9)
        
        # 计算RSI
        processed_data['rsi14'] = self._calculate_rsi(processed_data['close'], period=14)
        
        # 计算布林带
        processed_data = self._calculate_bollinger_bands(processed_data, window=20, std=2)
        
        # 计算成交量指标
        processed_data['volume_ma20'] = processed_data['volume'].rolling(window=20).mean()
        
        return processed_data
    
    def _calculate_macd(self, data, fast=12, slow=26, signal=9):
        """计算MACD
        
        Args:
            data: 股票数据
            fast: 快速周期
            slow: 慢速周期
            signal: 信号周期
            
        Returns:
            pd.DataFrame: 包含MACD指标的数据
        """
        # 计算EMA
        ema_fast = data['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = data['close'].ewm(span=slow, adjust=False).mean()
        
        # 计算MACD线
        data['macd'] = ema_fast - ema_slow
        
        # 计算信号线
        data['macd_signal'] = data['macd'].ewm(span=signal, adjust=False).mean()
        
        # 计算柱状图
        data['macd_hist'] = data['macd'] - data['macd_signal']
        
        return data
    
    def _calculate_rsi(self, prices, period=14):
        """计算RSI
        
        Args:
            prices: 价格序列
            period: 计算周期
            
        Returns:
            pd.Series: RSI值
        """
        # 计算价格变化
        delta = prices.diff()
        
        # 分离涨跌
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # 计算RS
        rs = gain / loss
        
        # 计算RSI
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_bollinger_bands(self, data, window=20, std=2):
        """计算布林带
        
        Args:
            data: 股票数据
            window: 计算窗口
            std: 标准差倍数
            
        Returns:
            pd.DataFrame: 包含布林带指标的数据
        """
        # 计算中轨
        data['bb_middle'] = data['close'].rolling(window=window).mean()
        
        # 计算标准差
        data['bb_std'] = data['close'].rolling(window=window).std()
        
        # 计算上轨和下轨
        data['bb_upper'] = data['bb_middle'] + (data['bb_std'] * std)
        data['bb_lower'] = data['bb_middle'] - (data['bb_std'] * std)
        
        return data
    
    def clean_data(self, data):
        """清洗数据
        
        Args:
            data: 股票历史数据
            
        Returns:
            pd.DataFrame: 清洗后的数据
        """
        # 复制数据
        cleaned_data = data.copy()
        
        # 删除包含NaN的行
        cleaned_data = cleaned_data.dropna()
        
        # 检查并删除异常值（使用3倍标准差法则）
        for col in ['open', 'high', 'low', 'close', 'volume']:
            if col in cleaned_data.columns:
                mean = cleaned_data[col].mean()
                std = cleaned_data[col].std()
                cleaned_data = cleaned_data[(cleaned_data[col] >= mean - 3 * std) & 
                                           (cleaned_data[col] <= mean + 3 * std)]
        
        return cleaned_data
    
    def resample_data(self, data, timeframe):
        """重采样数据到指定时间框架
        
        Args:
            data: 原始数据
            timeframe: 目标时间框架，如'1H'（1小时）、'1D'（1天）
            
        Returns:
            pd.DataFrame: 重采样后的数据
        """
        # 重采样规则
        resampled_data = data.resample(timeframe).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        })
        
        # 删除包含NaN的行
        resampled_data = resampled_data.dropna()
        
        return resampled_data
    
    def prepare_backtest_data(self, data):
        """准备回测数据
        
        Args:
            data: 原始数据
            
        Returns:
            pd.DataFrame: 准备好的回测数据
        """
        # 清洗数据
        cleaned_data = self.clean_data(data)
        
        # 计算技术指标
        processed_data = self.calculate_indicators(cleaned_data)
        
        return processed_data

if __name__ == "__main__":
    # 测试数据处理
    from data_fetcher import DataFetcher
    
    fetcher = DataFetcher()
    processor = DataProcessor()
    
    # 获取数据
    data = fetcher.get_stock_data('AAPL', '2023-01-01', '2023-12-31')
    
    # 处理数据
    processed_data = processor.prepare_backtest_data(data)
    print(processed_data.head())