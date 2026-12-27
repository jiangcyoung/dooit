<template>
  <div class="calendar-view">
    <div class="cal-header">
      <h2>{{ year }} 年 {{ month }} 月</h2>
      <div class="cal-nav">
        <button @click="prevMonth">‹</button>
        <button class="today-btn" @click="goToday">今天</button>
        <button @click="nextMonth">›</button>
      </div>
    </div>

    <div class="cal-grid">
      <div v-for="d in weekDays" :key="d" class="cal-weekday">{{ d }}</div>
      <div
        v-for="(cell, idx) in calendarCells"
        :key="idx"
        class="cal-cell"
        :class="{
          'other-month': !cell.inMonth,
          'today': cell.isToday,
          'selected': cell.dateStr === selectedDate,
        }"
        @click="selectDate(cell.dateStr)"
      >
        <div class="cal-day" :class="{ overdue: cell.hasOverdue }">{{ cell.day }}</div>
        <div v-for="ev in cell.events.slice(0, 3)" :key="ev.id" class="cal-event" :class="'ev-' + ev.priority[0]">
          {{ ev.title }}
        </div>
        <div v-if="cell.events.length > 3" class="cal-more">+{{ cell.events.length - 3 }} 更多</div>
      </div>
    </div>

    <!-- Day Detail -->
    <div v-if="selectedDate && dayEvents.length" class="day-detail">
      <h3>{{ formatDateTitle(selectedDate) }} <small>{{ dayEvents.length }} 项待办</small></h3>
      <div v-for="ev in dayEvents" :key="ev.id" class="dd-item">
        <span class="dd-prio" :style="{ background: prioColor(ev.priority) }"></span>
        <span class="dd-title">{{ ev.title }}</span>
        <span class="dd-cat">{{ ev.category }}</span>
        <span class="dd-status" :class="'s-' + ev.status">{{ statusLabel(ev.status) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { api, type Todo } from '../api'

const weekDays = ['一', '二', '三', '四', '五', '六', '日']
const now = new Date()
const year = ref(now.getFullYear())
const month = ref(now.getMonth() + 1)
const selectedDate = ref('')
const calTodos = ref<Todo[]>([])

interface CalCell {
  day: number
  dateStr: string
  inMonth: boolean
  isToday: boolean
  hasOverdue: boolean
  events: Todo[]
}

const todayStr = now.toISOString().slice(0, 10)

const calendarCells = computed<CalCell[]>(() => {
  const y = year.value, m = month.value
  const firstDay = new Date(y, m - 1, 1)
  const startDow = (firstDay.getDay() + 6) % 7 // Monday = 0
  const daysInMonth = new Date(y, m, 0).getDate()

  // Group todos by date
  const byDate: Record<string, Todo[]> = {}
  calTodos.value.forEach(t => {
    if (t.due_date) {
      byDate[t.due_date] = byDate[t.due_date] || []
      byDate[t.due_date].push(t)
    }
  })

  const cells: CalCell[] = []
  // Previous month padding
  const prevMonthDays = new Date(y, m - 1, 0).getDate()
  for (let i = startDow - 1; i >= 0; i--) {
    const d = prevMonthDays - i
    const pm = m === 1 ? 12 : m - 1
    const py = m === 1 ? y - 1 : y
    cells.push({
      day: d,
      dateStr: `${py}-${String(pm).padStart(2,'0')}-${String(d).padStart(2,'0')}`,
      inMonth: false,
      isToday: false,
      hasOverdue: false,
      events: byDate[`${py}-${String(pm).padStart(2,'0')}-${String(d).padStart(2,'0')}`] || [],
    })
  }
  // Current month
  for (let d = 1; d <= daysInMonth; d++) {
    const dateStr = `${y}-${String(m).padStart(2,'0')}-${String(d).padStart(2,'0')}`
    const events = byDate[dateStr] || []
    const hasOverdue = dateStr < todayStr && events.some(e => e.status !== 'done')
    cells.push({
      day: d,
      dateStr,
      inMonth: true,
      isToday: dateStr === todayStr,
      hasOverdue,
      events,
    })
  }
  // Next month padding
  const remaining = 7 - (cells.length % 7)
  if (remaining < 7) {
    for (let d = 1; d <= remaining; d++) {
      const nm = m === 12 ? 1 : m + 1
      const ny = m === 12 ? y + 1 : y
      cells.push({
        day: d,
        dateStr: `${ny}-${String(nm).padStart(2,'0')}-${String(d).padStart(2,'0')}`,
        inMonth: false,
        isToday: false,
        hasOverdue: false,
        events: [],
      })
    }
  }
  return cells
})

const dayEvents = computed(() => {
  if (!selectedDate.value) return []
  return calTodos.value.filter(t => t.due_date === selectedDate.value)
})

function selectDate(d: string) { selectedDate.value = d }
function prevMonth() {
  if (month.value === 1) { month.value = 12; year.value-- }
  else month.value--
  load()
}
function nextMonth() {
  if (month.value === 12) { month.value = 1; year.value++ }
  else month.value++
  load()
}
function goToday() {
  year.value = now.getFullYear()
  month.value = now.getMonth() + 1
  selectedDate.value = todayStr
  load()
}

function formatDateTitle(ds: string) {
  const [y, m, d] = ds.split('-')
  const weekdays = ['周日','周一','周二','周三','周四','周五','周六']
  const dt = new Date(Number(y), Number(m) - 1, Number(d))
  return `${Number(m)}月${Number(d)}日 · ${weekdays[dt.getDay()]}`
}

function prioColor(p: string) {
  return p === 'high' ? 'var(--red)' : p === 'medium' ? 'var(--orange)' : 'var(--green)'
}
function statusLabel(s: string) {
  return s === 'todo' ? '待办' : s === 'doing' ? '进行中' : '已完成'
}

async function load() {
  const m = `${year.value}-${String(month.value).padStart(2, '0')}`
  calTodos.value = await api.getCalendar(m)
}

onMounted(() => {
  selectedDate.value = todayStr
  load()
})
watch([year, month], load)
</script>

<style scoped>
.calendar-view { max-width: 900px; }
.cal-header {
  display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px;
}
.cal-header h2 { font-size: 18px; font-weight: 700; }
.cal-nav { display: flex; gap: 6px; }
.cal-nav button {
  width: 30px; height: 30px; border: 1px solid var(--bd);
  border-radius: 6px; background: var(--s); font-size: 14px;
  display: flex; align-items: center; justify-content: center; transition: .15s;
}
.cal-nav button:hover { border-color: var(--accent); color: var(--accent); }
.today-btn { width: auto !important; padding: 0 10px; font-size: 12px; font-weight: 500; }

.cal-grid {
  display: grid; grid-template-columns: repeat(7, 1fr);
  border: 1px solid var(--bd); border-radius: var(--r);
  overflow: hidden; background: var(--s);
}
.cal-weekday {
  padding: 8px; text-align: center; font-size: 11px; font-weight: 600;
  color: var(--t3); background: var(--s2); border-bottom: 1px solid var(--bd);
}
.cal-cell {
  min-height: 90px; padding: 6px;
  border-right: 1px solid var(--bd); border-bottom: 1px solid var(--bd);
  cursor: pointer; transition: background .12s;
}
.cal-cell:nth-child(7n) { border-right: none; }
.cal-cell:hover { background: var(--s2); }
.cal-cell.other-month { background: #FCFCFC; }
.cal-cell.other-month .cal-day { color: var(--t3); }
.cal-cell.today { background: var(--accent-l); }
.cal-cell.today .cal-day {
  background: var(--accent); color: #fff;
  width: 22px; height: 22px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
}
.cal-cell.selected { outline: 2px solid var(--accent); outline-offset: -2px; }
.cal-day { font-size: 12px; font-weight: 600; margin-bottom: 3px; }
.cal-day.overdue { color: var(--red); }
.cal-event {
  font-size: 10px; padding: 1px 5px; border-radius: 3px;
  margin-bottom: 2px; white-space: nowrap; overflow: hidden;
  text-overflow: ellipsis; font-weight: 500;
}
.ev-h { background: #FFF0F0; color: var(--red); border-left: 2px solid var(--red); }
.ev-m { background: #FFF8ED; color: #CC7A00; border-left: 2px solid var(--orange); }
.ev-l { background: #EDFFF3; color: #1D8348; border-left: 2px solid var(--green); }
.cal-more { font-size: 9px; color: var(--t3); margin-top: 1px; }

.day-detail {
  margin-top: 16px; background: var(--s); border-radius: var(--r);
  padding: 18px; box-shadow: 0 1px 2px rgba(0,0,0,.04); border: 1px solid var(--bd);
}
.day-detail h3 { font-size: 14px; font-weight: 700; margin-bottom: 12px; }
.day-detail h3 small { font-size: 12px; color: var(--t3); font-weight: 400; }
.dd-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 10px; border-radius: 6px; transition: .12s;
}
.dd-item:hover { background: var(--s2); }
.dd-prio { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.dd-title { flex: 1; font-size: 13px; font-weight: 500; }
.dd-cat { font-size: 11px; color: var(--t3); }
.dd-status { font-size: 10px; padding: 2px 7px; border-radius: 4px; font-weight: 600; }
.s-todo { background: #E3F2FF; color: var(--blue); }
.s-doing { background: #FFF8ED; color: var(--orange); }
.s-done { background: #EDFFF3; color: var(--green); }
</style>