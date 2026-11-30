#!/usr/bin/env python3
"""
Minimal Task Manager Web App
Features: Add/List/Complete/Delete, Due dates, Categories/Tags, Recurring tasks
Run: python task_app.py (serves on http://localhost:5000)
"""

import sqlite3
import os
from datetime import datetime, date, timedelta
from functools import wraps
from flask import Flask, render_template_string, request, redirect, url_for, flash, g, jsonify

DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")

# ───────────────────────────────────────────────
# Database
# ───────────────────────────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    completed INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    due_date TEXT,
    category TEXT,
    tags TEXT,              -- comma-separated
    recurring TEXT,         -- 'daily', 'weekly', 'monthly', or NULL
    last_completed TEXT,    -- for recurring tasks
    completed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_tasks_due ON tasks(due_date);
CREATE INDEX IF NOT EXISTS idx_tasks_category ON tasks(category);
"""

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        db.commit()

# ───────────────────────────────────────────────
# Helpers
# ───────────────────────────────────────────────
RECURRING_DELTAS = {
    "daily": timedelta(days=1),
    "weekly": timedelta(weeks=1),
    "monthly": timedelta(days=30),  # approximate
}

def parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None

def fmt_date(d):
    if isinstance(d, str):
        return d
    if isinstance(d, date):
        return d.isoformat()
    return ""

def task_to_dict(row):
    d = dict(row)
    d["tags_list"] = [t.strip() for t in (d["tags"] or "").split(",") if t.strip()]
    d["is_overdue"] = (
        d["due_date"] and not d["completed"] and parse_date(d["due_date"]) < date.today()
    )
    d["due_fmt"] = fmt_date(d["due_date"])
    d["created_fmt"] = fmt_date(d["created_at"])
    return d

def get_categories():
    db = get_db()
    rows = db.execute("SELECT DISTINCT category FROM tasks WHERE category IS NOT NULL AND category != '' ORDER BY category").fetchall()
    return [r["category"] for r in rows]

def get_all_tags():
    db = get_db()
    rows = db.execute("SELECT tags FROM tasks WHERE tags IS NOT NULL AND tags != ''").fetchall()
    tags = set()
    for r in rows:
        for t in (r["tags"] or "").split(","):
            t = t.strip()
            if t:
                tags.add(t)
    return sorted(tags)

# ───────────────────────────────────────────────
# Recurring task logic
# ───────────────────────────────────────────────
def maybe_create_next_recurring(task):
    """If task is recurring and just completed, create the next occurrence."""
    if not task["recurring"] or task["recurring"] not in RECURRING_DELTAS:
        return
    delta = RECURRING_DELTAS[task["recurring"]]
    last = parse_date(task["last_completed"] or task["completed_at"])
    if not last:
        return
    next_due = last + delta
    # Don't create if next due date is in the past (catch-up)
    if next_due < date.today():
        next_due = date.today()
    db = get_db()
    db.execute("""
        INSERT INTO tasks (title, description, category, tags, recurring, due_date, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        task["title"], task["description"], task["category"],
        task["tags"], task["recurring"], next_due.isoformat(),
        datetime.now().isoformat()
    ))
    db.commit()

# ───────────────────────────────────────────────
# Routes
# ───────────────────────────────────────────────
INDEX_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tasks</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">
  <style>
    .task { border: 1px solid var(--border-color); border-radius: 8px; padding: 1rem; margin-bottom: 0.75rem; display: flex; gap: 1rem; align-items: flex-start; }
    .task.completed { opacity: 0.6; text-decoration: line-through; }
    .task-header { flex: 1; }
    .task-title { font-size: 1.1rem; font-weight: 600; margin: 0 0 0.25rem; }
    .task-meta { font-size: 0.85rem; color: var(--muted-color); display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 0.5rem; }
    .tag { background: var(--primary-background); padding: 0.15rem 0.5rem; border-radius: 999px; font-size: 0.75rem; }
    .category { background: var(--secondary-background); padding: 0.15rem 0.5rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }
    .overdue { color: var(--pico-color-red-500); font-weight: 600; }
    .due-soon { color: var(--pico-color-orange-500); font-weight: 600; }
    .actions { display: flex; gap: 0.5rem; flex-wrap: wrap; }
    .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.8rem; }
    form.inline { display: inline; }
    .filter-bar { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.5rem; align-items: center; }
    .stats { display: flex; gap: 2rem; margin-bottom: 1rem; font-size: 0.9rem; color: var(--muted-color); }
    .stat { font-weight: 600; color: inherit; }
    .empty { text-align: center; padding: 3rem; color: var(--muted-color); }
  </style>
