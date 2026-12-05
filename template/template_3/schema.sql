-- Схема базы данных. Выполняется при каждом старте приложения:
-- CREATE TABLE IF NOT EXISTS ничего не ломает, если таблицы уже есть.

PRAGMA foreign_keys = ON;

-- Пользователи сайта (аккаунты)
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- База знаний: статьи про прокрастинацию
CREATE TABLE IF NOT EXISTS articles (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    slug            TEXT    NOT NULL UNIQUE,   -- часть адреса: /knowledge/chto-takoe-prokrastinatsiya
    title           TEXT    NOT NULL,
    category        TEXT    NOT NULL,
    excerpt         TEXT    NOT NULL,          -- короткое описание для карточки
    body            TEXT    NOT NULL,          -- текст в мини-разметке (## заголовок, - список)
    reading_minutes INTEGER NOT NULL DEFAULT 4,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Сообщения из формы на странице «Контакты»
CREATE TABLE IF NOT EXISTS contact_messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    message    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Заявки на выезд помощника (из личного кабинета)
CREATE TABLE IF NOT EXISTS service_requests (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL,
    service        TEXT    NOT NULL,           -- session | day | week
    preferred_date TEXT,
    city           TEXT,
    comment        TEXT,
    status         TEXT    NOT NULL DEFAULT 'new',  -- new | in_progress | done
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_requests_user ON service_requests (user_id);
CREATE INDEX IF NOT EXISTS idx_articles_category ON articles (category);
