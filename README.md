# HR System (Flask)

Полнофункциональное веб‑приложение для автоматизации HR: учет сотрудников, оргструктура, штатное расписание, послужные списки, поощрения/взыскания, квалификация.

## Стек
- Python 3.12, Flask, SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF
- PostgreSQL 13+
- Bootstrap 5, Jinja2
- Docker + docker-compose

## Быстрый старт (Docker)
```bash
cp .env.sample .env
docker-compose up --build -d
```

### Применить миграции (первая инициализация)
```bash
docker-compose exec web flask db upgrade
```

### Применить серверные функции/триггеры/роли (SQL-скрипты)
Скрипты разнесены по файлам в `scripts/`:
1) Домены и enum: `01_domains_types.sql`
2) Функции и триггеры: `02_functions_triggers.sql`
3) Индексы: `03_indices.sql`
4) Роли и RLS политики: `04_roles_policies.sql`
Примерные пользователи: `05_sample_users.sql` — выполняйте вручную через web-приложение.

Пример применения по порядку:
```bash
docker-compose exec db psql -U postgres -d hr_system -f /app/scripts/01_domains_types.sql
docker-compose exec db psql -U postgres -d hr_system -f /app/scripts/02_functions_triggers.sql
docker-compose exec db psql -U postgres -d hr_system -f /app/scripts/03_indices.sql
docker-compose exec db psql -U postgres -d hr_system -f /app/scripts/04_roles_policies.sql
```

## Локальный запуск без Docker
```bash
python -m venv .venv
source .venv/bin/activate  # или .venv\Scripts\activate
pip install -r requirements.txt
cp .env.sample .env
flask db upgrade
flask run
```

## Пользователи и роли
- Администратор может создать себя через CLI:
```bash
docker-compose exec web flask create-admin
# логин: admin, пароль: admin123 (поменяйте позже)
```
- Создание HR-пользователя (только админ) через UI: `/admin/hr-users/new`
- Создание сотрудников (HR и админ): `/hr/employees/new`

## Маршруты (основные)
- `/` — редирект на дашборд по роли
- `/auth/login`, `/auth/logout`
- `/employee/dashboard` — дашборд сотрудника (послужной список, квалификации)
- `/hr/dashboard` — дашборд кадровика (штатка с вакансиями, список сотрудников по подразделению)
- `/hr/employees/new` — создание сотрудника
- `/admin/dashboard` — дашборд администратора (счётчики)
- `/admin/hr-users/new` — создание HR-пользователя

## Структура проекта
```
hr_system/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── utils.py
│   ├── auth/
│   ├── employee/
│   ├── hr/
│   ├── admin/
│   ├── templates/
│   └── static/
├── scripts/
│   ├── 01_domains_types.sql
│   ├── 02_functions_triggers.sql
│   ├── 03_indices.sql
│   ├── 04_roles_policies.sql
│   └── 05_sample_users.sql (опц.)
├── migrations/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── run.py
└── .env.sample
```

## Конфигурация
- Переменные читаются из `.env` (через `python-dotenv`).
- Пример в `.env.sample`: `SECRET_KEY`, `DATABASE_URL`, `
