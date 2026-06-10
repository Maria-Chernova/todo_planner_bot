# 🤖 Telegram-бот «Планировщик задач»

**Учебный проект для портфолио.**

Telegram-бот для управления задачами с напоминаниями, календарём и удобным интерфейсом.

## 📸 Скриншоты

![Главное меню](screenshots/start.png)
![Список задач](screenshots/list.png)

## 🚀 Функции

- Добавление задач на любой день
- Выбор даты через интерактивный календарь
- Напоминания в указанное время
- Просмотр задач: сегодня, завтра, все
- Отметка задач выполненными
- Просроченные задачи подсвечиваются

## 🛠️ Технологии

- **Python 3.12** + **pyTelegramBotAPI**
- **SQLite** — хранение задач
- **python-dotenv** — безопасное хранение токена

## 🚀 Запуск

```bash
git clone https://github.com/Maria-Chernova/todo_planner_bot.git
cd todo_planner_bot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Создайте файл .env
Запустите: python main.py
```
## ⚠️ Дисклеймер
Учебный проект. Не является коммерческим продуктом.