<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-left">
        <h1 class="app-title">量化交易系统</h1>
      </div>
      <div class="header-right">
        <el-dropdown>
          <div class="user-info">
            <el-avatar size="small" :src="userAvatar"></el-avatar>
            <span class="user-name">{{ userName }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item>个人中心</el-dropdown-item>
              <el-dropdown-item>系统设置</el-dropdown-item>
              <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>
    <main class="app-main">
      <el-container>
        <el-aside width="180px" class="app-sidebar">
          <el-menu
            :default-active="activeMenu"
            class="el-menu-vertical-demo"
            @select="handleMenuSelect"
          >
            <el-menu-item index="dashboard">
              <el-icon><House /></el-icon>
              <span>我的主页</span>
            </el-menu-item>
            <el-menu-item index="points">
              <el-icon><Coin /></el-icon>
              <span>积分中心</span>
            </el-menu-item>
            <el-menu-item index="wallet">
              <el-icon><Money /></el-icon>
              <span>我的钱包</span>
            </el-menu-item>
            <el-menu-item index="collections">
              <el-icon><Star /></el-icon>
              <span>我的收藏</span>
            </el-menu-item>
            <el-menu-item index="themes">
              <el-icon><Palette /></el-icon>
              <span>我的主题</span>
            </el-menu-item>
            <el-menu-item index="backtest">
              <el-icon><DataAnalysis /></el-icon>
              <span>我的回测</span>
            </el-menu-item>
            <el-menu-item index="strategies">
              <el-icon><Document /></el-icon>
              <span>策略管理</span>
            </el-menu-item>
            <el-menu-item index="portfolio">
              <el-icon><Collection /></el-icon>
              <span>投资组合</span>
            </el-menu-item>
            <el-menu-item index="stock">
              <el-icon><TrendCharts /></el-icon>
              <span>股票K线</span>
            </el-menu-item>
            <el-menu-item index="holdings">
              <el-icon><Collection /></el-icon>
              <span>我的持仓</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main class="app-content">
          <!-- 仪表盘 -->
          <div v-if="activeMenu === 'dashboard'" class="dashboard-container">
            <!-- 我的模拟策略 -->
            <div class="simulation-strategy-section" @click="showSimulateTradeDialog = true" style="cursor: pointer;">
              <h2>我的模拟策略</h2>
              <div class="strategy-overview">
                <p class="strategy-desc">模拟交易的数据与实时数据同步，您可以通过模拟交易检验策略的有效性。聚宽支持股票、期货的日级、分钟级模拟交易。</p>
                <el-button type="primary" @click.stop="showSimulateTradeDialog = true" class="create-strategy-btn">去新建</el-button>
              </div>
            </div>

            <!-- 我的策略和研究文件 -->
            <el-row :gutter="30" style="margin-top: 30px;">
              <!-- 我的策略 -->
              <el-col :span="12">
                <div class="my-strategies-section">
                  <div class="section-header">
                    <h3>我的策略</h3>
                    <el-link type="primary" href="#">进入策略列表 ></el-link>
                  </div>
                  <el-table :data="myStrategies" style="width: 100%" stripe @row-click="handleStrategyClick">
                    <el-table-column prop="name" label="名称" min-width="180"></el-table-column>
                    <el-table-column prop="compileCount" label="历史编译运行" width="120"></el-table-column>
                    <el-table-column prop="backtestCount" label="历史回测" width="120"></el-table-column>
                  </el-table>
                </div>
              </el-col>
              <!-- 我的研究文件 -->
              <el-col :span="12">
                <div class="my-research-section">
                  <div class="section-header">
                    <h3>我的研究文件</h3>
                    <el-link type="primary" href="#">进入研究环境 ></el-link>
                  </div>
                  <el-table :data="researchFiles" style="width: 100%" stripe>
                    <el-table-column prop="name" label="名称" min-width="200"></el-table-column>
                    <el-table-column prop="lastModified" label="最后修改日期" width="150"></el-table-column>
                  </el-table>
                </div>
              </el-col>
            </el-row>

            <!-- 账号概览 -->
            <h2 style="margin-top: 30px;">账号概览</h2>
            <el-row :gutter="20">
              <el-col :span="6">
                <el-card shadow="hover" class="account-card">
                  <template #header>
                    <div class="card-header">
                      <span>总资产</span>
                    </div>
                  </template>
                  <div class="card-content">
                    <p class="account-value">{{ accountInfo?.total_asset || 0 }}</p>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="account-card">
                  <template #header>
                    <div class="card-header">
                      <span>持仓市值</span>
                    </div>
                  </template>
                  <div class="card-content">
                    <p class="account-value">{{ accountInfo?.market_value || 0 }}</p>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="account-card">
                  <template #header>
                    <div class="card-header">
                      <span>可用资金</span>
                    </div>
                  </template>
                  <div class="card-content">
                    <p class="account-value">{{ accountInfo?.available_cash || 0 }}</p>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="account-card">
                  <template #header>
                    <div class="card-header">
                      <span>总盈亏</span>
                    </div>
                  </template>
                  <div class="card-content">
                    <p class="account-value" :class="{ 'profit': accountInfo?.total_profit > 0, 'loss': accountInfo?.total_profit < 0 }">
                      {{ accountInfo?.total_profit || 0 }}
                    </p>
                  </div>
                </el-card>
              </el-col>
            </el-row>

            <!-- 持仓明细 -->
            <h2 style="margin-top: 30px;">持仓明细</h2>
            <el-card shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>当前持仓股票</span>
                </div>
              </template>
              <div class="card-content">
                <el-table :data="holdings" style="width: 100%" stripe>
                  <el-table-column prop="symbol" label="股票代码" width="120">
                    <template #default="scope">
                      <el-link type="primary" @click="viewStockKline(scope.row.symbol, scope.row.name)">{{ scope.row.symbol }}</el-link>
                    </template>
                  </el-table-column>
                  <el-table-column prop="name" label="股票名称" width="150"></el-table-column>
                  <el-table-column prop="quantity" label="持仓数量" width="120"></el-table-column>
                  <el-table-column prop="cost_price" label="成本价" width="120"></el-table-column>
                  <el-table-column prop="current_price" label="当前价" width="120"></el-table-column>
                  <el-table-column prop="market_value" label="市值" width="120"></el-table-column>
                  <el-table-column prop="profit" label="盈亏" width="120">
                    <template #default="scope">
                      <span :class="{ 'profit': scope.row.profit > 0, 'loss': scope.row.profit < 0 }">
                        {{ scope.row.profit }}
                      </span>
                    </template>
                  </el-table-column>
                  <el-table-column prop="profit_rate" label="盈亏比例" width="120">
                    <template #default="scope">
                      <span :class="{ 'profit': scope.row.profit_rate > 0, 'loss': scope.row.profit_rate < 0 }">
                        {{ (scope.row.profit_rate * 100).toFixed(2) }}%
                      </span>
                    </template>
                  </el-table-column>
                </el-table>
              </div>
            </el-card>

            <!-- 交易记录 -->
            <h2 style="margin-top: 30px;">交易记录</h2>
            <el-card shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>最近交易记录</span>
                </div>
              </template>
              <div class="card-content">
                <el-table :data="transactions" style="width: 100%" stripe>
                  <el-table-column prop="date" label="交易日期" width="150"></el-table-column>
                  <el-table-column prop="type" label="交易类型" width="120"></el-table-column>
                  <el-table-column prop="symbol" label="股票代码" width="120">
                    <template #default="scope">
                      <el-link type="primary" @click="viewStockKline(scope.row.symbol, scope.row.name)">{{ scope.row.symbol }}</el-link>
                    </template>
                  </el-table-column>
                  <el-table-column prop="name" label="股票名称" width="150"></el-table-column>
                  <el-table-column prop="quantity" label="交易数量" width="120"></el-table-column>
                  <el-table-column prop="price" label="交易价格" width="120"></el-table-column>
                  <el-table-column prop="amount" label="交易金额" width="150"></el-table-column>
                </el-table>
              </div>
            </el-card>
          </div>

          <!-- 策略管理 -->
          <div v-if="activeMenu === 'strategies'" class="strategies-container">
            <h2>策略管理</h2>
            <el-button type="primary" @click="router.push('/strategy/create')" style="margin-bottom: 20px">
              新建策略
            </el-button>
            <el-card shadow="hover" style="margin-bottom: 20px">
              <template #header>
                <div class="card-header">
                  <span>策略实例</span>
                  <el-button type="info" @click="fetchStrategyInstances" style="float: right">
                    刷新列表
                  </el-button>
                </div>
              </template>
              <el-table :data="strategyInstances" style="width: 100%">
                <el-table-column prop="id" label="策略ID" width="200"></el-table-column>
                <el-table-column prop="name" label="策略名称" width="180"></el-table-column>
                <el-table-column prop="type" label="策略类型" width="180"></el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="{
                      'RUNNING': 'success',
                      'STOPPED': 'info',
                      'PAUSED': 'warning'
                    }[scope.row.status] || 'default'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="params" label="策略参数">
                  <template #default="scope">
                    <el-tag v-for="(value, key) in scope.row.params" :key="key" size="small" style="margin-right: 5px">
                      {{ key }}: {{ value }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作">
                  <template #default="scope">
                    <el-button type="primary" size="small" @click="runBacktest(scope.row)">
                      运行回测
                    </el-button>
                    <el-button 
                      :type="scope.row.status === 'RUNNING' ? 'warning' : 'success'" 
                      size="small" 
                      @click="scope.row.status === 'RUNNING' ? stopStrategy(scope.row) : startStrategy(scope.row)"
                      style="margin-left: 8px"
                    >
                      {{ scope.row.status === 'RUNNING' ? '停止' : '启动' }}
                    </el-button>
                    <el-button 
                      v-if="scope.row.status === 'RUNNING'" 
                      type="info" 
                      size="small" 
                      @click="pauseStrategy(scope.row)"
                      style="margin-left: 8px"
                    >
                      暂停
                    </el-button>
                    <el-button 
                      v-if="scope.row.status === 'PAUSED'" 
                      type="info" 
                      size="small" 
                      @click="resumeStrategy(scope.row)"
                      style="margin-left: 8px"
                    >
                      恢复
                    </el-button>
                    <el-button type="danger" size="small" @click="deleteStrategy(scope.row)" style="margin-left: 8px">
                      删除
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
          </div>

          <!-- 回测管理 -->
          <div v-if="activeMenu === 'backtest'" class="backtest-container">
            <h2>回测管理</h2>
            <el-button type="primary" @click="showBacktestDialog = true">创建回测任务</el-button>
            <el-table :data="backtestTasks" style="width: 100%" :row-key="task => task.id">
              <el-table-column prop="id" label="任务ID" width="180"></el-table-column>
              <el-table-column prop="strategy" label="策略名称" width="180"></el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'completed' ? 'success' : 'warning'">
                    {{ scope.row.status }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="创建时间"></el-table-column>
              <el-table-column label="操作">
                <template #default="scope">
                  <el-button type="info" size="small" @click="viewBacktestResult(scope.row.id)">
                    查看结果
                  </el-button>
                  <el-button type="danger" size="small" @click="deleteBacktestTask(scope.row.id)" style="margin-left: 8px;">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <!-- 投资组合 -->
          <div v-if="activeMenu === 'portfolio'" class="portfolio-container">
            <h2>投资组合管理</h2>
            <el-button type="primary" @click="showPortfolioDialog = true">创建投资组合</el-button>
            <el-table :data="portfolios" style="width: 100%" :row-key="portfolio => portfolio.id">
              <el-table-column prop="name" label="组合名称" width="180"></el-table-column>
              <el-table-column prop="strategies" label="包含策略">
                <template #default="scope">
                  <el-tag v-for="strategy in scope.row.strategies" :key="strategy" size="small">
                    {{ strategy }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作">
                <template #default="scope">
                  <el-button type="info" size="small" @click="viewPortfolioDetails(scope.row.id)">
                    查看详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <!-- 股票K线 -->
          <div v-if="activeMenu === 'stock'" class="stock-container">
            <h2>股票K线图</h2>
            <el-row :gutter="20" style="margin-bottom: 20px">
              <el-col :span="6">
                <el-form :model="stockForm" label-width="80px">
                  <el-form-item label="股票代码">
                    <el-select v-model="stockForm.symbol" placeholder="请选择股票" @change="fetchStockData">
                      <el-option v-for="stock in stockList" :key="stock.symbol" :label="stock.name" :value="stock.symbol"></el-option>
                    </el-select>
                  </el-form-item>
                  <el-form-item label="时间周期">
                    <el-select v-model="stockForm.period" placeholder="请选择周期" @change="fetchStockData">
                      <el-option label="日线" value="1d"></el-option>
                      <el-option label="周线" value="1w"></el-option>
                      <el-option label="月线" value="1M"></el-option>
                    </el-select>
                  </el-form-item>
                  <el-form-item label="日期范围">
                    <el-date-picker
                      v-model="stockForm.date_range"
                      type="daterange"
                      range-separator="至"
                      start-placeholder="开始日期"
                      end-placeholder="结束日期"
                      format="YYYY-MM-DD"
                      value-format="YYYY-MM-DD"
                      @change="fetchStockData"
                    ></el-date-picker>
                  </el-form-item>
                </el-form>
              </el-col>
            </el-row>
            <el-card shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>{{ selectedStockName }} ({{ stockForm.symbol }}) K线图</span>
                </div>
              </template>
              <div ref="klineChart" class="chart-container" style="width: 100%; height: 500px;"></div>
            </el-card>
          </div>

          <!-- 我的持仓 -->
          <div v-if="activeMenu === 'holdings'" class="holdings-container">
            <h2>我的持仓</h2>
            <el-card shadow="hover" style="margin-bottom: 20px">
              <template #header>
                <div class="card-header">
                  <span>账户概览</span>
                  <el-button type="primary" @click="fetchHoldings" style="float: right">刷新持仓</el-button>
                </div>
              </template>
              <el-row :gutter="20">
                <el-col :span="6">
                  <el-statistic title="账户总资产" :value="accountOverview?.total_assets || 0" :precision="2">
                    <template #suffix>元</template>
                  </el-statistic>
                </el-col>
                <el-col :span="6">
                  <el-statistic title="持仓市值" :value="accountOverview?.holdings_value || 0" :precision="2">
                    <template #suffix>元</template>
                  </el-statistic>
                </el-col>
                <el-col :span="6">
                  <el-statistic title="可用资金" :value="accountOverview?.available_cash || 0" :precision="2">
                    <template #suffix>元</template>
                  </el-statistic>
                </el-col>
                <el-col :span="6">
                  <el-statistic title="总盈亏" :value="accountOverview?.total_pnl || 0" :precision="2">
                    <template #suffix>
                      <span :class="(accountOverview?.total_pnl || 0) >= 0 ? 'profit' : 'loss'">元</span>
                    </template>
                  </el-statistic>
                </el-col>
              </el-row>
            </el-card>
            
            <el-card shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>持仓明细</span>
                </div>
              </template>
              <el-table :data="holdings" style="width: 100%">
                <el-table-column prop="symbol" label="股票代码" width="120">
                  <template #default="scope">
                    <el-link type="primary" @click="viewStockKline(scope.row.symbol, scope.row.name)">{{ scope.row.symbol }}</el-link>
                  </template>
                </el-table-column>
                <el-table-column prop="name" label="股票名称" width="120">
                  <template #default="scope">
                    <el-link type="primary" @click="viewStockKline(scope.row.symbol, scope.row.name)">{{ scope.row.name }}</el-link>
                  </template>
                </el-table-column>
                <el-table-column prop="quantity" label="持仓数量" width="100"></el-table-column>
                <el-table-column prop="cost_price" label="成本价" width="100">
                  <template #default="scope">
                    {{ scope.row.cost_price.toFixed(2) }}
                  </template>
                </el-table-column>
                <el-table-column prop="current_price" label="当前价" width="100">
                  <template #default="scope">
                    {{ scope.row.current_price.toFixed(2) }}
                  </template>
                </el-table-column>
                <el-table-column prop="market_value" label="市值" width="120">
                  <template #default="scope">
                    {{ scope.row.market_value.toFixed(2) }}
                  </template>
                </el-table-column>
                <el-table-column prop="pnl" label="盈亏" width="100">
                  <template #default="scope">
                    <span :class="scope.row.pnl >= 0 ? 'profit' : 'loss'">
                      {{ scope.row.pnl.toFixed(2) }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="pnl_percent" label="盈亏比例" width="120">
                  <template #default="scope">
                    <span :class="scope.row.pnl_percent >= 0 ? 'profit' : 'loss'">
                      {{ scope.row.pnl_percent.toFixed(2) }}%
                    </span>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="150">
                  <template #default="scope">
                    <el-button type="primary" size="small" @click="openTradeDialog(scope.row, 'buy')">
                      买入
                    </el-button>
                    <el-button type="danger" size="small" @click="openTradeDialog(scope.row, 'sell')">
                      卖出
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
            <div class="trade-actions" style="margin-top: 20px;">
              <el-button type="primary" @click="openTradeDialog(null, 'buy')">
                买入新股票
              </el-button>
            </div>
          </div>
          
          <!-- 策略模拟 -->
          <div v-if="activeMenu === 'strategy-simulate'" class="strategy-simulate-container">
            <h2>策略模拟</h2>
            <el-card shadow="hover" style="margin-bottom: 20px">
              <template #header>
                <div class="card-header">
                  <span>模拟参数</span>
                </div>
              </template>
              <el-form :model="simulateForm" label-width="120px">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="策略选择">
                      <el-select v-model="simulateForm.strategy" placeholder="请选择策略">
                        <el-option label="移动平均线策略" value="MAStrategy"></el-option>
                        <el-option label="RSI策略" value="RSIStrategy"></el-option>
                      </el-select>
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="股票代码">
                      <el-input v-model="simulateForm.symbol" placeholder="请输入股票代码"></el-input>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="日期范围">
                      <el-date-picker
                        v-model="simulateForm.dateRange"
                        type="daterange"
                        range-separator="至"
                        start-placeholder="开始日期"
                        end-placeholder="结束日期"
                        style="width: 100%"
                      ></el-date-picker>
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="初始资金">
                      <el-input-number v-model="simulateForm.initialCash" :min="10000" :max="10000000" :step="10000" style="width: 100%"></el-input-number>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row>
                  <el-col :span="24" style="text-align: center;">
                    <el-button type="primary" size="large" @click="runStrategySimulate" :loading="simulateLoading">
                      运行模拟
                    </el-button>
                  </el-col>
                </el-row>
              </el-form>
            </el-card>
            
            <!-- 模拟结果 -->
            <div v-if="simulateResult" class="simulate-result">
              <el-card shadow="hover" style="margin-bottom: 20px">
                <template #header>
                  <div class="card-header">
                    <span>绩效指标</span>
                  </div>
                </template>
                <el-row :gutter="20">
                  <el-col :span="6">
                    <el-statistic title="初始资金" :value="simulateResult.initial_cash" :precision="2">
                      <template #suffix>元</template>
                    </el-statistic>
                  </el-col>
                  <el-col :span="6">
                    <el-statistic title="最终价值" :value="simulateResult.final_value" :precision="2">
                      <template #suffix>元</template>
                    </el-statistic>
                  </el-col>
                  <el-col :span="6">
                    <el-statistic title="总收益率" :value="simulateResult.total_return" :precision="2">
                      <template #suffix>%</template>
                    </el-statistic>
                  </el-col>
                  <el-col :span="6">
                    <el-statistic title="最大回撤" :value="simulateResult.max_drawdown" :precision="2">
                      <template #suffix>%</template>
                    </el-statistic>
                  </el-col>
                </el-row>
              </el-card>
              
              <el-card shadow="hover" style="margin-bottom: 20px">
                <template #header>
                  <div class="card-header">
                    <span>权益曲线</span>
                  </div>
                </template>
                <div ref="equityChart" class="chart-container" style="width: 100%; height: 400px;"></div>
              </el-card>
              
              <el-card shadow="hover">
                <template #header>
                  <div class="card-header">
                    <span>交易记录</span>
                  </div>
                </template>
                <el-table :data="simulateResult.trades" style="width: 100%">
                  <el-table-column prop="date" label="日期" width="120"></el-table-column>
                  <el-table-column prop="type" label="类型" width="80">
                    <template #default="scope">
                      <el-tag :type="scope.row.type === 'buy' ? 'success' : 'danger'">{{ scope.row.type === 'buy' ? '买入' : '卖出' }}</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="price" label="价格" width="100"></el-table-column>
                  <el-table-column prop="quantity" label="数量" width="100"></el-table-column>
                  <el-table-column prop="value" label="金额" width="120"></el-table-column>
                </el-table>
              </el-card>
            </div>
          </div>
          
          <!-- 策略运行 -->
          <div v-if="activeMenu === 'strategy-run'" class="strategy-run-container">
            <h2>策略运行</h2>
            <el-card shadow="hover" style="margin-bottom: 20px">
              <template #header>
                <div class="card-header">
                  <span>运行参数</span>
                </div>
              </template>
              <el-form :model="runForm" label-width="120px">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="策略选择">
                      <el-select v-model="runForm.strategy" placeholder="请选择策略">
                        <el-option label="移动平均线策略" value="MAStrategy"></el-option>
                        <el-option label="RSI策略" value="RSIStrategy"></el-option>
                      </el-select>
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="股票代码">
                      <el-input v-model="runForm.symbol" placeholder="请输入股票代码"></el-input>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="券商选择">
                      <el-select v-model="runForm.broker" placeholder="请选择券商">
                        <el-option label="JoinQuant" value="joinquant"></el-option>
                      </el-select>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row>
                  <el-col :span="24" style="text-align: center;">
                    <el-button type="primary" size="large" @click="runStrategy" :loading="runLoading">
                      运行策略
                    </el-button>
                  </el-col>
                </el-row>
              </el-form>
            </el-card>
            
            <!-- 运行结果 -->
            <div v-if="runResult" class="run-result">
              <el-card shadow="hover">
                <template #header>
                  <div class="card-header">
                    <span>运行结果</span>
                  </div>
                </template>
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="状态">
                    <el-tag :type="runResult.success ? 'success' : 'danger'">
                      {{ runResult.success ? '成功' : '失败' }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="消息">
                    {{ runResult.message }}
                  </el-descriptions-item>
                  <el-descriptions-item label="策略" v-if="runResult.strategy">
                    {{ runResult.strategy }}
                  </el-descriptions-item>
                  <el-descriptions-item label="股票" v-if="runResult.symbol">
                    {{ runResult.symbol }}
                  </el-descriptions-item>
                  <el-descriptions-item label="信号" v-if="runResult.latest_signal !== undefined">
                    <el-tag :type="runResult.latest_signal === 1 ? 'success' : runResult.latest_signal === -1 ? 'danger' : 'info'">
                      {{ runResult.latest_signal === 1 ? '买入' : runResult.latest_signal === -1 ? '卖出' : '无信号' }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="最新价格" v-if="runResult.latest_price">
                    {{ runResult.latest_price }} 元
                  </el-descriptions-item>
                  <el-descriptions-item label="当前持仓" v-if="runResult.current_holding">
                    {{ runResult.current_holding ? '有' : '无' }}
                  </el-descriptions-item>
                  <el-descriptions-item label="交易结果" v-if="runResult.trade_result">
                    <div v-if="runResult.trade_result">
                      <p>交易类型: {{ runResult.trade_result.type === 'buy' ? '买入' : '卖出' }}</p>
                      <p v-if="runResult.trade_result.amount">数量: {{ runResult.trade_result.amount }}</p>
                      <p v-if="runResult.trade_result.price">价格: {{ runResult.trade_result.price }} 元</p>
                    </div>
                    <div v-else>无交易</div>
                  </el-descriptions-item>
                </el-descriptions>
              </el-card>
            </div>
          </div>
        </el-main>
      </el-container>
    </main>
    <footer class="app-footer">
      <p>© 2024 量化交易系统</p>
    </footer>

    <!-- 回测任务对话框 -->
    <el-dialog
      v-model="showBacktestDialog"
      title="创建回测任务"
      width="500px"
    >
      <el-form :model="backtestForm" label-width="80px">
        <el-form-item label="策略名称">
          <el-select v-model="backtestForm.strategy" placeholder="请选择策略">
            <el-option v-for="strategy in strategies" :key="strategy" :label="strategy" :value="strategy"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="初始资金">
          <el-input v-model.number="backtestForm.initial_cash" placeholder="请输入初始资金"></el-input>
        </el-form-item>
        <el-form-item label="回测周期">
          <el-date-picker
            v-model="backtestForm.date_range"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          ></el-date-picker>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showBacktestDialog = false">取消</el-button>
          <el-button type="primary" @click="submitBacktestTask">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 投资组合对话框 -->
    <el-dialog
      v-model="showPortfolioDialog"
      title="创建投资组合"
      width="500px"
    >
      <el-form :model="portfolioForm" label-width="80px">
        <el-form-item label="组合名称">
          <el-input v-model="portfolioForm.name" placeholder="请输入组合名称"></el-input>
        </el-form-item>
        <el-form-item label="选择策略">
          <el-select
            v-model="portfolioForm.strategies"
            multiple
            placeholder="请选择策略"
            style="width: 100%"
          >
            <el-option v-for="strategy in strategies" :key="strategy" :label="strategy" :value="strategy"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="初始资金">
          <el-input v-model.number="portfolioForm.initial_cash" placeholder="请输入初始资金"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showPortfolioDialog = false">取消</el-button>
          <el-button type="primary" @click="submitPortfolio">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 回测结果对话框 -->
    <el-dialog
      v-model="showBacktestResultDialog"
      :title="`回测结果 - ${selectedBacktestResult?.strategy}`"
      width="800px"
    >
      <div v-if="selectedBacktestResult" class="backtest-result">
        <h3>绩效指标</h3>
        <el-table :data="backtestResultMetrics" style="width: 100%">
          <el-table-column prop="name" label="指标名称" width="180"></el-table-column>
          <el-table-column prop="value" label="指标值"></el-table-column>
        </el-table>
        <h3 style="margin-top: 20px">权益曲线</h3>
        <div ref="equityChart" class="chart-container" style="width: 100%; height: 400px;"></div>
      </div>
    </el-dialog>

    <!-- 投资组合详情对话框 -->
    <el-dialog
      v-model="showPortfolioDetailsDialog"
      :title="`投资组合详情 - ${selectedPortfolio?.name}`"
      width="800px"
    >
      <div v-if="selectedPortfolio" class="portfolio-details">
        <h3>组合绩效</h3>
        <el-table :data="portfolioMetrics" style="width: 100%">
          <el-table-column prop="name" label="指标名称" width="180"></el-table-column>
          <el-table-column prop="value" label="指标值"></el-table-column>
        </el-table>
        <h3 style="margin-top: 20px">策略表现</h3>
        <el-table :data="selectedPortfolio.strategy_performance" style="width: 100%">
          <el-table-column prop="strategy" label="策略名称" width="180"></el-table-column>
          <el-table-column prop="total_return" label="总收益"></el-table-column>
          <el-table-column prop="sharpe_ratio" label="夏普比率"></el-table-column>
          <el-table-column prop="max_drawdown" label="最大回撤"></el-table-column>
        </el-table>
      </div>
    </el-dialog>

    <!-- 交易对话框 -->
    <el-dialog
      v-model="showTradeDialog"
      :title="tradeForm.type === 'buy' ? '买入股票' : '卖出股票'"
      width="500px"
    >
      <el-form :model="tradeForm" label-width="80px">
        <el-form-item label="股票代码">
          <el-input v-model="tradeForm.symbol" placeholder="请输入股票代码" :disabled="tradeForm.name !== ''"></el-input>
        </el-form-item>
        <el-form-item label="股票名称">
          <el-input v-model="tradeForm.name" placeholder="请输入股票名称" :disabled="tradeForm.symbol !== ''"></el-input>
        </el-form-item>
        <el-form-item label="交易类型">
          <el-radio-group v-model="tradeForm.type">
            <el-radio label="buy">买入</el-radio>
            <el-radio label="sell">卖出</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="价格">
          <el-input v-model.number="tradeForm.price" type="number" placeholder="请输入交易价格"></el-input>
        </el-form-item>
        <el-form-item label="数量">
          <el-input v-model.number="tradeForm.amount" type="number" placeholder="请输入交易数量"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showTradeDialog = false">取消</el-button>
          <el-button type="primary" @click="submitTrade">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 订单状态对话框 -->
    <el-dialog
      v-model="showOrderStatusDialog"
      title="订单状态"
      width="500px"
    >
      <div v-if="orderStatus" class="order-status">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="订单ID">{{ orderStatus.order_id }}</el-descriptions-item>
          <el-descriptions-item label="股票代码">{{ orderStatus.symbol }}</el-descriptions-item>
          <el-descriptions-item label="交易类型">{{ orderStatus.type === 'buy' ? '买入' : '卖出' }}</el-descriptions-item>
          <el-descriptions-item label="价格">{{ orderStatus.price }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ orderStatus.amount }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ orderStatus.status }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ orderStatus.created_at }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <div v-else>
        <el-empty description="暂无订单信息"></el-empty>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showOrderStatusDialog = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
      
      <!-- 策略创建对话框 -->
    <el-dialog
      v-model="showStrategyCreateDialog"
      :title="editingStrategy ? '编辑策略' : '新建策略'"
      width="500px"
    >
      <el-form :model="strategyForm" label-width="100px">
        <el-form-item label="策略名称">
          <el-input v-model="strategyForm.name" placeholder="请输入策略名称"></el-input>
        </el-form-item>
        <el-form-item label="策略类型">
          <el-select v-model="strategyForm.type" placeholder="请选择策略类型">
            <el-option label="移动平均线策略" value="MAStrategy"></el-option>
            <el-option label="RSI策略" value="RSIStrategy"></el-option>
            <el-option label="自定义策略" value="CustomStrategy"></el-option>
          </el-select>
        </el-form-item>
        <template v-if="strategyForm.type === 'CustomStrategy'">
          <el-form-item label="策略代码">
            <el-input
              v-model="strategyForm.code"
              type="textarea"
              :rows="8"
              placeholder="请输入聚宽格式的策略代码"
              style="font-family: monospace; font-size: 14px;"
            ></el-input>
            <div style="margin-top: 10px; font-size: 12px; color: #909399;">
              参考聚宽策略格式：
              <pre style="margin-top: 5px; padding: 10px; background: #f5f7fa; border-radius: 4px; font-size: 12px;">
class Strategy():
    def __init__(self):
        pass
    
    def next(self, data):
        # 策略逻辑
        pass</pre>
            </div>
          </el-form-item>
        </template>
        <template v-else-if="strategyForm.type === 'MAStrategy'">
          <el-form-item label="短期窗口">
            <el-input-number v-model="strategyForm.params.short_window" :min="1" :max="100" @change="updateStrategyParams"></el-input-number>
          </el-form-item>
          <el-form-item label="长期窗口">
            <el-input-number v-model="strategyForm.params.long_window" :min="1" :max="200" @change="updateStrategyParams"></el-input-number>
          </el-form-item>
        </template>
        <template v-else-if="strategyForm.type === 'RSIStrategy'">
          <el-form-item label="RSI周期">
            <el-input-number v-model="strategyForm.params.period" :min="1" :max="50" @change="updateStrategyParams"></el-input-number>
          </el-form-item>
          <el-form-item label="超买阈值">
            <el-input-number v-model="strategyForm.params.overbought" :min="50" :max="100" @change="updateStrategyParams"></el-input-number>
          </el-form-item>
          <el-form-item label="超卖阈值">
            <el-input-number v-model="strategyForm.params.oversold" :min="0" :max="50" @change="updateStrategyParams"></el-input-number>
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showStrategyCreateDialog = false">取消</el-button>
          <el-button type="primary" @click="saveStrategy">确定</el-button>
        </span>
      </template>
    </el-dialog>
      
      <!-- 模拟交易对话框 -->
    <el-dialog
      v-model="showSimulateTradeDialog"
      title="新建模拟交易"
      width="500px"
    >
      <el-form :model="simulateTradeForm" label-width="100px">
        <el-form-item label="交易名称">
          <el-input v-model="simulateTradeForm.name" placeholder="请输入交易名称"></el-input>
        </el-form-item>
        <el-form-item label="选择策略">
          <el-select v-model="simulateTradeForm.strategy" placeholder="请选择一个策略">
            <el-option label="移动平均线策略" value="MAStrategy"></el-option>
            <el-option label="RSI策略" value="RSIStrategy"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="选择回测">
          <el-select v-model="simulateTradeForm.backtest" placeholder="请选择一个回测">
            <el-option label="回测结果1" value="backtest1"></el-option>
            <el-option label="回测结果2" value="backtest2"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="初始资金">
          <el-input v-model.number="simulateTradeForm.initial_cash" placeholder="请输入初始资金"></el-input>
        </el-form-item>
        <el-form-item label="运行频率">
          <el-select v-model="simulateTradeForm.frequency" placeholder="请选择运行频率">
            <el-option label="每天" value="daily"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="simulateTradeForm.start_date" type="date" placeholder="选择日期"></el-date-picker>
        </el-form-item>
        <el-form-item label="模拟交易位">
          <el-select v-model="simulateTradeForm.trade_position" placeholder="请选择模拟交易位">
            <el-option label="2026-03-03到期" value="position1"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showSimulateTradeDialog = false">取消</el-button>
          <el-button type="primary" @click="saveSimulateTrade">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import * as echarts from 'echarts'

import { House, Document, DataAnalysis, Collection, TrendCharts, Setting, Coin, Money, Star } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()

// 状态管理
const activeMenu = ref('dashboard')
const activeNav = ref('home')
const userAvatar = ref('https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png')
const userName = ref('gushenlialle')
const strategies = ref([])
const backtestTasks = ref([])
const portfolios = ref([])
const bestPortfolio = ref(null)
const myStrategies = ref([])
const researchFiles = ref([])

// 股票相关数据
const stockList = ref([
  { symbol: 'AAPL', name: '苹果' },
  { symbol: 'MSFT', name: '微软' },
  { symbol: 'GOOGL', name: '谷歌' },
  { symbol: 'AMZN', name: '亚马逊' },
  { symbol: 'TSLA', name: '特斯拉' }
])
const selectedStockName = ref('')

// 持仓相关数据
const holdings = ref([])
const accountOverview = ref({
  total_assets: 0,
  holdings_value: 0,
  available_cash: 0,
  total_pnl: 0,
  total_pnl_percent: 0
})

// 账号信息
const accountInfo = ref({
  total_asset: 0,
  market_value: 0,
  available_cash: 0,
  total_profit: 0
})

// 交易记录数据
const transactions = ref([])

// 对话框状态
const showBacktestDialog = ref(false)
const showPortfolioDialog = ref(false)
const showBacktestResultDialog = ref(false)
const showPortfolioDetailsDialog = ref(false)
const showTradeDialog = ref(false)
const showOrderStatusDialog = ref(false)

// 表单数据
const backtestForm = ref({
  strategy: '',
  initial_cash: 100000,
  date_range: []
})

const portfolioForm = ref({
  name: '',
  strategies: [],
  initial_cash: 100000
})

const stockForm = ref({
  symbol: 'AAPL',
  period: '1d',
  date_range: []
})

// 交易相关数据
const tradeForm = ref({
  symbol: '',
  name: '',
  type: 'buy',
  price: 0,
  amount: 0
})

// 订单状态数据
const orderStatus = ref(null)

// 策略管理相关数据
const strategyList = ref([])

// 处理策略点击事件
const handleStrategyClick = (row) => {
  router.push(`/strategy/${row.id}`)
}
const strategyInstances = ref([])
const showStrategyCreateDialog = ref(false)
const editingStrategy = ref(null)
const strategyForm = ref({
  name: '',
  type: 'MAStrategy',
  params: {
    short_window: 10,
    long_window: 20
  },
  code: '' // 聚宽格式的策略代码
})

// 模拟交易相关数据
const simulateTradeForm = ref({
  name: '模拟交易-1',
  strategy: '',
  backtest: '',
  initial_cash: 10000,
  frequency: 'daily',
  start_date: new Date(),
  trade_position: ''
})
const showSimulateTradeDialog = ref(false)

// 策略模拟相关数据
const simulateForm = ref({
  strategy: 'MAStrategy',
  symbol: 'AAPL',
  initial_cash: 100000,
  date_range: []
})
const simulateLoading = ref(false)
const simulateResult = ref(null)

// 策略运行相关数据
const runForm = ref({
  strategy: 'MAStrategy',
  symbol: 'AAPL',
  broker: 'joinquant'
})
const runLoading = ref(false)
const runResult = ref(null)

// 选中的结果
const selectedBacktestResult = ref(null)
const selectedPortfolio = ref(null)
const backtestResultMetrics = ref([])
const portfolioMetrics = ref([])
const stockData = ref(null)

// 图表引用
const equityChart = ref(null)
const klineChart = ref(null)
const strategySimulateChart = ref(null)

// 定时器
let klineRefreshTimer = null

// 策略管理相关函数
const fetchStrategies = async () => {
  try {
    const response = await axios.get('/api/strategy/list')
    if (response.data.success) {
      strategyList.value = response.data.strategies
    }
  } catch (error) {
    console.error('获取策略列表失败:', error)
  }
}

// 获取策略实例列表
const fetchStrategyInstances = async () => {
  try {
    const response = await axios.get('/api/strategy/instances')
    if (response.data.success) {
      strategyInstances.value = response.data.instances
    }
  } catch (error) {
    console.error('获取策略实例列表失败:', error)
  }
}

const openStrategyDialog = () => {
  editingStrategy.value = null
  strategyForm.value = {
    name: '',
    type: 'MAStrategy',
    params: {
      short_window: 10,
      long_window: 20
    },
    code: ''
  }
  showStrategyCreateDialog.value = true
}

const editStrategy = (strategy) => {
  editingStrategy.value = strategy
  strategyForm.value = {
    name: strategy.name,
    type: strategy.type,
    params: { ...strategy.params },
    code: strategy.code || ''
  }
  showStrategyCreateDialog.value = true
}

// 更新策略参数
const updateStrategyParams = () => {
  // 可以在这里添加参数验证逻辑
  console.log('策略参数已更新:', strategyForm.value.params)
}

const saveStrategy = async () => {
  if (!strategyForm.value.name) {
    ElMessage.error('请输入策略名称')
    return
  }
  
  if (strategyForm.value.type === 'CustomStrategy' && !strategyForm.value.code) {
    ElMessage.error('请输入策略代码')
    return
  }
  
  try {
    const response = await axios.post('/api/strategy/create', {
      name: strategyForm.value.name, // 使用用户输入的策略名称
      type: strategyForm.value.type, // 策略类型
      params: strategyForm.value.params,
      code: strategyForm.value.code // 聚宽格式的策略代码
    })
    
    if (response.data.success) {
      ElMessage.success(editingStrategy.value ? '策略编辑成功' : '策略创建成功')
      // 重新获取策略实例列表
      await fetchStrategyInstances()
      showStrategyCreateDialog.value = false
    } else {
      ElMessage.error(response.data.message || '操作失败')
    }
  } catch (error) {
    console.error('保存策略失败:', error)
    ElMessage.error('保存策略失败')
  }
}

// 保存模拟交易
const saveSimulateTrade = async () => {
  if (!simulateTradeForm.value.name) {
    ElMessage.error('请输入交易名称')
    return
  }
  
  if (!simulateTradeForm.value.strategy) {
    ElMessage.error('请选择策略')
    return
  }
  
  try {
    // 模拟保存模拟交易
    console.log('保存模拟交易:', simulateTradeForm.value)
    
    // 显示成功消息
    ElMessage.success('模拟交易创建成功')
    
    // 关闭对话框
    showSimulateTradeDialog.value = false
    
    // 重置表单
    simulateTradeForm.value = {
      name: '',
      strategy: '',
      backtest: '',
      initial_cash: 10000,
      frequency: 'daily',
      start_date: new Date(),
      trade_position: ''
    }
  } catch (error) {
    console.error('保存模拟交易失败:', error)
    ElMessage.error('保存模拟交易失败')
  }
}

const deleteStrategy = (strategy) => {
  ElMessageBox.confirm(`确定要删除策略 ${strategy.name} 吗？`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const response = await axios.delete(`/api/strategy/${strategy.id}`)
      
      if (response.data.success) {
        ElMessage.success('策略删除成功')
        // 重新获取策略实例列表
        await fetchStrategyInstances()
      } else {
        ElMessage.error(response.data.message || '删除失败')
      }
    } catch (error) {
      console.error('删除策略失败:', error)
      ElMessage.error('删除策略失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 启动策略
const startStrategy = async (strategy) => {
  try {
    const response = await axios.post(`/api/strategy/${strategy.id}/start`)
    if (response.data.success) {
      ElMessage.success('策略启动成功')
      await fetchStrategyInstances()
    } else {
      ElMessage.error(response.data.message || '启动失败')
    }
  } catch (error) {
    console.error('启动策略失败:', error)
    ElMessage.error('启动策略失败')
  }
}

// 停止策略
const stopStrategy = async (strategy) => {
  try {
    const response = await axios.post(`/api/strategy/${strategy.id}/stop`)
    if (response.data.success) {
      ElMessage.success('策略停止成功')
      await fetchStrategyInstances()
    } else {
      ElMessage.error(response.data.message || '停止失败')
    }
  } catch (error) {
    console.error('停止策略失败:', error)
    ElMessage.error('停止策略失败')
  }
}

// 暂停策略
const pauseStrategy = async (strategy) => {
  try {
    const response = await axios.post(`/api/strategy/${strategy.id}/pause`)
    if (response.data.success) {
      ElMessage.success('策略暂停成功')
      await fetchStrategyInstances()
    } else {
      ElMessage.error(response.data.message || '暂停失败')
    }
  } catch (error) {
    console.error('暂停策略失败:', error)
    ElMessage.error('暂停策略失败')
  }
}

// 恢复策略
const resumeStrategy = async (strategy) => {
  try {
    const response = await axios.post(`/api/strategy/${strategy.id}/resume`)
    if (response.data.success) {
      ElMessage.success('策略恢复成功')
      await fetchStrategyInstances()
    } else {
      ElMessage.error(response.data.message || '恢复失败')
    }
  } catch (error) {
    console.error('恢复策略失败:', error)
    ElMessage.error('恢复策略失败')
  }
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('token')
  router.push('/login')
}

// 初始化
// 模拟数据
const mockMyStrategies = [
  { id: 1, name: '小市值策略', compileCount: 0, backtestCount: 0 },
  { id: 2, name: '双均线策略', compileCount: 0, backtestCount: 0 },
  { id: 3, name: '银行股轮动策略', compileCount: 0, backtestCount: 0 },
  { id: 4, name: '低估值选股策略', compileCount: 0, backtestCount: 0 },
  { id: 5, name: 'Dual_Thrust策略一股指期货', compileCount: 0, backtestCount: 0 }
]

const mockResearchFiles = [
  { id: 1, name: '新手指引.ipynb', lastModified: '2026-02-01' },
  { id: 2, name: '新手教程—Pandas库使用示例.ipynb', lastModified: '2026-02-01' },
  { id: 3, name: '新手教程—Seaborn库使用示例.ipynb', lastModified: '2026-02-01' },
  { id: 4, name: '新手教程—收益率计算.ipynb', lastModified: '2026-02-01' },
  { id: 5, name: '新手教程—财务数据.ipynb', lastModified: '2026-02-01' }
]

onMounted(async () => {
  fetchSystemInfo()
  // 获取策略列表
  await fetchStrategies()
  // 获取策略实例列表
  await fetchStrategyInstances()
  // 设置默认股票名称
  const defaultStock = stockList.value.find(stock => stock.symbol === stockForm.value.symbol)
  if (defaultStock) {
    selectedStockName.value = defaultStock.name
  }
  // 获取默认股票数据
  fetchStockData()
  // 获取账号信息
  fetchAccountInfo()
  // 获取持仓数据
  fetchHoldings()
  // 获取交易记录
  fetchTransactions()
  
  // 加载模拟数据
  myStrategies.value = mockMyStrategies
  researchFiles.value = mockResearchFiles
})

// 监听选中的回测结果，更新图表
watch(selectedBacktestResult, (newResult) => {
  if (newResult && newResult.equity_curve) {
    setTimeout(() => {
      renderEquityChart(newResult.equity_curve)
    }, 100)
  }
})

// 监听菜单变化，控制K线图自动刷新
watch(activeMenu, (newMenu) => {
  // 清除之前的定时器
  if (klineRefreshTimer) {
    clearInterval(klineRefreshTimer)
    klineRefreshTimer = null
  }
  
  // 当切换到K线图页面时，开始1分钟自动刷新
  if (newMenu === 'stock-kline') {
    klineRefreshTimer = setInterval(() => {
      fetchStockData()
    }, 60000) // 60000毫秒 = 1分钟
  }
})

// 获取系统信息
const fetchSystemInfo = async () => {
  try {
    const response = await axios.get('/api/system_info')
    strategies.value = response.data.strategies
    backtestTasks.value = response.data.backtest_tasks
    portfolios.value = response.data.portfolios
    
    // 找出最佳投资组合
    if (portfolios.value.length > 0) {
      bestPortfolio.value = portfolios.value.reduce((best, current) => {
        return (current.portfolio_metrics?.total_return || 0) > (best.portfolio_metrics?.total_return || 0) ? current : best
      })
    }
  } catch (error) {
    console.error('获取系统信息失败:', error)
  }
}

// 菜单选择处理
const handleMenuSelect = (key) => {
  activeMenu.value = key
  
  // 当切换到仪表盘页面时，刷新数据
  if (key === 'dashboard') {
    fetchAccountInfo()
    fetchHoldings()
    fetchTransactions()
  }
  // 当切换到股票K线菜单时，确保K线图正确渲染
  if (key === 'stock' && stockData.value) {
    setTimeout(renderKlineChart, 100)
  }
}

// 运行回测
const runBacktest = async (strategy) => {
  backtestForm.value.strategy = strategy
  showBacktestDialog.value = true
}

// 提交回测任务
const submitBacktestTask = async () => {
  try {
    const response = await axios.post('/api/backtest/create', {
      strategy_name: backtestForm.value.strategy,
      initial_cash: backtestForm.value.initial_cash,
      start_date: backtestForm.value.date_range[0],
      end_date: backtestForm.value.date_range[1]
    })
    
    if (response.data.success) {
      // 运行回测
      const runResponse = await axios.post('/api/backtest/run', {
        task_id: response.data.task_id
      })
      
      if (runResponse.data.success) {
        ElMessage.success('回测任务已开始运行')
        // 刷新数据
        setTimeout(fetchSystemInfo, 1000)
      }
    }
    
    showBacktestDialog.value = false
    // 重置表单
    backtestForm.value = {
      strategy: '',
      initial_cash: 100000,
      date_range: []
    }
  } catch (error) {
    console.error('提交回测任务失败:', error)
    ElMessage.error('提交回测任务失败')
  }
}

// 查看回测结果
const viewBacktestResult = async (taskId) => {
  try {
    const response = await axios.get(`/api/backtest/result/${taskId}`)
    if (response.data.success) {
      selectedBacktestResult.value = response.data.result
      // 转换指标为表格格式
      backtestResultMetrics.value = Object.entries(selectedBacktestResult.value.metrics).map(([key, value]) => ({
        name: key,
        value: value
      }))
      showBacktestResultDialog.value = true
    }
  } catch (error) {
    console.error('获取回测结果失败:', error)
  }
}

// 删除回测任务
const deleteBacktestTask = async (taskId) => {
  try {
    const response = await axios.delete(`/api/backtest/delete`, {
      data: { task_id: taskId }
    })
    
    if (response.data.success) {
      ElMessage.success('回测任务已删除')
      // 刷新数据
      fetchSystemInfo()
    }
  } catch (error) {
    console.error('删除回测任务失败:', error)
    ElMessage.error('删除回测任务失败')
  }
}

// 提交投资组合
const submitPortfolio = async () => {
  try {
    const response = await axios.post('/api/portfolio/create', {
      portfolio_name: portfolioForm.value.name,
      strategies: portfolioForm.value.strategies,
      initial_cash: portfolioForm.value.initial_cash
    })
    
    if (response.data.success) {
      ElMessage.success('投资组合创建成功')
      // 刷新数据
      fetchSystemInfo()
    }
    
    showPortfolioDialog.value = false
    // 重置表单
    portfolioForm.value = {
      name: '',
      strategies: [],
      initial_cash: 100000
    }
  } catch (error) {
    console.error('创建投资组合失败:', error)
    ElMessage.error('创建投资组合失败')
  }
}

// 查看投资组合详情
const viewPortfolioDetails = async (portfolioId) => {
  try {
    const response = await axios.get(`/api/portfolio/${portfolioId}`)
    if (response.data.success) {
      selectedPortfolio.value = response.data.portfolio
      // 转换指标为表格格式
      portfolioMetrics.value = Object.entries(selectedPortfolio.value.portfolio_metrics).map(([key, value]) => ({
        name: key,
        value: value
      }))
      showPortfolioDetailsDialog.value = true
    }
  } catch (error) {
    console.error('获取投资组合详情失败:', error)
  }
}

// 渲染权益曲线
const renderEquityChart = (equityCurve) => {
  if (!equityChart.value) return
  
  const chart = echarts.init(equityChart.value)
  
  // 准备数据
  const dates = Object.keys(equityCurve)
  const values = Object.values(equityCurve)
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        return `${params[0].name}<br/>权益: ${params[0].value.toFixed(2)}`
      }
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: {
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '权益'
    },
    series: [{
      data: values,
      type: 'line',
      smooth: true,
      areaStyle: {
        opacity: 0.3
      }
    }]
  }
  
  chart.setOption(option)
  
  // 响应式
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 渲染策略模拟结果图表
const renderStrategySimulateChart = (equityCurve) => {
  if (!strategySimulateChart.value) return
  
  const chart = echarts.init(strategySimulateChart.value)
  
  // 准备数据
  const dates = Object.keys(equityCurve)
  const values = Object.values(equityCurve)
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        return `${params[0].name}<br/>权益: ${params[0].value.toFixed(2)}`
      }
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: {
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '权益'
    },
    series: [{
      data: values,
      type: 'line',
      smooth: true,
      areaStyle: {
        opacity: 0.3
      }
    }]
  }
  
  chart.setOption(option)
  
  // 响应式
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 运行策略模拟
const runStrategySimulate = async () => {
  try {
    simulateLoading.value = true
    
    // 构建请求数据
    const requestData = {
      strategy: simulateForm.value.strategy,
      symbol: simulateForm.value.symbol,
      initial_cash: simulateForm.value.initial_cash
    }
    
    // 添加日期范围参数（如果有）
    if (simulateForm.value.date_range && simulateForm.value.date_range.length === 2) {
      requestData.start_date = simulateForm.value.date_range[0]
      requestData.end_date = simulateForm.value.date_range[1]
    }
    
    // 调用后端API
    const response = await axios.post('/api/strategy/simulate', requestData)
    
    if (response.data.success) {
      simulateResult.value = response.data.data
      
      // 渲染模拟结果图表
      setTimeout(() => {
        renderStrategySimulateChart(simulateResult.value.equity_curve)
      }, 100)
    } else {
      ElMessage.error('策略模拟失败: ' + response.data.message)
    }
  } catch (error) {
    console.error('策略模拟失败:', error)
    ElMessage.error('策略模拟失败，请检查网络连接')
  } finally {
    simulateLoading.value = false
  }
}

// 运行策略
const runStrategy = async () => {
  try {
    runLoading.value = true
    
    // 构建请求数据
    const requestData = {
      strategy: runForm.value.strategy,
      symbol: runForm.value.symbol,
      broker: runForm.value.broker
    }
    
    // 调用后端API
    const response = await axios.post('/api/strategy/run', requestData)
    
    if (response.data.success) {
      runResult.value = response.data
      ElMessage.success('策略运行成功')
    } else {
      runResult.value = { success: false, message: response.data.message }
      ElMessage.error('策略运行失败: ' + response.data.message)
    }
  } catch (error) {
    console.error('策略运行失败:', error)
    runResult.value = {
      success: false,
      message: '策略运行失败，请检查网络连接'
    }
    ElMessage.error('策略运行失败，请检查网络连接')
  } finally {
    runLoading.value = false
  }
}

// 获取股票数据
const fetchStockData = async () => {
  try {
    // 更新选中的股票名称
    const selectedStock = stockList.value.find(stock => stock.symbol === stockForm.value.symbol)
    if (selectedStock) {
      selectedStockName.value = selectedStock.name
    }

    // 构建请求参数
    const params = {
      symbol: stockForm.value.symbol,
      period: stockForm.value.period
    }

    // 添加日期范围参数（如果有）
    if (stockForm.value.date_range && stockForm.value.date_range.length === 2) {
      params.start_date = stockForm.value.date_range[0]
      params.end_date = stockForm.value.date_range[1]
    }

    // 请求股票数据
    const response = await axios.get('/api/stock/kline', { params })
    if (response.data.success) {
      stockData.value = response.data.data
      renderKlineChart()
    }
  } catch (error) {
    console.error('获取股票数据失败:', error)
  }
}

// 渲染K线图
const renderKlineChart = () => {
  if (!klineChart.value || !stockData.value) return

  const chart = echarts.init(klineChart.value)

  // 准备K线数据
  const klineData = stockData.value.map(item => [
    item.date,
    item.open,
    item.close,
    item.low,
    item.high
  ])

  // 准备成交量数据
  const volumeData = stockData.value.map(item => [
    item.date,
    item.volume
  ])

  // 计算MA5和MA10
  const calculateMA = (data, dayCount) => {
    const result = []
    for (let i = 0; i < data.length; i++) {
      if (i < dayCount - 1) {
        result.push(['', null])
        continue
      }
      let sum = 0
      for (let j = 0; j < dayCount; j++) {
        sum += data[i - j][4]
      }
      result.push([data[i][0], sum / dayCount])
    }
    return result
  }

  const ma5 = calculateMA(klineData, 5)
  const ma10 = calculateMA(klineData, 10)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['K线', 'MA5', 'MA10', '成交量']
    },
    grid: [
      {
        left: '3%',
        right: '4%',
        height: '60%'
      },
      {
        left: '3%',
        right: '4%',
        top: '70%',
        height: '20%'
      }
    ],
    xAxis: [
      {
        type: 'category',
        data: klineData.map(item => item[0]),
        scale: true,
        boundaryGap: false,
        axisLine: { onZero: false },
        splitLine: { show: false },
        splitNumber: 20,
        min: 'dataMin',
        max: 'dataMax',
        axisLabel: {
          formatter: function (value) {
            return value.substring(5)
          }
        }
      },
      {
        type: 'category',
        gridIndex: 1,
        data: klineData.map(item => item[0]),
        scale: true,
        boundaryGap: false,
        axisLine: { onZero: false },
        splitLine: { show: false },
        axisTick: { show: false },
        splitNumber: 20,
        axisLabel: {
          show: false
        }
      }
    ],
    yAxis: [
      {
        scale: true,
        splitArea: {
          show: true
        }
      },
      {
        scale: true,
        gridIndex: 1,
        splitNumber: 2,
        axisLabel: {
          show: false
        },
        splitLine: { show: false }
      }
    ],
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: [0, 1],
        start: 50,
        end: 100
      },
      {
        show: true,
        xAxisIndex: [0, 1],
        type: 'slider',
        bottom: '10%',
        start: 50,
        end: 100
      }
    ],
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: klineData.map(item => [
          item[1], // open
          item[4], // high
          item[3], // low
          item[2]  // close
        ])
      },
      {
        name: 'MA5',
        type: 'line',
        data: ma5.map(item => item[1]),
        smooth: true,
        showSymbol: false,
        lineStyle: {
          width: 1
        }
      },
      {
        name: 'MA10',
        type: 'line',
        data: ma10.map(item => item[1]),
        smooth: true,
        showSymbol: false,
        lineStyle: {
          width: 1
        }
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: volumeData
      }
    ]
  }

  chart.setOption(option)

  // 响应式
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 获取账号信息
const fetchAccountInfo = async () => {
  try {
    const response = await axios.get('/api/holdings')
    if (response.data.success && response.data.data && response.data.data.account_overview) {
      const accountData = response.data.data.account_overview
      // 更新账号信息
      accountInfo.value = {
        total_asset: accountData.total_assets || 0,
        market_value: accountData.market_value || 0,
        available_cash: accountData.cash_available || 0,
        total_profit: accountData.total_profit_loss || 0
      }
    }
  } catch (error) {
    console.error('获取账号信息失败:', error)
  }
}

