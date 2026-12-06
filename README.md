# Task Management System

REST API для управления задачами: FastAPI, PostgreSQL, JWT-аутентификация и RBAC (USER/ADMIN).

## Стек

- Python 3.11+, FastAPI, Pydantic v2
- SQLAlchemy 2.0 (async) + asyncpg, Alembic
- JWT (python-jose), bcrypt
- Pytest, pytest-asyncio, httpx, Testcontainers
- Docker, Docker Compose, GitHub Actions

## Архитектура

Проект построен по принципам Clean Architecture:

```
src/
├── api/            # HTTP-слой: роуты, схемы, зависимости
├── core/           # конфигурация, подключение к БД, безопасность
├── models/         # SQLAlchemy-модели
├── repositories/   # доступ к данным (Repository)
├── services/       # бизнес-логика и доменные ошибки
├── utils/          # Unit of Work, уведомления
└── main.py         # сборка приложения
```

Слои идут сверху вниз: роут вызывает сервис, сервис работает через репозитории внутри Unit of Work. Ошибки бизнес-логики (`NotFoundError`, `PermissionDeniedError` и другие) переводятся в HTTP-статусы единым обработчиком.

## Быстрый старт

```bash
docker compose up -d
```

Поднимаются PostgreSQL (5432) и приложение (8000). При старте контейнер применяет миграции Alembic.

Swagger UI: http://localhost:8000/docs

Остановка:

```bash
docker compose down -v
```

## Переменные окружения

Скопируйте `.env.example` в `.env` для локального запуска без Docker:

```
DATABASE_URL=postgresql+asyncpg://app:app@localhost:5432/app
SECRET_KEY=change-me-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Администратор

Регистрация создаёт только пользователей с ролью USER. Сделать администратора можно так:

```bash
docker compose exec app python -m scripts.create_admin admin@example.com adminpass123
```

Скрипт создаёт пользователя или повышает роль уже существующего.

## API

| Метод | Эндпоинт | Описание | Доступ |
|---|---|---|---|
| POST | /auth/register | Регистрация | Публичный |
| POST | /auth/login | Вход, получение JWT | Публичный |
| GET | /auth/profile | Профиль текущего пользователя | Аутентифицированный |
| GET | /tasks | Список задач (пагинация, фильтры status и priority) | Аутентифицированный |
| GET | /tasks/{id} | Задача по ID | Владелец или ADMIN |
| POST | /tasks | Создание задачи | Аутентифицированный |
| PUT | /tasks/{id} | Обновление задачи | Владелец или ADMIN |
| DELETE | /tasks/{id} | Удаление задачи | Владелец или ADMIN |
| GET | /admin/users | Список пользователей | ADMIN |
| PUT | /admin/users/{id}/role | Изменение роли | ADMIN |
| GET | /health | Проверка работоспособности | Публичный |

При создании задачи в фоне отправляется email-уведомление через `BackgroundTasks` (в MVP пишется в лог). Поэтому Redis и Celery не нужны.

## Примеры запросов

```bash
# Регистрация
curl -X POST http://localhost:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"user@example.com","password":"password123","name":"Иван Иванов"}'

# Логин
curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"user@example.com","password":"password123"}'

# Создание задачи
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"title":"Разработать API","description":"REST API на FastAPI","priority":"high"}'

# Список задач с фильтром
curl "http://localhost:8000/tasks?status=pending&page=1&size=10" \
  -H "Authorization: Bearer $TOKEN"
```

## Тесты

14 интеграционных тестов на Testcontainers (реальный PostgreSQL в Docker):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

Покрыты регистрация и логин, CRUD задач, RBAC (чужие задачи, админ-эндпоинты), пагинация и обработка ошибок.

## CI

GitHub Actions (`.github/workflows/ci.yml`):

- job `tests`: установка зависимостей и запуск `pytest`;
- job `docker`: сборка образа, `docker compose up -d --build --wait` и проверка, что `/docs` отвечает.
