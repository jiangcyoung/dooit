<template>
  <div class="app">
    <SideBar :active="activeView" @navigate="activeView = $event" />
    <div class="main">
      <TopBar :title="pageTitle" @new="showModal = true" @search="onSearch" />
      <div class="content">
        <KanbanView v-if="activeView === 'kanban'" @refresh="loadData" />
        <CalendarView v-else-if="activeView === 'calendar'" />
        <ReportView v-else-if="activeView === 'report'" />
      </div>
    </div>
    <TodoModal v-if="showModal" @close="showModal = false" @saved="onSaved" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import SideBar from './components/SideBar.vue'
import TopBar from './components/TopBar.vue'
import TodoModal from './components/TodoModal.vue'
import KanbanView from './views/KanbanView.vue'
import CalendarView from './views/CalendarView.vue'
import ReportView from './views/ReportView.vue'

const activeView = ref('kanban')
const showModal = ref(false)
const searchQuery = ref('')

const titles: Record<string, string> = { kanban: '看板', calendar: '日历', report: '报表' }
const pageTitle = computed(() => titles[activeView.value] || 'Dooit')

function onSearch(q: string) { searchQuery.value = q }
function onSaved() { showModal.value = false; loadData() }
function loadData() { /* trigger re-render */ }
</script>

<style scoped>
.app { display: flex; min-height: 100vh; }
.main { flex: 1; margin-left: 220px; }
.content { padding: 24px; max-width: 1300px; }
</style>