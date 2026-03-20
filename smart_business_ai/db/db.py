# smart_business_ai/db/db.py

import sqlite3
from pathlib import Path
from datetime import datetime
import json


class Database:
    def __init__(self, db_name: str = "ai_assistant.db"):
        base_dir = Path(__file__).resolve().parent
        base_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = base_dir / db_name

        # 💥 всегда создаём чистое подключение
        self.conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False
        )
        self.conn.row_factory = sqlite3.Row

        self._init_db()

    # -------------------------
    # INIT DB
    # -------------------------
    def _init_db(self):
        cur = self.conn.cursor()

        cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id TEXT UNIQUE,
            username TEXT,
            name TEXT,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text TEXT,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS ideas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            idea TEXT,
            analysis TEXT,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            test_name TEXT,
            score INTEGER,
            total INTEGER,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS open_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            question TEXT,
            created_at TEXT
        );
        """)

        self.conn.commit()

    # -------------------------
    # USERS
    # -------------------------
    def add_user(self, telegram_id: str, name: str, username: str = None):
        cur = self.conn.cursor()

        cur.execute("""
        INSERT OR IGNORE INTO users (telegram_id, username, name, created_at)
        VALUES (?, ?, ?, ?)
        """, (telegram_id, username, name, self._now()))

        self.conn.commit()

        cur.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
        return cur.fetchone()["id"]

    def get_user(self, telegram_id: str):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    # -------------------------
    # MESSAGES
    # -------------------------
    def save_message(self, user_id: int, text: str):
        cur = self.conn.cursor()

        cur.execute("""
        INSERT INTO messages (user_id, text, created_at)
        VALUES (?, ?, ?)
        """, (user_id, text, self._now()))

        self.conn.commit()

    # -------------------------
    # IDEAS
    # -------------------------
    def save_idea(self, user_id: int, idea: str, analysis: dict):
        cur = self.conn.cursor()

        cur.execute("""
        INSERT INTO ideas (user_id, idea, analysis, created_at)
        VALUES (?, ?, ?, ?)
        """, (
            user_id,
            idea,
            json.dumps(analysis, ensure_ascii=False),
            self._now()
        ))

        self.conn.commit()

    def get_ideas(self, user_id: int):
        cur = self.conn.cursor()

        cur.execute("""
        SELECT * FROM ideas
        WHERE user_id = ?
        ORDER BY id DESC
        """, (user_id,))

        rows = cur.fetchall()

        result = []
        for r in rows:
            item = dict(r)
            try:
                item["analysis"] = json.loads(item["analysis"])
            except:
                item["analysis"] = {}
            result.append(item)

        return result

    # -------------------------
    # TESTS
    # -------------------------
    def save_test(self, user_id: int, name: str, score: int, total: int):
        cur = self.conn.cursor()

        cur.execute("""
        INSERT INTO tests (user_id, test_name, score, total, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (user_id, name, score, total, self._now()))

        self.conn.commit()

    def get_tests(self, user_id: int):
        cur = self.conn.cursor()

        cur.execute("""
        SELECT * FROM tests
        WHERE user_id = ?
        ORDER BY id DESC
        """, (user_id,))

        return [dict(r) for r in cur.fetchall()]

    # -------------------------
    # OPEN QUESTIONS
    # -------------------------
    def save_question(self, user_id: int, question: str):
        cur = self.conn.cursor()

        cur.execute("""
        INSERT INTO open_questions (user_id, question, created_at)
        VALUES (?, ?, ?)
        """, (user_id, question, self._now()))

        self.conn.commit()

    def get_questions(self, user_id: int):
        cur = self.conn.cursor()

        cur.execute("""
        SELECT * FROM open_questions
        WHERE user_id = ?
        """, (user_id,))

        return [dict(r) for r in cur.fetchall()]

    # -------------------------
    # UTILS
    # -------------------------
    def _now(self):
        return datetime.utcnow().isoformat()

    def close(self):
        if self.conn:
            self.conn.close()