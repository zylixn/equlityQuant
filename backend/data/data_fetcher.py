import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from config import DATA_FETCHER_CONFIG

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataFetcher:
    """数据获取类"""
    
    def __init__(self, source=DATA_FETCHER_CONFIG['default_source']):
        """初始化数据获取器
        
        Args:
            source: 数据来源，默认为'yfinance'
        """
        self.source = source
        self.timeout = DATA_FETCHER_CONFIG['timeout']
        self.retry_count = DATA_FETCHER_CONFIG['retry_count']
    
    def get_stock_data(self, symbol, start_date, end_date, interval='1d'):
        """获取股票历史数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期，格式为'YYYY-MM-DD'
            end_date: 结束日期，格式为'YYYY-MM-DD'
            interval: 时间间隔，默认为'1d'（日线）
            
        Returns:
            pd.DataFrame: 股票历史数据
        """
        if self.source == 'yfinance':
            return self._get_data_from_yfinance(symbol, start_date, end_date, interval)
        else:
            raise ValueError(f"不支持的数据源: {self.source}")
    
    def _get_data_from_yfinance(self, symbol, start_date, end_date, interval):
        """从YFinance获取数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间间隔
            
        Returns:
            pd.DataFrame: 股票历史数据
        """
        retry = 0
        while retry < self.retry_count:
            try:
                logger.info(f"从YFinance获取 {symbol} 的数据，时间范围: {start_date} 到 {end_date}")
                data = yf.download(
                    symbol, 
                    start=start_date, 
                    end=end_date, 
                    interval=interval, 
                    timeout=self.timeout
                )
                if data.empty:
                    logger.warning(f"未获取到 {symbol} 的数据")
                    return pd.DataFrame()
                
                # 重命名列，确保列名一致
                data = data.rename(columns={
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Adj Close': 'adj_close',
                    'Volume': 'volume'
                })
                
                # 确保索引是 datetime 类型
                data.index = pd.to_datetime(data.index)
                
                return data
            except Exception as e:
                retry += 1
                logger.error(f"获取数据失败 (尝试 {retry}/{self.retry_count}): {str(e)}")
                if retry >= self.retry_count:
                    logger.error(f"达到最大重试次数，无法获取 {symbol} 的数据")
                    return pd.DataFrame()
    
    def get_multiple_stocks_data(self, symbols, start_date, end_date, interval='1d'):
        """获取多只股票的历史数据
        
        Args:
            symbols: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间间隔
            
        Returns:
            dict: 以股票代码为键，数据框为值的字典
        """
        data_dict = {}
        for symbol in symbols:
            data = self.get_stock_data(symbol, start_date, end_date, interval)
            if not data.empty:
                data_dict[symbol] = data
        return data_dict
    
    def get_sample_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取示例数据（用于测试）
        
        Args:
            start_date: 开始日期，格式为'YYYY-MM-DD'
            end_date: 结束日期，格式为'YYYY-MM-DD'
            
        Returns:
            data: 包含示例股票数据的DataFrame
        """
        # 创建示例数据
        dates = pd.date_range(start=start_date, end=end_date, freq='B')
        np.random.seed(42)  # 设置随机种子以保证可重复性
        
        # 生成模拟价格数据
        base_price = 100
        returns = np.random.normal(0, 0.01, len(dates))
        prices = base_price * (1 + returns).cumprod()
        
        # 生成其他数据
        opens = prices * (1 + np.random.normal(0, 0.005, len(dates)))
        highs = prices * (1 + np.random.normal(0, 0.008, len(dates)))
        lows = prices * (1 - np.random.normal(0, 0.008, len(dates)))
        volumes = np.random.randint(100000, 1000000, len(dates))
        
        # 创建DataFrame
        data = pd.DataFrame({
            'open': opens,
            'high': highs,
            'low': lows,
            'close': prices,
            'adj_close': prices,
            'volume': volumes
        }, index=dates)
        
        return data

if __name__ == "__main__":
    # 测试数据获取
    fetcher = DataFetcher()
    data = fetcher.get_stock_data('AAPL', '2023-01-01', '2023-12-31')
    print(data.head())