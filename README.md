# JobinSearch ("Работа в розыске") - FastAPI Auth & Vacancy Search

Веб-приложение на FastAPI: 
- авторизация пользователей,
- личный кабинет,
- поиск вакансий,
- вывод на карту.

Хостинг — Fly.io.

## Функционал

- Авторизация по токену (`/login`), защищённые маршруты через зависимость
  `get_current_user`.
- Личный кабинет (`/cabinet`).
- Поиск вакансий: страница `/search` + API `/api/search`
  (запрос, город, зарплатная вилка).
- Вакансии обогащаются координатами для отображения на карте (`/map`).
- Swagger-документация: `/docs`.

![Sequence diagram](https://raw.githubusercontent.com/dchizhikov/FastAPI/main/docs/uml_sd_search.png)
*Последовательность вызовов при поиске вакансий (PlantUML)*

## Стек

- Python 3.12, FastAPI, Uvicorn
- SQLAlchemy + PosgreSQL на supabase.com (модели пользователей)
- requests (запросы к внешним API)
- Fly.io (деплой, конфиг в `fly.toml`)

## Структура проекта

    main.py                  — точка входа, регистрация маршрутов
    auth.py                  — JWT, зависимость get_current_user
    schemas.py               — Pydantic-схемы (TokenOut и др.)
    database.py              — engine, сессии, get_db
    models.py                — ORM-модели (users)
    map.py                   — точки для карты, /api/map/points
    routers/
      routers_auth.py        — login, echo, health, cabinet, get_user
      routers_search.py      — /search и /api/search (api поиска)
    static/
      login.html, map.html, search.html (с *.js и с *.css)
    requirements.txt
    fly.toml
    Dockerfile

## Переменные окружения

| Переменная     | Назначение                                  |
|----------------|---------------------------------------------|
| SUPERJOB_KEY   | API-ключ SuperJob |
| SECRET_KEY     | Секрет для подписи JWT-токенов              |

Секреты на Fly:

    fly secrets set SUPERJOB_KEY=ваш_ключ

## Локальный запуск

    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --reload

Приложение: http://127.0.0.1:8000, документация: http://127.0.0.1:8000/docs

## Деплой на Fly.io

    fly deploy

Порядок работы с кодом: изменения сначала коммитятся и пушатся в GitHub,
затем запускается деплой — сборка идёт из актуального состояния репозитория.

## Эндпоинты

| Метод | Путь              | Описание                          |
|-------|-------------------|-----------------------------------|
| POST  | /login            | Получение JWT-токена              |
| GET   | /cabinet          | Личный кабинет (страница)         |
| POST  | /echo             | Эхо-эндпоинт                      |
| GET   | /health           | Проверка живости                  |
| GET   | /map              | Страница карты                    |
| GET   | /api/map/points   | Точки для карты                   |
| GET   | /search           | Страница поиска вакансий          |
| GET   | /api/search       | Поиск вакансий (API)|
| GET   | /users/{username} | Информация о пользователе         |

## Лицензия

MIT
