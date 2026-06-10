
"""
Модуль для работы с базой данных SQLite:
- инициализация
- добавление задачи
- получение задач
- отметка о выполнении
"""

import sqlite3
from config import DATABASE_NAME


def init_db():
    """
    Создаёт таблицу задач, если она ещё не существует.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_text TEXT NOT NULL,
            task_date TEXT NOT NULL,
            task_time TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def add_task(user_id: int, task_text: str, task_date: str, task_time: str) -> int:
    """
    Добавляет новую задачу в базу.
    Возвращает ID созданной задачи.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (user_id, task_text, task_date, task_time) VALUES (?, ?, ?, ?)",
        (user_id, task_text, task_date, task_time)
    )
    task_id = cur.lastrowid
    conn.commit()
    conn.close()
    return task_id


def get_tasks_by_date(user_id: int, task_date: str):
    """
    Возвращает список невыполненных задач пользователя на конкретную дату.
    Каждый элемент: (id, task_text, task_time)
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, task_text, task_time FROM tasks "
        "WHERE user_id=? AND task_date=? AND completed=0 "
        "ORDER BY task_time",
        (user_id, task_date)
    )
    tasks = cur.fetchall()
    conn.close()
    return tasks


def get_all_active_tasks(user_id: int):
    """
    Возвращает все невыполненные задачи пользователя.
    Каждый элемент: (task_date, id, task_text, task_time)
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT task_date, id, task_text, task_time FROM tasks "
        "WHERE user_id=? AND completed=0 "
        "ORDER BY task_date, task_time",
        (user_id,)
    )
    tasks = cur.fetchall()
    conn.close()
    return tasks


def mark_task_done(task_id: int, user_id: int) -> bool:
    """
    Отмечает задачу как выполненную.
    Возвращает True, если задача найдена и обновлена, иначе False.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM tasks WHERE id=? AND user_id=? AND completed=0",
        (task_id, user_id)
    )
    task = cur.fetchone()
    if task:
        cur.execute(
            "UPDATE tasks SET completed=1 WHERE id=? AND user_id=?",
            (task_id, user_id)
        )
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False


def get_tasks_for_reminder(task_date: str, task_time: str):
    """
    Возвращает задачи, для которых нужно отправить напоминание.
    Каждый элемент: (id, user_id, task_text)
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, user_id, task_text FROM tasks "
        "WHERE task_date=? AND task_time=? AND completed=0",
        (task_date, task_time)
    )
    tasks = cur.fetchall()
    conn.close()
    return tasks
