from config import RISK_CONFIG

class RiskManager:
    """风险管理类"""
    
    def __init__(self, max_position_size=None, max_drawdown=None):
        """初始化风险管理
        
        Args:
            max_position_size: 单个持仓最大比例
            max_drawdown: 最大回撤限制
        """
        self.max_position_size = max_position_size or RISK_CONFIG['max_position_size']
        self.max_drawdown = max_drawdown or RISK_CONFIG['max_drawdown']
        self.equity_history = []  # 权益历史记录
    
    def check_risk(self, capital, position, signal):
        """检查风险
        
        Args:
            capital: 当前资金
            position: 当前持仓
            signal: 交易信号
            
        Returns:
            bool: 是否通过风险检查
        """
        # 检查持仓大小
        if not self.check_position_size(capital, position, signal):
            return False
        
        # 检查最大回撤
        if not self.check_max_drawdown():
            return False
        
        return True
    
    def check_position_size(self, capital, position, signal):
        """检查持仓大小
        
        Args:
            capital: 当前资金
            position: 当前持仓
            signal: 交易信号
            
        Returns:
            bool: 是否通过持仓大小检查
        """
        # 计算当前持仓价值
        current_price = 100  # 假设当前价格为100，实际应该传入
        position_value = abs(position) * current_price
        total_capital = capital + position_value
        
        # 计算新持仓价值
        if signal['signal'] == 1:
            # 买入
            new_position = position + signal['quantity']
        elif signal['signal'] == -1:
            # 卖出
            new_position = position - signal['quantity']
        else:
            # 持有
            return True
        
        new_position_value = abs(new_position) * current_price
        position_ratio = new_position_value / total_capital
        
        if position_ratio > self.max_position_size:
            print(f"持仓比例超过限制，当前比例: {position_ratio:.2%}, 最大限制: {self.max_position_size:.2%}")
            return False
        
        return True
    
    def check_max_drawdown(self):
        """检查最大回撤
        
        Returns:
            bool: 是否通过最大回撤检查
        """
        if not self.equity_history:
            return True
        
        # 计算当前回撤
        max_equity = max(self.equity_history)
        current_equity = self.equity_history[-1]
        drawdown = (current_equity - max_equity) / max_equity
        
        if abs(drawdown) > self.max_drawdown:
            print(f"回撤超过限制，当前回撤: {drawdown:.2%}, 最大限制: {self.max_drawdown:.2%}")
            return False
        
        return True
    
    def update_equity(self, equity):
        """更新权益记录
        
        Args:
            equity: 当前权益
        """
        self.equity_history.append(equity)
    
    def get_max_drawdown(self):
        """获取当前最大回撤
        
        Returns:
            float: 最大回撤
        """
        if not self.equity_history:
            return 0
        
        max_equity = max(self.equity_history)
        drawdowns = [(equity - max_equity) / max_equity for equity in self.equity_history]
        max_drawdown = min(drawdowns)
        
        return max_drawdown