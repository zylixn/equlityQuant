import importlib
import os
from typing import Dict, List, Type, Optional
from strategies.base_strategy import BaseStrategy


class StrategyManager:
    """策略管理类"""
    
    def __init__(self):
        """
        初始化策略管理器
        """
        self.strategies: Dict[str, Type[BaseStrategy]] = {}
        self.strategy_instances: Dict[str, BaseStrategy] = {}
        self._load_strategies()
    
    def _load_strategies(self):
        """
        自动加载策略目录中的所有策略
        """
        strategies_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'strategies')
        
        for filename in os.listdir(strategies_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                module_name = f"strategies.{filename[:-3]}"
                try:
                    module = importlib.import_module(module_name)
                    # 查找继承自BaseStrategy的类
                    for name, obj in module.__dict__.items():
                        if (
                            isinstance(obj, type) and 
                            issubclass(obj, BaseStrategy) and 
                            obj != BaseStrategy
                        ):
                            strategy_name = obj.__name__
                            self.strategies[strategy_name] = obj
                            print(f"加载策略: {strategy_name}")
                except Exception as e:
                    print(f"加载策略模块 {module_name} 失败: {e}")
    
    def register_strategy(self, name: str, strategy_class: Type[BaseStrategy]):
        """
        注册新策略
        
        Args:
            name: 策略名称
            strategy_class: 策略类
        """
        if issubclass(strategy_class, BaseStrategy):
            self.strategies[name] = strategy_class
            print(f"注册策略: {name}")
        else:
            print(f"注册失败: {name} 不是 BaseStrategy 的子类")
    
    def create_strategy(self, name: str, **kwargs) -> Optional[BaseStrategy]:
        """
        创建策略实例
        
        Args:
            name: 策略名称
            **kwargs: 策略参数
            
        Returns:
            策略实例
        """
        if name in self.strategies:
            try:
                strategy = self.strategies[name](**kwargs)
                self.strategy_instances[name] = strategy
                return strategy
            except Exception as e:
                print(f"创建策略 {name} 失败: {e}")
                return None
        else:
            print(f"策略 {name} 不存在")
            return None
    
    def get_strategy(self, name: str) -> Optional[BaseStrategy]:
        """
        获取策略实例
        
        Args:
            name: 策略名称
            
        Returns:
            策略实例
        """
        return self.strategy_instances.get(name)
    
    def list_strategies(self) -> List[str]:
        """
        列出所有可用策略
        
        Returns:
            策略名称列表
        """
        return list(self.strategies.keys())
    
    def list_strategy_instances(self) -> List[str]:
        """
        列出所有策略实例
        
        Returns:
            策略实例名称列表
        """
        return list(self.strategy_instances.keys())