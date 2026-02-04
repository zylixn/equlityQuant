import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '../components/MainPage.vue'
import Login from '../components/Login.vue'
import StrategyDetail from '../components/StrategyDetail.vue'
import BacktestDetail from '../components/BacktestDetail.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: MainPage,
    meta: { 
      requiresAuth: true,
      title: '量化交易系统 - 仪表盘'
    }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: {
      title: '量化交易系统 - 登录'
    }
  },
  {
    path: '/strategy/:id',
    name: 'StrategyDetail',
    component: StrategyDetail,
    meta: {
      requiresAuth: true,
      title: '量化交易系统 - 策略详情'
    }
  },
  {
    path: '/strategy/create',
    name: 'StrategyCreate',
    component: StrategyDetail,
    meta: {
      requiresAuth: true,
      title: '量化交易系统 - 新建策略'
    }
  },
  {
    path: '/backtest/:id',
    name: 'BacktestDetail',
    component: BacktestDetail,
    meta: {
      requiresAuth: true,
      title: '量化交易系统 - 回测详情'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 动态设置页面标题
  document.title = to.meta.title || '量化交易系统'
  
  const isAuthenticated = localStorage.getItem('token')
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!isAuthenticated) {
      next({ name: 'Login' })
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router