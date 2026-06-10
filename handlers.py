
"""
Модуль с обработчиками команд и callback-запросов:
- приветствие
- добавление задачи
- просмотр задач
- отметка выполнения
- напоминания
"""

import threading
import time
from datetime import datetime
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import BOT_TOKEN, TIMEZONE, MAX_TASK_LENGTH, REMINDER_CHECK_INTERVAL
from database import (
    init_db, add_task, get_tasks_by_date, get_all_active_tasks,
    mark_task_done, get_tasks_for_reminder
)
from keyboards import (
    main_menu_keyboard, date_selector_keyboard,
    task_done_keyboard, cancel_keyboard
)
from utils import (
    get_today_date, get_tomorrow_date, is_task_overdue,
    format_date_for_display, parse_display_date, validate_time
)

# --- ИНИЦИАЛИЗАЦИЯ БОТА ---
bot = telebot.TeleBot(BOT_TOKEN)

# --- ВРЕМЕННОЕ ХРАНИЛИЩЕ СОСТОЯНИЙ ПОЛЬЗОВАТЕЛЕЙ ---
# Для production лучше использовать Redis, но для портфолио ОК
user_state = {}


# ==================== БАЗОВЫЕ КОМАНДЫ ====================

@bot.message_handler(commands=['start'])
def handle_start(message):
    """Приветствие и показ главного меню"""
    welcome_text = f"""
━━━━━━━━━━━━━━━━━━━━━━
      🗓️ *ПЛАНИРОВЩИК ЗАДАЧ*
━━━━━━━━━━━━━━━━━━━━━━

🌟 *Привет, {message.from_user.first_name}!* 🌟

Я твой личный помощник в мире дел и задач.
Помогу ничего не забыть и всё успеть!

✨ *Что я умею:*
• 📝 Добавлять задачи на любой день
• ⏰ Напоминать о важных делах
• 📊 Показывать все задачи по датам
• ✅ Отмечать выполненное

🎯 *Как пользоваться:*
Просто нажимай на кнопочки меню 👇

━━━━━━━━━━━━━━━━━━━━━━
    """
    bot.reply_to(
        message,
        welcome_text,
        parse_mode='Markdown'
    )
    handle_menu_command(message)


@bot.message_handler(commands=['help'])
def handle_help(message):
    """Показывает справку (то же, что и /start)"""
    handle_start(message)


@bot.message_handler(commands=['menu'])
def handle_menu_command(message):
    """Показывает главное меню с кнопками"""
    bot.send_message(
        message.chat.id,
        "📌 *Главное меню*\n\nВыбери действие:",
        parse_mode='Markdown',
        reply_markup=main_menu_keyboard()
    )


# ==================== КНОПКИ МЕНЮ ====================

@bot.message_handler(func=lambda m: m.text in [
    "📅 Сегодня", "📅 Завтра", "➕ Добавить задачу", "📋 Все задачи", "❓ Помощь"
])
def handle_menu_buttons(message):
    """Маршрутизация нажатий на кнопки главного меню"""
    if message.text == "📅 Сегодня":
        cmd_show_today(message)
    elif message.text == "📅 Завтра":
        cmd_show_tomorrow(message)
    elif message.text == "➕ Добавить задачу":
        cmd_add_task_prompt(message)
    elif message.text == "📋 Все задачи":
        cmd_list_tasks(message)
    elif message.text == "❓ Помощь":
        handle_start(message)


# ==================== ОТМЕНА ====================

@bot.message_handler(func=lambda m: m.text == "❌ Отмена")
def handle_cancel(message):
    """Сбрасывает состояние пользователя и возвращает в меню"""
    if message.chat.id in user_state:
        user_state.pop(message.chat.id)
    bot.send_message(
        message.chat.id,
        "❌ Операция отменена",
        reply_markup=main_menu_keyboard()
    )


# ==================== ПРОСМОТР ЗАДАЧ ====================

