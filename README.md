# Запуск проекта с uv

Проект мигрирован на `uv` (быстрый менеджер Python-зависимостей и окружений). Используйте команды ниже для установки и запуска.

## Требования

- Python 3.11
- macOS/Linux/Windows

## Установка uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Проверка версии
uv --version
```

При необходимости установите интерпретатор:
```bash
uv python install 3.11
```

## Установка зависимостей

```bash
# Установит зависимости из pyproject.toml и создаст изолированное окружение (.venv)
uv sync --python 3.11
```

> Примечание: старую папку `venv/` можно удалить или игнорировать — `uv` использует `.venv`.

## Запуск приложения

```bash
# Режим разработки (hot-reload)
uv run dev

# Обычный запуск
uv run start
```

Сервер: `http://127.0.0.1:8000`

Документация:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Миграции БД (Alembic)

```bash
# Применить все миграции
uv run migrate

# Создать новую ревизию (автогенерация) с сообщением
uv run revision -m "your message"

# Откатить одну миграцию назад
uv run downgrade

# Прямой доступ к командам alembic
uv run alembic --help
uv run alembic current
uv run alembic history
```

## Полезные команды

```bash
# Добавить зависимость
uv add <package>

# Обновить все зависимости по lock-файлу / проекту
uv sync --upgrade

# Запустить произвольную команду в окружении
uv run python -m app.main
```

## Структура (кратко)

```
app/
├── api/
│   └── v1/
├── cli/
│   ├── migrate.py    # Команды миграций
│   ├── server.py     # Команды запуска сервера
│   └── manage_roles.py
├── core/
├── db/
├── models/
├── schemas/
├── services/
└── main.py
```

