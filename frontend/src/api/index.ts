export interface Todo {
  id: number
  title: string
  description: string
  status: 'todo' | 'doing' | 'done'
  priority: 'high' | 'medium' | 'low'
  category: string
  tags: string[]
  due_date: string
  sort_order: number
  created_at: string
  updated_at: string
  completed_at: string | null
}

export interface TodoCreate {
  title: string
  description?: string
  status?: string
  priority?: string
  category?: string
  tags?: string[]
  due_date?: string
}

export interface ReportData {
  total: number
  done: number
  completion_rate: number
  by_priority: Record<string, number>
  by_category: { category: string; count: number }[]
  trend: { date: string; count: number }[]
  upcoming: Todo[]
}

const BASE = '/api'

async function request<T>(url: string, opts?: RequestInit): Promise<T> {
  const res = await fetch(BASE + url, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (res.status === 204) return null as T
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const api = {
  listTodos: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : ''
    return request<Todo[]>('/todos' + qs)
  },
  getTodo: (id: number) => request<Todo>(`/todos/${id}`),
  createTodo: (data: TodoCreate) => request<Todo>('/todos', { method: 'POST', body: JSON.stringify(data) }),
  updateTodo: (id: number, data: Partial<TodoCreate>) => request<Todo>(`/todos/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteTodo: (id: number) => request<void>(`/todos/${id}`, { method: 'DELETE' }),
  getStats: () => request<{ todo: number; doing: number; done: number }>('/stats'),
  getCategories: () => request<string[]>('/categories'),
  getTags: () => request<string[]>('/tags'),
  getCalendar: (month: string) => request<Todo[]>(`/calendar?month=${month}`),
  getReport: () => request<ReportData>('/report'),
}