// 获取交易记录
const fetchTransactions = async () => {
  try {
    const response = await axios.get('/api/transactions')
    if (response.data.success && response.data.data) {
      transactions.value = response.data.data
    }
  } catch (error) {
    console.error('获取交易记录失败:', error)
  }
}

// 获取持仓数据
const fetchHoldings = async () => {
  try {
    const response = await axios.get('/api/holdings')
    if (response.data.success) {
      // 更新账户概览
      accountOverview.value = response.data.data.account_overview
      // 更新持仓明细
      holdings.value = response.data.data.holdings
    }
  } catch (error) {
    console.error('获取持仓数据失败:', error)
  }
}

// 查看股票K线图
const viewStockKline = (symbol, name) => {
  // 更新股票代码和名称
  stockForm.value.symbol = symbol
  selectedStockName.value = name
  // 切换到K线图页面
  activeMenu.value = 'stock'
  // 获取股票数据
  fetchStockData()
}

// 打开交易对话框
const openTradeDialog = (stock, type) => {
  if (stock) {
    // 编辑现有股票
    tradeForm.value = {
      symbol: stock.symbol,
      name: stock.name,
      type: type,
      price: stock.current_price,
      amount: 0
    }
  } else {
    // 新股票
    tradeForm.value = {
      symbol: '',
      name: '',
      type: type,
      price: 0,
      amount: 0
    }
  }
  showTradeDialog.value = true
}

