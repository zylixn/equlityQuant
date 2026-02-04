import importlib
import os
from typing import Dict, List, Type, Optional, Any
from strategies.base_strategy import BaseStrategy, TradeSignal


class StrategyManager:
    """策略管理类"""
    
    def __init__(self):
        """
        初始化策略管理器
        """
        self.strategies: Dict[str, Type[BaseStrategy]] = {}
        self.strategy_instances: Dict[str, BaseStrategy] = {}
        self.strategy_status: Dict[str, str] = {}  # 策略状态: RUNNING, STOPPED, PAUSED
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
    
    def create_strategy(self, strategy_id: str, strategy_name: str, params: Dict[str, Any] = None) -> Optional[BaseStrategy]:
        """
        创建策略实例
        
        Args:
            strategy_id: 策略唯一标识
            strategy_name: 策略类名
            params: 策略参数
            
        Returns:
            策略实例
        """
        if strategy_name in self.strategies:
            try:
                if params is None:
                    params = {}
                strategy = self.strategies[strategy_name](strategy_id, params)
                self.strategy_instances[strategy_id] = strategy
                self.strategy_status[strategy_id] = "STOPPED"
                return strategy
            except Exception as e:
                print(f"创建策略 {strategy_name} 失败: {e}")
                return None
        else:
            print(f"策略 {strategy_name} 不存在")
            return None
    
    def get_strategy(self, strategy_id: str) -> Optional[BaseStrategy]:
        """
        获取策略实例
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            策略实例
        """
        return self.strategy_instances.get(strategy_id)
    
    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        列出所有可用策略
        
        Returns:
            策略信息列表
        """
        strategy_list = []
        for name, strategy_class in self.strategies.items():
            strategy_info = {
                "name": name,
                "description": getattr(strategy_class, "__doc__", "").strip() or "无描述"
            }
            strategy_list.append(strategy_info)
        return strategy_list
    
    def list_strategy_instances(self) -> List[Dict[str, Any]]:
        """
        列出所有策略实例
        
        Returns:
            策略实例信息列表
        """
        instance_list = []
        for strategy_id, instance in self.strategy_instances.items():
            instance_info = {
                "strategy_id": strategy_id,
                "name": instance.name,
                "status": self.strategy_status.get(strategy_id, "UNKNOWN"),
                "params": instance.params
            }
            instance_list.append(instance_info)
        return instance_list
    
    def start_strategy(self, strategy_id: str) -> bool:
        """
        启动策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 启动是否成功
        """
        if strategy_id in self.strategy_instances:
            self.strategy_status[strategy_id] = "RUNNING"
            print(f"启动策略: {strategy_id}")
            return True
        return False
    
    def stop_strategy(self, strategy_id: str) -> bool:
        """
        停止策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 停止是否成功
        """
        if strategy_id in self.strategy_instances:
            self.strategy_status[strategy_id] = "STOPPED"
            print(f"停止策略: {strategy_id}")
            return True
        return False
    
    def pause_strategy(self, strategy_id: str) -> bool:
        """
        暂停策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 暂停是否成功
        """
        if strategy_id in self.strategy_instances:
            self.strategy_status[strategy_id] = "PAUSED"
            print(f"暂停策略: {strategy_id}")
            return True
        return False
    
    def resume_strategy(self, strategy_id: str) -> bool:
        """
        恢复策略
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 恢复是否成功
        """
        if strategy_id in self.strategy_instances:
            self.strategy_status[strategy_id] = "RUNNING"
            print(f"恢复策略: {strategy_id}")
            return True
        return False
    
    def remove_strategy(self, strategy_id: str) -> bool:
        """
        移除策略实例
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            bool: 移除是否成功
        """
        if strategy_id in self.strategy_instances:
            del self.strategy_instances[strategy_id]
            if strategy_id in self.strategy_status:
                del self.strategy_status[strategy_id]
            print(f"移除策略: {strategy_id}")
            return True
        return False
    
    def get_strategy_status(self, strategy_id: str) -> Optional[str]:
        """
        获取策略状态
        
        Args:
            strategy_id: 策略唯一标识
            
        Returns:
            str: 策略状态
        """
        return self.strategy_status.get(strategy_id)
    
    def execute_strategy(self, strategy_id: str, bar_data: Dict[str, Any]) -> List[TradeSignal]:
        """
        执行策略，生成交易信号
        
        Args:
            strategy_id: 策略唯一标识
            bar_data: K线数据
            
        Returns:
            List[TradeSignal]: 交易信号列表
        """
        if strategy_id in self.strategy_instances and self.strategy_status.get(strategy_id) == "RUNNING":
            strategy = self.strategy_instances[strategy_id]
            try:
                signals = strategy.on_bar(bar_data)
                return signals
            except Exception as e:
                print(f"执行策略 {strategy_id} 失败: {e}")
                return []
        return []