from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from typing import Optional
import json
import os

from backend.database import get_db, init_db
from backend.models import TodoCreate, TodoUpdate, TodoOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Dooit", lifespan=lifespan)

# Serve frontend
_static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(_static_dir):
    app.mount("/assets", StaticFiles(directory=os.path.join(_static_dir, "assets")), name="assets")


@app.get("/")
async def index():
    return FileResponse(os.path.join(_static_dir, "index.html"))


def _row_to_dict(row) -> dict:
    d = dict(row)
    d["tags"] = json.loads(d.get("tags") or "[]")
    return d


def _build_where(status, priority, category, tag, search):
    conds, params = [], []
    if status:
        conds.append("status = ?")
        params.append(status)
    if priority:
        conds.append("priority = ?")
        params.append(priority)
    if category:
        conds.append("category = ?")
        params.append(category)
    if tag:
        conds.append("tags LIKE ?")
        params.append(f'%"{tag}"%')
    if search:
        conds.append("(title LIKE ? OR description LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])
    where = " AND ".join(conds) if conds else "1=1"
    return where, params


# ---- CRUD ----

@app.get("/api/todos", response_model=list[TodoOut])
async def list_todos(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    where, params = _build_where(status, priority, category, tag, search)
    db = get_db()
    rows = db.execute(
        f"SELECT * FROM todo_item WHERE {where} ORDER BY "
        "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, "
        "due_date ASC, sort_order ASC, created_at DESC",
        params,
    ).fetchall()
    db.close()
    return [TodoOut(**_row_to_dict(r)) for r in rows]


@app.get("/api/todos/{todo_id}", response_model=TodoOut)
async def get_todo(todo_id: int):
    db = get_db()
    row = db.execute("SELECT * FROM todo_item WHERE id = ?", (todo_id,)).fetchone()
    db.close()
    if not row:
        raise HTTPException(404, "Not found")
    return TodoOut(**_row_to_dict(row))


@app.post("/api/todos", response_model=TodoOut, status_code=201)
async def create_todo(item: TodoCreate):
    db = get_db()
    cur = db.execute(
        "INSERT INTO todo_item (title, description, status, priority, category, tags, due_date) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (item.title, item.description, item.status, item.priority,
         item.category, json.dumps(item.tags, ensure_ascii=False), item.due_date),
    )
    db.commit()
    row = db.execute("SELECT * FROM todo_item WHERE id = ?", (cur.lastrowid,)).fetchone()
    db.close()
    return TodoOut(**_row_to_dict(row))


@app.put("/api/todos/{todo_id}", response_model=TodoOut)
async def update_todo(todo_id: int, item: TodoUpdate):
    db = get_db()
    existing = db.execute("SELECT * FROM todo_item WHERE id = ?", (todo_id,)).fetchone()
    if not existing:
        db.close()
        raise HTTPException(404, "Not found")

    updates = item.model_dump(exclude_none=True)
    if "tags" in updates and isinstance(updates["tags"], list):
        updates["tags"] = json.dumps(updates["tags"], ensure_ascii=False)

    if updates:
        set_parts = [f"{k} = ?" for k in updates]
        set_parts.append("updated_at = datetime('now','localtime')")
        if updates.get("status") == "done":
            set_parts.append("completed_at = datetime('now','localtime')")
        elif updates.get("status") in ("todo", "doing"):
            set_parts.append("completed_at = NULL")
        set_clause = ", ".join(set_parts)
        params = list(updates.values()) + [todo_id]
        db.execute(f"UPDATE todo_item SET {set_clause} WHERE id = ?", params)
        db.commit()

    row = db.execute("SELECT * FROM todo_item WHERE id = ?", (todo_id,)).fetchone()
    db.close()
    return TodoOut(**_row_to_dict(row))


@app.delete("/api/todos/{todo_id}", status_code=204)
async def delete_todo(todo_id: int):
    db = get_db()
    db.execute("DELETE FROM todo_item WHERE id = ?", (todo_id,))
    db.commit()
    db.close()


# ---- Stats & Meta ----

@app.get("/api/stats")
async def stats():
    db = get_db()
    rows = db.execute("SELECT status, COUNT(*) as cnt FROM todo_item GROUP BY status").fetchall()
    db.close()
    result = {r["status"]: r["cnt"] for r in rows}
    return {"todo": result.get("todo", 0), "doing": result.get("doing", 0), "done": result.get("done", 0)}


@app.get("/api/categories")
async def list_categories():
    db = get_db()
    rows = db.execute("SELECT DISTINCT category FROM todo_item WHERE category != '' ORDER BY category").fetchall()
    db.close()
    return [r["category"] for r in rows]


@app.get("/api/tags")
async def list_tags():
    db = get_db()
    rows = db.execute("SELECT tags FROM todo_item WHERE tags != '[]'").fetchall()
    db.close()
    all_tags = set()
    for r in rows:
        all_tags.update(json.loads(r["tags"]))
    return sorted(all_tags)


@app.get("/api/calendar")
async def calendar_data(month: str = Query(..., description="YYYY-MM")):
    """Return todos with due_date in the given month."""
    db = get_db()
    rows = db.execute(
        "SELECT * FROM todo_item WHERE due_date LIKE ? AND due_date != '' ORDER BY due_date ASC",
        (month + "%",),
    ).fetchall()
    db.close()
    return [TodoOut(**_row_to_dict(r)) for r in rows]


@app.get("/api/report")
async def report():
    db = get_db()
    total = db.execute("SELECT COUNT(*) as c FROM todo_item").fetchone()["c"]
    done = db.execute("SELECT COUNT(*) as c FROM todo_item WHERE status='done'").fetchone()["c"]
    by_priority = db.execute(
        "SELECT priority, COUNT(*) as cnt FROM todo_item GROUP BY priority"
    ).fetchall()
    by_category = db.execute(
        "SELECT category, COUNT(*) as cnt FROM todo_item WHERE category != '' GROUP BY category ORDER BY cnt DESC"
    ).fetchall()
    # Last 7 days completion trend
    trend = db.execute("""
        SELECT date(completed_at) as d, COUNT(*) as cnt
        FROM todo_item
        WHERE completed_at >= date('now', '-7 days')
        GROUP BY d ORDER BY d
    """).fetchall()
    # Upcoming (next 3 days)
    upcoming = db.execute("""
        SELECT * FROM todo_item
        WHERE due_date != '' AND due_date <= date('now', '+3 days') AND status != 'done'
        ORDER BY due_date ASC LIMIT 10
    """).fetchall()
    db.close()
    return {
        "total": total,
        "done": done,
        "completion_rate": round(done / total * 100) if total else 0,
        "by_priority": {r["priority"]: r["cnt"] for r in by_priority},
        "by_category": [{"category": r["category"], "count": r["cnt"]} for r in by_category],
        "trend": [{"date": r["d"], "count": r["cnt"]} for r in trend],
        "upcoming": [TodoOut(**_row_to_dict(r)) for r in upcoming],
    }


# Fallback: serve index.html for SPA routes
@app.get("/{full_path:path}")
async def spa_fallback(full_path: str):
    file_path = os.path.join(_static_dir, full_path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(_static_dir, "index.html"))