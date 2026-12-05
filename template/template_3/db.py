"""Тонкая обёртка над SQLite, чтобы SQL был виден и понятен.

Flask даёт объект `g` — хранилище данных на время одного запроса.
Соединение с базой открываем лениво (при первом обращении) и закрываем
автоматически в конце запроса.
"""
import os
import sqlite3

import click
from flask import current_app, g


def get_db() -> sqlite3.Connection:
    """Вернуть соединение с базой для текущего запроса."""
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        # Папка instance/ может отсутствовать при первом запуске
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        g.db = sqlite3.connect(
            db_path,
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        # row_factory позволяет обращаться к колонкам по имени: row["email"]
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    """Закрыть соединение в конце запроса."""
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    """Создать таблицы из schema.sql (безопасно вызывать повторно)."""
    conn = get_db()
    with current_app.open_resource("schema.sql") as schema_file:
        conn.executescript(schema_file.read().decode("utf-8"))
    conn.commit()


def query(sql: str, args=(), one: bool = False):
    """SELECT: вернуть список строк (или одну строку при one=True)."""
    cursor = get_db().execute(sql, args)
    rows = cursor.fetchall()
    cursor.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql: str, args=()) -> int:
    """INSERT / UPDATE / DELETE: зафиксировать изменения и вернуть lastrowid."""
    conn = get_db()
    cursor = conn.execute(sql, args)
    conn.commit()
    last_id = cursor.lastrowid
    cursor.close()
    return last_id


@click.command("init-db")
def init_db_command():
    """flask --app app init-db — создать таблицы вручную."""
    init_db()
    click.echo("База данных инициализирована.")


@click.command("seed-db")
def seed_db_command():
    """flask --app app seed-db — заново наполнить базу статьями."""
    from seed import seed_articles

    count = seed_articles(force=True)
    click.echo(f"Статьи обновлены: {count} шт.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
