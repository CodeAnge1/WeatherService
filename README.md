# WeatherService

## Запуск проекта

```bash
git clone https://github.com/CodeAnge1/WeatherService.git
cd WeatherService
uv sync
```

Создать владельца БД:

```sql
CREATE ROLE weather_db_owner WITH LOGIN CREATEROLE PASSWORD 'password';
CREATE DATABASE weather_db OWNER weather_db_owner;
```

Обновить файлы:
- `.env.example` -> `.env`
- `.env.dev.example` -> `.env.dev`

Применить миграции:
```bash
uv run alembic upgrade head
```

Создать админа приложения:
```sql
CREATE USER admin1 WITH PASSWORD 'admin_password';
GRANT admin TO admin1;
```

## Генерация данных

```bash
uv run generate
```

## Запуск приложения

```bash
uv run app
```