</head>
<body>
<main class="container" style="max-width: 800px; margin-top: 2rem;">
  <header>
    <h1>Tasks</h1>
    <p>Minimal task manager with due dates, categories, tags & recurring tasks</p>
  </header>

  <div class="stats">
    <span class="stat">{{ total }} total</span>
    <span class="stat">{{ active }} active</span>
    <span class="stat">{{ completed }} done</span>
    <span class="stat">{{ overdue }} overdue</span>
  </div>

  <!-- Add Task Form -->
  <details open>
    <summary><strong>Add Task</strong></summary>
    <form method="POST" action="{{ url_for('add_task') }}" class="grid" style="margin-top: 1rem;">
      <div class="grid" style="grid-template-columns: 2fr 1fr 1fr 1fr auto; gap: 0.5rem; align-items: end;">
        <div>
          <label>Title <input type="text" name="title" required placeholder="What needs to be done?"></label>
        </div>
        <div>
          <label>Due Date <input type="date" name="due_date"></label>
        </div>
        <div>
          <label>Category
            <select name="category">
              <option value="">—</option>
              {% for c in categories %}<option value="{{ c }}">{{ c }}</option>{% endfor %}
            </select>
          </label>
        </div>
        <div>
          <label>Recurring
            <select name="recurring">
              <option value="">None</option>
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
            </select>
          </label>
        </div>
        <button type="submit">Add</button>
      </div>
      <div style="margin-top: 0.5rem;">
        <label>Description <textarea name="description" rows="2" placeholder="Optional details..."></textarea></label>
      </div>
      <div style="margin-top: 0.5rem;">
        <label>Tags (comma-separated) <input type="text" name="tags" placeholder="work, urgent, home"></label>
      </div>
    </form>
  </details>

  <!-- Filters -->
  <div class="filter-bar">
    <form method="GET" class="inline">
      <input type="hidden" name="filter" value="all">
      <button type="submit" class="{{ 'secondary' if current_filter != 'all' else '' }}">All</button>
    </form>
    <form method="GET" class="inline">
      <input type="hidden" name="filter" value="active">
      <button type="submit" class="{{ 'secondary' if current_filter != 'active' else '' }}">Active</button>
    </form>
    <form method="GET" class="inline">
      <input type="hidden" name="filter" value="completed">
      <button type="submit" class="{{ 'secondary' if current_filter != 'completed' else '' }}">Completed</button>
    </form>
    <form method="GET" class="inline">
      <input type="hidden" name="filter" value="overdue">
      <button type="submit" class="{{ 'secondary' if current_filter != 'overdue' else '' }}">Overdue</button>
    </form>
    <form method="GET" class="inline" style="flex: 1;">
      <label>Category
        <select name="category" onchange="this.form.submit()">
          <option value="">All Categories</option>
          {% for c in categories %}
          <option value="{{ c }}" {% if current_category == c %}selected{% endif %}>{{ c }}</option>
          {% endfor %}
        </select>
      </label>
      <input type="hidden" name="filter" value="{{ current_filter }}">
    </form>
  </div>

  <!-- Task List -->
  {% if tasks %}
    {% for task in tasks %}
    <article class="task {% if task.completed %}completed{% endif %}">
      <form method="POST" action="{{ url_for('toggle_task', task_id=task.id) }}" class="inline">
        <input type="checkbox" {% if task.completed %}checked{% endif %} onchange="this.form.submit()">
      </form>
      <div class="task-header">
        <h3 class="task-title">{{ task.title }}</h3>
        {% if task.description %}
        <p style="margin: 0.25rem 0 0; color: var(--muted-color);">{{ task.description }}</p>
        {% endif %}
        <div class="task-meta">
          {% if task.due_date %}
            <span class="{% if task.is_overdue %}overdue{% elif task.due_date_obj and task.due_date_obj <= (today + timedelta(days=3)) %}due-soon{% endif %}">
              📅 {{ task.due_fmt }}{% if task.is_overdue %} (OVERDUE){% elif task.due_date_obj and task.due_date_obj <= (today + timedelta(days=3)) %} (soon){% endif %}
            </span>
          {% endif %}
          {% if task.category %}<span class="category">📁 {{ task.category }}</span>{% endif %}
          {% if task.recurring %}<span class="tag">🔁 {{ task.recurring }}</span>{% endif %}
          {% for tag in task.tags_list %}<span class="tag">#{{ tag }}</span>{% endfor %}
        </div>
      </div>
      <div class="actions">
        <form method="POST" action="{{ url_for('edit_task', task_id=task.id) }}" class="inline">
          <button class="btn-sm outline">Edit</button>
        </form>
        <form method="POST" action="{{ url_for('delete_task', task_id=task.id) }}" class="inline" onsubmit="return confirm('Delete this task?')">
          <button class="btn-sm" style="background: var(--pico-color-red-500); border-color: var(--pico-color-red-500);">Delete</button>
        </form>
      </div>
    </article>
    {% endfor %}
  {% else %}
    <div class="empty">No tasks found. Add one above! ✨</div>
  {% endif %}
