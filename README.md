# Dooit — 待办事项管理

本地 Web 待办事项管理工具，看板 + 日历 + 报表三视图。

## 快速启动

```bash
./start.sh
```

浏览器打开 http://127.0.0.1:8370

## 技术栈

- **后端**: Python FastAPI + SQLite
- **前端**: Vue 3 + TypeScript + Vite + ECharts
- **部署**: 前端 build 产物内嵌 FastAPI，单进程运行

## 功能

- ✅ 看板视图：三列拖拽（待办/进行中/已完成）
- ✅ 日历视图：月历按截止日期展示，点日期看详情
- ✅ 报表视图：统计图表（状态/优先级/分类/趋势）
- ✅ CRUD：创建、编辑、删除待办
- ✅ 优先级：高/中/低
- ✅ 分类与标签
- ✅ 截止日期与逾期标记
- ✅ 搜索与筛选

## 开发

```bash
# 后端
pip3 install -r requirements.txt
python3 -m uvicorn backend.routes:app --host 127.0.0.1 --port 8370 --reload

# 前端（另一个终端）
cd frontend
npm install
npm run dev   # 开发模式，代理 API 到 8370
```

## API 文档

启动后访问 http://127.0.0.1:8370/docs （FastAPI 自动生成的 OpenAPI 文档）

## 数据

数据存储在 `backend/dooit.db`（SQLite），备份即复制此文件。