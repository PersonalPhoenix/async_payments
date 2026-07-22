# Асинхронный сервис процессинга платежей

Микросервис для асинхронной обработки платежей. Принимает запросы на оплату, гарантированно передает их в очередь через паттерн Transactional Outbox, обрабатывает через эмулятор платежного шлюза (в FastStream-консьюмере) и уведомляет клиента о результате через вебхуки с механизмом повторных попыток.

Проект разработан с соблюдением **чистой гексагональной архитектуры** (Hexagonal Architecture / Ports and Adapters).

---

## Технологический стек
- **Язык**: Python 3.13
- **Веб-фреймворк**: FastAPI
- **Брокер сообщений**: RabbitMQ
- **Фреймворк для очередей**: FastStream
- **База данных**: PostgreSQL 16
- **ORM / Миграции**: SQLAlchemy 2.0 (asyncpg / psycopg2-binary), Alembic
- **Контейнеризация**: Docker / Docker Compose

---

## Архитектура и Паттерны

### 1. Гексагональная архитектура (Clean / Hexagonal)
Код разделен на независимые слои:
- **Domain (Ядро)**: Чистые бизнес-сущности (`Payment`), доменные правила переходов состояний (с проверкой невозможности изменения уже обработанных платежей) и интерфейсы портов (`PaymentRepository`, `OutboxRepository`, `Clock`).
- **Application (Варианты использования)**: Бизнес-сценарии выполнения команд (`CreatePaymentUseCase`, `GetPaymentUseCase`). Не зависит от фреймворков и БД.
- **Infrastructure (Адаптеры)**:
  - *Driven (управляемые)*: SQLAlchemy-репозитории, системные часы.
  - *Driving (управляющие)*: FastAPI HTTP-роутеры, фоновый процесс Outbox Publisher, FastStream RabbitMQ подписчик (consumer).

### 2. Transactional Outbox Pattern
Для исключения рассинхронизации между записью в БД и отправкой в брокер внедрен паттерн **Outbox**:
1. При создании платежа запись о платеже и событие `PaymentCreated` сохраняются в БД в рамках **единой транзакции**.
2. Фоновый процесс `Outbox Relay` в API раз в 1 секунду считывает неотправленные события, публикует их в RabbitMQ с флагом персистентности (`delivery_mode=2` для надежности при сбое брокера).
3. Это гарантирует надежность доставки событий даже при временном отказе сети или брокера (гарантия *At-Least-Once*).

### 3. Разделение прав и Безопасность БД (Security & Roles)
Для повышения безопасности приложения и изоляции прав в PostgreSQL создаются две отдельные роли вместо прямого подключения от `root` / `postgres`:
- **`payments_admin` (DDL Owner)**: Владеет базой данных и всеми схемами. Используется исключительно для выполнения миграций (создание таблиц, изменение структур). Подключается по синхронному URL.
- **`payments_service` (Restricted DML Role)**: Используется веб-приложением FastAPI и консьюмером FastStream. Этот пользователь не может изменять схему (защита от `DROP/ALTER TABLE`), но имеет полные права на чтение/запись данных (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) и выполнение хранимых процедур и функций (`GRANT EXECUTE ON ALL FUNCTIONS`).

Для демонстрации прав на уровне СУБД создается тестовая функция `public.get_payment_count()`, доступ к вызову которой автоматически предоставляется ограниченному пользователю:
```sql
CREATE OR REPLACE FUNCTION public.get_payment_count()
RETURNS integer AS $$
BEGIN
    RETURN (SELECT count(*) FROM public.payments);
END;
$$ LANGUAGE plpgsql;
```

### 4. Два подключения к БД (Sync & Async URIs)
- **Синхронный URL (`postgresql+psycopg2://...`)**: Используется утилитой Alembic при старте контейнера для последовательного наката миграций. Это гарантирует надежность DDL-операций.
- **Асинхронный URL (`postgresql+asyncpg://...`)**: Используется приложением FastAPI и фоновым консьюмером FastStream для работы под нагрузкой в неблокирующем асинхронном режиме.

---

## Переменные окружения (`.env`)

Конфигурация считывается из файлов `.env` (для локального запуска и Docker Compose):

| Переменная | Описание | Значение по умолчанию |
|---|---|---|
| **DB_NAME** | Имя базы данных Postgres | `payments_db` |
| **DB_HOST** | Хост СУБД | `localhost` (в docker: `db`) |
| **DB_PORT** | Порт Postgres | `5432` |
| **DB_USER** | Ограниченный пользователь приложения | `payments_service` |
| **DB_PASSWORD**| Пароль пользователя приложения | `service_password` |
| **DB_ADMIN_USER** | Административный владелец схем БД | `payments_admin` |
| **DB_ADMIN_PASSWORD** | Пароль администратора | `admin_password` |
| **DB_READ_TIMEOUT**| Таймаут чтения из БД (по ТЗ) | `5.0` (секунд) |
| **DB_WRITE_TIMEOUT**| Таймаут записи в БД (по ТЗ) | `10.0` (секунд) |
| **API_STATIC_KEY**| Статический токен авторизации | `super-secret-api-key` |
| **LOG_LEVEL** | Уровень логирования (микросекунды включены) | `INFO` |
| **RABBITMQ_DEFAULT_USER** | Имя пользователя RabbitMQ | `pay_user` |
| **RABBITMQ_DEFAULT_PASS** | Пароль пользователя RabbitMQ | `pay_pass` |
| **RABBITMQ_URL** | Строка подключения к брокеру | `amqp://pay_user:pay_pass@localhost:5672/` |

