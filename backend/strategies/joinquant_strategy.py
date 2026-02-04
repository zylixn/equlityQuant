import datetime
import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy, TradeSignal

class JoinQuantStrategy(BaseStrategy):
    """符合JoinQuant API的策略引擎"""
    
    def __init__(self, strategy_id, params=None, code=None):
        """初始化JoinQuant策略
        
        Args:
            strategy_id: 策略ID
            params: 策略参数
            code: 策略代码
        """
        super().__init__(strategy_id, params or {})
        self.code = code
        self.strategy_instance = None
        self.scheduled_functions = []
        self.current_price = 100
        self.backtest_data = {}
        self.global_vars = {}
        
        # 初始化context对象
        self.context = self.Context()
        
        # 加载策略代码
        if code:
            self._load_strategy_code()
    
    class Context:
        """JoinQuant上下文对象"""
        def __init__(self):
            self.current_dt = datetime.datetime.now()
            self.portfolio = {
                'cash': 100000,
                'positions': {},
                'start_date': None,
                'end_date': None
            }
            self.universe = []
            self.run_params = {}
    
    def _load_strategy_code(self):
        """加载策略代码并执行"""
        if not self.code:
            return
        
        try:
            # 创建局部命名空间
            local_vars = {
                'context': self.context,
                'set_commission': self.set_commission,
                'set_slippage': self.set_slippage,
                'run_daily': self.run_daily,
                'run_weekly': self.run_weekly,
                'run_monthly': self.run_monthly,
                'order': self.order,
                'order_value': self.order_value,
                'order_target': self.order_target,
                'attribute_history': self.attribute_history,
                'get_price': self.get_price,
                'history': self.history,
                'get_extras': self.get_extras,
                'get_fundamentals': self.get_fundamentals,
                'get_security_info': self.get_security_info,
                'log': self.log,
                'warn': self.warn,
                'error': self.error,
                'info': self.info,
                'datetime': datetime,
                'pd': pd,
                'np': np
            }
            
            # 执行策略代码
            exec(self.code, {}, local_vars)
            
            # 检查是否定义了initialize函数
            if 'initialize' in local_vars:
                try:
                    local_vars['initialize'](self.context)
                except Exception as e:
                    print(f"执行initialize函数失败: {e}")
                    import traceback
                    traceback.print_exc()
            
            # 保存全局变量
            self.global_vars = local_vars
            
            # 检查是否定义了handle_data函数
            if 'handle_data' in local_vars:
                self.handle_data = local_vars['handle_data']
            
        except Exception as e:
            print(f"加载策略代码失败: {e}")
            import traceback
            traceback.print_exc()
    
    def generate_signals(self, data):
        """生成交易信号"""
        signals = []
        # 处理每一根K线
        for i in range(len(data)):
            current_data = data.iloc[:i+1]
            signal = self.on_bar(current_data)
            if signal:
                signals.append(signal)
        return signals
    
    def on_bar(self, data):
        """处理K线数据"""
        # 更新当前时间
        if isinstance(data.index, pd.DatetimeIndex):
            self.context.current_dt = data.index[-1]
        else:
            self.context.current_dt = datetime.datetime.now()
        
        # 保存当前价格
        if 'close' in data.columns:
            self.current_price = data['close'].iloc[-1]
        
        # 保存回测数据
        self.backtest_data = {'stock': data}
        
        # 运行定时函数
        for func, time in self.scheduled_functions:
            try:
                func(self.context)
            except Exception as e:
                print(f"执行定时函数失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 调用handle_data函数
        if hasattr(self, 'handle_data'):
            try:
                # 转换数据中的numpy类型为Python原生类型
                def convert_numpy_types(obj):
                    import numpy as np
                    if isinstance(obj, dict):
                        return {k: convert_numpy_types(v) for k, v in obj.items()}
                    elif isinstance(obj, (list, tuple)):
                        return [convert_numpy_types(item) for item in obj]
                    elif hasattr(obj, 'tolist'):
                        return obj.tolist()
                    elif isinstance(obj, np.integer):
                        return int(obj)
                    elif isinstance(obj, np.floating):
                        return float(obj)
                    elif isinstance(obj, np.bool_):
                        return bool(obj)
                    else:
                        return obj
                
                # 转换context中的值
                if hasattr(self.context, 'portfolio') and isinstance(self.context.portfolio, dict):
                    self.context.portfolio = convert_numpy_types(self.context.portfolio)
                
                # 转换data中的值
                if hasattr(data, 'applymap'):
                    # 对于DataFrame，使用applymap转换所有值
                    data = data.applymap(lambda x: convert_numpy_types(x))
                
                # 调用用户策略的handle_data函数
                # 创建执行环境，包含所有需要的函数和变量
                exec_env = {
                    'context': self.context,
                    'data': data,
                    'attribute_history': self.attribute_history,
                    'set_commission': self.set_commission,
                    'set_slippage': self.set_slippage,
                    'run_daily': self.run_daily,
                    'run_weekly': self.run_weekly,
                    'run_monthly': self.run_monthly,
                    'order': self.order,
                    'order_value': self.order_value,
                    'order_target': self.order_target,
                    'get_price': self.get_price,
                    'history': self.history,
                    'get_extras': self.get_extras,
                    'get_fundamentals': self.get_fundamentals,
                    'get_security_info': self.get_security_info,
                    'log': self.log,
                    'warn': self.warn,
                    'error': self.error,
                    'info': self.info,
                    'datetime': datetime,
                    'pd': pd,
                    'np': np
                }
                # 合并全局变量
                exec_env.update(self.global_vars)
                
                # 使用exec执行handle_data函数，确保它能访问所有需要的函数
                import types
                if isinstance(self.handle_data, types.FunctionType):
                    # 创建一个新的函数，绑定到当前执行环境
                    import copy
                    handle_data_func = copy.copy(self.handle_data)
                    handle_data_func.__globals__.update(exec_env)
                    handle_data_func(self.context, data)
                else:
                    # 如果不是函数类型，直接调用
                    self.handle_data(self.context, data)
            except Exception as e:
                print(f"执行handle_data函数失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 检查是否有交易信号
        if hasattr(self, 'signal'):
            signal = self.signal
            if signal == 'buy':
                return TradeSignal(
                    symbol='000001.SZ',
                    signal_type='buy',
                    price=self.current_price,
                    timestamp=data.index[-1]
                )
            elif signal == 'sell':
                return TradeSignal(
                    symbol='000001.SZ',
                    signal_type='sell',
                    price=self.current_price,
                    timestamp=data.index[-1]
                )
        
        return None
    
    def update_code(self, code):
        """更新策略代码"""
        self.code = code
        self._load_strategy_code()
    
    # JoinQuant API 核心方法
    def set_commission(self, commission):
        """设置佣金"""
        print(f"设置佣金: {commission}")
    
    def set_slippage(self, slippage):
        """设置滑点"""
        print(f"设置滑点: {slippage}")
    
    def run_daily(self, func, time='9:30'):
        """每天运行"""
        self.scheduled_functions.append((func, time))
    
    def run_weekly(self, func, day_of_week=1, time='9:30'):
        """每周运行"""
        self.scheduled_functions.append((func, (day_of_week, time)))
    
    def run_monthly(self, func, day_of_month=1, time='9:30'):
        """每月运行"""
        self.scheduled_functions.append((func, (day_of_month, time)))
    
    def order(self, symbol, amount):
        """下单"""
        print(f"下单: {symbol}, {amount}")
        # 这里可以添加实际的下单逻辑
    
    def order_value(self, symbol, value):
        """按价值下单"""
        print(f"按价值下单: {symbol}, {value}")
        # 这里可以添加实际的下单逻辑
    
    def order_target(self, symbol, amount):
        """下单到目标数量"""
        print(f"下单到目标数量: {symbol}, {amount}")
        # 这里可以添加实际的下单逻辑
    
    def attribute_history(self, symbol, count, unit='1d', fields=['close'], skip_paused=False, fq='pre'):
        """获取历史数据"""
        print(f"获取历史数据: {symbol}, {count}, {unit}, {fields}")
        # 返回模拟数据
        dates = pd.date_range(end=datetime.datetime.now(), periods=count)
        return pd.DataFrame(
            {'close': [100 + i for i in range(count)]},
            index=dates
        )
    
    def get_price(self, securities, start_date=None, end_date=None, frequency='1d', fields=['close'], skip_paused=False, fq='pre'):
        """获取价格数据"""
        print(f"获取价格数据: {securities}, {start_date}, {end_date}, {frequency}, {fields}")
        # 返回模拟数据
        if start_date and end_date:
            dates = pd.date_range(start=start_date, end=end_date)
        else:
            dates = pd.date_range(end=datetime.datetime.now(), periods=10)
        return pd.DataFrame(
            {'close': [100 + i for i in range(len(dates))]},
            index=dates
        )
    
    def history(self, count, unit='1d', field='close', security_list=None):
        """获取历史数据"""
        print(f"获取历史数据: {count}, {unit}, {field}")
        # 返回模拟数据
        dates = pd.date_range(end=datetime.datetime.now(), periods=count)
        return pd.DataFrame(
            {'close': [100 + i for i in range(count)]},
            index=dates
        )
    
    def get_extras(self, fields, securities, start_date=None, end_date=None, df=True):
        """获取额外数据"""
        print(f"获取额外数据: {fields}, {securities}")
        return {}
    
    def get_fundamentals(self, query_object, date=None, statDate=None):
        """获取基本面数据"""
        print(f"获取基本面数据")
        return {}
    
    def get_security_info(self, code):
        """获取证券信息"""
        print(f"获取证券信息: {code}")
        return type('SecurityInfo', (), {
            'code': code,
            'display_name': '测试股票',
            'start_date': datetime.datetime(2000, 1, 1),
            'end_date': datetime.datetime(2025, 12, 31),
            'type': 'stock'
        })
    
    def log(self, message):
        """日志"""
        print(f"日志: {message}")
    
    def warn(self, message):
        """警告"""
        print(f"警告: {message}")
    
    def error(self, message):
        """错误"""
        print(f"错误: {message}")
    
    def info(self, message):
        """信息"""
        print(f"信息: {message}")