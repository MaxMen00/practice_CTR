# Cost Operations Analytics

Веб-система расчёта и анализа стоимости операций на основе трудозатрат сотрудников и ставок подразделений.

## Стек

- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL
- **Frontend:** React, TypeScript, Vite, React Router
- **Инфраструктура:** Docker Compose

## Быстрый старт

```bash
cp .env.example .env
docker compose up --build
```

| Сервис | URL |
|--------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 |

## Пагинация

Все списковые API поддерживают параметры `page` и `page_size` (по умолчанию 20, максимум 100):

```
GET /api/operations?page=1&page_size=20
```

Ответ:
```json
{
  "items": [...],
  "total": 3000,
  "page": 1,
  "page_size": 20,
  "total_pages": 150
}
```

## Реализованные этапы

### Этап 0 — Базовая инфраструктура
- Docker Compose, PostgreSQL, FastAPI, React
- Health-check и Swagger

### Этап 1 — Модель данных
- ORM-модели: `departments`, `employees`, `cases`, `operations`, `calculation_runs`, `cost_anomalies`
- Автосоздание таблиц при старте backend + `database/init.sql`
- Страницы просмотра справочников

### Этап 2 — Загрузка и генерация данных
- `POST /api/departments/upload` — загрузка CSV отделов
- `POST /api/employees/upload` — загрузка CSV сотрудников
- `POST /api/operations/upload` — загрузка CSV операций
- `POST /api/sample/generate` — генерация тестовых данных
- Страница «Загрузка данных»
- Примеры CSV в папке `data/`

### Этап 3 — Расчёт стоимости операций
- `POST /api/costs/calculate` — запуск расчёта
- Страница «Стоимость операций»

### Этап 4 — Агрегация стоимости
- `GET /api/costs/cases`, `/employees`, `/departments`, `/summary`
- Страницы стоимости по разрезам

### Этап 5 — Финансовая аналитическая панель
- `GET /api/dashboard/summary` — ключевые метрики
- Самый дорогой отдел и сотрудник, количество дорогих кейсов

### Этап 6 — Визуализация затрат
- `GET /api/dashboard/charts` — данные для графиков
- ECharts: топ операций, стоимость по отделам/сотрудникам, распределение кейсов, динамика по дням

### Этап 7 — Выявление подозрительных кейсов
- `POST /api/anomalies/detect` — поиск аномалий (медиана, P75/P95, IQR, z-score)
- `GET /api/anomalies` — список аномальных кейсов
- `GET /api/anomalies/{case_id}` — детализация

### Этап 8 — Отчёты и экспорт
- `GET /api/reports/operations.csv` — стоимость операций
- `GET /api/reports/cases.csv` — стоимость кейсов
- `GET /api/reports/employees.csv` — стоимость сотрудников
- `GET /api/reports/departments.csv` — стоимость отделов
- `GET /api/reports/anomalies.csv` — список аномалий
- `GET /api/reports/summary.json` — финансовая сводка JSON
- `GET /api/reports/summary.txt` — краткий отчёт TXT

## API

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/api/departments` | Список отделов (пагинация) |
| GET | `/api/employees` | Список сотрудников (пагинация) |
| GET | `/api/cases` | Список кейсов (пагинация) |
| GET | `/api/operations` | Список операций (пагинация) |
| POST | `/api/costs/calculate` | Расчёт стоимости |
| GET | `/api/costs/operations` | Стоимость операций (пагинация) |
| GET | `/api/costs/cases` | Стоимость кейсов (пагинация) |
| GET | `/api/costs/employees` | Стоимость сотрудников (пагинация) |
| GET | `/api/costs/departments` | Стоимость отделов (пагинация) |
| GET | `/api/dashboard/summary` | Финансовая сводка панели |
| GET | `/api/dashboard/charts` | Данные для графиков |
| POST | `/api/anomalies/detect` | Поиск аномальных кейсов |
| GET | `/api/anomalies` | Список аномалий (пагинация) |
| GET | `/api/anomalies/{case_id}` | Детализация аномалии |
| GET | `/api/reports/operations.csv` | Экспорт стоимости операций |
| GET | `/api/reports/cases.csv` | Экспорт стоимости кейсов |
| GET | `/api/reports/employees.csv` | Экспорт стоимости сотрудников |
| GET | `/api/reports/departments.csv` | Экспорт стоимости отделов |
| GET | `/api/reports/anomalies.csv` | Экспорт аномалий |
| GET | `/api/reports/summary.json` | Финансовая сводка JSON |
| GET | `/api/reports/summary.txt` | Текстовый отчёт |

## Остановка

```bash
docker compose down
```
