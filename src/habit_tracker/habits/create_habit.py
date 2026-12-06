from habit_tracker.db import get_db_connection, init_db
from datetime import date


def create_habit(name: str, frequency_type: str = "daily", target_per_week: int=1) -> int:
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Habit name cannot be empty.")
    if frequency_type == "daily":
        target = 1
    elif frequency_type == "weekly_count":
        if (
            isinstance(target_per_week, bool)
            or not isinstance(target_per_week, int)
            or target_per_week <= 0
        ):
            raise ValueError("Weekly target must be a positive integer.")
        target = target_per_week
    else:
        raise ValueError("Invalid frequency type. Must be 'daily' or 'weekly_count'.")

    today_str = date.today().isoformat()
    init_db()
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO habits (name, frequency_type, target_per_week, created_date, active)
            VALUES (?, ?, ?, ?, 1)
            """,
            (clean_name, frequency_type, target, today_str),
        )
        conn.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("Failed to insert habit into the database.")
        return int(cursor.lastrowid)


if __name__ == "__main__":
    # Example usage
    habit_id = create_habit("Test Habit", "daily")
    print(f"Habit created with ID: {habit_id}")
