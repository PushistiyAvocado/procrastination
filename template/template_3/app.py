"""Точка входа приложения: маршруты, авторизация, статьи, заявки.

Запуск:   python app.py
Открыть:  http://127.0.0.1:5000
"""
import html
import os
import re
from datetime import date, datetime
from functools import wraps

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

import db as database
from config import Config
from seed import seed_articles

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")

# Услуги и цены. Меняйте тексты/цены здесь — они сами появятся на сайте.
SERVICES = {
    "session": {
        "title": "Разовая сессия",
        "price": "2 900 ₽",
        "duration": "3 часа",
        "description": "Приезжаю, помогаем разобрать завал и вместе делаем первый шаг. "
                       "Хорошо, когда нужно просто начать.",
        "features": [
            "Разбор задач и приоритетов",
            "Совместный старт работы",
            "План на 3 дня после встречи",
        ],
    },
    "day": {
        "title": "День сопровождения",
        "price": "5 400 ₽",
        "duration": "6 часов",
        "description": "Провожу с вами день: помогаю не сорваться, держу ритм и мягко "
                       "возвращаю к делу, когда внимание уплывает.",
        "features": [
            "Утро: план на день",
            "Работа блоками по 45 минут",
            "Итоги и разбор вечером",
        ],
    },
    "week": {
        "title": "Неделя мягкого сопровождения",
        "price": "14 900 ₽",
        "duration": "5 встреч",
        "description": "Пять встреч за неделю, чтобы закрепить привычку начинать "
                       "без внутренней борьбы.",
        "features": [
            "5 выездов по договорённости",
            "Поддержка в чате между встречами",
            "Итоговая карта привычек",
        ],
    },
}

STATUS_LABELS = {
    "new": "Новая",
    "in_progress": "В работе",
    "done": "Завершена",
}


