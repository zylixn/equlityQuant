<template>
  <div class="strategy-detail-container">
    <!-- 顶部导航栏 -->
    <div class="top-nav">
      <div class="nav-title">
        <el-input
          v-model="strategyName"
          placeholder="请输入策略名称"
          class="strategy-name-input"
          size="small"
        ></el-input>
        <span class="strategy-id">：7</span>
      </div>
      <div class="nav-actions">
        <el-button size="small" plain>编辑策略</el-button>
        <el-button size="small" plain>回测详情</el-button>
        <el-button size="small" plain>编译运行列表</el-button>
        <el-button size="small" plain>回测列表</el-button>
      </div>
    </div>
    
    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span class="status-item">已保存</span>
        <span class="status-item">编译运行</span>
        <span class="status-item">
          <el-button size="small" plain>回测详情</el-button>
        </span>
        <span class="status-item">
          <el-button size="small" plain>优化参数</el-button>
        </span>
      </div>
      <div class="toolbar-right">
        <el-button size="small" plain>克隆</el-button>
        <el-button size="small" plain>格式调整</el-button>
        <el-button size="small" plain>插入代码块</el-button>
        <el-dropdown>
          <el-button size="small" plain>
            更多
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item>设置1</el-dropdown-item>
              <el-dropdown-item>设置2</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
    
    <!-- 回测设置和代码编辑区 -->
    <div class="content-area">
      <!-- 左侧回测设置 -->
      <div class="backtest-settings">
        <div class="setting-row">
          <span class="setting-label">开始日期：</span>
          <el-date-picker
            v-model="backtestSettings.startDate"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 150px;"
          ></el-date-picker>
        </div>
        <div class="setting-row">
          <span class="setting-label">结束日期：</span>
          <el-date-picker
            v-model="backtestSettings.endDate"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 150px;"
          ></el-date-picker>
        </div>
        <div class="setting-row">
          <span class="setting-label">初始资金：</span>
          <el-input
            v-model="backtestSettings.initialCash"
            placeholder="输入初始资金"
            style="width: 100px;"
          ></el-input>
        </div>
        <div class="setting-row">
          <span class="setting-label">回测频率：</span>
          <el-select
            v-model="backtestSettings.frequency"
            placeholder="选择频率"
            style="width: 80px;"
          >
            <el-option label="每天" value="daily"></el-option>
            <el-option label="每分钟" value="minute"></el-option>
          </el-select>
        </div>
        <div class="setting-row">
          <span class="setting-label">基准指数：</span>
          <el-select
            v-model="backtestSettings.benchmark"
            placeholder="选择基准指数"
            style="width: 100px;"
          >
            <el-option label="沪深300" value="000300.SH"></el-option>
            <el-option label="中证500" value="000905.SH"></el-option>
            <el-option label="上证指数" value="000001.SH"></el-option>
          </el-select>
        </div>
        <div class="setting-row">
          <el-button type="primary" @click="handleCompileRun">编译运行</el-button>
          <el-button type="success" @click="handleBacktest">运行回测</el-button>
        </div>
      </div>
      
      <!-- 右侧代码编辑区 -->
      <div class="code-editor-section">
        <div class="code-editor-wrapper">
          <el-input
            type="textarea"
            v-model="strategyCode"
            placeholder="请输入策略代码"
            class="code-editor"
            :rows="25"
          ></el-input>
        </div>
        
        <!-- 编译运行日志 -->
        <div class="compile-log">
          <h4>编译运行日志</h4>
          <el-input
            type="textarea"
            v-model="compileLog"
            placeholder="编译运行日志将显示在这里"
            class="log-editor"
            :rows="10"
            readonly
          ></el-input>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import axios from 'axios';
import { ElMessage } from 'element-plus';

