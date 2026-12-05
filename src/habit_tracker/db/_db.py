from datetime import date
import os
import sqlite3
from pathlib import Path

def get_db_path() -> Path:
    """ returns the path to the database file, 
    creating the directory if it doesn't exist. """
    storage_dir = os.environ.get("FLET_APP_STORAGE_DATA")
    if storage_dir:
        base_dir = Path(storage_dir)
    else:
        base_dir = Path(__file__).resolve().parent.parent.parent.parent / "data"
    base_dir.mkdir(parents=True, exist_ok=True)
    print(f"Database path: {base_dir / 'habit_tracker.sqlite3'}")
    return base_dir / "habit_tracker.sqlite3"


def get_db_connection() -> sqlite3.Connection:
    """ returns a connection to the database, creating the database file if it doesn't exist. """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    # without this, row[0], row[1]. With it, row["column_name"], it's like a dictionary.
    conn.row_factory = sqlite3.Row 
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """ initializes the database, creating the tables if they don't exist. """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create habits table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            frequency_type TEXT NOT NULL CHECK(frequency_type IN ('daily', 'weekly_count')),
            target_per_week INTEGER NOT NULL DEFAULT 1 CHECK (target_per_week >= 1),
            created_date TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
        );
        """
    )

    # Create habit_logs table
    cursor.execute(
        """
            CREATE TABLE IF NOT EXISTS habit_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                entry_date TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
                UNIQUE (habit_id, entry_date),
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
            );  
            """
    )

    conn.commit()
    conn.close()    


def get_habits(only_active: bool = True) -> list[sqlite3.Row]:
    query ="SELECT id, name, frequency_type, target_per_week, active FROM habits"
    if only_active:
        query += " WHERE active = 1"
    with get_db_connection() as conn:
        cursor = conn.execute(query)
        return cursor.fetchall()