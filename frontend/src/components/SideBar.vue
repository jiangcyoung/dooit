<template>
  <aside class="sidebar">
    <div class="logo">
      <span class="logo-icon">✓</span>
      <span class="logo-text">Dooit</span>
    </div>
    <nav class="nav">
      <button
        v-for="item in navItems"
        :key="item.id"
        class="nav-item"
        :class="{ active: active === item.id }"
        @click="$emit('navigate', item.id)"
      >
        <span class="nav-icon">{{ item.icon }}</span>
        <span class="nav-label">{{ item.label }}</span>
        <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
      </button>
    </nav>
    <div class="sidebar-footer">v1.0 · Dooit</div>
  </aside>
</template>

<script setup lang="ts">
defineProps<{ active: string }>()
defineEmits<{ navigate: [view: string] }>()

const navItems = [
  { id: 'kanban', icon: '▦', label: '看板', badge: '' },
  { id: 'calendar', icon: '📅', label: '日历', badge: '' },
  { id: 'report', icon: '📊', label: '报表', badge: '' },
]
</script>

<style scoped>
.sidebar {
  width: 220px;
  background: var(--s);
  border-right: 1px solid var(--bd);
  padding: 16px 0;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0; left: 0; bottom: 0;
  z-index: 40;
}
.logo {
  padding: 0 16px 16px;
  display: flex; align-items: center; gap: 10px;
  border-bottom: 1px solid var(--bd);
  margin-bottom: 8px;
}
.logo-icon {
  width: 30px; height: 30px; border-radius: 8px;
  background: linear-gradient(135deg, var(--accent), #AF52DE);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 14px; font-weight: 700;
}
.logo-text { font-size: 16px; font-weight: 700; }
.nav { flex: 1; padding: 0 10px; }
.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 9px 12px; border-radius: var(--rs);
  font-size: 13px; font-weight: 500; color: var(--t2);
  width: 100%; border: none; background: none;
  text-align: left; transition: all .15s;
  margin-bottom: 2px;
}
.nav-item:hover { background: var(--s2); color: var(--t1); }
.nav-item.active { background: var(--accent-l); color: var(--accent); font-weight: 600; }
.nav-icon { font-size: 16px; width: 20px; text-align: center; }
.nav-badge {
  margin-left: auto; font-size: 11px; font-weight: 600;
  background: var(--s2); color: var(--t3);
  padding: 1px 7px; border-radius: 100px;
}
.nav-item.active .nav-badge { background: rgba(88,86,214,.12); color: var(--accent); }
.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid var(--bd);
  font-size: 11px; color: var(--t3);
}
</style>