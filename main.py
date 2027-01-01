from flask import Flask, render_template, request, redirect, url_for
from database import initialize_database
from models.habit import get_all_habits, add_habit, delete_habit, update_habit, complete_habit, get_completions, get_all_completions, calculate_streaks
from datetime import date
import calendar as cal

app = Flask(__name__)

initialize_database()


@app.route("/")
def dashboard():
    habits = get_all_habits()
    today = date.today().isoformat()

    habits_with_streaks = []
    today_habits = []
    completed_count = 0
    scheduled_count = 0

    for habit in habits:
        habit = dict(habit)

        current_streak, longest_streak = calculate_streaks(habit["id"])

        habit["current_streak"] = current_streak
        habit["longest_streak"] = longest_streak

        # Check whether the habit is scheduled today
        weekday = date.today().weekday()

        if habit["frequency"] == "daily" or weekday in [
            ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"].index(day)
            for day in (habit["scheduled_days"] or "").split(",")
            if day
        ]:
            scheduled_count += 1

            completions = get_completions(habit["id"])

            habit["completed_today"] = any(
                completion["completion_date"] == today
                for completion in completions
            )

            if habit["completed_today"]:
                completed_count += 1

            today_habits.append(habit)

        habits_with_streaks.append(habit)

    progress = (
        round((completed_count / scheduled_count) * 100)
        if scheduled_count > 0 else 0
    )

    return render_template(
        "dashboard.html",
        habits=habits_with_streaks,
        today_habits=today_habits,
        today=today,
        completed_count=completed_count,
        scheduled_count=scheduled_count,
        progress=progress
    )

@app.route("/habits", methods=["GET", "POST"])
def habits():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        frequency = request.form.get("frequency")

        scheduled_days = None

        if frequency == "scheduled":
            scheduled_days = ",".join(
                request.form.getlist("scheduled_days")
            )

        if name and frequency in ["daily", "scheduled"]:
            if frequency == "daily" or scheduled_days:
                add_habit(name, description, frequency, scheduled_days)

        return redirect(url_for("habits"))

    selected_date = request.args.get("date") or date.today().isoformat()

    all_habits = get_all_habits()
    habits_list = []

    for habit in all_habits:
        habit = dict(habit)
        completions = get_completions(habit["id"])

        habit["completed_on_selected_date"] = any(
            completion["completion_date"] == selected_date
            for completion in completions
        )

        habits_list.append(habit)

    return render_template(
        "habits.html",
        habits=habits_list,
        selected_date=selected_date
    )
    
@app.route("/delete-habit/<int:habit_id>", methods=["POST"])
def delete_habit_route(habit_id):
    delete_habit(habit_id)
    return redirect(url_for("habits"))

@app.route("/edit-habit/<int:habit_id>", methods=["GET", "POST"])
def edit_habit_route(habit_id):
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        frequency = request.form.get("frequency")

        scheduled_days = None

        if frequency == "scheduled":
            scheduled_days = ",".join(
                request.form.getlist("scheduled_days")
            )

        if name and frequency in ["daily", "scheduled"]:
            if frequency == "daily" or scheduled_days:
                update_habit(
                    habit_id, name, description,
                    frequency, scheduled_days
                )

        return redirect(url_for("habits"))

    all_habits = get_all_habits()
    habit = next(
        (h for h in all_habits if h["id"] == habit_id), None
    )

    if habit is None:
        return redirect(url_for("habits"))

    return render_template("edit_habit.html", habit=habit)

@app.route("/complete-habit/<int:habit_id>", methods=["POST"])
def complete_habit_route(habit_id):
    completion_date = request.form.get("completion_date")
    return_to = request.form.get("return_to")

    if completion_date:
        complete_habit(habit_id, completion_date)

    if return_to == "dashboard":
        return redirect(url_for("dashboard"))

    return redirect(url_for("habits", date=completion_date))

@app.route("/calendar")
def calendar():
    today = date.today()

    year = int(request.args.get("year", today.year))
    month = int(request.args.get("month", today.month))

    month_calendar = cal.Calendar(firstweekday=0)
    weeks = month_calendar.monthdayscalendar(year, month)

    completions = get_all_completions()

    completed_dates = {}

    for completion in completions:
        completion_date = completion["completion_date"]

        if completion_date not in completed_dates:
            completed_dates[completion_date] = []

        completed_dates[completion_date].append(
            completion["habit_name"]
        )

    previous_month = month - 1
    previous_year = year

    if previous_month == 0:
        previous_month = 12
        previous_year -= 1

    next_month = month + 1
    next_year = year

    if next_month == 13:
        next_month = 1
        next_year += 1

    return render_template(
        "calendar.html",
        weeks=weeks,
        year=year,
        month=month,
        month_name=cal.month_name[month],
        completed_dates=completed_dates,
        previous_month=previous_month,
        previous_year=previous_year,
        next_month=next_month,
        next_year=next_year
    )

if __name__ == "__main__":
    app.run(debug=True)

from models.habit import (
    get_all_habits,
    add_habit,
    delete_habit,
    update_habit,
    complete_habit,
    get_completions,
    get_all_completions
)