// 提交交易订单
const submitTrade = async () => {
  try {
    const response = await axios.post('/api/order', {
      symbol: tradeForm.value.symbol,
      type: tradeForm.value.type,
      price: tradeForm.value.price,
      amount: tradeForm.value.amount
    })
    
    if (response.data.success) {
      ElMessage.success('交易订单已提交')
      // 显示订单状态
      orderStatus.value = response.data.data
      showOrderStatusDialog.value = true
      // 刷新持仓数据
      setTimeout(fetchHoldings, 1000)
    } else {
      ElMessage.error(response.data.message || '交易订单提交失败')
    }
    
    showTradeDialog.value = false
    // 重置表单
    tradeForm.value = {
      symbol: '',
      name: '',
      type: 'buy',
      price: 0,
      amount: 0
    }
  } catch (error) {
    console.error('提交交易订单失败:', error)
    ElMessage.error('提交交易订单失败')
  }
}
</script>

<style scoped>
/* 全局样式 */
.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* 头部样式 */
.app-header {
  background: linear-gradient(135deg, #1c3f80 0%, #254b90 100%);
  color: white;
  padding: 0 36px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  position: sticky;
  top: 0;
  z-index: 100;
  transition: all 0.3s ease;
}

.app-header:hover {
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
}

.app-header h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 1.2px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 12px;
  transition: all 0.3s ease;
}

