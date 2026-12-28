# Foodgram («Фудграм»)

[![Foodgram CI/CD](https://github.com/dima79rus/foodgram/actions/workflows/foodgramm.yml/badge.svg?branch=main)](https://github.com/dima79rus/foodgram/actions/workflows/foodgramm.yml)

Foodgram — веб-приложение для публикации рецептов и обмена ими. Пользователи
создают рецепты с тегами, ингредиентами и фото, подписываются на авторов,
добавляют рецепты в избранное и формируют список покупок.

Продовый стенд: <https://nelzuagramm.ddns.net>

Документация API: <https://nelzuagramm.ddns.net/api/docs/>


## Возможности

- регистрация и авторизация по email с выдачей токена (Djoser token auth);
- личный профиль: аватар, имя, email, смена пароля;
- создание, редактирование и удаление своих рецептов;
- теги и ингредиенты с количеством и единицами измерения;
- фильтрация рецептов по тегам, автору, избранному и списку покупок;
- подписки на авторов и список подписок;
- избранные рецепты;
- список покупок: добавление рецептов и скачивание файла
  `shopping_cart.txt` со сводным списком ингредиентов;
- админ-панель Django;
- OpenAPI-документация (Redoc) и Postman-коллекция для проверки API.

## Стек

| Слой | Технологии |
| --- | --- |
| Backend | Python 3.12, Django 5.0, Django REST Framework 3.15, Djoser 2.2 |
| БД | PostgreSQL 13 (для локальной разработки также поддерживается SQLite) |
| Backend-инфраструктура | Gunicorn, Pillow, django-filter, python-dotenv, psycopg2-binary |
| Frontend | React 17, React Router 5, Create React App 5, Node.js 21 (в Docker) |
| Gateway | Nginx |
| Контейнеризация | Docker, Docker Compose |
| Качество кода | flake8, isort, pylint + pylint-django, mypy + django-stubs |
| CI/CD | GitHub Actions, Docker Hub, SSH-деплой, Telegram-уведомление |

## Структура проекта

```text
.
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt          # runtime-зависимости
│   ├── requirements-dev.txt      # линтеры, тайпчекер и runtime-зависимости
│   └── foodgram/
│       ├── manage.py
│       ├── foodgram/             # настройки Django, корневые urls, wsgi/asgi
│       ├── users/                # пользователи, подписки, аватар
│       └── recipes/              # рецепты, теги, ингредиенты, избранное, корзина
├── frontend/                     # React SPA
├── nginx/                        # Dockerfile и конфигурация Nginx
├── infra/
│   ├── docker-compose.local.yml  # локальный запуск всего стека
│   ├── docker-compose.prod.yml   # продакшен-конфигурация для сервера
│   └── docker-compose.yml        # исходный шаблон frontend + nginx
├── data/                         # ingredients.json, tags.json
├── docs/                         # openapi-schema.yml и redoc.html
├── postman_collection/           # Postman-коллекция и инструкция
├── .github/workflows/foodgramm.yml
├── setup.cfg                     # настройки flake8, isort, pylint, mypy
├── .dockerignore
├── .env.example
└── README.md
```

## Запуск локально через Docker Compose

### 1. Переменные окружения

Создайте `.env` в корне репозитория на основе `.env.example` и заполните
переменные:

```bash
cp .env.example .env
```

| Переменная | Назначение | Примечание |
| --- | --- | --- |
| `SECRET_KEY` | секретный ключ Django | задайте своё значение |
| `DEBUG` | режим отладки | `True` для локального запуска |
| `ALLOWED_HOSTS` | разрешённые хосты через запятую | например `localhost,127.0.0.1` |
| `USE_SQLITE` | использовать SQLite вместо PostgreSQL | для Docker-стека оставьте пустым/`False` |
| `POSTGRES_DB` | имя базы данных | для примера `foodgram` |
| `POSTGRES_USER` | пользователь PostgreSQL | для примера `foodgram_user` |
| `POSTGRES_PASSWORD` | пароль PostgreSQL | задайте своё значение |
| `POSTGRES_HOST` | хост PostgreSQL | для локального compose — `db` |
| `POSTGRES_PORT` | порт PostgreSQL | `5432` |

Файл `.env` добавлен в `.gitignore` — не коммитьте его.

### 2. Запуск стека

```bash
cd infra
docker compose -f docker-compose.local.yml up --build -d
```

### 3. Первичная инициализация

Выполните команды из папки `infra`:

```bash
docker compose -f docker-compose.local.yml exec backend \
    python manage.py migrate
docker compose -f docker-compose.local.yml exec backend \
    python manage.py load_data
docker compose -f docker-compose.local.yml exec backend \
    python manage.py collectstatic --no-input
docker compose -f docker-compose.local.yml exec backend \
    cp -r /app/foodgram/collected_static/. /backend_static/static/
docker compose -f docker-compose.local.yml exec backend \
    python manage.py createsuperuser
```

`load_data` загружает ингредиенты из `data/ingredients.json` и теги из
`data/tags.json` (в контейнере они доступны по пути `/app/data`).

### 4. Адреса

- приложение: <http://localhost:8000>
- админ-панель: <http://localhost:8000/admin/>
- документация API: <http://localhost:8000/api/docs/>

### Остановка

```bash
docker compose -f docker-compose.local.yml down
```

Флаг `-v` дополнительно удалит тома с данными PostgreSQL и статикой.

## API

Базовый префикс API — `/api/`. Авторизация по токену:

```http
Authorization: Token <токен>
```

Токен выдаёт `POST /api/auth/token/login/` (поле `auth_token` в ответе).
Удаление токена — `POST /api/auth/token/logout/`.

Основные группы эндпоинтов:

| Группа | Эндпоинты | Назначение |
| --- | --- | --- |
| Пользователи | `GET/POST /api/users/`, `GET /api/users/{id}/` | список и профили пользователей |
| Текущий пользователь | `GET /api/users/me/`, `PUT/DELETE /api/users/me/avatar/` | профиль и аватар |
| Подписки | `GET /api/users/subscriptions/`, `POST/DELETE /api/users/{id}/subscribe/` | подписки на авторов |
| Рецепты | `GET/POST /api/recipes/`, `GET/PATCH/DELETE /api/recipes/{id}/` | рецепты и фильтры `tags`, `author`, `is_favorited`, `is_in_shopping_cart` |
| Избранное | `POST/DELETE /api/recipes/{id}/favorite/` | добавление/удаление из избранного |
| Список покупок | `POST/DELETE /api/recipes/{id}/shopping_cart/`, `GET /api/recipes/download_shopping_cart/` | корзина и скачивание списка |
| Справочники | `GET /api/tags/`, `GET /api/ingredients/?name=...` | теги и поиск ингредиентов |

Полная спецификация — в `docs/openapi-schema.yml` и по адресу `/api/docs/`.

## Данные и Postman

- `data/ingredients.json` — ингредиенты (2186 позиций);
- `data/tags.json` — теги `breakfast`, `lunch`, `dinner`;
- загрузка в БД: `python manage.py load_data`;
- Postman-коллекция: `postman_collection/foodgram.postman_collection.json`,
  инструкция — в `postman_collection/README.md`.

## Проверки и CI

Автотесты в проекте пока отсутствуют. Вместо них CI выполняет статические
проверки и проверки конфигурации Django.

Локально после установки `backend/requirements-dev.txt` из корня репозитория:

```bash
python -m flake8 ./backend
python -m isort --check-only --diff --settings-path setup.cfg backend/foodgram
python -m pylint --score=n backend/foodgram
python -m mypy --config-file setup.cfg backend/foodgram
```

GitHub Actions (`.github/workflows/foodgramm.yml`) запускается при пуше в
`main` и выполняет:

1. `backend_checks`: flake8, isort, pylint, mypy, `manage.py check`,
   `makemigrations --check --dry-run`;
2. сборку и пуш образов `foodgram_backend`, `foodgram_frontend`,
   `foodgram_gateway` в Docker Hub;
3. деплой на сервер по SSH: копирование `infra/docker-compose.prod.yml`,
   `pull`, пересоздание контейнеров, `migrate`, `collectstatic`, `load_data`;
4. уведомление в Telegram после успешного деплоя.

Для работы workflow в GitHub Actions должны быть заданы секреты:
`DOCKER_USERNAME`, `DOCKER_PASSWORD`, `HOST`, `USER`, `SSH_KEY`,
`TELEGRAM_TO`, `TELEGRAM_TOKEN`. На сервере в каталоге `~/foodgram/` должны
находиться `.env`, `data/` и `docs/`. Имена образов в
`infra/docker-compose.prod.yml` соответствуют Docker Hub-пользователю
`dima79rus`.


## Автор

Дмитрий

- GitHub: <https://github.com/dima79rus>
- Docker Hub: <https://hub.docker.com/u/dima79rus>