def show_tasks_for_date(message, date_str: str, display_name: str = None):
    """
    Показывает задачи на конкретную дату.
    Выводит каждую задачу отдельным сообщением с кнопкой отметки выполнения.
    """
    if not display_name:
        display_name = format_date_for_display(date_str)

    tasks = get_tasks_by_date(message.chat.id, date_str)

    if not tasks:
        bot.send_message(
            message.chat.id,
            f"📭 На *{display_name}* задач нет",
            parse_mode='Markdown',
            reply_markup=main_menu_keyboard()
        )
        return

    today = get_today_date()
    now_time = datetime.now(TIMEZONE).strftime('%H:%M')

    for task_id, task_text, task_time in tasks:
        if is_task_overdue(date_str, task_time):
            task_message = f"⚠️ *{task_text}* — ⏰ *{task_time}* (просрочено)"
        else:
            task_message = f"🔹 *{task_text}* — ⏰ *{task_time}*"

        bot.send_message(
            message.chat.id,
            task_message,
            parse_mode='Markdown',
            reply_markup=task_done_keyboard(task_id)
        )

    # После всех задач показываем меню
    handle_menu_command(message)


@bot.message_handler(commands=['today'])
def cmd_show_today(message):
    """Показывает задачи на сегодня"""
    show_tasks_for_date(message, get_today_date(), "сегодня")


@bot.message_handler(commands=['tomorrow'])
def cmd_show_tomorrow(message):
    """Показывает задачи на завтра"""
    show_tasks_for_date(message, get_tomorrow_date(), "завтра")


@bot.message_handler(commands=['date'])
def cmd_show_date(message):
    """Показывает задачи на указанную дату"""
    try:
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            bot.reply_to(
                message,
                "❌ Укажи дату. Пример: `/date 2026-03-15` или `/date завтра`",
                parse_mode='Markdown'
            )
            return

        date_input = parts[1].strip()
        from utils import parse_date
        target_date = parse_date(date_input)

        if not target_date:
            bot.reply_to(
                message,
                "❌ Неправильный формат даты. Используй *ГГГГ-ММ-ДД* или *сегодня/завтра/послезавтра*",
                parse_mode='Markdown'
            )
            return

        show_tasks_for_date(message, target_date, date_input)
    except Exception as e:
        bot.reply_to(message, "❌ Произошла ошибка")
        print(f"Ошибка в cmd_show_date: {e}")


@bot.message_handler(commands=['list'])
def cmd_list_tasks(message):
    """Показывает все невыполненные задачи, сгруппированные по датам"""
    tasks = get_all_active_tasks(message.chat.id)

    if not tasks:
        bot.send_message(
            message.chat.id,
            "📭 У тебя нет активных задач.",
            reply_markup=main_menu_keyboard()
        )
        return

    today = get_today_date()
    now_time = datetime.now(TIMEZONE).strftime('%H:%M')

    # Группируем по датам
    tasks_by_date = {}
    for task_date, task_id, task_text, task_time in tasks:
        if task_date not in tasks_by_date:
            tasks_by_date[task_date] = []
        tasks_by_date[task_date].append((task_id, task_text, task_time))

    for date_str, date_tasks in tasks_by_date.items():
        display_date = format_date_for_display(date_str)

        if date_str < today:
            header = f"⚠️ *{display_date} (просрочено)*"
        elif date_str == today:
            header = f"📅 *{display_date} (сегодня)*"
        else:
            header = f"📅 *{display_date}*"

        bot.send_message(message.chat.id, header, parse_mode='Markdown')

        for task_id, task_text, task_time in date_tasks:
            if is_task_overdue(date_str, task_time):
                msg_text = f"⚠️ *{task_text}* — ⏰ *{task_time}* (просрочено)"
            else:
                msg_text = f"🔹 *{task_text}* — ⏰ *{task_time}*"

            bot.send_message(
                message.chat.id,
                msg_text,
                parse_mode='Markdown',
                reply_markup=task_done_keyboard(task_id)
            )

    handle_menu_command(message)


# ==================== ДОБАВЛЕНИЕ ЗАДАЧ ====================

@bot.message_handler(commands=['add'])
def cmd_add_task_prompt(message):
    """Показывает календарь для выбора даты"""
    keyboard = date_selector_keyboard()
    bot.send_message(
        message.chat.id,
        "📅 *Сначала выбери дату для задачи:*",
        parse_mode='Markdown',
        reply_markup=keyboard
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith('date_') and call.data != 'date_manual')
def handle_date_selection(call):
    """Обрабатывает выбор даты из календаря"""
    selected_date = call.data.replace('date_', '')

    bot.edit_message_text(
        f"📅 Ты выбрал дату: *{selected_date}*",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='Markdown'
    )

    msg = bot.send_message(
        call.message.chat.id,
        f"📝 Теперь напиши текст задачи и время в формате:\n"
        f"`Текст задачи ЧЧ:ММ`\n\n"
        f"*Пример:* Купить молоко 18:00",
        parse_mode='Markdown'
    )

    bot.register_next_step_handler(msg, process_task_text, selected_date)