.app-header h1:hover {
  transform: translateY(-1px);
}

.header-nav {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-left: 40px;
}

.header-nav a {
  color: white;
  text-decoration: none;
  font-size: 14px;
  padding: 0 12px;
  height: 48px;
  line-height: 48px;
  display: inline-block;
  transition: all 0.3s ease;
}

.header-nav a:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-button {
  color: white;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s ease;
}

.header-button:hover {
  color: rgba(255, 255, 255, 0.8);
  background-color: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

/* 主内容区域 */
.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background-color: #f0f2f5;
}

/* 侧边栏 */
.app-sidebar {
  background-color: #f5f7fa;
  height: 100%;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  width: 180px;
}

.app-sidebar:hover {
  box-shadow: 2px 0 12px rgba(0, 0, 0, 0.12);
}

/* 侧边栏用户信息 */
.sidebar-user {
  padding: 0 20px 20px;
  border-bottom: 1px solid #e8e8e8;
  margin-bottom: 20px;
}

.sidebar-user-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background-color: #1890ff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-bottom: 10px;
}

.sidebar-user-name {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 5px;
}

.sidebar-user-stats {
  display: flex;
  gap: 10px;
  font-size: 12px;
  color: #666;
}

.sidebar-user-stats span {
  cursor: pointer;
}

