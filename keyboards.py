
"""
Модуль с клавиатурами:
- главное меню
- календарь выбора даты
- кнопка отметки выполнения
- кнопка отмены
"""

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils import get_week_dates


def main_menu_keyboard():
    """
    Главное меню с reply-кнопками (постоянные кнопки снизу).
    """
    keyboard = telebot.types.ReplyKeyboardMarkup(
        resize_keyboard=True, row_width=2
    )
    btn_today = telebot.types.KeyboardButton("📅 Сегодня")
    btn_tomorrow = telebot.types.KeyboardButton("📅 Завтра")
    btn_add = telebot.types.KeyboardButton("➕ Добавить задачу")
    btn_list = telebot.types.KeyboardButton("📋 Все задачи")
    btn_help = telebot.types.KeyboardButton("❓ Помощь")

    keyboard.add(btn_today, btn_tomorrow)
    keyboard.add(btn_add)
    keyboard.add(btn_list, btn_help)
    return keyboard


def date_selector_keyboard():
    """
    Inline-клавиатура с датами на ближайшие 7 дней и кнопкой ручного ввода.
    """
    keyboard = InlineKeyboardMarkup(row_width=3)
    days = get_week_dates()

    buttons = []
    for day_str, label, _ in days:
        buttons.append(InlineKeyboardButton(
            label, callback_data=f"date_{day_str}"
        ))

    # Добавляем кнопки дат
    for i in range(0, len(buttons), 3):
        keyboard.add(*buttons[i:i+3])

    # Кнопка ручного ввода
    keyboard.add(InlineKeyboardButton(
        "✏️ Ввести другую дату", callback_data="date_manual"
    ))
    return keyboard


def task_done_keyboard(task_id: int):
    """
    Inline-кнопка для отметки задачи выполненной.
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton(
        "✅ Отметить выполненным",
        callback_data=f"done_{task_id}"
    ))
    return keyboard


def cancel_keyboard():
    """
    Reply-клавиатура с одной кнопкой отмены.
    """
    keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(telebot.types.KeyboardButton("❌ Отмена"))
    return keyboard