</main>
</body>
</html>
"""

EDIT_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Edit Task</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">
</head>
<body>
<main class="container" style="max-width: 600px; margin-top: 3rem;">
  <a href="{{ url_for('index') }}">← Back</a>
  <h1>Edit Task</h1>
  <form method="POST" action="{{ url_for('edit_task', task_id=task.id) }}" class="grid">
    <div>
      <label>Title <input type="text" name="title" value="{{ task.title }}" required></label>
    </div>
    <div>
      <label>Due Date <input type="date" name="due_date" value="{{ task.due_fmt }}"></label>
    </div>
    <div>
      <label>Category
        <select name="category">
          <option value="">—</option>
          {% for c in categories %}
          <option value="{{ c }}" {% if task.category == c %}selected{% endif %}>{{ c }}</option>
          {% endfor %}
        </select>
      </label>
    </div>
    <div>
      <label>Recurring
        <select name="recurring">
          <option value="">None</option>
          <option value="daily" {% if task.recurring == 'daily' %}selected{% endif %}>Daily</option>
          <option value="weekly" {% if task.recurring == 'weekly' %}selected{% endif %}>Weekly</option>
          <option value="monthly" {% if task.recurring == 'monthly' %}selected{% endif %}>Monthly</option>
        </select>
      </label>
    </div>
    <div style="grid-column: 1/-1;">
      <label>Description <textarea name="description" rows="3">{{ task.description or '' }}</textarea></label>
    </div>
    <div style="grid-column: 1/-1;">
      <label>Tags (comma-separated) <input type="text" name="tags" value="{{ task.tags or '' }}"></label>
    </div>
    <div style="grid-column: 1/-1; display: flex; gap: 0.5rem;">
      <button type="submit">Save</button>
      <a href="{{ url_for('index') }}" class="secondary" role="button">Cancel</a>
    </div>
  </form>
</main>
</body>
</html>
"""