.sidebar-user-stats span:hover {
  color: #1890ff;
}

.sidebar-user-btn {
  margin-top: 10px;
  width: 100%;
}

/* 侧边栏菜单 */
.el-menu-vertical-demo {
  border-right: none;
  background-color: transparent !important;
}

.el-menu-item {
  height: 48px;
  line-height: 48px;
  margin: 4px 12px;
  border-radius: 4px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}

.el-menu-item:hover {
  background-color: rgba(24, 144, 255, 0.1) !important;
  color: #1890ff !important;
  transform: none;
}

.el-menu-item.is-active {
  background-color: #1890ff !important;
  color: white !important;
  font-weight: 500;
  box-shadow: none;
  transform: none;
}

.el-menu-item.is-active:hover {
  background-color: #40a9ff !important;
}

.el-menu-item .el-icon {
  font-size: 20px;
  margin-right: 0;
}

/* 内容区域 */
.app-content {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 48px);
}

/* 容器样式 */
.dashboard-container,
.strategies-container,
.backtest-container,
.portfolio-container,
.stock-container,
.holdings-container {
  background-color: #ffffff;
  border-radius: 4px;
  padding: 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.dashboard-container:hover,
.strategies-container:hover,
.backtest-container:hover,
.portfolio-container:hover,
.stock-container:hover,
.holdings-container:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* 标题样式 */
h2 {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
  color: #262626;
  border-bottom: 1px solid #e8e8e8;
  padding-bottom: 10px;
}

/* 卡片样式 */
.el-card {
  border-radius: 4px;
  margin-bottom: 16px;
  transition: all 0.3s ease;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.el-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15) !important;
  transform: none;
}

