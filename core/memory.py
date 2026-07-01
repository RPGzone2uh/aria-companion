"""
core/memory.py
Long-term memory using SQLite.
Stores facts about the user that persist across all conversations.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from config import MEMORY_DB, MAX_MEMORIES_PER_QUERY


def _get_conn():
    MEMORY_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(MEMORY_DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist yet."""
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                fact      TEXT NOT NULL,
                category  TEXT DEFAULT 'general',
                timestamp TEXT NOT NULL,
                importance INTEGER DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                role      TEXT NOT NULL,
                content   TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.commit()


def save_memory(fact: str, category: str = "general", importance: int = 1):
    """Save a new fact about the user."""
    with _get_conn() as conn:
        conn.execute(
            "INSERT INTO memories (fact, category, timestamp, importance) VALUES (?, ?, ?, ?)",
            (fact, category, datetime.now().isoformat(), importance),
        )
        conn.commit()
    print(f"[Memory] Saved: {fact}")


def get_recent_memories(limit: int = MAX_MEMORIES_PER_QUERY) -> str:
    """Return the most important/recent memories as a formatted string."""
    with _get_conn() as conn:
        rows = conn.execute(
            """SELECT fact, category, timestamp FROM memories
               ORDER BY importance DESC, timestamp DESC LIMIT ?""",
            (limit,),
        ).fetchall()

    if not rows:
        return ""

    lines = []
    for r in rows:
        ts = r["timestamp"][:10]  # just the date
        lines.append(f"- [{r['category']}] {r['fact']} (noted {ts})")
    return "\n".join(lines)


def search_memories(query: str, limit: int = MAX_MEMORIES_PER_QUERY) -> str:
    """Simple keyword search over stored memories."""
    words = query.lower().split()
    with _get_conn() as conn:
        rows = conn.execute("SELECT fact, category, timestamp FROM memories").fetchall()

    matches = []
    for r in rows:
        score = sum(1 for w in words if w in r["fact"].lower())
        if score > 0:
            matches.append((score, r))

    matches.sort(key=lambda x: x[0], reverse=True)
    top = matches[:limit]

    if not top:
        return get_recent_memories(limit)  # fall back to recent

    lines = [f"- [{r['category']}] {r['fact']}" for _, r in top]
    return "\n".join(lines)


def save_conversation_turn(role: str, content: str):
    """Log every conversation turn for context."""
    with _get_conn() as conn:
        conn.execute(
            "INSERT INTO conversations (role, content, timestamp) VALUES (?, ?, ?)",
            (role, content, datetime.now().isoformat()),
        )
        conn.commit()


def get_recent_history(turns: int = 10) -> list:
    """Return last N conversation turns as a list of dicts."""
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT role, content FROM conversations ORDER BY id DESC LIMIT ?",
            (turns,),
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def list_all_memories():
    """For debugging — print all stored memories."""
    with _get_conn() as conn:
        rows = conn.execute("SELECT * FROM memories ORDER BY timestamp DESC").fetchall()
    for r in rows:
        print(f"  [{r['id']}] ({r['category']}) {r['fact']}")