export default {
  name: 'StrategyDetail',
  setup() {
    // 策略相关数据
    const strategyId = ref('7'); // 固定为7，与标题对应
    const strategyName = ref('这是一个简单的策略');
    const strategyCode = ref('');
    
    // 响应式变量
    const compileLog = ref('');
    
    // 路由
    const router = useRouter();
    
    // 回测设置
    const backtestSettings = ref({
      startDate: '2019-01-01',
      endDate: '2019-06-30',
      initialCash: '100000',
      frequency: 'daily',
      benchmark: '000300.SH'
    });
    
    // 编译运行策略
    const handleCompileRun = async () => {
      if (!strategyName.value || !strategyCode.value) {
        ElMessage.warning('请输入策略名称和代码');
        return;
      }

      try {
        // 清空日志
        compileLog.value = '';
        compileLog.value += '开始编译运行...\n';

        // 调用后端API编译运行策略
        const response = await axios.post('/api/strategy/compile', {
          name: strategyName.value,
          code: strategyCode.value
        });

        if (response.data.success) {
          ElMessage.success('编译运行成功！');
          compileLog.value += '编译运行成功！\n';
          compileLog.value += response.data.log || '策略执行无错误\n';
        } else {
          ElMessage.error(`编译运行失败：${response.data.message}`);
          compileLog.value += `编译运行失败：${response.data.message}\n`;
          if (response.data.error_details) {
            compileLog.value += `错误详情：${response.data.error_details}\n`;
          }
        }
      } catch (error) {
        ElMessage.error('编译运行失败，请检查网络连接或后端服务');
        compileLog.value += `编译运行失败：${error.message}\n`;
        console.error('编译运行失败:', error);
      }
    };

    // 运行回测策略
    const handleBacktest = async () => {
      if (!strategyName.value || !strategyCode.value) {
        ElMessage.warning('请输入策略名称和代码');
        return;
      }

      try {
        // 清空日志
        compileLog.value = '';
        compileLog.value += '开始运行回测...\n';

        // 调用后端API运行回测
        const response = await axios.post('/api/strategy/create', {
          name: strategyName.value,
          code: strategyCode.value,
          start_date: backtestSettings.value.startDate,
          end_date: backtestSettings.value.endDate,
          initial_capital: backtestSettings.value.initialCash
        });

        if (response.data.success) {
          ElMessage.success('回测运行成功！');
          compileLog.value += '回测运行成功！\n';
          // 显示回测结果
          compileLog.value += `回测结果：\n`;
          compileLog.value += `累计收益率: ${(response.data.backtest_results.total_return * 100).toFixed(4)}%\n`;
          compileLog.value += `最大回撤: ${(response.data.backtest_results.max_drawdown * 100).toFixed(4)}%\n`;
          compileLog.value += `夏普比率: ${response.data.backtest_results.sharpe_ratio.toFixed(4)}\n`;
          compileLog.value += `年化收益率: ${(response.data.backtest_results.annualized_return * 100).toFixed(4)}%\n`;
          compileLog.value += `胜率: ${(response.data.backtest_results.win_rate * 100).toFixed(4)}%\n`;
          
          // 跳转到回测详情页面
          // 暂时使用策略ID作为回测ID，后续应该从后端获取真实的回测ID
          setTimeout(() => {
            router.push(`/backtest/${response.data.strategy_id}`);
          }, 1000);
        } else {
          ElMessage.error(`回测运行失败：${response.data.error}`);
          compileLog.value += `回测运行失败：${response.data.error}\n`;
        }
      } catch (error) {
        ElMessage.error('回测运行失败，请检查网络连接或后端服务');
        compileLog.value += `回测运行失败：${error.message}\n`;
        console.error('回测运行失败:', error);
      }
    };
    
    // 页面加载时初始化
    onMounted(() => {
      // 检查是否是创建策略页面
      const route = useRoute();
      if (route.path === '/strategy/create') {
        // 提供默认的策略代码样例
        strategyCode.value = `def initialize(context):
    """初始化策略"""
    # 设置基准指数
    g.security = '000001.SZ'  # 平安银行
    
    # 设置交易频率
    run_daily(handle_data, time='every_bar')

def handle_data(context, data):
    """处理K线数据"""
    # 获取历史数据
    hist = attribute_history(g.security, 5, '1d', ['close'])
    
    # 计算移动平均线
    if len(hist) >= 5:
        ma5 = hist['close'].mean()
        current_price = data['close'].iloc[-1]
        
        # 策略逻辑：金叉买入，死叉卖出
        if current_price > ma5 and g.security not in context.portfolio.positions:
            # 买入股票
            order(g.security, 100)
            log('买入股票: {}, 价格: {}'.format(g.security, current_price))
        elif current_price < ma5 and g.security in context.portfolio.positions:
            # 卖出股票
            order(g.security, -context.portfolio.positions[g.security].total_amount)
            log('卖出股票: {}, 价格: {}'.format(g.security, current_price))`;
      }
    });
    
    return {
      strategyName,
      strategyCode,
      compileLog,
      backtestSettings,
      handleCompileRun,
      handleBacktest
    };
  }
};
</script>

<style scoped>
.strategy-detail-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background-color: #f0f2f5;
}

/* 顶部导航栏 */
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  height: 50px;
  background-color: #ffffff;
  border-bottom: 1px solid #e0e6ed;
}

.nav-title {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.strategy-name-input {
  width: 300px;
  font-weight: bold;
}

.strategy-id {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.nav-actions {
  display: flex;
  gap: 5px;
}

/* 工具栏 */
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background-color: #fafafa;
  border-bottom: 1px solid #e0e6ed;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.status-item {
  font-size: 14px;
  color: #606266;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 5px;
}

/* 内容区域 */
.content-area {
  flex: 1;
  display: flex;
  gap: 20px;
  padding: 20px;
  overflow: hidden;
}

/* 左侧回测设置 */
.backtest-settings {
  width: 400px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.setting-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.setting-label {
  font-size: 14px;
  color: #606266;
  width: 80px;
  text-align: right;
}

/* 右侧代码编辑区 */
.code-editor-section {
  flex: 1;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.code-editor-wrapper {
  flex: 1;
  overflow: hidden;
}

.code-editor {
  width: 100%;
  height: 100%;
  font-family: 'Courier New', Courier, monospace;
  font-size: 14px;
  line-height: 1.5;
  border: none;
  resize: none;
  outline: none;
  padding: 15px;
  background-color: #fafafa;
  overflow: auto;
}

.code-editor:focus {
  background-color: #ffffff;
  border: 1px solid #e0e6ed;
}

/* 编译运行日志 */
.compile-log {
  margin-top: 20px;
  padding: 15px;
  background-color: #f8f9fa;
  border-top: 1px solid #e0e6ed;
}

.compile-log h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  font-weight: bold;
  color: #303133;
}

.log-editor {
  background-color: #f0f2f5;
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  line-height: 1.4;
}

.log-editor:focus {
  background-color: #f0f2f5;
  border: 1px solid #e0e6ed;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-area {
    flex-direction: column;
  }
  
  .backtest-settings {
    width: 100%;
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .setting-row {
    flex: 1;
    min-width: 200px;
  }
}
</style>