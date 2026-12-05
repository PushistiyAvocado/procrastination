"""Smoke-тест без сторонних библиотек.

Запуск:  python tests/smoke_test.py

Проверяет, что страницы открываются, аккаунт создаётся, заявка сохраняется,
форма контактов пишет в базу, а неверный пароль не пускает в кабинет.
Результат печатается в консоль и дублируется в tests/last_run.txt (UTF-8).
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Отдельная временная база: переменные окружения задаём ДО импорта приложения
DB_PATH = Path(tempfile.gettempdir()) / "not_procrastination_smoke.sqlite3"
if DB_PATH.exists():
    DB_PATH.unlink()
os.environ["DATABASE_PATH"] = str(DB_PATH)
os.environ["SECRET_KEY"] = "smoke-test-secret"

import db as database  # noqa: E402
from app import app  # noqa: E402

app.config.update(TESTING=True, DATABASE=str(DB_PATH))


def run_checks():
    results = []

    def check(name, condition, details=""):
        results.append((name, bool(condition), details))

    client = app.test_client()

    with app.app_context():
        articles = database.query("SELECT slug, title FROM articles ORDER BY id")
    check("articles seeded", len(articles) >= 5, f"count={len(articles)}")
    slug = articles[0]["slug"] if articles else "none"
    title = articles[0]["title"] if articles else ""

    # --- публичные страницы ---
    home = client.get("/")
    check("GET /", home.status_code == 200, f"status={home.status_code}")
    check("home has hero text", "Начать" in home.get_data(as_text=True))

    knowledge = client.get("/knowledge")
    check("GET /knowledge", knowledge.status_code == 200)

    article_page = client.get(f"/knowledge/{slug}")
    check("GET /knowledge/<slug>", article_page.status_code == 200)
    check("article renders title", title in article_page.get_data(as_text=True))

    check(
        "unknown article -> 404",
        client.get("/knowledge/no-such-article").status_code == 404,
    )
    check("unknown page -> 404", client.get("/no-such-page").status_code == 404)
    check("GET /contacts", client.get("/contacts").status_code == 200)
    check(
        "GET /static/css/style.css",
        client.get("/static/css/style.css").status_code == 200,
    )

    # --- форма контактов ---
    bad_contact = client.post(
        "/contacts", data={"name": "А", "email": "nope", "message": "коротко"}
    )
    check("contact form validates", bad_contact.status_code == 200)
    check(
        "validation message shown",
        "Проверьте email" in bad_contact.get_data(as_text=True),
    )

    good_contact = client.post(
        "/contacts",
        data={
            "name": "Мария",
            "email": "maria@example.com",
            "message": "Не могу начать диплом, помогите пожалуйста.",
        },
        follow_redirects=True,
    )
    check("contact form saved", good_contact.status_code == 200)
    check("success flash shown", "Спасибо" in good_contact.get_data(as_text=True))

    with app.app_context():
        messages_count = database.query(
            "SELECT COUNT(*) AS c FROM contact_messages", one=True
        )["c"]
    check("contact row in db", messages_count == 1, f"rows={messages_count}")

    # --- аккаунт ---
    guarded = client.get("/account")
    check(
        "account requires login",
        guarded.status_code == 302,
        f"status={guarded.status_code}",
    )

    weak = client.post(
        "/register",
        data={
            "name": "Тест",
            "email": "test@example.com",
            "password": "123",
            "password2": "123",
        },
    )
    check("register rejects weak password", weak.status_code == 200)
    check(
        "password error shown",
        "не короче 8 символов" in weak.get_data(as_text=True),
    )

    registered = client.post(
        "/register",
        data={
            "name": "Тест Тестович",
            "email": "test@example.com",
            "password": "strong-pass-123",
            "password2": "strong-pass-123",
        },
        follow_redirects=True,
    )
    check("register success", registered.status_code == 200)
    check("cabinet opened", "Привет" in registered.get_data(as_text=True))

    # Дубликат проверяем анонимным клиентом: авторизованного /register
    # сразу отправляет в кабинет, и проверка email не выполняется
    duplicate = app.test_client().post(
        "/register",
        data={
            "name": "Другой",
            "email": "test@example.com",
            "password": "strong-pass-123",
            "password2": "strong-pass-123",
        },
    )
    check("duplicate email rejected", duplicate.status_code == 200)
    check(
        "duplicate message shown",
        "уже зарегистрирован" in duplicate.get_data(as_text=True),
    )

    # --- заявка на выезд ---
    request_ok = client.post(
        "/account/requests",
        data={
            "service": "day",
            "preferred_date": "",
            "city": "Москва",
            "comment": "Диплом",
        },
        follow_redirects=True,
    )
    check("request created", request_ok.status_code == 200)
    check("request flash shown", "Заявка принята" in request_ok.get_data(as_text=True))

    request_bad = client.post(
        "/account/requests", data={"service": "unknown", "city": ""}
    )
    check("bad request -> redirect", request_bad.status_code == 302)

    with app.app_context():
        requests_count = database.query(
            "SELECT COUNT(*) AS c FROM service_requests", one=True
        )["c"]
    check("only valid request stored", requests_count == 1, f"rows={requests_count}")

    # --- выход и вход ---
    logout = client.post("/logout")
    check("logout redirects", logout.status_code == 302)
    check(
        "account closed after logout",
        client.get("/account").status_code == 302,
    )

    wrong_login = client.post(
        "/login", data={"email": "test@example.com", "password": "wrong-password"}
    )
    check("wrong password rejected", wrong_login.status_code == 200)
    check(
        "login error message",
        "Не получилось войти" in wrong_login.get_data(as_text=True),
    )

    login = client.post(
        "/login", data={"email": "test@example.com", "password": "strong-pass-123"}
    )
    check("login success", login.status_code == 302, f"status={login.status_code}")
    check("cabinet available again", client.get("/account").status_code == 200)

    return results


def main():
    try:
        sys.stdout.reconfigure(errors="replace")  # консоль Windows любит cp1251
    except Exception:  # noqa: BLE001
        pass

    report = Path(__file__).resolve().parent / "last_run.txt"

    try:
        results = run_checks()
    except Exception:  # noqa: BLE001
        import traceback

        text = "ОШИБКА при выполнении проверок:\n" + traceback.format_exc()
        print(text)
        report.write_text(text, encoding="utf-8")
        return 2

    passed = sum(1 for _, ok, _ in results if ok)

    lines = []
    for name, ok, details in results:
        mark = "OK  " if ok else "FAIL"
        line = f"[{mark}] {name}" + (f" ({details})" if details else "")
        lines.append(line)
        print(line)

    summary = f"{passed}/{len(results)} checks passed"
    print(summary)
    lines.append(summary)

    report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
