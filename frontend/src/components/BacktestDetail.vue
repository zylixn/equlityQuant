<template>
  <div class="backtest-detail-container">
    <!-- 顶部导航栏 -->
    <div class="top-nav">
      <div class="nav-title">
        <span class="strategy-name">{{ strategyName }}</span>
        <span class="strategy-id">：{{ backtestId }}</span>
      </div>
      <div class="nav-actions">
        <el-button size="small" plain @click="goBack">编辑策略</el-button>
        <el-button size="small" type="primary" plain>回测详情</el-button>
        <el-button size="small" plain>编译运行列表</el-button>
        <el-button size="small" plain>回测列表</el-button>
      </div>
    </div>
    
    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span class="status-item">设置: {{ backtestSettings.startDate }} 到 {{ backtestSettings.endDate }}，￥{{ backtestSettings.initialCash }}，{{ backtestSettings.frequency }}</span>
        <span class="status-item">状态: <el-tag type="success">回测完成</el-tag></span>
        <span class="status-item">实际耗时: {{ backtestSettings.duration }}秒</span>
        <span class="status-item">Python3</span>
      </div>
      <div class="toolbar-right">
        <el-button size="small" type="warning">编辑策略</el-button>
        <el-button size="small" type="primary">归因分析</el-button>
        <el-button size="small" plain>分享社区</el-button>
        <el-dropdown>
          <el-button size="small" plain>
            导出 -
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item>导出PDF</el-dropdown-item>
              <el-dropdown-item>导出Excel</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
    
    <!-- 主内容区域 -->
    <div class="content-area">
      <!-- 左侧导航菜单 -->
      <div class="side-menu">
        <el-menu
          :default-active="activeMenu"
          class="el-menu-vertical-demo"
          @select="handleMenuSelect"
        >
          <el-menu-item index="overview">
            <span>收益概览</span>
          </el-menu-item>
          <el-menu-item index="transactions">
            <span>交易详情</span>
          </el-menu-item>
          <el-menu-item index="dailyReturns">
            <span>每日收益分析</span>
          </el-menu-item>
          <el-menu-item index="logs">
            <span>日志输出</span>
          </el-menu-item>
          <el-menu-item index="performance">
            <span>性能分析</span>
          </el-menu-item>
          <el-menu-item index="code">
            <span>策略代码</span>
          </el-menu-item>
          <el-menu-item index="cumulativeReturns">
            <span>累计收益</span>
          </el-menu-item>
          <el-menu-item index="drawdown">
            <span>最大回撤</span>
          </el-menu-item>
          <el-menu-item index="alpha">
            <span>阿尔法</span>
          </el-menu-item>
          <el-menu-item index="beta">
            <span>贝塔</span>
          </el-menu-item>
          <el-menu-item index="sharpe">
            <span>夏普比率</span>
          </el-menu-item>
          <el-menu-item index="sortino">
            <span>索提诺比率</span>
          </el-menu-item>
        </el-menu>
      </div>
      
      <!-- 右侧内容区域 -->
      <div class="main-content">
        <!-- 收益概览 -->
        <div v-if="activeMenu === 'overview'" class="overview-section">
          <h3>收益概览</h3>
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>策略收益</span>
              </div>
            </template>
            <div class="overview-metrics">
              <div class="metric-item">
                <div class="metric-label">策略收益</div>
                <div class="metric-value">15.93%</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">策略年化收益</div>
                <div class="metric-value profit">36.79%</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">超额收益</div>
                <div class="metric-value loss">-8.76%</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">基准收益</div>
                <div class="metric-value profit">27.07%</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">阿尔法</div>
                <div class="metric-value">{{ overviewMetrics[2].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">贝塔</div>
                <div class="metric-value">{{ overviewMetrics[3].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">夏普比率</div>
                <div class="metric-value">{{ overviewMetrics[4].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">胜率</div>
                <div class="metric-value">{{ overviewMetrics[5].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">盈亏比</div>
                <div class="metric-value">{{ overviewMetrics[6].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">最大回撤</div>
                <div class="metric-value">{{ overviewMetrics[7].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">索提诺比率</div>
                <div class="metric-value">{{ overviewMetrics[8].value }}</div>
              </div>
            </div>
            <div class="overview-metrics">
              <div class="metric-item">
                <div class="metric-label">日均超额收益</div>
                <div class="metric-value loss">{{ overviewMetrics[9].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">超额收益最大回撤</div>
                <div class="metric-value">{{ overviewMetrics[10].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">超额收益夏普比</div>
                <div class="metric-value loss">{{ overviewMetrics[11].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">日胜率</div>
                <div class="metric-value">{{ overviewMetrics[12].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">盈利次数</div>
                <div class="metric-value">{{ overviewMetrics[13].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">亏损次数</div>
                <div class="metric-value">{{ overviewMetrics[14].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">信息比率</div>
                <div class="metric-value loss">{{ overviewMetrics[15].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">策略波动率</div>
                <div class="metric-value">{{ overviewMetrics[16].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">基准波动率</div>
                <div class="metric-value">{{ overviewMetrics[17].value }}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">最大回撤区间</div>
                <div class="metric-value">{{ overviewMetrics[18].value }}</div>
              </div>
            </div>
          </el-card>
          
          <!-- 收益曲线图表 -->
          <el-card shadow="hover" style="margin-top: 20px;">
            <template #header>
              <div class="card-header">
                <span>收益曲线</span>
                <div class="chart-controls">
                  <span class="range-label">维度:</span>
                  <el-radio-group v-model="chartDimension" size="small">
                    <el-radio-button label="1m">1个月</el-radio-button>
                    <el-radio-button label="all" border-color="#409EFF" text-color="#409EFF">全部</el-radio-button>
                  </el-radio-group>
                  <el-button size="small" plain>策略收益</el-button>
                  <el-button size="small" plain>超额收益</el-button>
                  <el-button size="small" plain>沪深300</el-button>
                  <el-button size="small" plain>普通股票</el-button>
                  <el-button size="small" plain>对数超额</el-button>
                  <el-button size="small" plain border-color="#409EFF" text-color="#409EFF">超额收益</el-button>
                  <span class="time-range">
                    时间: [{{ backtestSettings.startDate }} - {{ backtestSettings.endDate }}]
                  </span>
                </div>
              </div>
            </template>
            <div class="chart-container">
              <!-- 这里可以使用ECharts或其他图表库实现收益曲线 -->
              <div class="mock-chart" style="height: 400px; background-color: #f5f7fa;">
                <div class="chart-placeholder">
                  <el-icon class="icon"><DataAnalysis /></el-icon>
                  <p>收益曲线图表</p>
                </div>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 交易详情 -->
        <div v-if="activeMenu === 'transactions'" class="transactions-section">
          <h3>交易详情</h3>
          <el-card shadow="hover">
            <el-table :data="transactions" style="width: 100%">
              <el-table-column prop="date" label="交易日期" width="150"></el-table-column>
              <el-table-column prop="symbol" label="股票代码" width="120"></el-table-column>
              <el-table-column prop="name" label="股票名称" width="150"></el-table-column>
              <el-table-column prop="type" label="交易类型" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.type === 'buy' ? 'success' : 'danger'">
                    {{ scope.row.type === 'buy' ? '买入' : '卖出' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="price" label="交易价格" width="120"></el-table-column>
              <el-table-column prop="quantity" label="交易数量" width="120"></el-table-column>
              <el-table-column prop="amount" label="交易金额" width="150"></el-table-column>
            </el-table>
          </el-card>
        </div>
        
        <!-- 每日收益分析 -->
        <div v-if="activeMenu === 'dailyReturns'" class="daily-returns-section">
          <h3>每日收益分析</h3>
          <el-card shadow="hover">
            <el-table :data="dailyReturns" style="width: 100%">
              <el-table-column prop="date" label="日期" width="150"></el-table-column>
              <el-table-column prop="return" label="当日收益" width="120">
                <template #default="scope">
                  <span :class="{ 'profit': scope.row.return > 0, 'loss': scope.row.return < 0 }">
                    {{ scope.row.return.toFixed(2) }}%
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="cumulativeReturn" label="累计收益" width="120">
                <template #default="scope">
                  <span :class="{ 'profit': scope.row.cumulativeReturn > 0, 'loss': scope.row.cumulativeReturn < 0 }">
                    {{ scope.row.cumulativeReturn.toFixed(2) }}%
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
        
        <!-- 日志输出 -->
        <div v-if="activeMenu === 'logs'" class="logs-section">
          <h3>日志输出</h3>
          <el-card shadow="hover">
            <el-input
              type="textarea"
              v-model="logs"
              placeholder="回测日志将显示在这里"
              class="logs-editor"
              :rows="20"
              readonly
            ></el-input>
          </el-card>
        </div>
        
        <!-- 性能分析 -->
        <div v-if="activeMenu === 'performance'" class="performance-section">
          <h3>性能分析</h3>
          <el-card shadow="hover">
            <div class="performance-metrics">
              <div class="metric-item">
                <h4>年化收益率</h4>
                <p class="metric-value">{{ performanceMetrics.annualReturn }}%</p>
              </div>
              <div class="metric-item">
                <h4>最大回撤</h4>
                <p class="metric-value">{{ performanceMetrics.maxDrawdown }}%</p>
              </div>
              <div class="metric-item">
                <h4>夏普比率</h4>
                <p class="metric-value">{{ performanceMetrics.sharpeRatio }}</p>
              </div>
              <div class="metric-item">
                <h4>胜率</h4>
                <p class="metric-value">{{ performanceMetrics.winRate }}%</p>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 策略代码 -->
        <div v-if="activeMenu === 'code'" class="code-section">
          <h3>策略代码</h3>
          <el-card shadow="hover">
            <el-input
              type="textarea"
              v-model="strategyCode"
              placeholder="策略代码将显示在这里"
              class="code-editor"
              :rows="30"
              readonly
            ></el-input>
          </el-card>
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
import { DataAnalysis } from '@element-plus/icons-vue';

export default {
  name: 'BacktestDetail',
  components: {
    DataAnalysis
  },
  setup() {
    const route = useRoute();
    const router = useRouter();
    
    // 回测ID
    const backtestId = ref(route.params.id || '1');
    
    // 策略名称
    const strategyName = ref('这是一个简单的策略');
    
    // 激活的菜单
    const activeMenu = ref('overview');
    
    // 回测设置
    const backtestSettings = ref({
      startDate: '2019-01-01',
      endDate: '2019-06-30',
      initialCash: '100000',
      frequency: '每天',
      duration: '00:00:05'
    });
    
    // 概览指标
    const overviewMetrics = ref([
      { name: '年化收益率', value: '36.79%' },
      { name: '超额收益', value: '27.07%' },
      { name: '阿尔法', value: '-0.015' },
      { name: '贝塔', value: '0.553' },
      { name: '夏普比率', value: '1.351' },
      { name: '胜率', value: '60.00%' },
      { name: '盈亏比', value: '2.545' },
      { name: '最大回撤', value: '10.29%' },
      { name: '索提诺比率', value: '2.452' },
      { name: '日均收益率', value: '-0.07%' },
      { name: '总收益最大回撤', value: '12.48%' },
      { name: '超额收益夏普比', value: '-0.946' },
      { name: '日胜率', value: '44.10%' },
      { name: '盈利次数', value: '6次' },
      { name: '亏损次数', value: '4次' },
      { name: '信息比率', value: '-1.281' },
      { name: '市场波动率', value: '0.243' },
      { name: '基准波动率', value: '0.248' },
      { name: '最大回撤区间', value: '2019/04/19-2019/06/19' }
    ]);
    
    // 交易记录
    const transactions = ref([
      { date: '2019-01-10', symbol: '000001.SZ', name: '平安银行', type: 'buy', price: '15.20', quantity: '100', amount: '1520.00' },
      { date: '2019-02-15', symbol: '000001.SZ', name: '平安银行', type: 'sell', price: '16.80', quantity: '100', amount: '1680.00' },
      { date: '2019-03-20', symbol: '000001.SZ', name: '平安银行', type: 'buy', price: '15.50', quantity: '100', amount: '1550.00' },
      { date: '2019-04-25', symbol: '000001.SZ', name: '平安银行', type: 'sell', price: '17.20', quantity: '100', amount: '1720.00' }
    ]);
    
    // 每日收益
    const dailyReturns = ref([
      { date: '2019-01-02', return: 0.5, cumulativeReturn: 0.5 },
      { date: '2019-01-03', return: -0.2, cumulativeReturn: 0.3 },
      { date: '2019-01-04', return: 0.8, cumulativeReturn: 1.1 },
      { date: '2019-01-05', return: 0.3, cumulativeReturn: 1.4 },
      { date: '2019-01-06', return: -0.5, cumulativeReturn: 0.9 }
    ]);
    
    // 日志
    const logs = ref('2019-01-01 00:00:00 - 策略初始化完成\n2019-01-02 00:00:00 - 买入股票: 000001.SZ, 价格: 15.20\n2019-01-03 00:00:00 - 无交易信号\n2019-01-04 00:00:00 - 无交易信号\n2019-01-05 00:00:00 - 无交易信号\n2019-01-06 00:00:00 - 无交易信号\n');
    
    // 性能指标
    const performanceMetrics = ref({
      annualReturn: '36.79',
      maxDrawdown: '10.29',
      sharpeRatio: '1.351',
      winRate: '60.00'
    });
    
    // 策略代码
    const strategyCode = ref(`def initialize(context):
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
            log('卖出股票: {}, 价格: {}'.format(g.security, current_price))`);
    
    // 图表周期
    const chartPeriod = ref('all');
    
    // 图表维度
    const chartDimension = ref('all');
    
    // 菜单选择处理
    const handleMenuSelect = (key) => {
      activeMenu.value = key;
    };
    
    // 返回上一页
    const goBack = () => {
      router.back();
    };
    
    // 页面加载时获取回测数据
    onMounted(async () => {
      try {
        // 这里可以调用后端API获取回测详情数据
        // const response = await axios.get(`/api/backtest/detail/${backtestId.value}`);
        // if (response.data.success) {
        //   // 填充数据
        // }
        console.log('回测详情页面加载完成');
      } catch (error) {
        console.error('获取回测详情失败:', error);
        ElMessage.error('获取回测详情失败');
      }
    });
    
    return {
      backtestId,
      strategyName,
      activeMenu,
      chartDimension,
      backtestSettings,
      overviewMetrics,
      transactions,
      dailyReturns,
      logs,
      performanceMetrics,
      strategyCode,
      chartPeriod,
      handleMenuSelect,
      goBack
    };
  }
};
</script>

<style scoped>
.backtest-detail-container {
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
  padding: 8px 20px;
  height: 44px;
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

.strategy-name {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.strategy-id {
  font-size: 14px;
  font-weight: normal;
  color: #606266;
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
  padding: 6px 20px;
  background-color: #f5f7fa;
  border-bottom: 1px solid #e0e6ed;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-item {
  font-size: 12px;
  color: #606266;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 5px;
}

/* 主内容区域 */
.content-area {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* 左侧导航菜单 */
.side-menu {
  width: 160px;
  background-color: #ffffff;
  border-right: 1px solid #e0e6ed;
  overflow-y: auto;
}

/* 右侧内容区域 */
.main-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  background-color: #f0f2f5;
}

.main-content h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

/* 概览部分 */
.overview-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.overview-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px;
  background-color: #f9f9f9;
  border-radius: 4px;
  text-align: center;
}

.metric-label {
  font-size: 11px;
  color: #606266;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100%;
}

.metric-value {
  font-size: 13px;
  font-weight: bold;
  color: #303133;
  white-space: nowrap;
}

.metric-value.profit {
  color: #67c23a;
}

.metric-value.loss {
  color: #f56c6c;
}

/* 表格样式 */
.el-table {
  font-size: 12px;
}

.el-table th {
  font-weight: bold;
  background-color: #f5f7fa;
}

.el-table td {
  padding: 8px 12px;
}

/* 卡片样式 */
.el-card {
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header span {
  font-size: 14px;
  font-weight: bold;
  color: #303133;
}

/* 图表容器 */
.chart-container {
  position: relative;
}

.mock-chart {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.chart-placeholder {
  text-align: center;
  color: #909399;
}

.chart-placeholder .icon {
  font-size: 48px;
  margin-bottom: 10px;
}

/* 图表控制 */
.chart-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.range-label {
  font-size: 12px;
  color: #606266;
}

.time-range {
  font-size: 12px;
  color: #606266;
  margin-left: 10px;
  white-space: nowrap;
}

/* 交易详情部分 */
.transactions-section,
.daily-returns-section,
.logs-section,
.performance-section,
.code-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 性能指标 */
.performance-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.metric-item {
  text-align: center;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.metric-item h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: #606266;
}

.metric-value {
  margin: 0;
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

/* 日志编辑器 */
.logs-editor {
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  line-height: 1.4;
  background-color: #f0f2f5;
}

/* 代码编辑器 */
.code-editor {
  font-family: 'Courier New', Courier, monospace;
  font-size: 14px;
  line-height: 1.5;
  background-color: #f0f2f5;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-area {
    flex-direction: column;
  }
  
  .side-menu {
    width: 100%;
    height: auto;
    max-height: 200px;
  }
  
  .toolbar {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .toolbar-left,
  .toolbar-right {
    width: 100%;
    justify-content: space-between;
  }
}
</style>