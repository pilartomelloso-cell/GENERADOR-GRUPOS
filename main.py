from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3

app = FastAPI(title="Generador de Grupos API")

DB_FILE = "grupos.db"

class Student(BaseModel):
    name: str
    first: str
    last: str
    genero: str
    ayuda: int
    like: List[str] = []
    avoid: List[str] = []
    foto: Optional[str] = None
    lockGroup: Optional[int] = None
    locked: Optional[bool] = False

class ClassData(BaseModel):
    name: str
    students: List[Student]

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            name TEXT PRIMARY KEY,
            data TEXT
        )
        """)
init_db()

@app.get("/classes")
def list_classes():
    with sqlite3.connect(DB_FILE) as conn:
        cur = conn.execute("SELECT name FROM classes")
        return [row[0] for row in cur.fetchall()]

@app.get("/classes/{name}")
def get_class(name: str):
    with sqlite3.connect(DB_FILE) as conn:
        cur = conn.execute("SELECT data FROM classes WHERE name=?", (name,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Clase no encontrada")
        import json
        return {"name": name, "students": json.loads(row[0])}

@app.post("/classes")
def save_class(data: ClassData):
    import json
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("REPLACE INTO classes (name, data) VALUES (?, ?)",
                     (data.name, json.dumps([s.dict() for s in data.students])))
    return {"ok": True, "name": data.name}

@app.delete("/classes/{name}")
def delete_class(name: str):
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("DELETE FROM classes WHERE name=?", (name,))
    return {"ok": True}