@app.route("/")
def index():
    filter_ = request.args.get("filter", "active")
    category = request.args.get("category", "")

    db = get_db()
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if filter_ == "active":
        query += " AND completed = 0"
    elif filter_ == "completed":
        query += " AND completed = 1"
    elif filter_ == "overdue":
        query += " AND completed = 0 AND due_date IS NOT NULL AND due_date < ?"
        params.append(date.today().isoformat())

    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY completed ASC, due_date IS NULL, due_date ASC, created_at DESC"
    rows = db.execute(query, params).fetchall()
    tasks = [task_to_dict(r) for r in rows]

    # Add date objects for template logic
    for t in tasks:
        t["due_date_obj"] = parse_date(t["due_date"])
        t["today"] = date.today()

    # Stats
    all_rows = db.execute("SELECT completed, due_date FROM tasks").fetchall()
    total = len(all_rows)
    completed = sum(1 for r in all_rows if r["completed"])
    active = total - completed
    overdue = sum(1 for r in all_rows if not r["completed"] and r["due_date"] and parse_date(r["due_date"]) < date.today())

    return render_template_string(INDEX_HTML,
        tasks=tasks,
        categories=get_categories(),
        current_filter=filter_,
        current_category=category,
        total=total, active=active, completed=completed, overdue=overdue,
        today=date.today(),
        timedelta=timedelta,
    )

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form["title"].strip()
    if not title:
        flash("Title required")
        return redirect(url_for("index"))

    due_date = parse_date(request.form.get("due_date"))
    category = request.form.get("category", "").strip() or None
    tags = request.form.get("tags", "").strip() or None
    recurring = request.form.get("recurring") or None
    description = request.form.get("description", "").strip() or None

    db = get_db()
    db.execute("""
        INSERT INTO tasks (title, description, due_date, category, tags, recurring, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (title, description, fmt_date(due_date), category, tags, recurring, datetime.now().isoformat()))
    db.commit()
    flash("Task added")
    return redirect(url_for("index"))

@app.route("/task/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        flash("Task not found")
        return redirect(url_for("index"))

    new_completed = 0 if task["completed"] else 1
    now = datetime.now().isoformat()

    if new_completed:
        db.execute("UPDATE tasks SET completed = 1, completed_at = ?, last_completed = ? WHERE id = ?",
                   (now, now, task_id))
        # Create next recurring instance
        maybe_create_next_recurring(dict(task))
    else:
        db.execute("UPDATE tasks SET completed = 0, completed_at = NULL WHERE id = ?", (task_id,))

    db.commit()
    return redirect(url_for("index"))

@app.route("/task/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        flash("Task not found")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form["title"].strip()
        due_date = parse_date(request.form.get("due_date"))
        category = request.form.get("category", "").strip() or None
        tags = request.form.get("tags", "").strip() or None
        recurring = request.form.get("recurring") or None
        description = request.form.get("description", "").strip() or None

        db.execute("""
            UPDATE tasks SET title=?, description=?, due_date=?, category=?, tags=?, recurring=?
            WHERE id=?
        """, (title, description, fmt_date(due_date), category, tags, recurring, task_id))
        db.commit()
        flash("Task updated")
        return redirect(url_for("index"))

    return render_template_string(EDIT_HTML,
        task=task_to_dict(task),
        categories=get_categories(),
    )

@app.route("/task/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    flash("Task deleted")
    return redirect(url_for("index"))

# ───────────────────────────────────────────────
# API (optional, for integrations)
# ───────────────────────────────────────────────
@app.route("/api/tasks")
def api_tasks():
    db = get_db()
    rows = db.execute("SELECT * FROM tasks ORDER BY completed, due_date IS NULL, due_date").fetchall()
    return jsonify([task_to_dict(r) for r in rows])

@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    data = request.get_json() or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "title required"}), 400
    due = parse_date(data.get("due_date"))
    db = get_db()
    cur = db.execute("""
        INSERT INTO tasks (title, description, due_date, category, tags, recurring, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (title, data.get("description"), fmt_date(due), data.get("category"), data.get("tags"), data.get("recurring"), datetime.now().isoformat()))
    db.commit()
    return jsonify({"id": cur.lastrowid}), 201

# ───────────────────────────────────────────────
# Entrypoint
# ───────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("Starting task manager on http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)