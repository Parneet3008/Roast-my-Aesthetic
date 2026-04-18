"""
Database service — SQLite setup for Roast My Aesthetic.
Tables: users, roasts, votes.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "roast.db")


def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            avatar_url TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS roasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            image_urls TEXT DEFAULT '[]',
            text_input TEXT DEFAULT '',
            intensity TEXT DEFAULT 'standard',
            roast_text TEXT NOT NULL,
            compliment_text TEXT NOT NULL,
            diagnosis_label TEXT NOT NULL,
            vibe_upgrade TEXT NOT NULL,
            meme_caption TEXT DEFAULT '',
            aesthetic_score INTEGER DEFAULT 50,
            is_published INTEGER DEFAULT 0,
            vote_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roast_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            vote_type TEXT DEFAULT 'up',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (roast_id) REFERENCES roasts(id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(roast_id, user_id)
        );

        CREATE INDEX IF NOT EXISTS idx_roasts_published ON roasts(is_published, vote_count);
        CREATE INDEX IF NOT EXISTS idx_votes_roast ON votes(roast_id);
    """)

    conn.commit()
    conn.close()
    print(f"[OK] Database initialized at {DB_PATH}")


def dict_from_row(row):
    """Convert a sqlite3.Row to a dictionary."""
    if row is None:
        return None
    return dict(row)


# --------------- User Operations ---------------

def create_user(username: str, email: str, password_hash: str) -> dict:
    conn = get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )
        conn.commit()
        user = conn.execute("SELECT id, username, email, created_at FROM users WHERE id = ?",
                            (cursor.lastrowid,)).fetchone()
        return dict_from_row(user)
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict:
    conn = get_db()
    try:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict_from_row(user)
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict:
    conn = get_db()
    try:
        user = conn.execute(
            "SELECT id, username, email, avatar_url, created_at FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()
        return dict_from_row(user)
    finally:
        conn.close()


# --------------- Roast Operations ---------------

def save_roast(user_id, image_urls, text_input, intensity, roast_text,
               compliment_text, diagnosis_label, vibe_upgrade, meme_caption, aesthetic_score) -> dict:
    conn = get_db()
    try:
        cursor = conn.execute(
            """INSERT INTO roasts 
               (user_id, image_urls, text_input, intensity, roast_text, compliment_text,
                diagnosis_label, vibe_upgrade, meme_caption, aesthetic_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, str(image_urls), text_input, intensity, roast_text,
             compliment_text, diagnosis_label, vibe_upgrade, meme_caption, aesthetic_score)
        )
        conn.commit()
        roast = conn.execute("SELECT * FROM roasts WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict_from_row(roast)
    finally:
        conn.close()


def publish_roast(roast_id: int, user_id: int) -> dict:
    conn = get_db()
    try:
        conn.execute(
            "UPDATE roasts SET is_published = 1 WHERE id = ? AND user_id = ?",
            (roast_id, user_id)
        )
        conn.commit()
        roast = conn.execute("SELECT * FROM roasts WHERE id = ?", (roast_id,)).fetchone()
        return dict_from_row(roast)
    finally:
        conn.close()


def get_hall_of_fame(limit: int = 20, offset: int = 0) -> list:
    conn = get_db()
    try:
        roasts = conn.execute(
            """SELECT r.*, u.username FROM roasts r 
               LEFT JOIN users u ON r.user_id = u.id
               WHERE r.is_published = 1 
               ORDER BY r.vote_count DESC, r.created_at DESC
               LIMIT ? OFFSET ?""",
            (limit, offset)
        ).fetchall()
        return [dict_from_row(r) for r in roasts]
    finally:
        conn.close()


def vote_on_roast(roast_id: int, user_id: int, vote_type: str = "up") -> dict:
    conn = get_db()
    try:
        # Check if already voted
        existing = conn.execute(
            "SELECT * FROM votes WHERE roast_id = ? AND user_id = ?",
            (roast_id, user_id)
        ).fetchone()

        if existing:
            # Remove vote if same type, change if different
            if existing["vote_type"] == vote_type:
                conn.execute("DELETE FROM votes WHERE id = ?", (existing["id"],))
                delta = -1 if vote_type == "up" else 1
            else:
                conn.execute("UPDATE votes SET vote_type = ? WHERE id = ?",
                             (vote_type, existing["id"]))
                delta = 2 if vote_type == "up" else -2
        else:
            conn.execute(
                "INSERT INTO votes (roast_id, user_id, vote_type) VALUES (?, ?, ?)",
                (roast_id, user_id, vote_type)
            )
            delta = 1 if vote_type == "up" else -1

        conn.execute("UPDATE roasts SET vote_count = vote_count + ? WHERE id = ?",
                     (delta, roast_id))
        conn.commit()

        roast = conn.execute("SELECT * FROM roasts WHERE id = ?", (roast_id,)).fetchone()
        return dict_from_row(roast)
    finally:
        conn.close()


def get_roast_by_id(roast_id: int) -> dict:
    conn = get_db()
    try:
        roast = conn.execute(
            """SELECT r.*, u.username FROM roasts r
               LEFT JOIN users u ON r.user_id = u.id
               WHERE r.id = ?""",
            (roast_id,)
        ).fetchone()
        return dict_from_row(roast)
    finally:
        conn.close()
