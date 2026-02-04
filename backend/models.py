from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    """用户表"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    strategies = relationship('Strategy', back_populates='user')
    backtests = relationship('Backtest', back_populates='user')
    portfolios = relationship('Portfolio', back_populates='user')

class Strategy(Base):
    """策略表"""
    __tablename__ = 'strategies'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # MAStrategy, RSIStrategy, CustomStrategy
    description = Column(Text)
    params = Column(Text)  # JSON格式存储策略参数
    code = Column(Text)  # 自定义策略的代码
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    user = relationship('User', back_populates='strategies')
    backtests = relationship('Backtest', back_populates='strategy')
    portfolio_strategies = relationship('PortfolioStrategy', back_populates='strategy')

class Backtest(Base):
    """回测表"""
    __tablename__ = 'backtests'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    strategy_id = Column(Integer, ForeignKey('strategies.id'), nullable=False)
    name = Column(String(100), nullable=False)
    symbol = Column(String(20), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    initial_cash = Column(Float, nullable=False)
    status = Column(String(20), default='pending')  # pending, running, completed, failed
    total_return = Column(Float)
    sharpe_ratio = Column(Float)
    max_drawdown = Column(Float)
    win_rate = Column(Float)
    trades_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    user = relationship('User', back_populates='backtests')
    strategy = relationship('Strategy', back_populates='backtests')

class Portfolio(Base):
    """投资组合表"""
    __tablename__ = 'portfolios'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    initial_cash = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    user = relationship('User', back_populates='portfolios')
    portfolio_strategies = relationship('PortfolioStrategy', back_populates='portfolio')

class PortfolioStrategy(Base):
    """投资组合策略关联表"""
    __tablename__ = 'portfolio_strategies'
    
    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey('portfolios.id'), nullable=False)
    strategy_id = Column(Integer, ForeignKey('strategies.id'), nullable=False)
    weight = Column(Float, nullable=False)  # 策略权重
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联关系
    portfolio = relationship('Portfolio', back_populates='portfolio_strategies')
    strategy = relationship('Strategy', back_populates='portfolio_strategies')

class Trade(Base):
    """交易记录表"""
    __tablename__ = 'trades'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    strategy_id = Column(Integer, ForeignKey('strategies.id'), nullable=False)
    symbol = Column(String(20), nullable=False)
    side = Column(String(10), nullable=False)  # buy, sell
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default='executed')  # pending, executed, cancelled
    
    # 关联关系
    user = relationship('User')
    strategy = relationship('Strategy')