import sqlite3
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse

app = FastAPI()
DB = "demo.db"


def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.executescript("""
        DROP TABLE IF EXISTS users;
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT,
            role     TEXT DEFAULT 'user'
        );
    """)
    cur.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        [
            ("admin", "s3cr3t_flag!", "admin"),
            ("alice", "qwerty123",    "user"),
            ("bob",   "hunter2",      "user"),
        ],
    )
    con.commit()
    con.close()


init_db()


@app.get("/api/check")
async def check_user(username: str = ""):
    if not username:
        return JSONResponse({"exists": False})

    con = sqlite3.connect(DB)
    cur = con.cursor()
    sql = f"SELECT id FROM users WHERE username='{username}'"
    try:
        cur.execute(sql)
        exists = cur.fetchone() is not None
    except Exception:
        exists = False
    finally:
        con.close()

    return JSONResponse({"exists": exists})


@app.get("/", response_class=HTMLResponse)
async def index():
    return open("index.html", encoding="utf-8").read()