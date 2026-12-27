import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "dooit.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS todo_item (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'todo' CHECK(status IN ('todo','doing','done')),
            priority TEXT NOT NULL DEFAULT 'medium' CHECK(priority IN ('high','medium','low')),
            category TEXT DEFAULT '',
            tags TEXT DEFAULT '[]',
            due_date TEXT DEFAULT '',
            sort_order INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT DEFAULT (datetime('now','localtime')),
            completed_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_status ON todo_item(status);
        CREATE INDEX IF NOT EXISTS idx_priority ON todo_item(priority);
        CREATE INDEX IF NOT EXISTS idx_category ON todo_item(category);
        CREATE INDEX IF NOT EXISTS idx_due_date ON todo_item(due_date);
    """)
    conn.commit()
    conn.close()