.el-card__header {
  padding: 14px 16px;
  background-color: #f5f7fa;
  border-bottom: 1px solid #e8e8e8;
  font-weight: 600;
  color: #262626;
  font-size: 14px;
}

/* 模拟策略卡片样式 */
.simulation-strategy-card {
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  padding: 20px;
  margin-bottom: 20px;
}

.simulation-strategy-card p {
  color: #666;
  font-size: 14px;
  line-height: 1.5;
  margin-bottom: 20px;
}

/* 策略和研究文件表格样式 */
.strategy-table .el-table__header-wrapper th,
.research-table .el-table__header-wrapper th {
  font-weight: 600;
  font-size: 14px;
  color: #666;
  background-color: #fafafa;
}

.strategy-table .el-table__body-wrapper td,
.research-table .el-table__body-wrapper td {
  font-size: 14px;
  color: #333;
}

.strategy-table .el-table__row:hover,
.research-table .el-table__row:hover {
  background-color: #f5f7fa;
}

/* 链接样式 */
.link {
  color: #1890ff;
  text-decoration: none;
  transition: all 0.3s ease;
}

.link:hover {
  color: #40a9ff;
  text-decoration: underline;
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.fade-in {
  animation: fadeIn 0.5s ease forwards;
}

/* 数据展示样式 */
.data-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #e8e8e8;
}

