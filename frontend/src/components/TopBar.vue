<template>
  <div class="topbar">
    <h1 class="title">{{ title }}</h1>
    <div class="search-wrap">
      <span class="search-icon">⌕</span>
      <input
        type="text"
        placeholder="搜索待办..."
        :value="searchValue"
        @input="$emit('search', ($event.target as HTMLInputElement).value)"
      />
    </div>
    <button class="btn-new" @click="$emit('new')">+ 新建</button>
  </div>
</template>

<script setup lang="ts">
defineProps<{ title: string; searchValue?: string }>()
defineEmits<{ new: []; search: [q: string] }>()
</script>

<style scoped>
.topbar {
  position: sticky; top: 0; z-index: 30;
  background: rgba(255,255,255,.82);
  backdrop-filter: saturate(180%) blur(16px);
  border-bottom: 1px solid var(--bd);
  padding: 12px 24px;
  display: flex; align-items: center; gap: 14px;
}
.title { font-size: 17px; font-weight: 700; }
.search-wrap {
  flex: 1; max-width: 260px; margin-left: auto; position: relative;
}
.search-wrap input {
  width: 100%; padding: 7px 12px 7px 32px;
  border: 1px solid var(--bd); border-radius: var(--rs);
  background: var(--s2); font-size: 13px; outline: none;
  transition: all .2s;
}
.search-wrap input:focus {
  border-color: var(--accent); background: var(--s);
  box-shadow: 0 0 0 3px rgba(88,86,214,.1);
}
.search-icon {
  position: absolute; left: 10px; top: 50%; transform: translateY(-50%);
  color: var(--t3); font-size: 14px;
}
.btn-new {
  padding: 7px 14px; border: none; border-radius: var(--rs);
  background: var(--accent); color: #fff;
  font-size: 13px; font-weight: 600; transition: all .15s;
  white-space: nowrap;
}
.btn-new:hover { filter: brightness(1.1); }
</style>