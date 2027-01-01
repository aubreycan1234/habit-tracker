import sqlite3
from database import DATABASE
from datetime import date, timedelta


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def get_all_habits():
    connection = get_connection()

    habits = connection.execute(
        "SELECT * FROM habits ORDER BY id"
    ).fetchall()

    connection.close()

    return habits


def add_habit(name, description, frequency, scheduled_days=None):
    connection = get_connection()

    connection.execute("""
        INSERT INTO habits
        (name, description, frequency, scheduled_days, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        description,
        frequency,
        scheduled_days,
        date.today().isoformat()
    ))

    connection.commit()
    connection.close()

def delete_habit(habit_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM habits WHERE id = ?",
        (habit_id,)
    )

    connection.commit()
    connection.close()

def update_habit(habit_id, name, description, frequency, scheduled_days=None):
    connection = get_connection()

    connection.execute("""
        UPDATE habits
        SET name = ?,
            description = ?,
            frequency = ?,
            scheduled_days = ?
        WHERE id = ?
    """, (
        name,
        description,
        frequency,
        scheduled_days,
        habit_id
    ))

    connection.commit()
    connection.close()

def complete_habit(habit_id, completion_date):
    connection = get_connection()

    connection.execute("""
        INSERT OR IGNORE INTO completions
        (habit_id, completion_date)
        VALUES (?, ?)
    """, (habit_id, completion_date))

    connection.commit()
    connection.close()

def get_completions(habit_id):
    connection = get_connection()

    completions = connection.execute("""
        SELECT completion_date
        FROM completions
        WHERE habit_id = ?
        ORDER BY completion_date DESC
    """, (habit_id,)).fetchall()

    connection.close()

    return completions

def get_all_completions():
    connection = get_connection()

    completions = connection.execute("""
        SELECT completions.*, habits.name AS habit_name
        FROM completions
        JOIN habits ON completions.habit_id = habits.id
        ORDER BY completion_date DESC
    """).fetchall()

    connection.close()

    return completions

def calculate_streaks(habit_id):
    connection = get_connection()

    habit = connection.execute(
        "SELECT * FROM habits WHERE id = ?",
        (habit_id,)
    ).fetchone()

    completions = connection.execute("""
        SELECT completion_date
        FROM completions
        WHERE habit_id = ?
        ORDER BY completion_date
    """, (habit_id,)).fetchall()

    connection.close()

    if not habit or not completions:
        return 0, 0

    completed_dates = {
        date.fromisoformat(row["completion_date"])
        for row in completions
    }

    if habit["frequency"] == "daily":
        scheduled_days = set(range(7))
    else:
        day_names = (habit["scheduled_days"] or "").split(",")
        scheduled_days = {
            ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"].index(day)
            for day in day_names if day
        }

    # Calculate longest streak
    longest_streak = 0
    streak = 0

    for completed_date in sorted(completed_dates):
        if streak == 0:
            streak = 1
        else:
            current_date = previous_completed_date + timedelta(days=1)

            while current_date < completed_date:
                if current_date.weekday() in scheduled_days:
                    break
                current_date += timedelta(days=1)

            if current_date == completed_date:
                streak += 1
            else:
                streak = 1

        longest_streak = max(longest_streak, streak)
        previous_completed_date = completed_date

    # Calculate current streak
    current_streak = 0
    check_date = date.today()

    if check_date not in completed_dates:
        check_date -= timedelta(days=1)

    while check_date >= min(completed_dates):
        if check_date.weekday() in scheduled_days:
            if check_date in completed_dates:
                current_streak += 1
            else:
                break

        check_date -= timedelta(days=1)

    return current_streak, longest_streak