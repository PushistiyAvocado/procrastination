# Нет прокрастинации

## Локальный запуск

Откройте PowerShell в папке `Not_pocrastination` и выполните:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver

домен https://procrastination.cc.cd/
cd .\Not_pocrastination
```

Команду `migrate` нужно выполнить один раз для новой базы данных и после
обновления проекта с новыми миграциями. При обычном запуске достаточно
`.\.venv\Scripts\python.exe manage.py runserver`. Папка `.venv` содержит
локальное окружение Python; отдельное production-окружение `.venv-deploy`
используется для Waitress.

Сайт будет доступен по адресу `http://127.0.0.1:8000/`. Для первого запуска,
если Django ещё не установлен в выбранном Python, создайте виртуальное
окружение и установите зависимости:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Отправленные обращения сохраняются локально. Чтобы просматривать их в панели
администратора (`/admin/`), один раз создайте учётную запись командой
`.\.venv\Scripts\python.exe manage.py createsuperuser`.

Для локального `runserver` проект включает режим разработки и генерирует
временный секретный ключ, если `DJANGO_SECRET_KEY` не задан. Для production
обязательно задайте собственный секретный ключ и `DJANGO_DEBUG=False`.

## Публикация

Основной адрес проекта: <https://procrastination.cc.cd/>. Production-приложение
обслуживается Waitress на `127.0.0.1:8004` и публикуется через Cloudflare Tunnel.
Локальные настройки `.env` и `cloudflared/config.yml` не хранятся в Git.

Для подготовки после изменения зависимостей или миграций выполните в PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\prepare-site.ps1
```

Запустите сайт и туннель в отдельных окнах PowerShell:

```powershell
.\scripts\start-site.ps1
```

Для перезапуска production-сайта выполните:

```powershell
.\scripts\restart-site.ps1
```

Туннель запустите отдельно:

```powershell
.\scripts\start-tunnel.ps1
```

Сайт будет доступен, пока компьютер включён, а оба процесса работают.
