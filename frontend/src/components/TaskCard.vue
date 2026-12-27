<template>
  <div class="task-card" :class="{ done: todo.status === 'done' }"
       draggable="true" @dragstart="onDragStart" @dragend="onDragEnd">
    <div class="card-actions">
      <button @click.stop="$emit('edit', todo)" title="编辑">✎</button>
      <button @click.stop="$emit('delete', todo.id)" title="删除">✕</button>
    </div>
    <span v-if="todo.status !== 'done'" class="priority-badge" :class="'p-' + todo.priority">
      {{ priorityLabel[todo.priority] }}
    </span>
    <div class="card-title">{{ todo.title }}</div>
    <div v-if="todo.description" class="card-desc">{{ todo.description }}</div>
    <div v-if="todo.status !== 'done'" class="card-meta">
      <span v-if="todo.category" class="tag tag-cat">{{ todo.category }}</span>
      <span v-for="tag in todo.tags" :key="tag" class="tag tag-label">{{ tag }}</span>
      <span v-if="todo.due_date" class="tag" :class="isOverdue ? 'tag-overdue' : 'tag-due'">
        📅 {{ todo.due_date }}{{ isOverdue ? ' 逾期' : '' }}
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Todo } from '../api'

const props = defineProps<{ todo: Todo }>()
const emit = defineEmits<{
  edit: [todo: Todo]
  delete: [id: number]
  dragstart: [id: number]
  dragend: []
}>()

const priorityLabel: Record<string, string> = { high: '高', medium: '中', low: '低' }

const isOverdue = computed(() => {
  if (!props.todo.due_date || props.todo.status === 'done') return false
  return props.todo.due_date < new Date().toISOString().slice(0, 10)
})

function onDragStart(e: DragEvent) {
  e.dataTransfer?.setData('text/plain', String(props.todo.id))
  emit('dragstart', props.todo.id)
}
function onDragEnd() {
  emit('dragend')
}
</script>

<style scoped>
.task-card {
  background: var(--s); border-radius: 10px;
  padding: 12px 14px; margin-bottom: 8px;
  box-shadow: 0 1px 2px rgba(0,0,0,.04);
  border: 1px solid transparent;
  cursor: pointer; transition: all .2s;
  position: relative;
}
.task-card:hover {
  border-color: var(--accent);
  box-shadow: 0 4px 12px rgba(0,0,0,.07);
  transform: translateY(-1px);
}
.task-card.done { opacity: .5; }
.task-card.done .card-title { text-decoration: line-through; color: var(--t2); }

.priority-badge {
  display: inline-block; font-size: 10px; font-weight: 700;
  padding: 2px 6px; border-radius: 3px; margin-bottom: 6px;
}
.p-high { background: #FFF0F0; color: var(--red); }
.p-medium { background: #FFF8ED; color: var(--orange); }
.p-low { background: #EDFFF3; color: var(--green); }

.card-title { font-size: 14px; font-weight: 600; line-height: 1.4; margin-bottom: 3px; }
.card-desc {
  font-size: 12px; color: var(--t2); margin-bottom: 8px;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.card-meta { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
.tag { font-size: 10px; padding: 2px 6px; border-radius: 4px; font-weight: 500; }
.tag-cat { background: var(--s2); color: var(--t2); }
.tag-label { background: var(--accent-l); color: var(--accent); }
.tag-due { background: #FFF3E0; color: #E65100; }
.tag-overdue { background: #FFF0F0; color: var(--red); }

.card-actions {
  position: absolute; top: 6px; right: 6px;
  display: flex; gap: 2px; opacity: 0; transition: opacity .15s;
}
.task-card:hover .card-actions { opacity: 1; }
.card-actions button {
  width: 24px; height: 24px; border: none; border-radius: 5px;
  background: var(--s2); color: var(--t2); font-size: 11px;
  display: flex; align-items: center; justify-content: center;
}
.card-actions button:hover { background: var(--accent-l); color: var(--accent); }
</style>