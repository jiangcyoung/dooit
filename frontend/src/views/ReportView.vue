<template>
  <div class="report-view">
    <div class="metrics" v-if="data">
      <div class="metric-box m-total">
        <div class="m-label">总计</div>
        <div class="m-value">{{ data.total }}</div>
        <div class="m-sub">全部待办事项</div>
      </div>
      <div class="metric-box m-rate">
        <div class="m-label">完成率</div>
        <div class="m-value">{{ data.completion_rate }}%</div>
        <div class="m-sub">{{ data.done }} / {{ data.total }} 已完成</div>
      </div>
      <div class="metric-box m-new">
        <div class="m-label">本周新增</div>
        <div class="m-value">+{{ weekNew }}</div>
        <div class="m-sub">{{ weekRange }}</div>
      </div>
      <div class="metric-box m-over">
        <div class="m-label">逾期</div>
        <div class="m-value">{{ overdueCount }}</div>
        <div class="m-sub">需要立即处理</div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-box">
        <h3>状态分布</h3>
        <div ref="statusChart" class="chart-area"></div>
      </div>
      <div class="chart-box">
        <h3>优先级分布</h3>
        <div ref="priorityChart" class="chart-area"></div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-box">
        <h3>分类统计</h3>
        <div ref="categoryChart" class="chart-area"></div>
      </div>
      <div class="chart-box">
        <h3>近 7 日完成趋势</h3>
        <div ref="trendChart" class="chart-area"></div>
      </div>
    </div>

    <div class="upcoming-box" v-if="data && data.upcoming.length">
      <h3>⏰ 即将到期（未来 3 天）</h3>
      <div v-for="item in data.upcoming" :key="item.id" class="up-item">
        <span class="up-dot" :style="{ background: prioColor(item.priority) }"></span>
        <span class="up-title">{{ item.title }}</span>
        <span class="up-meta">{{ item.category }} · {{ prioLabel(item.priority) }}优先级</span>
        <span class="up-date" :class="{ urgent: isTodayOrPast(item.due_date) }">{{ item.due_date }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { api, type ReportData } from '../api'

const data = ref<ReportData | null>(null)
const statusChart = ref<HTMLElement>()
const priorityChart = ref<HTMLElement>()
const categoryChart = ref<HTMLElement>()
const trendChart = ref<HTMLElement>()

const font = '-apple-system, PingFang SC, sans-serif'

const weekNew = computed(() => {
  if (!data.value) return 0
  // Count items created in last 7 days from trend data approximation
  return data.value.trend.reduce((s, t) => s + t.count, 0) || 0
})

const weekRange = computed(() => {
  const now = new Date()
  const start = new Date(now)
  start.setDate(start.getDate() - 6)
  return `${start.getMonth() + 1}/${start.getDate()} — ${now.getMonth() + 1}/${now.getDate()}`
})

const overdueCount = ref(0)

function prioColor(p: string) {
  return p === 'high' ? 'var(--red)' : p === 'medium' ? 'var(--orange)' : 'var(--green)'
}
function prioLabel(p: string) {
  return p === 'high' ? '高' : p === 'medium' ? '中' : '低'
}
function isTodayOrPast(d: string) {
  return d <= new Date().toISOString().slice(0, 10)
}

async function load() {
  data.value = await api.getReport()
  // Count overdue from all todos
  const todos = await api.listTodos({})
  const today = new Date().toISOString().slice(0, 10)
  overdueCount.value = todos.filter(t => t.due_date && t.due_date < today && t.status !== 'done').length

  await nextTick()
  renderCharts()
}

function renderCharts() {
  if (!data.value) return

  // Status donut
  if (statusChart.value) {
    const c = echarts.init(statusChart.value)
    c.setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: 0, textStyle: { fontFamily: font, fontSize: 11 } },
      series: [{
        type: 'pie', radius: ['42%', '68%'], center: ['50%', '45%'],
        label: { show: false },
        data: [
          { value: data.value.total - data.value.done, name: '未完成', itemStyle: { color: '#007AFF' } },
          { value: data.value.done, name: '已完成', itemStyle: { color: '#34C759' } },
        ]
      }]
    })
  }

  // Priority bar
  if (priorityChart.value && data.value.by_priority) {
    const c = echarts.init(priorityChart.value)
    const bp = data.value.by_priority
    c.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 36, right: 16, top: 16, bottom: 28 },
      xAxis: { type: 'category', data: ['高', '中', '低'], axisLabel: { fontFamily: font, fontSize: 11 } },
      yAxis: { type: 'value', axisLabel: { fontFamily: font, fontSize: 11 } },
      series: [{
        type: 'bar', barWidth: 36,
        itemStyle: { borderRadius: [5, 5, 0, 0] },
        data: [
          { value: bp.high || 0, itemStyle: { color: '#FF3B30' } },
          { value: bp.medium || 0, itemStyle: { color: '#FF9500' } },
          { value: bp.low || 0, itemStyle: { color: '#34C759' } },
        ]
      }]
    })
  }

  // Category horizontal bar
  if (categoryChart.value && data.value.by_category?.length) {
    const c = echarts.init(categoryChart.value)
    const cats = data.value.by_category
    c.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 60, right: 16, top: 8, bottom: 28 },
      xAxis: { type: 'value', axisLabel: { fontFamily: font, fontSize: 11 } },
      yAxis: {
        type: 'category',
        data: cats.map(c => c.category).reverse(),
        axisLabel: { fontFamily: font, fontSize: 11 }
      },
      series: [{
        type: 'bar', barWidth: 18,
        itemStyle: { color: '#5856D6', borderRadius: [0, 5, 5, 0] },
        data: cats.map(c => c.count).reverse()
      }]
    })
  }

  // Trend line
  if (trendChart.value && data.value.trend?.length) {
    const c = echarts.init(trendChart.value)
    const trend = data.value.trend
    c.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 36, right: 16, top: 16, bottom: 28 },
      xAxis: {
        type: 'category',
        data: trend.map(t => t.date.slice(5)),
        axisLabel: { fontFamily: font, fontSize: 10 }
      },
      yAxis: { type: 'value', axisLabel: { fontFamily: font, fontSize: 11 } },
      series: [{
        type: 'line', smooth: true,
        symbol: 'circle', symbolSize: 7,
        lineStyle: { color: '#5856D6', width: 2.5 },
        itemStyle: { color: '#5856D6' },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(88,86,214,.15)' },
              { offset: 1, color: 'rgba(88,86,214,.01)' }
            ]
          }
        },
        data: trend.map(t => t.count)
      }]
    })
  }

  window.addEventListener('resize', () => {
    echarts.dispose(statusChart.value!)
    echarts.dispose(priorityChart.value!)
    echarts.dispose(categoryChart.value!)
    echarts.dispose(trendChart.value!)
    renderCharts()
  })
}

