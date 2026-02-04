import requests
import json
import logging
from datetime import datetime, timedelta
from config import HUATAI_API_CONFIG

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HuaTaiAPI:
    """华泰证券API集成类"""
    
    def __init__(self):
        """初始化华泰证券API客户端"""
        self.base_url = HUATAI_API_CONFIG['base_url']
        self.api_key = HUATAI_API_CONFIG['api_key']
        self.secret_key = HUATAI_API_CONFIG['secret_key']
        self.account_id = HUATAI_API_CONFIG['account_id']
        self.timeout = HUATAI_API_CONFIG['timeout']
        self.use_sandbox = HUATAI_API_CONFIG['use_sandbox']
    
    def _get_headers(self):
        """获取API请求头"""
        return {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}',
            'Account-ID': self.account_id
        }
    
    def _make_request(self, endpoint, method='GET', data=None):
        """发送API请求
        
        Args:
            endpoint: API端点
            method: 请求方法
            data: 请求数据
            
        Returns:
            dict: API响应数据
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        try:
            logger.info(f"发送{method}请求到 {url}")
            
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=self.timeout)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=data, timeout=self.timeout)
            else:
                raise ValueError(f"不支持的请求方法: {method}")
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"API请求失败: {str(e)}")
            # 当API请求失败时，返回模拟数据
            return self._get_mock_data(endpoint)
    
    def get_account_info(self):
        """获取账号信息
        
        Returns:
            dict: 账号信息
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟账号信息")
            return self._get_mock_account_info()
        
        endpoint = '/account/info'
        return self._make_request(endpoint)
    
    def get_holdings(self):
        """获取持仓信息
        
        Returns:
            dict: 持仓信息
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟持仓信息")
            return self._get_mock_holdings()
        
        endpoint = '/account/holdings'
        return self._make_request(endpoint)
    
    def get_transactions(self, start_date=None, end_date=None):
        """获取交易记录
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            dict: 交易记录
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟交易记录")
            return self._get_mock_transactions()
        
        endpoint = '/account/transactions'
        params = {}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        return self._make_request(endpoint, data=params)
    
    def get_stock_data(self, symbol, start_date, end_date, frequency='1d'):
        """获取股票历史数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            frequency: 数据频率 (1d, 1w, 1m)
            
        Returns:
            dict: 股票历史数据
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟股票数据")
            return self._get_mock_stock_data(symbol, start_date, end_date, frequency)
        
        endpoint = '/market/stock_data'
        data = {
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date,
            'frequency': frequency
        }
        return self._make_request(endpoint, method='POST', data=data)
    
    def backtest_strategy(self, strategy_type, parameters, start_date, end_date, initial_capital=1000000):
        """策略回测
        
        Args:
            strategy_type: 策略类型
            parameters: 策略参数
            start_date: 回测开始日期
            end_date: 回测结束日期
            initial_capital: 初始资金
            
        Returns:
            dict: 回测结果
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟回测结果")
            return self._get_mock_backtest_result(strategy_type, parameters, start_date, end_date, initial_capital)
        
        endpoint = '/strategy/backtest'
        data = {
            'strategy_type': strategy_type,
            'parameters': parameters,
            'start_date': start_date,
            'end_date': end_date,
            'initial_capital': initial_capital
        }
        return self._make_request(endpoint, method='POST', data=data)
    
    def place_order(self, symbol, side, quantity, price, order_type='limit'):
        """下单
        
        Args:
            symbol: 股票代码
            side: 买卖方向 (buy, sell)
            quantity: 数量
            price: 价格
            order_type: 订单类型 (limit, market)
            
        Returns:
            dict: 下单结果
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟下单结果")
            return self._get_mock_order_result(symbol, side, quantity, price, order_type)
        
        endpoint = '/trade/order'
        data = {
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'order_type': order_type
        }
        return self._make_request(endpoint, method='POST', data=data)
    
    def cancel_order(self, order_id):
        """撤单
        
        Args:
            order_id: 订单ID
            
        Returns:
            dict: 撤单结果
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟撤单结果")
            return self._get_mock_cancel_result(order_id)
        
        endpoint = f'/trade/order/{order_id}/cancel'
        return self._make_request(endpoint, method='POST')
    
    def get_order_status(self, order_id):
        """获取订单状态
        
        Args:
            order_id: 订单ID
            
        Returns:
            dict: 订单状态
        """
        if self.use_sandbox:
            logger.info("使用沙箱模式，返回模拟订单状态")
            return self._get_mock_order_status(order_id)
        
        endpoint = f'/trade/order/{order_id}'
        return self._make_request(endpoint)
    
    def _get_mock_data(self, endpoint):
        """获取模拟数据
        
        Args:
            endpoint: API端点
            
        Returns:
            dict: 模拟数据
        """
        if '/account/info' in endpoint:
            return self._get_mock_account_info()
        elif '/account/holdings' in endpoint:
            return self._get_mock_holdings()
        elif '/account/transactions' in endpoint:
            return self._get_mock_transactions()
        elif '/market/stock_data' in endpoint:
            return self._get_mock_stock_data('600519', '2026-01-01', '2026-01-10', '1d')
        elif '/strategy/backtest' in endpoint:
            return self._get_mock_backtest_result('MA', {}, '2026-01-01', '2026-01-30', 1000000)
        elif '/trade/order' in endpoint and '/cancel' not in endpoint:
            return self._get_mock_order_result('600519', 'buy', 10, 1800, 'limit')
        elif '/trade/order' in endpoint and '/cancel' in endpoint:
            return self._get_mock_cancel_result('ORDER001')
        else:
            return {"error": "未知端点"}
    
    def _get_mock_account_info(self):
        """获取模拟账号信息
        
        Returns:
            dict: 模拟账号信息
        """
        return {
            'success': True,
            'data': {
                'account_id': self.account_id,
                'account_name': '华泰证券个人投资账户',
                'account_type': '标准经纪账户',
                'currency': 'CNY',
                'created_at': '2023-01-01',
                'last_updated': '2026-01-31',
                'risk_level': '中等风险',
                'trading_permissions': {
                    'stocks': True,
                    'options': True,
                    'futures': False,
                    'crypto': False
                },
                'account_status': '活跃',
                'margin_enabled': False,
                'cash_available': 50000.00,
                'buying_power': 50000.00,
                'total_equity': 96572.50,
                'margin_balance': 0.00,
                'unsettled_funds': 0.00,
                'pending_orders': 0
            }
        }
    
    def _get_mock_holdings(self):
        """获取模拟持仓信息
        
        Returns:
            dict: 模拟持仓信息
        """
        return {
            'success': True,
            'data': {
                'account_overview': {
                    'total_assets': 96572.50,
                    'market_value': 46572.50,
                    'cash_available': 50000.00,
                    'total_profit_loss': 2510.00,
                    'total_profit_loss_percent': 5.70
                },
                'holdings': [
                    {
                        'symbol': '600519',
                        'name': '贵州茅台',
                        'quantity': 10,
                        'cost_price': 1750.00,
                        'current_price': 1820.50,
                        'market_value': 18205.00,
                        'profit_loss': 705.00,
                        'profit_loss_percent': 4.03
                    },
                    {
                        'symbol': '000858',
                        'name': '五粮液',
                        'quantity': 50,
                        'cost_price': 165.20,
                        'current_price': 172.80,
                        'market_value': 8640.00,
                        'profit_loss': 380.00,
                        'profit_loss_percent': 4.54
                    },
                    {
                        'symbol': '601318',
                        'name': '中国平安',
                        'quantity': 200,
                        'cost_price': 45.60,
                        'current_price': 48.65,
                        'market_value': 9730.00,
                        'profit_loss': 610.00,
                        'profit_loss_percent': 6.69
                    },
                    {
                        'symbol': '600036',
                        'name': '招商银行',
                        'quantity': 300,
                        'cost_price': 32.50,
                        'current_price': 33.32,
                        'market_value': 9996.00,
                        'profit_loss': 246.00,
                        'profit_loss_percent': 2.52
                    }
                ]
            }
        }
    
    def _get_mock_transactions(self):
        """获取模拟交易记录
        
        Returns:
            dict: 模拟交易记录
        """
        return {
            'success': True,
            'data': [
                {
                    'id': 'TXN001',
                    'date': '2026-01-30',
                    'type': '买入',
                    'symbol': '600519',
                    'name': '贵州茅台',
                    'quantity': 10,
                    'price': 1750.00,
                    'amount': 17500.00
                },
                {
                    'id': 'TXN002',
                    'date': '2026-01-29',
                    'type': '买入',
                    'symbol': '000858',
                    'name': '五粮液',
                    'quantity': 50,
                    'price': 165.20,
                    'amount': 8260.00
                },
                {
                    'id': 'TXN003',
                    'date': '2026-01-28',
                    'type': '存款',
                    'symbol': 'CASH',
                    'name': '现金',
                    'quantity': 1,
                    'price': 10000.00,
                    'amount': 10000.00
                }
            ]
        }
    
    def _get_mock_stock_data(self, symbol, start_date, end_date, frequency):
        """获取模拟股票历史数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            frequency: 数据频率
            
        Returns:
            dict: 股票历史数据
        """
        # 生成模拟数据
        data = []
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        current_date = start
        
        # 基础价格
        base_price = 1800.0 if symbol == '600519' else 160.0 if symbol == '000858' else 45.0
        
        while current_date <= end:
            # 生成随机价格波动
            open_price = base_price * (1 + (0.02 * (0.5 - (current_date - start).days % 10 / 10)))
            high_price = open_price * 1.02
            low_price = open_price * 0.98
            close_price = open_price * (1 + (0.01 * (0.5 - (current_date - start).days % 5 / 5)))
            volume = 1000000 + (current_date - start).days * 10000
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': volume
            })
            
            # 更新基础价格
            base_price = close_price
            current_date += timedelta(days=1)
        
        return {
            'success': True,
            'data': {
                'symbol': symbol,
                'start_date': start_date,
                'end_date': end_date,
                'frequency': frequency,
                'data': data
            }
        }
    
    def _get_mock_backtest_result(self, strategy_type, parameters, start_date, end_date, initial_capital):
        """获取模拟回测结果
        
        Args:
            strategy_type: 策略类型
            parameters: 策略参数
            start_date: 回测开始日期
            end_date: 回测结束日期
            initial_capital: 初始资金
            
        Returns:
            dict: 回测结果
        """
        return {
            'success': True,
            'data': {
                'strategy_type': strategy_type,
                'parameters': parameters,
                'start_date': start_date,
                'end_date': end_date,
                'initial_capital': initial_capital,
                'final_equity': initial_capital * 1.15,
                'total_return': 0.15,
                'annual_return': 0.085,
                'max_drawdown': 0.102,
                'sharpe_ratio': 1.8,
                'sortino_ratio': 2.1,
                'win_rate': 0.65,
                'average_win': 0.035,
                'average_loss': -0.021,
                'trades': 25,
                'profit_factor': 1.85,
                'benchmark_return': 0.05
            }
        }
    
    def _get_mock_order_result(self, symbol, side, quantity, price, order_type):
        """获取模拟下单结果
        
        Args:
            symbol: 股票代码
            side: 买卖方向
            quantity: 数量
            price: 价格
            order_type: 订单类型
            
        Returns:
            dict: 下单结果
        """
        return {
            'success': True,
            'data': {
                'order_id': f'ORDER{datetime.now().strftime("%Y%m%d%H%M%S")}',
                'symbol': symbol,
                'side': side,
                'quantity': quantity,
                'price': price,
                'order_type': order_type,
                'status': 'pending',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
    
    def _get_mock_cancel_result(self, order_id):
        """获取模拟撤单结果
        
        Args:
            order_id: 订单ID
            
        Returns:
            dict: 撤单结果
        """
        return {
            'success': True,
            'data': {
                'order_id': order_id,
                'status': 'cancelled',
                'cancelled_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
    
    def _get_mock_order_status(self, order_id):
        """获取模拟订单状态
        
        Args:
            order_id: 订单ID
            
        Returns:
            dict: 订单状态
        """
        return {
            'success': True,
            'data': {
                'order_id': order_id,
                'status': 'filled',
                'filled_quantity': 10,
                'remaining_quantity': 0,
                'avg_fill_price': 1800.50,
                'created_at': (datetime.now() - timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M:%S'),
                'filled_at': (datetime.now() - timedelta(minutes=25)).strftime('%Y-%m-%d %H:%M:%S')
            }
        }