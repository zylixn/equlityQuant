from .order import Order, OrderType, OrderSide

class Broker:
    """券商类，负责执行交易"""
    
    def __init__(self, initial_capital, commission, slippage):
        """初始化券商
        
        Args:
            initial_capital: 初始资金
            commission: 佣金费率
            slippage: 滑点
        """
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.position = 0  # 当前持仓
        self.orders = []  # 订单记录
        self.trades = []  # 交易记录
    
    def reset(self):
        """重置券商状态"""
        self.capital = self.initial_capital
        self.position = 0
        self.orders = []
        self.trades = []
    
    def buy(self, price, quantity):
        """买入股票
        
        Args:
            price: 买入价格
            quantity: 买入数量
        """
        # 计算实际价格（考虑滑点）
        actual_price = price * (1 + self.slippage)
        
        # 计算交易成本
        cost = actual_price * quantity
        commission = cost * self.commission
        total_cost = cost + commission
        
        # 检查资金是否足够
        if total_cost > self.capital:
            print(f"资金不足，无法买入 {quantity} 股，需要 {total_cost}，可用资金 {self.capital}")
            return False
        
        # 执行交易
        self.capital -= total_cost
        self.position += quantity
        
        # 记录交易
        trade = {
            'type': 'buy',
            'price': actual_price,
            'quantity': quantity,
            'cost': total_cost,
            'commission': commission,
            'timestamp': self.get_current_timestamp()
        }
        self.trades.append(trade)
        
        return True
    
    def sell(self, price, quantity):
        """卖出股票
        
        Args:
            price: 卖出价格
            quantity: 卖出数量
        """
        # 检查持仓是否足够
        if quantity > self.position:
            print(f"持仓不足，无法卖出 {quantity} 股，当前持仓 {self.position}")
            return False
        
        # 计算实际价格（考虑滑点）
        actual_price = price * (1 - self.slippage)
        
        # 计算交易收入
        revenue = actual_price * quantity
        commission = revenue * self.commission
        total_revenue = revenue - commission
        
        # 执行交易
        self.capital += total_revenue
        self.position -= quantity
        
        # 记录交易
        trade = {
            'type': 'sell',
            'price': actual_price,
            'quantity': quantity,
            'revenue': total_revenue,
            'commission': commission,
            'timestamp': self.get_current_timestamp()
        }
        self.trades.append(trade)
        
        return True
    
    def get_position(self):
        """获取当前持仓
        
        Returns:
            int: 当前持仓
        """
        return self.position
    
    def get_capital(self):
        """获取当前资金
        
        Returns:
            float: 当前资金
        """
        return self.capital
    
    def get_total_equity(self, current_price):
        """获取总权益
        
        Args:
            current_price: 当前股票价格
            
        Returns:
            float: 总权益
        """
        return self.capital + self.position * current_price
    
    def get_trades(self):
        """获取交易记录
        
        Returns:
            list: 交易记录
        """
        return self.trades
    
    def get_current_timestamp(self):
        """获取当前时间戳
        
        Returns:
            str: 当前时间戳
        """
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')