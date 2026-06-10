
"""
Модуль с настройками проекта:
- загрузка токена
- константы
- общие объекты (часовой пояс, словарь дней недели)
"""

import os
import pytz
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# --- ТОКЕН ---
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError(
        "❌ Токен не найден! Создайте файл .env и добавьте строку: BOT_TOKEN=ваш_токен"
    )

# --- ЧАСОВОЙ ПОЯС ---
TIMEZONE = pytz.timezone('Europe/Moscow')

# --- НАЗВАНИЕ БАЗЫ ДАННЫХ ---
DATABASE_NAME = 'todos.db'

# --- ПЕРЕВОД ДНЕЙ НЕДЕЛИ ДЛЯ КЛАВИАТУР ---
WEEKDAYS_RU = {
    'Mon': 'Пн', 'Tue': 'Вт', 'Wed': 'Ср', 'Thu': 'Чт',
    'Fri': 'Пт', 'Sat': 'Сб', 'Sun': 'Вс'
}

# --- МАКСИМАЛЬНАЯ ДЛИНА ТЕКСТА ЗАДАЧИ ---
MAX_TASK_LENGTH = 200

# --- ИНТЕРВАЛ ПРОВЕРКИ НАПОМИНАНИЙ (В СЕКУНДАХ) ---
REMINDER_CHECK_INTERVAL = 60
