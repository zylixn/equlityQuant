import pandas as pd
import json
import os
from typing import Dict, List, Optional
from backtest.backtester import Backtester
from backtest.performance import PerformanceAnalyzer
from data.data_fetcher import DataFetcher
from data.data_processor import DataProcessor
from .strategy_manager import StrategyManager


class BacktestManager:
    """回测管理类"""
    
    def __init__(self, results_dir: str = 'backtest_results'):
        """
        初始化回测管理器
        
        Args:
            results_dir: 回测结果存储目录
        """
        self.strategy_manager = StrategyManager()
        self.backtest_tasks: List[Dict] = []
        self.results_dir = results_dir
        
        # 创建结果目录
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)
    
    def create_backtest_task(self, name: str, strategy_name: str, strategy_params: Dict, 
                           symbol: str, start_date: str, end_date: str, initial_cash: float = 100000):
        """
        创建回测任务
        
        Args:
            name: 任务名称
            strategy_name: 策略名称
            strategy_params: 策略参数
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            initial_cash: 初始资金
        """
        task = {
            'name': name,
            'strategy_name': strategy_name,
            'strategy_params': strategy_params,
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date,
            'initial_cash': initial_cash,
            'status': 'pending'
        }
        
        self.backtest_tasks.append(task)
        print(f"创建回测任务: {name}")
    
    def run_backtest_task(self, name: str) -> Optional[Dict]:
        """
        运行回测任务
        
        Args:
            name: 任务名称
            
        Returns:
            回测结果字典
        """
        # 查找任务
        task = None
        for t in self.backtest_tasks:
            if t['name'] == name:
                task = t
                break
        
        if not task:
            print(f"回测任务 {name} 不存在")
            return None
        
        # 更新任务状态
        task['status'] = 'running'
        print(f"开始运行回测任务: {name}")
        
        try:
            # 创建策略实例
            strategy_id = f"backtest_{name}"
            strategy = self.strategy_manager.create_strategy(
                strategy_id,
                task['strategy_name'],
                task['strategy_params']
            )
            
            if not strategy:
                print(f"创建策略失败: {task['strategy_name']}")
                task['status'] = 'failed'
                return None
            
            # 获取数据
            fetcher = DataFetcher()
            data = fetcher.get_stock_data(
                task['symbol'], 
                task['start_date'], 
                task['end_date']
            )
            
            # 如果获取数据失败，使用示例数据
            if data.empty:
                print("无法获取真实数据，使用示例数据进行测试...")
                data = fetcher.get_sample_data(
                    task['start_date'], 
                    task['end_date']
                )
            
            # 处理数据
            processor = DataProcessor()
            processed_data = processor.prepare_backtest_data(data)
            
            # 运行回测
            backtester = Backtester(strategy=strategy, initial_capital=task['initial_cash'])
            results = backtester.run_backtest(processed_data)
            
            # 分析绩效
            analyzer = PerformanceAnalyzer(backtester.equity_curve)
            metrics = analyzer.calculate_metrics()
            
            # 保存结果
            result = {
                'task': task,
                'results': results,
                'metrics': metrics
            }
            
            # 存储结果到文件
            self._save_backtest_result(name, result)
            
            # 更新任务状态
            task['status'] = 'completed'
            print(f"回测任务 {name} 完成")
            
            return result
        except Exception as e:
            print(f"回测任务 {name} 失败: {e}")
            task['status'] = 'failed'
            return None
    
    def _save_backtest_result(self, name: str, result: Dict):
        """
        保存回测结果
        
        Args:
            name: 任务名称
            result: 回测结果
        """
        # 保存指标到JSON文件
        metrics_file = os.path.join(self.results_dir, f'{name}_metrics.json')
        with open(metrics_file, 'w', encoding='utf-8') as f:
            json.dump(result['metrics'], f, ensure_ascii=False, indent=2)
        
        # 保存回测结果到CSV文件
        results_file = os.path.join(self.results_dir, f'{name}_results.csv')
        if isinstance(result['results'], pd.DataFrame):
            result['results'].to_csv(results_file)
        
        print(f"回测结果已保存到: {self.results_dir}/{name}_*")
    
    def get_backtest_task_status(self, name: str) -> Optional[str]:
        """
        获取回测任务状态
        
        Args:
            name: 任务名称
            
        Returns:
            任务状态
        """
        for task in self.backtest_tasks:
            if task['name'] == name:
                return task['status']
        return None
    
    def list_backtest_tasks(self) -> List[Dict]:
        """
        列出所有回测任务
        
        Returns:
            回测任务列表
        """
        return self.backtest_tasks
    
    def load_backtest_result(self, name: str) -> Optional[Dict]:
        """
        加载回测结果
        
        Args:
            name: 任务名称
            
        Returns:
            回测结果
        """
        metrics_file = os.path.join(self.results_dir, f'{name}_metrics.json')
        results_file = os.path.join(self.results_dir, f'{name}_results.csv')
        
        if not os.path.exists(metrics_file):
            print(f"回测结果文件不存在: {metrics_file}")
            return None
        
        # 加载指标
        with open(metrics_file, 'r', encoding='utf-8') as f:
            metrics = json.load(f)
        
        # 加载结果
        results = None
        if os.path.exists(results_file):
            results = pd.read_csv(results_file, index_col=0, parse_dates=True)
        
        return {
            'metrics': metrics,
            'results': results
        }
    
    def delete_backtest_task(self, name: str) -> bool:
        """
        删除回测任务
        
        Args:
            name: 任务名称
            
        Returns:
            是否删除成功
        """
        # 查找任务
        task_index = None
        for i, t in enumerate(self.backtest_tasks):
            if t['name'] == name:
                task_index = i
                break
        
        if task_index is None:
            print(f"回测任务 {name} 不存在")
            return False
        
        # 删除任务
        self.backtest_tasks.pop(task_index)
        print(f"删除回测任务: {name}")
        
        # 删除相关文件
        metrics_file = os.path.join(self.results_dir, f'{name}_metrics.json')
        results_file = os.path.join(self.results_dir, f'{name}_results.csv')
        
        if os.path.exists(metrics_file):
            os.remove(metrics_file)
        
        if os.path.exists(results_file):
            os.remove(results_file)
        
        return True