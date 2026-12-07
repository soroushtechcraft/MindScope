from contextlib import asynccontextmanager
import csv
import io
import random
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import get_connection, initialize_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="MindScope API",
    description="A cognitive research companion by SoroushTechCraft",
    version="0.1.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


class FocusSessionIn(BaseModel):
    duration_minutes: int = Field(gt=0, le=1440)
    focus_score: int = Field(ge=1, le=10)
    distractions: int = Field(ge=0, le=1000)
    context: str = Field(default="", max_length=500)


class MemoryAttemptIn(BaseModel):
    language: str = Field(default="en", pattern="^(en|fa|ru)$")
    total_words: int = Field(gt=0, le=100)
    recalled_words: int = Field(ge=0, le=100)


@app.get("/", response_class=HTMLResponse)
def home():
    return (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
def health():
    return {"status": "online", "application": "MindScope", "brand": "SoroushTechCraft"}


@app.post("/api/focus-sessions", status_code=201)
def create_focus_session(payload: FocusSessionIn):
    with get_connection() as db:
        cursor = db.execute(
            """INSERT INTO focus_sessions
            (duration_minutes, focus_score, distractions, context)
            VALUES (?, ?, ?, ?)""",
            (payload.duration_minutes, payload.focus_score,
             payload.distractions, payload.context.strip()),
        )
        return {"id": cursor.lastrowid, "status": "saved"}


@app.get("/api/focus-sessions")
def list_focus_sessions(limit: int = 50):
    limit = max(1, min(limit, 200))
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM focus_sessions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


_WORD_BANK = {
    "en": ["apple", "river", "window", "planet", "garden", "mirror", "forest", "clock", "ocean", "bridge", "candle", "meadow"],
    "fa": ["سیب", "رودخانه", "پنجره", "سیاره", "باغ", "آینه", "جنگل", "ساعت", "اقیانوس", "پل", "شمع", "چمنزار"],
    "ru": ["яблоко", "река", "окно", "планета", "сад", "зеркало", "лес", "часы", "океан", "мост", "свеча", "луг"],
}


@app.get("/api/memory/words")
def memory_words(language: str = "en", count: int = 8):
    if language not in _WORD_BANK:
        raise HTTPException(status_code=400, detail="Unsupported language")
    count = max(3, min(count, 10))
    return {"language": language, "words": random.sample(_WORD_BANK[language], count)}


@app.post("/api/memory-attempts", status_code=201)
def create_memory_attempt(payload: MemoryAttemptIn):
    if payload.recalled_words > payload.total_words:
        raise HTTPException(status_code=400, detail="Recalled words cannot exceed total words")
    accuracy = round(payload.recalled_words / payload.total_words * 100, 2)
    with get_connection() as db:
        cursor = db.execute(
            """INSERT INTO memory_attempts
            (language, total_words, recalled_words, accuracy)
            VALUES (?, ?, ?, ?)""",
            (payload.language, payload.total_words, payload.recalled_words, accuracy),
        )
        return {"id": cursor.lastrowid, "accuracy": accuracy, "status": "saved"}


@app.get("/api/memory-attempts")
def list_memory_attempts(limit: int = 50):
    limit = max(1, min(limit, 200))
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM memory_attempts ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/summary")
def summary():
    with get_connection() as db:
        focus = db.execute("""
            SELECT COUNT(*) AS count,
                   COALESCE(AVG(focus_score), 0) AS average_score,
                   COALESCE(SUM(duration_minutes), 0) AS total_minutes,
                   COALESCE(SUM(distractions), 0) AS total_distractions
            FROM focus_sessions
        """).fetchone()
        memory = db.execute("""
            SELECT COUNT(*) AS count, COALESCE(AVG(accuracy), 0) AS average_accuracy
            FROM memory_attempts
        """).fetchone()
    return {
        "focus_sessions": focus["count"],
        "average_focus": round(focus["average_score"], 2),
        "total_focus_minutes": focus["total_minutes"],
        "total_distractions": focus["total_distractions"],
        "memory_attempts": memory["count"],
        "average_memory_accuracy": round(memory["average_accuracy"], 2),
    }


@app.get("/api/export.csv")
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "duration_minutes", "focus_score", "distractions", "context", "created_at"])
    with get_connection() as db:
        rows = db.execute("SELECT * FROM focus_sessions ORDER BY id").fetchall()
        for row in rows:
            writer.writerow([row["id"], row["duration_minutes"], row["focus_score"],
                             row["distractions"], row["context"], row["created_at"]])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="mindscope-focus.csv"'},
    )
