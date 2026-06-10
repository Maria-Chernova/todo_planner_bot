
"""
Вспомогательные функции:
- получение сегодняшней/завтрашней даты
- проверка просроченных задач
- парсинг и форматирование дат
"""

from datetime import datetime, timedelta
from config import TIMEZONE


def get_today_date() -> str:
    """Возвращает сегодняшнюю дату в формате YYYY-MM-DD"""
    return datetime.now(TIMEZONE).strftime('%Y-%m-%d')


def get_tomorrow_date() -> str:
    """Возвращает завтрашнюю дату в формате YYYY-MM-DD"""
    return (datetime.now(TIMEZONE) + timedelta(days=1)).strftime('%Y-%m-%d')


def is_task_overdue(task_date: str, task_time: str) -> bool:
    """
    Проверяет, просрочена ли задача.
    Возвращает True, если задача была на прошедшую дату или время уже прошло сегодня.
    """
    try:
        now = datetime.now(TIMEZONE)
        current_date = now.strftime('%Y-%m-%d')
        current_time = now.strftime('%H:%M')

        if task_date < current_date:
            return True
        if task_date == current_date and task_time < current_time:
            return True
        return False
    except Exception:
        return False


def parse_date(date_str: str) -> str | None:
    """
    Преобразует строку с датой в формат YYYY-MM-DD.
    Поддерживает: сегодня, завтра, послезавтра, YYYY-MM-DD.
    Возвращает None при ошибке.
    """
    date_str = date_str.lower().strip()

    if date_str == 'сегодня':
        return get_today_date()
    elif date_str == 'завтра':
        return get_tomorrow_date()
    elif date_str == 'послезавтра':
        return (datetime.now(TIMEZONE) + timedelta(days=2)).strftime('%Y-%m-%d')
    else:
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return date_str
        except ValueError:
            return None


def format_date_for_display(date_str: str) -> str:
    """Преобразует YYYY-MM-DD в ДД.ММ.ГГГГ для красивого отображения"""
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.strftime('%d.%m.%Y')
    except Exception:
        return date_str


def parse_display_date(date_str: str) -> str | None:
    """
    Преобразует дату из пользовательских форматов в YYYY-MM-DD.
    Поддерживает: сегодня, завтра, послезавтра, ДД.ММ.ГГГГ, ДД-ММ-ГГГГ, YYYY-MM-DD.
    Возвращает None при ошибке.
    """
    date_str = date_str.lower().strip()

    # Ключевые слова
    if date_str == 'сегодня':
        return get_today_date()
    elif date_str == 'завтра':
        return get_tomorrow_date()
    elif date_str == 'послезавтра':
        return (datetime.now(TIMEZONE) + timedelta(days=2)).strftime('%Y-%m-%d')

    # Числовые форматы
    try:
        if '.' in date_str:
            date_obj = datetime.strptime(date_str, '%d.%m.%Y')
            return date_obj.strftime('%Y-%m-%d')
        elif '-' in date_str and len(date_str) == 10 and date_str[2] == '-':
            date_obj = datetime.strptime(date_str, '%d-%m-%Y')
            return date_obj.strftime('%Y-%m-%d')
        else:
            datetime.strptime(date_str, '%Y-%m-%d')
            return date_str
    except ValueError:
        return None


def get_week_dates() -> list[tuple[str, str, str]]:
    """
    Возвращает список дат на ближайшие 7 дней.
    Каждый элемент: (дата YYYY-MM-DD, русское название, короткая дата ДД.ММ)
    """
    from config import WEEKDAYS_RU

    days = []
    for i in range(7):
        day_date = datetime.now(TIMEZONE) + timedelta(days=i)
        day_str = day_date.strftime('%Y-%m-%d')
        day_name_en = day_date.strftime('%a')
        day_name_ru = WEEKDAYS_RU.get(day_name_en, day_name_en)
        day_num = day_date.strftime('%d.%m')

        if i == 0:
            label = f"📅 Сегодня "
        elif i == 1:
            label = f"📅 Завтра "
        else:
            label = f"📅 {day_name_ru} ({day_num})"

        days.append((day_str, label, day_num))
    return days


def validate_time(time_str: str) -> bool:
    """Проверяет, что строка соответствует формату ЧЧ:ММ"""
    try:
        datetime.strptime(time_str, '%H:%M')
        return True
    except ValueError:
        return False