@bot.callback_query_handler(func=lambda call: call.data == 'date_manual')
def handle_manual_date_prompt(call):
    """Обрабатывает запрос ручного ввода даты"""
    bot.edit_message_text(
        "✏️ *Введи дату вручную*\n\n"
        "Форматы:\n"
        "• `ГГГГ-ММ-ДД` — например, 2026-03-15\n"
        "• `сегодня`\n"
        "• `завтра`\n"
        "• `послезавтра`\n\n"
        "👇 Напиши дату в ответ на это сообщение:",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='Markdown'
    )

    bot.send_message(
        call.message.chat.id,
        "Чтобы отменить, нажми кнопку ниже:",
        reply_markup=cancel_keyboard()
    )

    user_state[call.message.chat.id] = {'awaiting': 'date'}


@bot.message_handler(func=lambda m: user_state.get(m.chat.id, {}).get('awaiting') == 'date')
def handle_manual_date_input(message):
    """Обрабатывает введённую пользователем дату"""
    try:
        date_input = message.text.strip()
        target_date = parse_display_date(date_input)

        if not target_date:
            bot.reply_to(
                message,
                "❌ Неправильный формат даты. Попробуй еще раз:\n"
                "• `ГГГГ-ММ-ДД` (2026-03-15)\n"
                "• `сегодня`\n"
                "• `завтра`\n"
                "• `послезавтра`",
                parse_mode='Markdown'
            )
            return

        user_state[message.chat.id] = {
            'awaiting': 'task',
            'selected_date': target_date
        }

        msg = bot.send_message(
            message.chat.id,
            f"📅 Дата *{target_date}* выбрана!\n\n"
            f"📝 Теперь напиши текст задачи и время в формате:\n"
            f"`Текст задачи ЧЧ:ММ`\n\n"
            f"*Пример:* Купить молоко 18:00",
            parse_mode='Markdown'
        )
    except Exception as e:
        bot.reply_to(message, "❌ Произошла ошибка. Попробуй еще раз.")
        print(f"Ошибка в handle_manual_date_input: {e}")


@bot.message_handler(func=lambda m: user_state.get(m.chat.id, {}).get('awaiting') == 'task')
def handle_task_input(message):
    """Обрабатывает ввод текста задачи после выбора даты (ручной ввод)"""
    try:
        selected_date = user_state[message.chat.id].get('selected_date')
        if not selected_date:
            bot.reply_to(message, "❌ Что-то пошло не так. Начни заново с /add")
            user_state.pop(message.chat.id, None)
            return

        _process_and_save_task(message, selected_date)
        user_state.pop(message.chat.id, None)
    except Exception as e:
        bot.reply_to(message, "❌ Произошла ошибка. Попробуй еще раз.")
        print(f"Ошибка в handle_task_input: {e}")


def process_task_text(message, selected_date):
    """Обрабатывает текст задачи после выбора даты из календаря"""
    try:
        _process_and_save_task(message, selected_date)
    except Exception as e:
        bot.reply_to(message, "❌ Произошла ошибка. Попробуй еще раз.")
        print(f"Ошибка в process_task_text: {e}")


def _process_and_save_task(message, selected_date: str):
    """
    Внутренняя функция: парсит текст задачи и время, сохраняет в БД.
    Используется и для ручного ввода, и для выбора из календаря.
    """
    task_input = message.text.strip()

    # Ищем время в конце сообщения (последнее слово)
    parts = task_input.rsplit(' ', 1)
    if len(parts) != 2:
        bot.reply_to(
            message,
            "❌ Нужно указать текст и время. Пример: *Купить молоко 18:00*",
            parse_mode='Markdown'
        )
        return

    task_text = parts[0].strip()
    task_time = parts[1].strip()

    # Проверка времени
    if not validate_time(task_time):
        bot.reply_to(
            message,
            "❌ Время должно быть в формате *ЧЧ:ММ* (например, 18:00)",
            parse_mode='Markdown'
        )
        return

    # Проверка текста
    if not task_text or len(task_text) > MAX_TASK_LENGTH:
        bot.reply_to(
            message,
            f"❌ Текст задачи должен быть от 1 до {MAX_TASK_LENGTH} символов"
        )
        return

    # Сохраняем в БД
    add_task(message.chat.id, task_text, selected_date, task_time)

    # Форматируем дату для ответа
    today = get_today_date()
    tomorrow = get_tomorrow_date()
    if selected_date == today:
        display_date = "сегодня"
    elif selected_date == tomorrow:
        display_date = "завтра"
    else:
        display_date = selected_date

    bot.reply_to(
        message,
        f"✅ Задача *{task_text}* добавлена на *{display_date}* в *{task_time}*",
        parse_mode='Markdown',
        reply_markup=main_menu_keyboard()
    )


