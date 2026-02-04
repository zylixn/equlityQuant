from .base_strategy import BaseStrategy, TradeSignal
import types

class CustomStrategy(BaseStrategy):
    """自定义策略类，支持从代码字符串动态加载策略逻辑"""
    
    def __init__(self, strategy_id, params, code=None):
        """初始化自定义策略
        
        Args:
            strategy_id: 唯一策略ID
            params: 策略参数
            code: 聚宽格式的策略代码字符串
        """
        super().__init__(strategy_id, params)
        self.code = code
        self.strategy_instance = None
        
        # 如果提供了策略代码，初始化策略实例
        if code:
            self._initialize_strategy(code)
    
    def _initialize_strategy(self, code):
        """从代码字符串初始化策略实例
        
        Args:
            code: 聚宽格式的策略代码字符串
        """
        try:
            # 创建一个命名空间来执行策略代码
            namespace = {}
            exec(code, namespace)
            
            # 检查是否存在Strategy类
            if 'Strategy' in namespace:
                StrategyClass = namespace['Strategy']
                self.strategy_instance = StrategyClass()
                print(f"成功初始化自定义策略实例")
            else:
                print("策略代码中未找到Strategy类")
        except Exception as e:
            print(f"初始化自定义策略失败: {e}")
    
    def generate_signals(self, data):
        """生成交易信号
        
        Args:
            data: 股票数据
            
        Returns:
            pd.DataFrame: 包含交易信号的数据
        """
        if self.strategy_instance and hasattr(self.strategy_instance, 'generate_signals'):
            return self.strategy_instance.generate_signals(data)
        return None
    
    def on_bar(self, bar_data):
        """K线数据回调（核心方法）
        
        Args:
            bar_data: 标准化K线数据（含代码/时间/开高低收/成交量等）
            
        Returns:
            list[TradeSignal]: 交易信号列表
        """
        signals = []
        
        if self.strategy_instance:
            # 尝试调用聚宽格式的next方法
            if hasattr(self.strategy_instance, 'next'):
                try:
                    # 调用next方法，传入bar_data
                    result = self.strategy_instance.next(bar_data)
                    # 处理返回结果，转换为TradeSignal
                    if result:
                        # 这里需要根据实际返回格式进行转换
                        # 假设result是一个包含交易信号的列表
                        for signal_info in result:
                            signal = TradeSignal(
                                code=signal_info.get('code'),
                                signal_type=signal_info.get('signal_type'),
                                price=signal_info.get('price'),
                                volume=signal_info.get('volume')
                            )
                            signals.append(signal)
                except Exception as e:
                    print(f"执行自定义策略next方法失败: {e}")
        
        return signals
    
    def update_code(self, code):
        """更新策略代码
        
        Args:
            code: 新的策略代码字符串
        """
        self.code = code
        self._initialize_strategy(code)