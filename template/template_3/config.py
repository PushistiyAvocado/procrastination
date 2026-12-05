"""Настройки приложения.

Всё, что можно захотеть поменять (название сайта, контакты, город, база),
лежит здесь или в app.py — в одном месте и с комментариями.
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Ключ для подписи cookie-сессий. В продакшене задайте свой:
    # PowerShell:  $env:SECRET_KEY = "длинная-случайная-строка"
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Файл базы данных SQLite. Лежит в папке instance/ и не попадает в git.
    # Путь можно переопределить переменной окружения DATABASE_PATH
    # (так делает автотест: python tests/smoke_test.py).
    DATABASE = os.environ.get("DATABASE_PATH") or os.path.join(
        BASE_DIR, "instance", "not_procrastination.sqlite3"
    )

    # Немного безопасности для cookie
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Данные сайта — меняйте под себя
    SITE_NAME = "Не прокрастинируй"
    SITE_TAGLINE = "Выездной помощник, который помогает начать"
    CONTACT_PHONE = "+7 (900) 000-00-00"
    CONTACT_EMAIL = "hello@not-procrastination.ru"
    CONTACT_TELEGRAM = "@not_procrastination"
    WORK_CITY = "Москва"
    WORK_HOURS = "Пн–Сб, 9:00–21:00"