# ==================== ОТМЕТКА ВЫПОЛНЕНИЯ ====================

@bot.callback_query_handler(func=lambda call: call.data.startswith('done_'))
def handle_done_button(call):
    """Обрабатывает нажатие на кнопку 'Отметить выполненным'"""
    try:
        task_id = int(call.data.replace('done_', ''))
        user_id = call.message.chat.id

        success = mark_task_done(task_id, user_id)

        if success:
            bot.edit_message_text(
                f"✅ Задача отмечена выполненной!",
                user_id,
                call.message.message_id,
                parse_mode='Markdown'
            )
        else:
            bot.answer_callback_query(
                call.id, "❌ Задача уже выполнена или не найдена"
            )
    except Exception as e:
        bot.answer_callback_query(call.id, "❌ Произошла ошибка")
        print(f"Ошибка в handle_done_button: {e}")


# ==================== КОМАНДА /done (ТЕКСТОВАЯ) ====================

@bot.message_handler(commands=['done'])
def cmd_done_task(message):
    """Отмечает задачу выполненной по ID через команду"""
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.reply_to(
                message,
                "❌ Используй: `/done НОМЕР`",
                parse_mode='Markdown'
            )
            return

        task_id = int(parts[1])

        if mark_task_done(task_id, message.chat.id):
            bot.reply_to(
                message,
                f"✅ Задача *{task_id}* отмечена выполненной!",
                parse_mode='Markdown'
            )
        else:
            bot.reply_to(message, "❌ Задача не найдена или уже выполнена")
    except ValueError:
        bot.reply_to(message, "❌ Номер задачи должен быть числом")
    except Exception as e:
        bot.reply_to(message, "❌ Произошла ошибка")
        print(f"Ошибка в cmd_done_task: {e}")


# ==================== НАПОМИНАНИЯ ====================

def reminder_worker():
    """
    Фоновый поток: раз в минуту проверяет задачи
    и отправляет напоминания, если время совпало.
    """
    while True:
        try:
            now_time = datetime.now(TIMEZONE).strftime('%H:%M')
            today_date = get_today_date()

            tasks_to_remind = get_tasks_for_reminder(today_date, now_time)

            for task_id, user_id, task_text in tasks_to_remind:
                try:
                    bot.send_message(
                        user_id,
                        f"⏰ *НАПОМИНАНИЕ:* {task_text}",
                        parse_mode='Markdown'
                    )
                    print(
                        f"🔔 Напоминание отправлено user={user_id}, task={task_id}")
                except Exception as e:
                    print(
                        f"⚠️ Ошибка отправки напоминания user={user_id}: {e}")

        except Exception as e:
            print(f"❌ Ошибка в reminder_worker: {e}")

        time.sleep(REMINDER_CHECK_INTERVAL)


# ==================== ЗАПУСК БОТА ====================

def start_bot():
    """Точка входа: инициализация БД и запуск бота"""
    print("🔧 Инициализация базы данных...")
    init_db()

    print("⏰ Запуск планировщика напоминаний...")
    reminder_thread = threading.Thread(target=reminder_worker, daemon=True)
    reminder_thread.start()

    print("🤖 Бот запущен и готов к работе!")
    print(f"🔑 Токен загружен: {BOT_TOKEN[:5]}...{BOT_TOKEN[-5:]}")
    print(f"📁 База данных: todos.db")
    print(f"📅 Часовой пояс: {TIMEZONE}")
    print("-" * 40)

    try:
        bot.infinity_polling()
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен (Ctrl+C)")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")


if __name__ == '__main__':
    start_bot()
