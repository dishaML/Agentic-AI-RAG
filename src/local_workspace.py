"""Single-user local persistence, deliberately disabled on Render."""
from contextlib import closing
import json
import os
import sqlite3
from src.config import DATA_DIR

def enabled():
    return not os.getenv("RENDER") and os.getenv("LOCAL_WORKSPACES","1")=="1"

def connection():
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DATA_DIR/"workspaces.sqlite3")
    db.execute("CREATE TABLE IF NOT EXISTS workspace (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)")
    return db

def load():
    if not enabled():return {}
    with closing(connection()) as db:
        row=db.execute("SELECT payload FROM workspace WHERE id=1").fetchone()
    return json.loads(row[0]) if row else {}

def save(courses):
    if not enabled():return
    # Only course content is persisted. Never serialize session state or provider keys.
    allowed=("chunks","collection","messages","cards","quizzes")
    clean={name:{k:v for k,v in course.items() if k in allowed} for name,course in courses.items()}
    with closing(connection()) as db:
        db.execute("INSERT OR REPLACE INTO workspace VALUES (1,?)",(json.dumps(clean),))
        db.commit()

