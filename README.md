# TeamFinder — вариант 2

Веб-приложение для поиска участников pet-проектов. Реализованы пользовательские профили, проекты, участие в проектах, навыки пользователей с AJAX-управлением и фильтрация каталога по навыкам.

## Стек
- Python 3.12, Django 5
- PostgreSQL 16
- Docker Compose
- Pillow для генерации аватаров
- Bootstrap 5, JavaScript Fetch API

## Быстрый запуск через Docker

1. Скопируйте `.env.example` в `.env`.
2. При необходимости измените `SECRET_KEY` и пароль БД.
3. Выполните:

```bash
docker compose up --build
```

4. Откройте http://localhost:8000/
5. Создайте администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

Админ-панель: http://localhost:8000/admin/

## Локальный запуск

Нужны Python 3.12 и PostgreSQL. Создайте БД, скопируйте `.env.example` в `.env`, поменяйте `POSTGRES_HOST` на `localhost`, затем:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Тесты

```bash
python manage.py test
```

## Основные маршруты

- `/projects/list/` — каталог проектов, `?skill=Python` — фильтр по навыку проекта (в базовом варианте 2 фильтр проектов не обязателен; панель оставлена как задел).
- `/projects/<id>/` — страница проекта.
- `/projects/create-project/` — создание проекта.
- `/users/list/` — участники, `?skill=Python` — фильтр по навыку.
- `/users/<id>/` — профиль.
- `/users/register/`, `/users/login/`, `/users/logout/`
- `/users/edit/`, `/users/change-password/`
- `/users/skills/?q=Py` — подсказки навыков.
- `/users/<id>/skills/add/` — AJAX добавление навыка.
- `/users/<id>/skills/<skill_id>/remove/` — AJAX удаление навыка.

## Реализованные правила

- Вход по email; пароль хранится только в хешированном виде.
- Пользователь автоматически получает PNG-аватар с первой буквой имени.
- Телефон проверяется на форматы `8XXXXXXXXXX` и `+7XXXXXXXXXX`, сохраняется в нормализованном виде `+7...`; проверяется уникальность.
- GitHub URL должен вести на `github.com`.
- Проект создаётся с автором в списке участников.
- Изменять проект может только владелец.
- Присоединяться можно только к открытому чужому проекту.
- Навыки хранятся отдельно и не удаляются из справочника при удалении из профиля.
- Каталоги разбиты на страницы по 12 записей.

## Структура

- `config/` — настройки Django и маршрутизация.
- `core/` — модели, формы, представления, админка, тесты.
- `templates/` — HTML-шаблоны.
- `static/` — CSS и JavaScript.


