<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal">
      <h2>{{ isEdit ? '编辑待办' : '新建待办' }}</h2>

      <div class="fg">
        <label>标题 *</label>
        <input v-model="form.title" placeholder="输入待办标题" @keyup.enter="save" />
      </div>

      <div class="fg">
        <label>描述</label>
        <textarea v-model="form.description" placeholder="详细描述（可选）"></textarea>
      </div>

      <div class="fg-row">
        <div class="fg">
          <label>优先级</label>
          <select v-model="form.priority">
            <option value="high">高</option>
            <option value="medium">中</option>
            <option value="low">低</option>
          </select>
        </div>
        <div class="fg">
          <label>状态</label>
          <select v-model="form.status">
            <option value="todo">待办</option>
            <option value="doing">进行中</option>
            <option value="done">已完成</option>
          </select>
        </div>
      </div>

      <div class="fg-row">
        <div class="fg">
          <label>分类</label>
          <input v-model="form.category" placeholder="如：工作、生活" />
        </div>
        <div class="fg">
          <label>截止日期</label>
          <input type="date" v-model="form.due_date" />
        </div>
      </div>

      <div class="fg">
        <label>标签（逗号分隔）</label>
        <input v-model="tagsStr" placeholder="如：紧急, 项目A" />
      </div>

      <div class="modal-actions">
        <button class="btn-ghost" @click="$emit('close')">取消</button>
        <button class="btn-primary" @click="save" :disabled="!form.title.trim()">保存</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { api, type Todo, type TodoCreate } from '../api'

const props = defineProps<{ todo?: Todo }>()
const emit = defineEmits<{ close: []; saved: [] }>()

const isEdit = computed(() => !!props.todo)

const form = ref({
  title: props.todo?.title || '',
  description: props.todo?.description || '',
  priority: props.todo?.priority || 'medium',
  status: props.todo?.status || 'todo',
  category: props.todo?.category || '',
  due_date: props.todo?.due_date || '',
})

const tagsStr = ref((props.todo?.tags || []).join(', '))

async function save() {
  if (!form.value.title.trim()) return
  const tags = tagsStr.value.split(/[,，]/).map(s => s.trim()).filter(Boolean)
  const data: TodoCreate = { ...form.value, tags }

  if (isEdit.value && props.todo) {
    await api.updateTodo(props.todo.id, data)
  } else {
    await api.createTodo(data)
  }
  emit('saved')
}
</script>

<style scoped>
.modal-overlay {
  position: fixed; inset: 0; z-index: 100;
  background: rgba(0,0,0,.35);
  backdrop-filter: blur(6px);
  display: flex; align-items: center; justify-content: center;
}
.modal {
  background: var(--s); border-radius: 16px;
  padding: 24px; width: 92%; max-width: 440px;
  box-shadow: 0 20px 50px rgba(0,0,0,.15);
  animation: pop .2s ease;
}
@keyframes pop {
  from { opacity: 0; transform: scale(.96) translateY(6px); }
  to { opacity: 1; transform: none; }
}
h2 { font-size: 16px; font-weight: 700; margin-bottom: 18px; }
.fg { margin-bottom: 12px; }
.fg label {
  display: block; font-size: 11px; font-weight: 600;
  color: var(--t2); margin-bottom: 4px;
  text-transform: uppercase; letter-spacing: .3px;
}
.fg input, .fg select, .fg textarea {
  width: 100%; padding: 9px 11px;
  border: 1px solid var(--bd); border-radius: var(--rs);
  font-size: 13px; color: var(--t1); outline: none;
  transition: all .2s;
}
.fg input:focus, .fg select:focus, .fg textarea:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(88,86,214,.1);
}
.fg textarea { resize: vertical; min-height: 56px; }
.fg-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.modal-actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 18px; }
.btn-ghost {
  padding: 8px 14px; border: 1px solid var(--bd);
  border-radius: var(--rs); background: var(--s);
  font-size: 13px; font-weight: 500;
}
.btn-ghost:hover { background: var(--s2); }
.btn-primary {
  padding: 8px 14px; border: none; border-radius: var(--rs);
  background: var(--accent); color: #fff;
  font-size: 13px; font-weight: 600;
}
.btn-primary:hover { filter: brightness(1.1); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; }
</style>