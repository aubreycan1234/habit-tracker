import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "database.db"


def initialize_database():
    connection = sqlite3.connect(DATABASE)

    connection.execute("PRAGMA foreign_keys = ON")

    cursor = connection.cursor()

    # Store habit information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            frequency TEXT NOT NULL,
            scheduled_days TEXT,
            created_at TEXT NOT NULL
        )
    """)

    # Store daily habit completions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id INTEGER NOT NULL,
            completion_date TEXT NOT NULL,
            FOREIGN KEY (habit_id) REFERENCES habits(id)
                ON DELETE CASCADE,
            UNIQUE (habit_id, completion_date)
        )
    """)

    connection.commit()
    connection.close()