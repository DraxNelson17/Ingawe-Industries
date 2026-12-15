"""SQLite persistence for Ingawe Enterprise contact messages."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ingawe.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            subject TEXT,
            message TEXT NOT NULL,
            submitted_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def save_message(name, email, phone, subject, message):
    conn = get_connection()
    conn.execute(
        "INSERT INTO messages (name, email, phone, subject, message) VALUES (?, ?, ?, ?, ?)",
        (name, email, phone, subject, message),
    )
    conn.commit()
    conn.close()


def get_all_messages():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM messages ORDER BY submitted_at DESC").fetchall()
    conn.close()
    return rows