onMounted(load)
</script>

<style scoped>
.report-view { max-width: 1100px; }
.metrics {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px;
}
@media (max-width: 768px) { .metrics { grid-template-columns: repeat(2, 1fr); } }

.metric-box {
  background: var(--s); border-radius: var(--r); padding: 18px;
  box-shadow: 0 1px 2px rgba(0,0,0,.04); border: 1px solid var(--bd);
  position: relative; overflow: hidden;
}
.metric-box::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
}
.m-total::before { background: var(--accent); }
.m-rate::before { background: var(--green); }
.m-new::before { background: var(--blue); }
.m-over::before { background: var(--red); }
.m-label {
  font-size: 11px; color: var(--t2); font-weight: 600;
  text-transform: uppercase; letter-spacing: .4px; margin-bottom: 6px;
}
.m-value { font-size: 32px; font-weight: 800; letter-spacing: -1px; }
.m-total .m-value { color: var(--accent); }
.m-rate .m-value { color: var(--green); }
.m-new .m-value { color: var(--blue); }
.m-over .m-value { color: var(--red); }
.m-sub { font-size: 11px; color: var(--t3); margin-top: 4px; }

.charts-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px;
}
@media (max-width: 768px) { .charts-grid { grid-template-columns: 1fr; } }

.chart-box {
  background: var(--s); border-radius: var(--r); padding: 18px;
  box-shadow: 0 1px 2px rgba(0,0,0,.04); border: 1px solid var(--bd);
}
.chart-box h3 { font-size: 13px; font-weight: 700; margin-bottom: 14px; }
.chart-area { width: 100%; height: 200px; }

.upcoming-box {
  background: var(--s); border-radius: var(--r); padding: 18px;
  box-shadow: 0 1px 2px rgba(0,0,0,.04); border: 1px solid var(--bd);
}
.upcoming-box h3 { font-size: 13px; font-weight: 700; margin-bottom: 12px; }
.up-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 0; border-bottom: 1px solid var(--bd);
}
.up-item:last-child { border-bottom: none; }
.up-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.up-title { flex: 1; font-size: 13px; font-weight: 500; }
.up-meta { font-size: 11px; color: var(--t2); }
.up-date { font-size: 12px; font-weight: 600; }
.up-date.urgent { color: var(--red); }
</style>