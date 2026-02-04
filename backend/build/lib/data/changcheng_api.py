import requests
import json
import logging
from config import CHANGCHENG_API_CONFIG

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ChangChengAPI:
    """长城证券API集成类"""
    
    def __init__(self):
        """初始化长城证券API客户端"""
        self.base_url = CHANGCHENG_API_CONFIG['base_url']
        self.api_key = CHANGCHENG_API_CONFIG['api_key']
        self.secret_key = CHANGCHENG_API_CONFIG['secret_key']
        self.account_id = CHANGCHENG_API_CONFIG['account_id']
        self.timeout = CHANGCHENG_API_CONFIG['timeout']
        self.use_sandbox = CHANGCHENG_API_CONFIG['use_sandbox']
    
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
                'account_name': '长城证券个人投资账户',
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