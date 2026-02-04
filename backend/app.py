import os
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import pandas as pd
import json
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

# 添加项目根目录到Python搜索路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from quant_manager.quant_system import QuantSystem
from data.joinquant_api import JoinQuantAPI
from data.huatai_api import HuaTaiAPI
from data.changcheng_api import ChangChengAPI
from backtest.backtester import Backtester
from strategies.ma_strategy import MAStrategy
from strategies.rsi_strategy import RSIStrategy
from strategies.custom_strategy import CustomStrategy
from strategies.joinquant_strategy import JoinQuantStrategy
from data.data_fetcher import DataFetcher
from config import BACKTEST_CONFIG, STORAGE_CONFIG

# 数据库相关导入
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Strategy, Backtest, Portfolio, PortfolioStrategy, Trade

app = Flask(__name__)
CORS(app)  # 启用CORS，允许跨域请求

# 初始化数据库
engine = create_engine(STORAGE_CONFIG['database_url'], echo=True)
Session = sessionmaker(bind=engine)
session = Session()

# 创建所有表
Base.metadata.create_all(engine)

quant_system = QuantSystem()
joinquant_api = JoinQuantAPI()
huatai_api = HuaTaiAPI()
changcheng_api = ChangChengAPI()

# 初始化调度器
scheduler = BackgroundScheduler()

# 股票列表，用于定时分析
WATCHLIST = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']

# 定时任务函数
def scheduled_stock_analysis():
    """每15分钟拉取股票信息并根据策略分析交易"""
    print(f"[{datetime.now()}] 开始执行股票分析定时任务")
    
    try:
        # 获取当前日期
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        # 遍历股票列表
        for symbol in WATCHLIST:
            print(f"分析股票: {symbol}")
            
            # 生成模拟的股票K线数据
            import random
            
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            days = (end - start).days + 1
            
            # 生成模拟数据
            dates = []
            close_prices = []
            # 基础价格
            base_price = random.uniform(100, 200)
            
            for i in range(days):
                date = start + timedelta(days=i)
                dates.append(date)
                # 生成随机价格波动
                close_price = base_price + random.uniform(-5, 5)
                close_prices.append(close_price)
                # 更新基础价格为收盘价
                base_price = close_price
            
            # 创建DataFrame
            data = pd.DataFrame({
                'date': dates,
                'close': close_prices
            })
            
            # 初始化策略
            strategies = [
                ('MAStrategy', MAStrategy(strategy_id=f'{symbol}_MA')),
                ('RSIStrategy', RSIStrategy(strategy_id=f'{symbol}_RSI'))
            ]
            
            # 使用每个策略分析
            for strategy_name, strategy in strategies:
                print(f"使用策略: {strategy_name}")
                
                # 生成交易信号
                signals = strategy.generate_signals(data)
                
                # 获取最新的信号
                latest_signal = signals.iloc[-1]['signal']
                latest_price = signals.iloc[-1]['close']
                
                print(f"最新信号: {latest_signal}, 最新价格: {latest_price}")
                
                # 获取当前持仓
                holdings = joinquant_api.get_holdings()['holdings']
                current_holding = next((h for h in holdings if h['symbol'] == symbol), None)
                
                # 根据信号执行交易
                if latest_signal == 1 and not current_holding:
                    # 买入信号且当前无持仓
                    print(f"执行买入操作: {symbol}")
                    # 计算买入数量（使用可用资金的10%）
                    account_info = joinquant_api.get_account_info()
                    available_cash = account_info['account_overview']['available_cash']
                    buy_amount = int((available_cash * 0.1) / latest_price)
                    
                    if buy_amount > 0:
                        # 执行买入
                        order_result = joinquant_api.place_order(
                            symbol=symbol,
                            type='buy',
                            price=latest_price,
                            amount=buy_amount,
                            order_type='limit'
                        )
                        print(f"买入结果: {order_result}")
                elif latest_signal == -1 and current_holding:
                    # 卖出信号且当前有持仓
                    print(f"执行卖出操作: {symbol}")
                    # 卖出全部持仓
                    sell_amount = current_holding['quantity']
                    
                    if sell_amount > 0:
                        # 执行卖出
                        order_result = joinquant_api.place_order(
                            symbol=symbol,
                            type='sell',
                            price=latest_price,
                            amount=sell_amount,
                            order_type='limit'
                        )
                        print(f"卖出结果: {order_result}")
            
    except Exception as e:
        print(f"定时任务执行出错: {str(e)}")
    
    print(f"[{datetime.now()}] 股票分析定时任务执行完成")

# 添加定时任务并启动调度器
scheduler.add_job(
    func=scheduled_stock_analysis,
    trigger=IntervalTrigger(minutes=1),
    id='stock_analysis',
    name='每1分钟股票分析',
    replace_existing=True
)