---

## Инструкция по запуску

Проект имеет два раздельных окружения для запуска: **Development** (для локальной разработки с автоперезагрузкой кода) и **Production** (оптимизированный безопасный образ с ручными миграциями).

---

### 💻 1. Локальная разработка (Development)

В этом режиме контейнеры используют [dockerfile.dev](file:///c:/Users/rubts/PycharmProjects/async_payments/Pay-Async%20Service/dockerfile.dev), монтируют код из локальной папки в контейнер для горячей перезагрузки (hot-reload) и автоматически применяют миграции БД при старте.

1. Перейдите в каталог сервиса:
   ```bash
   cd "Pay-Async Service"
   ```
2. Запустите стек разработки:
   ```bash
   docker compose -f docker-compose.dev.yaml up --build
   ```
3. Для очистки контейнеров и баз данных разработки выполните:
   ```bash
   docker compose -f docker-compose.dev.yaml down -v
   ```

*Вы можете вносить изменения в файлы в папке `src/` — сервер Uvicorn и консьюмер FastStream автоматически перезапустятся с обновленным кодом.*

---

### 🛡️ 2. Продакшн окружение (Production)

В этом режиме контейнеры используют [dockerfile.prod](file:///c:/Users/rubts/PycharmProjects/async_payments/Pay-Async%20Service/dockerfile.prod), который собирается как мультистейдж-образ: он полностью очищен от пакетов разработки (`mypy`, `pytest`, `ruff`), запускает приложение под управлением асинхронного веб-сервера **Gunicorn** и работает от имени безопасного системного пользователя без прав суперпользователя (`appuser`). 

Автоматические миграции при старте отключены из соображений безопасности.

1. Запустите стек в фоновом (detached) режиме:
   ```bash
   docker compose -f docker-compose.prod.yaml up -d --build
   ```
   
    либо без билда
   ```bash
   docker compose -f docker-compose.prod.yaml up -d
   ```

2. Выполните накат базы данных (миграции) вручную с помощью встроенного скрипта-раннера:
   * **Проверить текущее состояние БД:**
     ```bash
     docker compose -f docker-compose.prod.yaml run --rm api ./migrate.sh current
     ```
   * **Накатить ВСЕ миграции до актуального состояния:**
     ```bash
     docker compose -f docker-compose.prod.yaml run --rm api ./migrate.sh upgrade head
     ```
   * **Применить ровно одну миграцию вперед (пошагово):**
     ```bash
     docker compose -f docker-compose.prod.yaml run --rm api ./migrate.sh upgrade +1
     ```
   * **Откатить последнюю миграцию (rollback):**
     ```bash
     docker compose -f docker-compose.prod.yaml run --rm api ./migrate.sh downgrade -1
     ```

3. Для остановки продакшн-окружения выполните:
   ```bash
   docker compose -f docker-compose.prod.yaml down
   ```

---

### 📊 Мониторинг логов

Вы можете просматривать логи контейнеров в реальном времени:
* **Для разработки:**
  ```bash
  docker logs -f payments_api_dev
  docker logs -f payments_consumer_dev
  ```
* **Для продакшна:**
  ```bash
  docker logs -f payments_api_prod
  docker logs -f payments_consumer_prod
  ```

---

## Примеры запросов и использования

Для авторизации запросов передавайте заголовок `X-API-Key: super-secret-api-key`.

### 1. Создание платежа (Асинхронный прием)

- **Метод**: `POST`
- **Путь**: `http://localhost:8000/api/v1/payments/`
- **Заголовки (Headers)**:
  - `Content-Type`: `application/json`
  - `X-API-Key`: `super-secret-api-key`
  - `Idempotency-Key`: `любая-уникальная-строка-версии-4` *(обязательно генерируйте новую строку для каждого нового платежа)*

- **Тело запроса (Body -> JSON)**:
  ```json
  {
    "amount": 2500.00,
    "currency": "USD",
    "description": "Покупка лицензии на ПО",
    "webhook_url": "https://httpbin.org/post",
    "metadata": {
      "customer_email": "client@example.com",
      "tier": "enterprise"
    }
  }
  ```

- **Ожидаемый ответ (`202 Accepted`)**:
  ```json
  {
    "payment_id": "cfa6c0c9-f949-45f1-8930-7d3ea1098001",
    "status": "pending",
    "created_at": "2026-07-15T10:06:15.610864"
  }
  ```

---

### 2. Получение информации о платеже

Позволяет проверить текущий статус платежа (изменяется с `pending` на `succeeded` или `failed` через 2-5 секунд после создания).

- **Метод**: `GET`
- **Путь**: `http://localhost:8000/api/v1/payments/cfa6c0c9-f949-45f1-8930-7d3ea1098001` *(подставьте полученный UUID)*
- **Заголовки (Headers)**:
  - `X-API-Key`: `super-secret-api-key`

- **Ожидаемый ответ (`200 OK`)**:
  ```json
  {
    "id": "cfa6c0c9-f949-45f1-8930-7d3ea1098001",
    "amount": 2500.00,
    "currency": "USD",
    "description": "Покупка лицензии на ПО",
    "status": "succeeded",
    "idempotency_key": "любая-уникальная-строка-версии-4",
    "webhook_url": "https://httpbin.org/post",
    "created_at": "2026-07-15T10:06:15.610864",
    "updated_at": "2026-07-15T10:06:19.472960",
    "metadata": {
      "customer_email": "client@example.com",
      "tier": "enterprise"
    }
  }
  ```