.data-item:last-child {
  border-bottom: none;
}

.data-label {
  color: #595959;
}

.data-value {
  font-weight: 500;
  color: #262626;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 卡片内容 */
.card-content {
  padding: 20px;
}

/* 策略标签 */
.strategy-tag {
  margin: 4px;
  padding: 8px 16px;
  border-radius: 20px;
  background-color: #f0f0f0;
  transition: all 0.3s ease;
}

.strategy-tag:hover {
  background-color: #e6f7ff;
  color: #1890ff;
  transform: translateY(-2px);
}

/* 账号卡片 */
.account-card {
  margin-bottom: 20px;
}

.account-value {
  font-size: 24px;
  font-weight: 600;
  color: #262626;
  margin: 0;
  text-align: center;
}

/* 盈亏样式 */
.profit {
  color: #52c41a;
}

.loss {
  color: #ff4d4f;
}

/* 回测结果 */
.backtest-result {
  padding: 20px;
}

.backtest-result h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #262626;
}

/* 投资组合详情 */
.portfolio-details {
  padding: 20px;
}

.portfolio-details h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #262626;
}

/* 图表容器 */
.chart-container {
  width: 100%;
  height: 400px;
  margin-top: 20px;
}

/* 订单状态 */
.order-status {
  padding: 20px;
}