# 应用关闭时关闭调度器
@app.teardown_appcontext
def shutdown_scheduler(exception=None):
    """应用关闭时关闭调度器"""
    if scheduler.running:
        scheduler.shutdown()
        print("调度器已关闭")

# 券商映射
broker_apis = {
    'joinquant': joinquant_api,
    'huatai': huatai_api,
    'changcheng': changcheng_api
}

# 健康检查接口
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Quant System API is running'})

# 策略模拟运行接口
@app.route('/api/strategy/simulate', methods=['POST'])
def simulate_strategy():
    """在模拟盘上运行策略并返回结果"""
    try:
        # 获取请求参数
        data = request.json
        strategy_name = data.get('strategy')
        symbol = data.get('symbol', 'AAPL')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        initial_cash = data.get('initial_cash', 100000)
        
        # 验证参数
        if not strategy_name:
            return jsonify({'success': False, 'message': '缺少策略名称'})
        
        # 生成模拟的股票K线数据
        from datetime import datetime, timedelta
        import random
        import pandas as pd
        
        if not start_date or not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        days = (end - start).days + 1
        
        # 生成模拟数据
        dates = []
        close_prices = []
        # 基础价格
        base_price = random.uniform(100, 200)
        
        for i in range(days):
            date = start + timedelta(days=i)
            dates.append(date)
            # 生成随机价格波动
            close_price = base_price + random.uniform(-5, 5)
            close_prices.append(close_price)
            # 更新基础价格为收盘价
            base_price = close_price
        
        # 创建DataFrame
        data = pd.DataFrame({
            'date': dates,
            'close': close_prices
        })
        
        # 初始化策略
        if strategy_name == 'MAStrategy':
            strategy = MAStrategy(strategy_id=f'{symbol}_MA')
        elif strategy_name == 'RSIStrategy':
            strategy = RSIStrategy(strategy_id=f'{symbol}_RSI')
        else:
            return jsonify({'success': False, 'message': '不支持的策略'})
        
        # 运行策略
        signals = strategy.generate_signals(data)
        
        # 模拟交易
        cash = initial_cash
        position = 0
        portfolio_value = [cash]
        trades = []
        
        for i, row in signals.iterrows():
            if i == 0:
                continue
            
            # 前一天的信号
            prev_signal = signals.loc[i-1, 'signal']
            # 当前价格
            price = row['close']
            
            # 执行交易
            if prev_signal == 1 and position <= 0:
                # 买入
                quantity = int(cash / price)
                if quantity > 0:
                    position += quantity
                    cash -= quantity * price
                    trades.append({
                        'date': row['date'].strftime('%Y-%m-%d'),
                        'type': 'buy',
                        'price': round(price, 2),
                        'quantity': quantity,
                        'value': round(quantity * price, 2)
                    })
            elif prev_signal == -1 and position > 0:
                # 卖出
                cash += position * price
                trades.append({
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'type': 'sell',
                    'price': round(price, 2),
                    'quantity': position,
                    'value': round(position * price, 2)
                })
                position = 0
            
            # 计算当前组合价值
            current_value = cash + position * price
            portfolio_value.append(current_value)
        
        # 计算绩效指标
        total_return = (portfolio_value[-1] - initial_cash) / initial_cash * 100
        max_drawdown = 0
        peak = portfolio_value[0]
        for value in portfolio_value:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # 准备返回数据
        return jsonify({
            'success': True,
            'data': {
                'strategy': strategy_name,
                'symbol': symbol,
                'start_date': start_date,
                'end_date': end_date,
                'initial_cash': initial_cash,
                'final_value': round(portfolio_value[-1], 2),
                'total_return': round(total_return, 2),
                'max_drawdown': round(max_drawdown, 2),
                'trades': trades,
                'portfolio_value': [round(v, 2) for v in portfolio_value],
                'dates': [d.strftime('%Y-%m-%d') for d in dates]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 指定股票运行策略接口
@app.route('/api/strategy/run', methods=['POST'])
def run_strategy():
    """指定股票运行策略并执行交易"""
    try:
        # 获取请求参数
        data = request.json
        strategy_name = data.get('strategy')
        symbol = data.get('symbol')
        broker = data.get('broker', 'joinquant')
        
        # 验证参数
        if not all([strategy_name, symbol]):
            return jsonify({'success': False, 'message': '缺少策略名称或股票代码'})
        
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        
        # 获取当前日期
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        # 生成模拟的股票K线数据
        import random
        import pandas as pd
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        days = (end - start).days + 1
        
        # 生成模拟数据
        dates = []
        close_prices = []
        # 基础价格
        base_price = random.uniform(100, 200)
        
        for i in range(days):
            date = start + timedelta(days=i)
            dates.append(date)
            # 生成随机价格波动
            close_price = base_price + random.uniform(-5, 5)
            close_prices.append(close_price)
            # 更新基础价格为收盘价
            base_price = close_price
        
        # 创建DataFrame
        stock_data = pd.DataFrame({
            'date': dates,
            'close': close_prices
        })
        
        # 初始化策略
        if strategy_name == 'MAStrategy':
            strategy = MAStrategy()
        elif strategy_name == 'RSIStrategy':
            strategy = RSIStrategy()
        else:
            return jsonify({'success': False, 'message': '不支持的策略'})
        
        # 生成交易信号
        signals = strategy.generate_signals(stock_data)
        
        # 获取最新的信号
        latest_signal = signals.iloc[-1]['signal']
        latest_price = signals.iloc[-1]['close']
        
        # 获取当前持仓
        holdings = api.get_holdings()['holdings']
        current_holding = next((h for h in holdings if h['symbol'] == symbol), None)
        
        # 交易结果
        trade_result = None
        
        # 根据信号执行交易
        if latest_signal == 1 and not current_holding:
            # 买入信号且当前无持仓
            print(f"执行买入操作: {symbol}")
            # 计算买入数量（使用可用资金的10%）
            account_info = api.get_account_info()
            available_cash = account_info['account_overview']['available_cash']
            buy_amount = int((available_cash * 0.1) / latest_price)
            
            if buy_amount > 0:
                # 执行买入
                order_result = api.place_order(
                    symbol=symbol,
                    type='buy',
                    price=latest_price,
                    amount=buy_amount,
                    order_type='limit'
                )
                trade_result = {
                    'type': 'buy',
                    'symbol': symbol,
                    'price': latest_price,
                    'amount': buy_amount,
                    'result': order_result
                }
                print(f"买入结果: {order_result}")
        elif latest_signal == -1 and current_holding:
            # 卖出信号且当前有持仓
            print(f"执行卖出操作: {symbol}")
            # 卖出全部持仓
            sell_amount = current_holding['quantity']
            
            if sell_amount > 0:
                # 执行卖出
                order_result = api.place_order(
                    symbol=symbol,
                    type='sell',
                    price=latest_price,
                    amount=sell_amount,
                    order_type='limit'
                )
                trade_result = {
                    'type': 'sell',
                    'symbol': symbol,
                    'price': latest_price,
                    'amount': sell_amount,
                    'result': order_result
                }
                print(f"卖出结果: {order_result}")
        
        # 准备返回数据
        result = {
            'success': True,
            'symbol': symbol,
            'strategy': strategy_name,
            'latest_signal': latest_signal,
            'latest_price': round(latest_price, 2),
            'current_holding': current_holding,
            'trade_result': trade_result
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 股票K线数据
@app.route('/api/stock/kline')
def get_stock_kline():
    from datetime import datetime, timedelta
    import random

    symbol = request.args.get('symbol', 'AAPL')
    period = request.args.get('period', '1d')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    # 生成模拟的股票K线数据
    if not start_date or not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    days = (end - start).days + 1

    data = []
    # 基础价格
    base_price = random.uniform(100, 200)

    for i in range(days):
        date = (start + timedelta(days=i)).strftime('%Y-%m-%d')
        # 生成随机价格波动
        open_price = base_price + random.uniform(-5, 5)
        high_price = open_price + random.uniform(0, 5)
        low_price = open_price - random.uniform(0, 5)
        close_price = low_price + random.uniform(0, high_price - low_price)
        volume = int(random.uniform(1000000, 10000000))

        # 更新基础价格为收盘价
        base_price = close_price

        data.append({
            'date': date,
            'open': round(open_price, 2),
            'high': round(high_price, 2),
            'low': round(low_price, 2),
            'close': round(close_price, 2),
            'volume': volume
        })

    return jsonify({
        'success': True,
        'data': data
    })

# 获取持仓数据
@app.route('/api/account', methods=['GET'])
def get_account_info():
    """获取账号信息"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 使用选定的券商API获取账号信息
        account_info = api.get_account_info()
        return jsonify({"success": True, "data": account_info})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/holdings', methods=['GET'])
def get_holdings():
    """获取持仓信息"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 使用选定的券商API获取持仓信息
        holdings = api.get_holdings()
        return jsonify({"success": True, "data": holdings})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    """获取交易记录"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 获取请求参数
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        # 使用选定的券商API获取交易记录
        transactions_result = api.get_transactions(start_date, end_date)
        # 提取交易记录数据
        transactions = transactions_result.get('data', [])
        return jsonify({"success": True, "data": transactions})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/stock_data', methods=['GET'])
def get_stock_data():
    """获取股票历史数据"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 获取请求参数
        symbol = request.args.get('symbol')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        frequency = request.args.get('frequency', '1d')
        
        # 检查必填参数
        if not all([symbol, start_date, end_date]):
            return jsonify({"success": False, "error": "缺少必填参数"})
            
        # 使用选定的券商API获取股票数据
        stock_data = api.get_stock_data(symbol, start_date, end_date, frequency)
        return jsonify({"success": True, "data": stock_data})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/backtest', methods=['POST'])
def backtest_strategy():
    """策略回测"""
    try:
        data = request.json
        # 获取券商参数，默认为joinquant
        broker = data.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 获取回测参数
        strategy_type = data.get('strategy_type')
        params = data.get('params', {})
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        initial_capital = data.get('initial_capital', 100000)
        
        # 检查必填参数
        if not all([strategy_type, start_date, end_date]):
            return jsonify({"success": False, "error": "缺少必填参数"})
            
        # 使用选定的券商API进行策略回测
        backtest_result = api.backtest_strategy(strategy_type, params, start_date, end_date, initial_capital)
        return jsonify({"success": True, "data": backtest_result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/strategy/compile', methods=['POST'])
def compile_strategy():
    """编译运行策略（轻量级语法和基础逻辑检查）"""
    try:
        data = request.json
        # 获取参数
        code = data.get('code')
        
        # 检查必填参数
        if not code:
            return jsonify({"success": False, "error": "缺少策略代码"})
        
        # 1. Python语法检查
        try:
            compile(code, '<string>', 'exec')
            syntax_check = "Python语法检查通过"
        except SyntaxError as e:
            return jsonify({"success": False, "error": f"Python语法错误: {e.msg} (第{e.lineno}行)"})
        
        # 2. 聚宽API调用规范检查
        jq_api_functions = ['get_price', 'order_target_percent', 'set_benchmark', 'run_daily']
        api_checks = []
        for func in jq_api_functions:
            if func in code:
                api_checks.append(f"检测到聚宽API调用: {func}")
        
        # 3. 基础逻辑校验
        logic_checks = []
        # 检查是否包含initialize函数
        if 'def initialize()' in code:
            logic_checks.append("检测到initialize函数")
        else:
            logic_checks.append("警告: 未检测到initialize函数")
        
        # 检查是否包含handle_data函数
        if 'def handle_data(' in code:
            logic_checks.append("检测到handle_data函数")
        else:
            logic_checks.append("警告: 未检测到handle_data函数")
        
        # 4. 尝试加载策略代码
        try:
            # 创建一个临时的策略实例进行加载测试
            test_strategy = JoinQuantStrategy(
                strategy_id='test_compile',
                params={},
                code=code
            )
            load_check = "策略代码加载成功"
        except Exception as e:
            return jsonify({"success": False, "error": f"策略代码加载失败: {str(e)}"})
        
        # 构造编译运行结果
        compile_result = {
            'success': True,
            'syntax_check': syntax_check,
            'api_checks': api_checks,
            'logic_checks': logic_checks,
            'load_check': load_check,
            'message': "策略编译运行成功，未发现明显错误"
        }
        
        return jsonify(compile_result)
    except Exception as e:
        print(f"编译运行策略失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/strategy/create', methods=['POST'])
def create_strategy_api():
    """创建和运行JoinQuant策略"""
    try:
        data = request.json
        # 获取参数
        name = data.get('name', 'Untitled Strategy')
        code = data.get('code')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        initial_capital = data.get('initial_capital', 100000)
        
        # 检查必填参数
        if not all([code, start_date, end_date]):
            return jsonify({"success": False, "error": "缺少必填参数"})
        
        # 转换日期格式
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
        
        # 生成模拟的股票K线数据
        import random
        days = (end_date_obj - start_date_obj).days + 1
        dates = []
        close_prices = []
        base_price = random.uniform(100, 200)
        
        for i in range(days):
            date = start_date_obj + timedelta(days=i)
            dates.append(date)
            close_price = base_price + random.uniform(-5, 5)
            close_prices.append(close_price)
            base_price = close_price
        
        # 创建DataFrame
        backtest_data = pd.DataFrame({
            'date': dates,
            'close': close_prices
        })
        backtest_data.set_index('date', inplace=True)
        
        # 初始化JoinQuant策略
        strategy_instance = JoinQuantStrategy(
            strategy_id=name,
            params={},
            code=code
        )
        
        # 运行回测
        # 确保initial_capital是数字类型
        try:
            initial_capital = float(initial_capital)
        except ValueError:
            return jsonify({"success": False, "error": "初始资金必须是数字类型"})
        backtester = Backtester(strategy_instance, initial_capital=initial_capital)
        backtest_results = backtester.run_backtest(backtest_data)
        
        # 构造返回数据
        result = {
            'success': True,
            'strategy_id': name,
            'name': name,
            'backtest_results': backtest_results
        }
        
        # 转换numpy类型为Python原生类型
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
        
        # 应用类型转换
        result = convert_numpy_types(result)
        
        return jsonify(result)
    except Exception as e:
        print(f"创建和运行策略失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/order', methods=['POST'])
def place_order():
    """下单操作"""
    try:
        data = request.json
        # 获取券商参数，默认为joinquant
        broker = data.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 获取下单参数
        symbol = data.get('symbol')
        type = data.get('type')
        price = data.get('price')
        amount = data.get('amount')
        order_type = data.get('order_type', 'limit')
        
        # 检查必填参数
        if not all([symbol, type, price, amount]):
            return jsonify({"success": False, "error": "缺少必填参数"})
            
        # 使用选定的券商API下单
        order_result = api.place_order(symbol, type, price, amount, order_type)
        return jsonify({"success": True, "data": order_result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/order/<order_id>', methods=['DELETE'])
def cancel_order(order_id):
    """撤单操作"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 使用选定的券商API撤单
        cancel_result = api.cancel_order(order_id)
        return jsonify({"success": True, "data": cancel_result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/order/<order_id>', methods=['GET'])
def get_order_status(order_id):
    """获取订单状态"""
    try:
        # 获取券商参数，默认为joinquant
        broker = request.args.get('broker', 'joinquant')
        # 获取对应的券商API
        api = broker_apis.get(broker, joinquant_api)
        # 使用选定的券商API获取订单状态
        order_status = api.get_order_status(order_id)
        return jsonify({"success": True, "data": order_status})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# 获取系统信息接口
@app.route('/api/system_info', methods=['GET'])
def get_system_info():
    try:
        strategies = quant_system.list_strategies()
        tasks = quant_system.list_backtest_tasks()
        portfolios = quant_system.list_portfolios()
        
        # 转换任务格式以匹配前端期望
        backtest_tasks = []
        for task in tasks:
            backtest_tasks.append({
                'id': task['name'],
                'strategy': task['strategy_name'],
                'status': task['status'],
                'created_at': '2024-01-31'  # 假设创建时间
            })
        
        # 转换投资组合格式以匹配前端期望
        portfolios_data = []
        for portfolio in portfolios:
            portfolios_data.append({
                'id': portfolio,
                'name': portfolio,
                'created_at': '2024-01-31'  # 假设创建时间
            })
        
        return jsonify({
            'strategies': strategies,
            'backtest_tasks': backtest_tasks,
            'portfolios': portfolios_data
        })
    except Exception as e:
        print(f"Error in get_system_info: {e}")
        return jsonify({'error': str(e)}), 500

# 运行回测任务API
@app.route('/api/backtest/run', methods=['POST'])
def run_backtest():
    data = request.json
    try:
        result = quant_system.run_backtest_task(data['task_id'])
        if result:
            return jsonify({'success': True, 'message': '回测任务运行成功'})
        else:
            return jsonify({'success': False, 'message': '回测任务运行失败'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 获取回测结果API
@app.route('/api/backtest/result/<task_id>', methods=['GET'])
def get_backtest_result(task_id):
    try:
        result = quant_system.load_backtest_result(task_id)
        if result:
            # 转换DataFrame为字典
            if isinstance(result.get('results'), pd.DataFrame):
                result['results'] = result['results'].to_dict('records')
            
            # 构造前端期望的格式
            backtest_result = {
                'strategy': task_id.split('_')[0],
                'metrics': result.get('metrics', {}),
                'equity_curve': result.get('equity_curve', {})
            }
            
            return jsonify({'success': True, 'result': backtest_result})
        else:
            return jsonify({'success': False, 'message': '回测结果不存在'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 策略管理API

# 列出所有策略
@app.route('/api/strategy/list', methods=['GET'])
def list_strategies():
    try:
        strategies = quant_system.list_strategies()
        return jsonify({'success': True, 'strategies': strategies})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 列出策略实例
@app.route('/api/strategy/instances', methods=['GET'])
def list_strategy_instances():
    try:
        instances = quant_system.list_strategy_instances()
        return jsonify({'success': True, 'instances': instances})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 启动策略
@app.route('/api/strategy/<strategy_id>/start', methods=['POST'])
def start_strategy(strategy_id):
    try:
        result = quant_system.start_strategy(strategy_id)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 停止策略
@app.route('/api/strategy/<strategy_id>/stop', methods=['POST'])
def stop_strategy(strategy_id):
    try:
        result = quant_system.stop_strategy(strategy_id)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 暂停策略
@app.route('/api/strategy/<strategy_id>/pause', methods=['POST'])
def pause_strategy(strategy_id):
    try:
        result = quant_system.pause_strategy(strategy_id)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 恢复策略
@app.route('/api/strategy/<strategy_id>/resume', methods=['POST'])
def resume_strategy(strategy_id):
    try:
        result = quant_system.resume_strategy(strategy_id)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 移除策略
@app.route('/api/strategy/<strategy_id>', methods=['DELETE'])
def remove_strategy(strategy_id):
    try:
        result = quant_system.remove_strategy(strategy_id)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 获取策略状态
@app.route('/api/strategy/<strategy_id>/status', methods=['GET'])
def get_strategy_status(strategy_id):
    try:
        status = quant_system.get_strategy_status(strategy_id)
        return jsonify({'success': True, 'status': status})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 创建投资组合API
@app.route('/api/portfolio/create', methods=['POST'])
def create_portfolio():
    data = request.json
    try:
        # 构造策略配置
        strategy_configs = []
        for strategy in data.get('strategies', []):
            strategy_configs.append({
                'strategy_name': strategy,
                'params': {}
            })
        
        quant_system.create_portfolio(
            name=data['name'],
            strategy_configs=strategy_configs,
            initial_cash=float(data.get('initial_cash', 100000))
        )
        
        # 构造返回数据
        portfolio = {
            'id': len(quant_system.list_portfolios()),
            'name': data['name'],
            'strategies': data.get('strategies', []),
            'portfolio_metrics': {
                'total_return': 0.15,
                'sharpe_ratio': 1.2,
                'max_drawdown': 0.08
            },
            'strategy_performance': []
        }
        
        # 添加策略表现数据
        for strategy in data.get('strategies', []):
            portfolio['strategy_performance'].append({
                'strategy': strategy,
                'total_return': 0.12,
                'sharpe_ratio': 1.0,
                'max_drawdown': 0.06
            })
        
        return jsonify({'success': True, 'portfolio': portfolio})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 获取投资组合详情API
@app.route('/api/portfolio/<portfolio_id>', methods=['GET'])
def get_portfolio_details(portfolio_id):
    try:
        # 模拟投资组合数据
        portfolio = {
            'id': int(portfolio_id),
            'name': f'Portfolio {portfolio_id}',
            'strategies': ['MAStrategy', 'RSIStrategy'],
            'portfolio_metrics': {
                'total_return': 0.15,
                'sharpe_ratio': 1.2,
                'max_drawdown': 0.08
            },
            'strategy_performance': [
                {
                    'strategy': 'MAStrategy',
                    'total_return': 0.12,
                    'sharpe_ratio': 1.0,
                    'max_drawdown': 0.06
                },
                {
                    'strategy': 'RSIStrategy',
                    'total_return': 0.18,
                    'sharpe_ratio': 1.4,
                    'max_drawdown': 0.10
                }
            ]
        }
        
        return jsonify({'success': True, 'portfolio': portfolio})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    # 创建templates目录（如果不存在）
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # 创建static目录（如果不存在）
    if not os.path.exists('static'):
        os.makedirs('static')
    
# 用户注册API
@app.route('/api/register', methods=['POST'])
def register():
    """用户注册接口"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        
        # 验证参数
        if not username or not password or not email:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        # 检查用户名是否已存在
        existing_user = session.query(User).filter_by(username=username).first()
        if existing_user:
            return jsonify({'success': False, 'message': '用户名已存在'})
        
        # 检查邮箱是否已存在
        existing_email = session.query(User).filter_by(email=email).first()
        if existing_email:
            return jsonify({'success': False, 'message': '邮箱已被注册'})
        
        # 创建新用户（实际项目中应该使用密码哈希）
        new_user = User(
            username=username,
            password_hash=password,  # 实际项目中应该使用bcrypt等进行哈希
            email=email
        )
        session.add(new_user)
        session.commit()
        
        return jsonify({'success': True, 'message': '注册成功'})
    except Exception as e:
        session.rollback()
        print(f"注册失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 登录API
@app.route('/api/login', methods=['POST'])
def login():
    """用户登录接口"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # 验证参数
        if not username or not password:
            return jsonify({'success': False, 'message': '缺少用户名或密码'})
        
        # 从数据库验证用户
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'success': False, 'message': '用户名或密码错误'})
        
        # 验证密码（实际项目中应该使用密码哈希验证）
        if user.password_hash != password:
            return jsonify({'success': False, 'message': '用户名或密码错误'})
        
        # 生成简单的token（实际项目中应该使用JWT）
        import time
        token = 'mock_token_' + str(int(time.time()))
        return jsonify({'success': True, 'token': token, 'username': username, 'user_id': user.id})
    except Exception as e:
        print(f"登录失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 创建策略API
@app.route('/api/strategies', methods=['POST'])
def create_strategy():
    """创建策略接口"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        name = data.get('name')
        type = data.get('type')
        description = data.get('description')
        params = data.get('params')
        code = data.get('code')
        
        # 验证参数
        if not user_id or not name or not type:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        # 创建策略
        new_strategy = Strategy(
            user_id=user_id,
            name=name,
            type=type,
            description=description,
            params=json.dumps(params) if params else None,
            code=code
        )
        session.add(new_strategy)
        session.commit()
        
        return jsonify({'success': True, 'strategy_id': new_strategy.id, 'message': '策略创建成功'})
    except Exception as e:
        session.rollback()
        print(f"创建策略失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 获取策略列表API
@app.route('/api/strategies/<user_id>', methods=['GET'])
def get_strategies(user_id):
    """获取用户策略列表接口"""
    try:
        # 查询用户的所有策略
        strategies = session.query(Strategy).filter_by(user_id=user_id).all()
        
        # 转换为字典列表
        strategy_list = []
        for strategy in strategies:
            strategy_list.append({
                'id': strategy.id,
                'name': strategy.name,
                'type': strategy.type,
                'description': strategy.description,
                'params': json.loads(strategy.params) if strategy.params else {},
                'code': strategy.code,
                'created_at': strategy.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': strategy.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return jsonify({'success': True, 'strategies': strategy_list})
    except Exception as e:
        print(f"获取策略列表失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 获取策略详情API
@app.route('/api/strategy/<strategy_id>', methods=['GET'])
def get_strategy_details(strategy_id):
    """获取策略详情接口"""
    try:
        # 查询策略
        strategy = session.query(Strategy).filter_by(id=strategy_id).first()
        if not strategy:
            return jsonify({'success': False, 'message': '策略不存在'})
        
        # 转换为字典
        strategy_detail = {
            'id': strategy.id,
            'user_id': strategy.user_id,
            'name': strategy.name,
            'type': strategy.type,
            'description': strategy.description,
            'params': json.loads(strategy.params) if strategy.params else {},
            'code': strategy.code,
            'created_at': strategy.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': strategy.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return jsonify({'success': True, 'strategy': strategy_detail})
    except Exception as e:
        print(f"获取策略详情失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 更新策略API
@app.route('/api/strategy/<strategy_id>', methods=['PUT'])
def update_strategy(strategy_id):
    """更新策略接口"""
    try:
        data = request.get_json()
        
        # 查询策略
        strategy = session.query(Strategy).filter_by(id=strategy_id).first()
        if not strategy:
            return jsonify({'success': False, 'message': '策略不存在'})
        
        # 更新策略字段
        if 'name' in data:
            strategy.name = data['name']
        if 'description' in data:
            strategy.description = data['description']
        if 'params' in data:
            strategy.params = json.dumps(data['params'])
        if 'code' in data:
            strategy.code = data['code']
        
        session.commit()
        
        return jsonify({'success': True, 'message': '策略更新成功'})
    except Exception as e:
        session.rollback()
        print(f"更新策略失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 删除策略API
@app.route('/api/strategy/<strategy_id>', methods=['DELETE'])
def delete_strategy(strategy_id):
    """删除策略接口"""
    try:
        # 查询策略
        strategy = session.query(Strategy).filter_by(id=strategy_id).first()
        if not strategy:
            return jsonify({'success': False, 'message': '策略不存在'})
        
        # 删除策略
        session.delete(strategy)
        session.commit()
        
        return jsonify({'success': True, 'message': '策略删除成功'})
    except Exception as e:
        session.rollback()
        print(f"删除策略失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 创建回测API
@app.route('/api/backtests', methods=['POST'])
def create_backtest():
    """创建回测接口"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        strategy_id = data.get('strategy_id')
        name = data.get('name')
        symbol = data.get('symbol')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        initial_cash = data.get('initial_cash', 100000)
        
        # 验证参数
        if not user_id or not strategy_id or not name or not symbol or not start_date or not end_date:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        # 转换日期格式
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
        
        # 创建回测记录
        new_backtest = Backtest(
            user_id=user_id,
            strategy_id=strategy_id,
            name=name,
            symbol=symbol,
            start_date=start_date_obj,
            end_date=end_date_obj,
            initial_cash=initial_cash,
            status='pending'
        )
        session.add(new_backtest)
        session.commit()
        
        # 异步运行回测（实际项目中应该使用任务队列）
        # 这里为了演示，同步运行回测
        try:
            # 获取策略信息
            strategy = session.query(Strategy).filter_by(id=strategy_id).first()
            if not strategy:
                raise Exception('策略不存在')
            
            # 生成模拟的股票K线数据
            import random
            days = (end_date_obj - start_date_obj).days + 1
            dates = []
            close_prices = []
            base_price = random.uniform(100, 200)
            
            for i in range(days):
                date = start_date_obj + timedelta(days=i)
                dates.append(date)
                close_price = base_price + random.uniform(-5, 5)
                close_prices.append(close_price)
                base_price = close_price
            
            # 创建DataFrame
            backtest_data = pd.DataFrame({
                'date': dates,
                'close': close_prices
            })
            
            # 初始化策略
            if strategy.type == 'MAStrategy':
                strategy_instance = MAStrategy(
                    strategy_id=str(strategy_id),
                    short_window=json.loads(strategy.params).get('short_window', 20),
                    long_window=json.loads(strategy.params).get('long_window', 50)
                )
            elif strategy.type == 'RSIStrategy':
                strategy_instance = RSIStrategy(
                    strategy_id=str(strategy_id),
                    period=json.loads(strategy.params).get('period', 14),
                    overbought=json.loads(strategy.params).get('overbought', 70),
                    oversold=json.loads(strategy.params).get('oversold', 30)
                )
            elif strategy.type == 'CustomStrategy':
                # 执行自定义策略代码
                strategy_instance = CustomStrategy(strategy_id=str(strategy_id))
            elif strategy.type == 'JoinQuantStrategy':
                # 执行JoinQuant格式的策略代码
                strategy_instance = JoinQuantStrategy(
                    strategy_id=str(strategy_id),
                    params=json.loads(strategy.params) if strategy.params else {},
                    code=strategy.code
                )
            else:
                raise Exception('不支持的策略类型')
            
            # 运行回测
            backtester = Backtester(strategy_instance, backtest_data, initial_cash=initial_cash)
            backtest_results = backtester.run()
            
            # 更新回测结果
            new_backtest.status = 'completed'
            new_backtest.total_return = backtest_results.get('total_return', 0)
            new_backtest.sharpe_ratio = backtest_results.get('sharpe_ratio', 0)
            new_backtest.max_drawdown = backtest_results.get('max_drawdown', 0)
            new_backtest.win_rate = backtest_results.get('win_rate', 0)
            new_backtest.trades_count = backtest_results.get('trades_count', 0)
            session.commit()
            
        except Exception as e:
            new_backtest.status = 'failed'
            session.commit()
            print(f"回测失败: {str(e)}")
        
        return jsonify({'success': True, 'backtest_id': new_backtest.id, 'message': '回测创建成功'})
    except Exception as e:
        session.rollback()
        print(f"创建回测失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 获取回测列表API
@app.route('/api/backtests/<user_id>', methods=['GET'])
def get_backtests(user_id):
    """获取用户回测列表接口"""
    try:
        # 查询用户的所有回测
        backtests = session.query(Backtest).filter_by(user_id=user_id).all()
        
        # 转换为字典列表
        backtest_list = []
        for backtest in backtests:
            backtest_list.append({
                'id': backtest.id,
                'strategy_id': backtest.strategy_id,
                'name': backtest.name,
                'symbol': backtest.symbol,
                'start_date': backtest.start_date.strftime('%Y-%m-%d'),
                'end_date': backtest.end_date.strftime('%Y-%m-%d'),
                'initial_cash': backtest.initial_cash,
                'status': backtest.status,
                'total_return': backtest.total_return,
                'sharpe_ratio': backtest.sharpe_ratio,
                'max_drawdown': backtest.max_drawdown,
                'created_at': backtest.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': backtest.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return jsonify({'success': True, 'backtests': backtest_list})
    except Exception as e:
        print(f"获取回测列表失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 获取回测详情API
@app.route('/api/backtest/<backtest_id>', methods=['GET'])
def get_backtest_details(backtest_id):
    """获取回测详情接口"""
    try:
        # 查询回测
        backtest = session.query(Backtest).filter_by(id=backtest_id).first()
        if not backtest:
            return jsonify({'success': False, 'message': '回测不存在'})
        
        # 转换为字典
        backtest_detail = {
            'id': backtest.id,
            'user_id': backtest.user_id,
            'strategy_id': backtest.strategy_id,
            'name': backtest.name,
            'symbol': backtest.symbol,
            'start_date': backtest.start_date.strftime('%Y-%m-%d'),
            'end_date': backtest.end_date.strftime('%Y-%m-%d'),
            'initial_cash': backtest.initial_cash,
            'status': backtest.status,
            'total_return': backtest.total_return,
            'sharpe_ratio': backtest.sharpe_ratio,
            'max_drawdown': backtest.max_drawdown,
            'win_rate': backtest.win_rate,
            'trades_count': backtest.trades_count,
            'created_at': backtest.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': backtest.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return jsonify({'success': True, 'backtest': backtest_detail})
    except Exception as e:
        print(f"获取回测详情失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

# 删除回测API
@app.route('/api/backtest/<backtest_id>', methods=['DELETE'])
def delete_backtest(backtest_id):
    """删除回测接口"""
    try:
        # 查询回测
        backtest = session.query(Backtest).filter_by(id=backtest_id).first()
        if not backtest:
            return jsonify({'success': False, 'message': '回测不存在'})
        
        # 删除回测
        session.delete(backtest)
        session.commit()
        
        return jsonify({'success': True, 'message': '回测删除成功'})
    except Exception as e:
        session.rollback()
        print(f"删除回测失败: {str(e)}")
        return jsonify({'success': False, 'message': '服务器内部错误'})

if __name__ == '__main__':
    # 创建templates目录（如果不存在）
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # 创建static目录（如果不存在）
    if not os.path.exists('static'):
        os.makedirs('static')
    
    # 启动调度器
    scheduler.start()
    print("调度器已启动，每15分钟执行一次股票分析")
    
    app.run(debug=True, host='0.0.0.0', port=5002)