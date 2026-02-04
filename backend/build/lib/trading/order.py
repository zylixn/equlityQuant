from enum import Enum
from datetime import datetime

class OrderType(Enum):
    """订单类型"""
    MARKET = 'market'  # 市价单
    LIMIT = 'limit'    # 限价单
    STOP = 'stop'      # 止损单
    STOP_LIMIT = 'stop_limit'  # 止损限价单

class OrderSide(Enum):
    """订单方向"""
    BUY = 'buy'  # 买入
    SELL = 'sell'  # 卖出

class Order:
    """订单类"""
    
    def __init__(self, order_type, order_side, quantity, price=None, stop_price=None):
        """初始化订单
        
        Args:
            order_type: 订单类型
            order_side: 订单方向
            quantity: 交易量
            price: 价格（限价单和止损限价单需要）
            stop_price: 止损价格（止损单和止损限价单需要）
        """
        self.order_id = f"order_{datetime.now().timestamp()}"
        self.order_type = order_type
        self.order_side = order_side
        self.quantity = quantity
        self.price = price
        self.stop_price = stop_price
        self.status = 'pending'  # pending, filled, cancelled
        self.filled_quantity = 0
        self.filled_price = 0
        self.created_at = datetime.now()
        self.filled_at = None
    
    def fill(self, quantity, price):
        """成交订单
        
        Args:
            quantity: 成交数量
            price: 成交价格
        """
        self.filled_quantity = quantity
        self.filled_price = price
        self.status = 'filled'
        self.filled_at = datetime.now()
    
    def cancel(self):
        """取消订单"""
        self.status = 'cancelled'
    
    def is_filled(self):
        """检查订单是否已成交
        
        Returns:
            bool: 是否已成交
        """
        return self.status == 'filled'
    
    def is_cancelled(self):
        """检查订单是否已取消
        
        Returns:
            bool: 是否已取消
        """
        return self.status == 'cancelled'
    
    def to_dict(self):
        """将订单转换为字典
        
        Returns:
            dict: 订单字典
        """
        return {
            'order_id': self.order_id,
            'order_type': self.order_type.value,
            'order_side': self.order_side.value,
            'quantity': self.quantity,
            'price': self.price,
            'stop_price': self.stop_price,
            'status': self.status,
            'filled_quantity': self.filled_quantity,
            'filled_price': self.filled_price,
            'created_at': self.created_at,
            'filled_at': self.filled_at
        }