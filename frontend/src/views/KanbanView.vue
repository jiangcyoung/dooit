<template>
  <div class="kanban">
    <div
      v-for="col in columns"
      :key="col.status"
      class="kanban-col"
      :class="'col-' + col.status"
      @dragover.prevent
      @dragenter.prevent="dragOverStatus = col.status"
      @dragleave="dragOverStatus = ''"
      @drop="onDrop(col.status)"
    >
      <div class="col-header">
        <span class="col-indicator"></span>
        <span class="col-name">{{ col.label }}</span>
        <span class="col-count">{{ grouped[col.status]?.length || 0 }}</span>
      </div>
      <div class="col-body" :class="{ 'drag-over': dragOverStatus === col.status }">
        <TaskCard
          v-for="todo in (grouped[col.status] || [])"
          :key="todo.id"
          :todo="todo"
          @edit="$emit('edit', $event)"
          @delete="onDelete"
          @dragstart="draggingId = $event"
          @dragend="draggingId = null"
        />
        <div v-if="!grouped[col.status]?.length" class="empty-hint">暂无待办</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { api, type Todo } from '../api'
import TaskCard from '../components/TaskCard.vue'

const props = defineProps<{ search?: string }>()
const emit = defineEmits<{ refresh: []; edit: [todo: Todo] }>()

const columns = [
  { status: 'todo', label: '待办' },
  { status: 'doing', label: '进行中' },
  { status: 'done', label: '已完成' },
]

const todos = ref<Todo[]>([])
const grouped = ref<Record<string, Todo[]>>({})
const draggingId = ref<number | null>(null)
const dragOverStatus = ref('')

async function load() {
  const params: Record<string, string> = {}
  if (props.search) params.search = props.search
  todos.value = await api.listTodos(params)
  groupByStatus()
}

function groupByStatus() {
  const g: Record<string, Todo[]> = { todo: [], doing: [], done: [] }
  todos.value.forEach(t => g[t.status]?.push(t))
  grouped.value = g
}

async function onDrop(status: string) {
  dragOverStatus.value = ''
  if (draggingId.value === null) return
  await api.updateTodo(draggingId.value, { status } as any)
  draggingId.value = null
  load()
  emit('refresh')
}

async function onDelete(id: number) {
  if (!confirm('确定删除此待办？')) return
  await api.deleteTodo(id)
  load()
  emit('refresh')
}

onMounted(load)
watch(() => props.search, load)
</script>

<style scoped>
.kanban { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
@media (max-width: 960px) { .kanban { grid-template-columns: 1fr; } }

.kanban-col {
  background: var(--s2); border-radius: var(--r); padding: 14px; min-height: 460px;
}
.col-header {
  display: flex; align-items: center; gap: 8px;
  margin-bottom: 12px; padding-bottom: 10px;
  border-bottom: 1px solid var(--bd);
}
.col-indicator { width: 4px; height: 16px; border-radius: 2px; }
.col-todo .col-indicator { background: var(--blue); }
.col-doing .col-indicator { background: var(--orange); }
.col-done .col-indicator { background: var(--green); }
.col-name { font-size: 13px; font-weight: 700; }
.col-count {
  margin-left: auto; font-size: 11px; font-weight: 600;
  color: var(--t3); background: var(--s);
  padding: 2px 7px; border-radius: 100px;
}
.col-body { min-height: 100px; transition: all .15s; }
.col-body.drag-over {
  background: rgba(88,86,214,.06);
  border: 2px dashed var(--accent);
  border-radius: 10px; padding: 8px;
}
.empty-hint {
  text-align: center; padding: 32px 16px;
  color: var(--t3); font-size: 13px;
}
</style>