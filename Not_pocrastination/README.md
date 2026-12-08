# Нет прокрастинации

## Локальный запуск

Откройте PowerShell в папке `Not_pocrastination` и выполните:

```powershell
python manage.py runserver
```

Сайт будет доступен по адресу `http://127.0.0.1:8000/`. Для первого запуска,
если Django ещё не установлен в выбранном Python, создайте виртуальное
окружение и установите зависимости:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py runserver
```

Для локального `runserver` проект включает режим разработки и генерирует
временный секретный ключ, если `DJANGO_SECRET_KEY` не задан. Для production
обязательно задайте собственный секретный ключ и `DJANGO_DEBUG=False`.
