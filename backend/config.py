# 配置文件

# 数据获取配置
DATA_FETCHER_CONFIG = {
    'default_source': 'yfinance',  # 默认数据来源
    'timeout': 30,  # 请求超时时间（秒）
    'retry_count': 3,  # 请求失败重试次数
}

# 回测配置
BACKTEST_CONFIG = {
    'initial_capital': 100000,  # 初始资金
    'commission': 0.0003,  # 佣金费率
    'slippage': 0.0001,  # 滑点
    'timezone': 'Asia/Shanghai',  # 时区
}

# 风险管理配置
RISK_CONFIG = {
    'max_position_size': 0.1,  # 单个持仓最大比例
    'max_drawdown': 0.2,  # 最大回撤限制
    'risk_free_rate': 0.02,  # 无风险利率
}

# 数据存储配置
STORAGE_CONFIG = {
    'data_dir': './data/storage',  # 数据存储目录
    'database_url': 'sqlite:///trading_system.db',  # 数据库连接URL
}

# 策略配置
STRATEGY_CONFIG = {
    'ma_strategy': {
        'short_window': 20,  # 短期移动平均线窗口
        'long_window': 50,  # 长期移动平均线窗口
    },
    'rsi_strategy': {
        'period': 14,  # RSI计算周期
        'overbought': 70,  # 超买阈值
        'oversold': 30,  # 超卖阈值
    },
}

# 长城证券API配置
CHANGCHENG_API_CONFIG = {
    'base_url': 'https://api.changcheng.com/v1',  # API基础URL
    'api_key': 'YOUR_API_KEY',  # API密钥
    'secret_key': 'YOUR_SECRET_KEY',  # API密钥
    'account_id': 'YOUR_ACCOUNT_ID',  # 账号ID
    'timeout': 30,  # 请求超时时间（秒）
    'use_sandbox': True,  # 是否使用沙箱模式
}

# JoinQuant API配置
JOINQUANT_API_CONFIG = {
    'account_id': 'YOUR_JOINQUANT_ACCOUNT_ID',  # 账号ID
    'use_sandbox': True,  # 是否使用沙箱模式
}

# 华泰证券API配置
HUATAI_API_CONFIG = {
    'base_url': 'https://api.huatai.com/v1',  # API基础URL
    'api_key': 'YOUR_API_KEY',  # API密钥
    'secret_key': 'YOUR_SECRET_KEY',  # API密钥
    'account_id': 'YOUR_ACCOUNT_ID',  # 账号ID
    'timeout': 30,  # 请求超时时间（秒）
    'use_sandbox': True,  # 是否使用沙箱模式
}