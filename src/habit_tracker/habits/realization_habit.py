
from habit_tracker.db import get_db_connection
from datetime import date



def realisation_of_habit(habit_id: int, realisation_date: date)->None:
    """realisation_date est pour entry_date dans la table habits_entries"""
    today_str = realisation_date.isoformat()
    if habit_id <= 0:
        raise ValueError("Habit ID must be a positive integer.")
    with get_db_connection() as conn:
        id_exists = conn.execute("SELECT 1 FROM habits WHERE id = ?", (habit_id,)).fetchone()
        if not id_exists:
            raise ValueError(f"Habit ID {habit_id} does not exist.")
        cursor = conn.execute(
            """
            INSERT INTO habit_entries (habit_id, entry_date, completed)
            VALUES (?, ?, 1)
            ON CONFLICT(habit_id, entry_date)
            DO UPDATE SET completed = excluded.completed
            """,
            (habit_id, today_str),
        )
        conn.commit()


def UNrealisation_of_habit(habit_id: int, realisation_date: date)->None:
    """realisation_date est pour entry_date dans la table habits_entries"""
    today_str = realisation_date.isoformat()
    if habit_id <= 0:
        raise ValueError("Habit ID must be a positive integer.")
    with get_db_connection() as conn:
        id_exists = conn.execute("SELECT 1 FROM habits WHERE id = ?", (habit_id,)).fetchone()
        if not id_exists:
            raise ValueError(f"Habit ID {habit_id} does not exist.")
        cursor = conn.execute(
            """
            INSERT INTO habit_entries (habit_id, entry_date, completed)
            VALUES (?, ?, 0)
            ON CONFLICT(habit_id, entry_date)
            DO UPDATE SET completed = excluded.completed
            """,
            (habit_id, today_str),
        )
        conn.commit()

if __name__ == "__main__":
    realisation_of_habit(1, date.today())  # Example usage
    UNrealisation_of_habit(1, date.today())  # Example usage