/* 交易对话框 */
.dialog-footer {
  text-align: right;
}

/* 交易操作区域 */
.trade-actions {
  margin-top: 20px;
}

/* 页脚样式 */
.app-footer {
  background-color: #1890ff;
  color: white;
  text-align: center;
  padding: 20px;
  margin-top: auto;
}

.app-footer p {
  margin: 0;
  font-size: 14px;
  opacity: 0.9;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .app-sidebar {
    width: 180px !important;
  }
  
  .el-menu-item {
    height: 50px;
    line-height: 50px;
  }
  
  .el-menu-item .el-icon {
    font-size: 18px;
  }
}

@media (max-width: 768px) {
  .app-header {
    padding: 0 20px;
  }
  
  .app-header h1 {
    font-size: 20px;
  }
  
  .app-sidebar {
    width: 100% !important;
    height: auto;
    position: relative;
  }
  
  .el-menu-vertical-demo {
    display: flex;
    overflow-x: auto;
  }
  
  .el-menu-item {
    white-space: nowrap;
    margin: 0 8px;
  }
  
  .app-content {
    padding: 16px;
  }
  
  .chart-container {
    height: 300px;
  }
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 加载动画 */
.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
}

/* 空数据提示 */
.empty-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  flex-direction: column;
  color: #999;
}

.empty-container .el-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

/* 表格样式 */
.el-table {
  border-radius: 8px;
  overflow: hidden;
  margin-top: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.el-table th {
  background-color: #fafafa;
  font-weight: 600;
  color: #262626;
}

.el-table tr:hover {
  background-color: rgba(24, 144, 255, 0.05) !important;
}

/* 按钮样式 */
.el-button {
  border-radius: 6px;
  transition: all 0.3s ease;
}

.el-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 表单样式 */
.el-form {
  margin-bottom: 20px;
}

.el-form-item {
  margin-bottom: 20px;
}

/* 选择器样式 */
.el-select,
.el-date-picker {
  width: 100%;
}

/* 对话框样式 */
.el-dialog {
  border-radius: 8px;
  overflow: hidden;
}

.el-dialog__header {
  background-color: #1890ff;
  color: white;
}

.el-dialog__title {
  color: white;
  font-weight: 600;
}

.el-dialog__close {
  color: white;
}

.el-dialog__close:hover {
  color: rgba(255, 255, 255, 0.8);
}

/* 统计组件样式 */
.el-statistic {
  text-align: center;
}

.el-statistic__title {
  color: #595959;
  font-size: 14px;
  margin-bottom: 8px;
}

.el-statistic__content {
  font-size: 24px;
  font-weight: 600;
  color: #262626;
}

/* 响应式调整 */
@media (max-width: 480px) {
  .app-header {
    flex-direction: column;
    height: auto;
    padding: 16px;
    gap: 12px;
  }
  
  .header-actions {
    width: 100%;
    justify-content: center;
  }
  
  .app-content {
    padding: 12px;
  }
  
  .chart-container {
    height: 250px;
  }
  
  .el-table {
    font-size: 12px;
  }
  
  .el-table th,
  .el-table td {
    padding: 8px;
  }
}

/* 动画效果 */
.el-menu-item {
  transition: all 0.3s ease;
}

.el-card {
  transition: all 0.3s ease;
}

.el-button {
  transition: all 0.3s ease;
}

/* 悬停效果 */
.el-link:hover {
  color: #40a9ff;
}

/* 消息提示样式 */
.el-message {
  min-width: 300px;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 标签样式 */
.el-tag {
  border-radius: 4px;
  font-size: 12px;
  padding: 2px 8px;
}

/* 下拉菜单样式 */
.el-dropdown-menu {
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  overflow: hidden;
}

.el-dropdown-item {
  padding: 10px 20px;
  transition: all 0.3s ease;
}

.el-dropdown-item:hover {
  background-color: rgba(24, 144, 255, 0.1);
  color: #1890ff;
}

/* 数据表格 */
.el-table--striped .el-table__row--striped {
  background-color: rgba(24, 144, 255, 0.02);
}

/* 交易操作区域 */
.trade-actions {
  margin-top: 20px;
  display: flex;
  justify-content: flex-start;
  gap: 12px;
}

/* 策略模拟容器 */
.strategy-simulate-container {
  background-color: #ffffff;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.strategy-simulate-container:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

/* 模拟结果 */
.simulate-result {
  margin-top: 20px;
}

/* 加载状态 */
.el-loading-mask {
  background-color: rgba(255, 255, 255, 0.8);
}

.el-loading-spinner .path {
  stroke: #1890ff;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .el-row {
    flex-direction: column;
  }
  
  .el-col {
    width: 100% !important;
    margin-bottom: 16px;
  }
}

/* 确保图表响应式 */
@media (max-width: 768px) {
  .chart-container {
    height: 300px;
  }
}

@media (max-width: 480px) {
  .chart-container {
    height: 250px;
  }
}

/* 表格响应式 */
@media (max-width: 1200px) {
  .el-table {
    font-size: 14px;
  }
}

@media (max-width: 768px) {
  .el-table {
    font-size: 12px;
  }
  
  .el-table th,
  .el-table td {
    padding: 8px;
  }
}

/* 确保页面在小屏幕上正常显示 */
@media (max-width: 768px) {
  .app-container {
    overflow-x: hidden;
  }
  
  .app-header {
    padding: 0 16px;
  }
  
  .app-content {
    padding: 16px;
  }
  
  .dashboard-container,
  .strategies-container,
  .backtest-container,
  .portfolio-container,
  .stock-container,
  .holdings-container {
  padding: 16px;
}

.strategy-run-container {
  padding: 16px;
}

.run-result {
  margin-top: 20px;
}
}

/* 页面过渡动画 */
.page-enter-active,
.page-leave-active {
  transition: opacity 0.3s ease;
}

.page-enter-from,
.page-leave-to {
  opacity: 0;
}

/* 确保所有元素都有适当的过渡效果 */
* {
  transition: color 0.3s ease, background-color 0.3s ease, border-color 0.3s ease;
}
</style>