def render_article(text: str) -> Markup:
    """Мини-разметка для статей базы знаний.

    Поддерживает:  "## Заголовок", "- пункт списка", пустую строку между
    абзацами и **жирный текст**. HTML экранируется, поэтому вставлять
    произвольный HTML в статьи нельзя — это безопасно.
    """
    safe_text = html.escape(text or "")
    result, paragraph = [], []
    list_tag = None  # None | "ul" | "ol"

    def flush_paragraph():
        if paragraph:
            result.append("<p>" + " ".join(paragraph) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_tag
        if list_tag:
            result.append(f"</{list_tag}>")
            list_tag = None

    def open_list(tag: str):
        nonlocal list_tag
        if list_tag != tag:
            close_list()
            result.append(f"<{tag}>")
            list_tag = tag

    def inline(chunk: str) -> str:
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", chunk)

    for raw_line in safe_text.split("\n"):
        line = raw_line.strip()
        ordered = re.match(r"^\d+[.)]\s+(.*)$", line)
        if not line:
            flush_paragraph()
            close_list()
        elif line.startswith("## "):
            flush_paragraph()
            close_list()
            result.append("<h2>" + inline(line[3:]) + "</h2>")
        elif line.startswith("- "):
            flush_paragraph()
            open_list("ul")
            result.append("<li>" + inline(line[2:]) + "</li>")
        elif ordered:
            flush_paragraph()
            open_list("ol")
            result.append("<li>" + inline(ordered.group(1)) + "</li>")
        else:
            close_list()
            paragraph.append(inline(line))

    flush_paragraph()
    close_list()
    return Markup("\n".join(result))


def login_required(view):
    """Декоратор: пускает только авторизованных, иначе — на страницу входа."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("Сначала войдите в аккаунт — так мы сохраним вашу заявку.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(app.instance_path, exist_ok=True)
database.init_app(app)

# Фильтр для статей и общие данные, доступные во всех шаблонах
app.jinja_env.filters["article"] = render_article
app.jinja_env.globals["site_name"] = app.config["SITE_NAME"]
app.jinja_env.globals["site_tagline"] = app.config["SITE_TAGLINE"]


@app.context_processor
def inject_globals():
    """Данные, которые нужны почти на каждой странице."""
    return {
        "services": SERVICES,
        "status_labels": STATUS_LABELS,
        "company": {
            "phone": app.config["CONTACT_PHONE"],
            "email": app.config["CONTACT_EMAIL"],
            "telegram": app.config["CONTACT_TELEGRAM"],
            "city": app.config["WORK_CITY"],
            "hours": app.config["WORK_HOURS"],
        },
        "current_year": datetime.now().year,
    }


@app.before_request
def load_logged_in_user():
    """Достаём пользователя из сессии перед каждым запросом."""
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = database.query(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (user_id,),
            one=True,
        )


# База создаётся и наполняется статьями сама при первом запуске
with app.app_context():
    database.init_db()
    seed_articles()


# --------------------------------------------------------------------------
# Публичные страницы
# --------------------------------------------------------------------------
@app.route("/")
def index():
    articles = database.query(
        "SELECT slug, title, category, excerpt, reading_minutes FROM articles "
        "ORDER BY id LIMIT 3"
    )
    stats = {
        "articles": database.query("SELECT COUNT(*) AS c FROM articles", one=True)["c"],
    }
    return render_template("index.html", articles=articles, stats=stats)


@app.route("/knowledge")
def knowledge():
    category = request.args.get("category", "").strip()
    if category:
        articles = database.query(
            "SELECT slug, title, category, excerpt, reading_minutes FROM articles "
            "WHERE category = ? ORDER BY id",
            (category,),
        )
    else:
        articles = database.query(
            "SELECT slug, title, category, excerpt, reading_minutes FROM articles "
            "ORDER BY id"
        )
    categories = [
        row["category"]
        for row in database.query(
            "SELECT DISTINCT category FROM articles ORDER BY category"
        )
    ]
    return render_template(
        "knowledge.html",
        articles=articles,
        categories=categories,
        active_category=category,
    )


@app.route("/knowledge/<slug>")
def article(slug):
    item = database.query("SELECT * FROM articles WHERE slug = ?", (slug,), one=True)
    if item is None:
        return render_template("404.html"), 404
    related = database.query(
        "SELECT slug, title, reading_minutes FROM articles "
        "WHERE category = ? AND slug != ? ORDER BY id LIMIT 3",
        (item["category"], slug),
    )
    return render_template("article.html", article=item, related=related)


@app.route("/contacts", methods=("GET", "POST"))
def contacts():
    form = {"name": "", "email": "", "message": ""}
    if request.method == "POST":
        form["name"] = request.form.get("name", "").strip()
        form["email"] = request.form.get("email", "").strip().lower()
        form["message"] = request.form.get("message", "").strip()

        errors = []
        if len(form["name"]) < 2:
            errors.append("Напишите, как к вам обращаться.")
        if not EMAIL_RE.match(form["email"]):
            errors.append("Проверьте email — кажется, там опечатка.")
        if len(form["message"]) < 10:
            errors.append("Расскажите чуть подробнее (минимум 10 символов).")

        if errors:
            for error in errors:
                flash(error, "error")
        else:
            database.execute(
                "INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)",
                (form["name"], form["email"], form["message"]),
            )
            flash(
                "Спасибо! Сообщение отправлено — ответим в течение рабочего дня.",
                "success",
            )
            return redirect(url_for("contacts"))

    return render_template("contacts.html", form=form)


# --------------------------------------------------------------------------
# Аккаунты: регистрация, вход, выход
# --------------------------------------------------------------------------
@app.route("/register", methods=("GET", "POST"))
def register():
    if g.user:
        return redirect(url_for("account"))

    form = {"name": "", "email": ""}
    if request.method == "POST":
        form["name"] = request.form.get("name", "").strip()
        form["email"] = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        errors = []
        if len(form["name"]) < 2:
            errors.append("Напишите, как к вам обращаться.")
        if not EMAIL_RE.match(form["email"]):
            errors.append("Проверьте email — кажется, там опечатка.")
        if len(password) < 8:
            errors.append("Пароль должен быть не короче 8 символов.")
        if password != password2:
            errors.append("Пароли не совпали — попробуйте ещё раз.")
        already_exists = database.query(
            "SELECT id FROM users WHERE email = ?", (form["email"],), one=True
        )
        if not errors and already_exists:
            errors.append("Этот email уже зарегистрирован. Попробуйте войти.")

        if not errors:
            user_id = database.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (form["name"], form["email"], generate_password_hash(password)),
            )
            session.clear()
            session["user_id"] = user_id
            flash(f"{form['name']}, добро пожаловать! Аккаунт создан.", "success")
            return redirect(url_for("account"))

        for error in errors:
            flash(error, "error")

    return render_template("auth/register.html", form=form)


@app.route("/login", methods=("GET", "POST"))
def login():
    if g.user:
        return redirect(url_for("account"))

    form = {"email": ""}
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        form["email"] = email

        user = database.query("SELECT * FROM users WHERE email = ?", (email,), one=True)
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Не получилось войти: проверьте email и пароль.", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            flash(f"С возвращением, {user['name']}!", "success")
            next_url = request.args.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("account"))

    return render_template(
        "auth/login.html", form=form, next_url=request.args.get("next", "")
    )


@app.post("/logout")
def logout():
    session.clear()
    flash("Вы вышли из аккаунта. Возвращайтесь, когда будете готовы.", "info")
    return redirect(url_for("index"))


# --------------------------------------------------------------------------
# Личный кабинет и заявки на выезд
# --------------------------------------------------------------------------
@app.route("/account")
@login_required
def account():
    user_requests = database.query(
        "SELECT id, service, preferred_date, city, comment, status, created_at "
        "FROM service_requests WHERE user_id = ? ORDER BY id DESC",
        (g.user["id"],),
    )
    return render_template(
        "account.html",
        requests=user_requests,
        today=date.today().isoformat(),
    )


@app.post("/account/requests")
@login_required
def create_request():
    service = request.form.get("service", "").strip()
    preferred_date = request.form.get("preferred_date", "").strip()
    city = request.form.get("city", "").strip()
    comment = request.form.get("comment", "").strip()

    errors = []
    if service not in SERVICES:
        errors.append("Выберите подходящий формат сопровождения.")
    if len(city) < 2:
        errors.append("Укажите город — помощнику нужно понимать, куда ехать.")
    if preferred_date:
        try:
            if date.fromisoformat(preferred_date) < date.today():
                errors.append("Дата уже прошла — выберите день начиная с сегодняшнего.")
        except ValueError:
            errors.append("Не получилось разобрать дату. Формат: ГГГГ-ММ-ДД.")

    if errors:
        for error in errors:
            flash(error, "error")
    else:
        database.execute(
            "INSERT INTO service_requests "
            "(user_id, service, preferred_date, city, comment) VALUES (?, ?, ?, ?, ?)",
            (g.user["id"], service, preferred_date or None, city, comment or None),
        )
        flash("Заявка принята! Свяжемся с вами, чтобы подтвердить время.", "success")

    return redirect(url_for("account"))


# --------------------------------------------------------------------------
# Ошибки и запуск
# --------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)

