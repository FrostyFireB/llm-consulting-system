# Двухсервисная система LLM-консультаций

Проект представляет собой распределённую систему из двух логически и технически независимых сервисов:

- `auth_service` — сервис авторизации, регистрации пользователей и выпуска JWT.
- `web_service` — веб-сервис с HTML-интерфейсом на Jinja для отправки запросов к LLM.

В проекте показаны разделение ответственности между сервисами, JWT-аутентификация, асинхронная обработка задач через Celery, использование RabbitMQ как брокера задач, Redis как хранилища состояния и OpenRouter как внешнего LLM API.

## Архитектура

`Auth Service` отвечает за регистрацию пользователей, хеширование паролей, вход пользователя, выпуск JWT и endpoint `/auth/me`.

`Web Service` отвечает за:

- отображение HTML-интерфейса;
- приём JWT от пользователя;
- проверку JWT;
- сохранение JWT в Redis по клиентской сессии;
- постановку LLM-запроса в Celery;
- отображение результата задачи на странице.

`Web Service` не хранит пользователей, не знает паролей, не выполняет регистрацию и логин, не обращается к базе данных `Auth Service` и не выпускает JWT.

## Используемые технологии

- Python 3.12
- FastAPI
- SQLAlchemy async
- SQLite
- Pydantic Settings
- JWT через `python-jose`
- Passlib + bcrypt
- Jinja2
- Redis
- RabbitMQ
- Celery
- OpenRouter
- Docker Compose
- Pytest
- respx
- fakeredis

## Схема работы

1. Пользователь регистрируется в `Auth Service`.
2. Пользователь логинится и получает JWT.
3. Пользователь открывает страницу `Web Service`.
4. Пользователь вставляет JWT в HTML-форму.
5. `Web Service` проверяет подпись и срок действия JWT.
6. Валидный JWT сохраняется в Redis и привязывается к клиентской сессии.
7. Пользователь отправляет промпт через HTML-форму.
8. `Web Service` повторно проверяет JWT.
9. `Web Service` ставит задачу в Celery.
10. RabbitMQ принимает задачу как брокер.
11. Celery worker обрабатывает задачу и вызывает OpenRouter через отдельный клиент.
12. Результат возвращается через backend результатов.
13. Пользователь видит ответ модели на HTML-странице.

## Запуск проекта

Перед запуском нужно создать рабочий файл окружения на основе примера:

```bash
cp auth_service/.env.example auth_service/.env
cp web_service/.env.example web_service/.env
```

Затем в `web_service/.env` нужно указать ключ OpenRouter:

```env
OPENROUTER_API_KEY=sk-or-v1-...
```

Модель для удобства указана так:

```env
OPENROUTER_MODEL=openrouter/free
```

Запуск всех сервисов выполняется из корня проекта:

```bash
docker compose up --build
```

После запуска доступны:

1. Auth Service Swagger: http://127.0.0.1:8000/docs
2. Web Service UI: http://127.0.0.1:8080
3. RabbitMQ Management: http://127.0.0.1:15672

RabbitMQ login/password:

```txt
guest
guest
```

## Endpoint-ы Auth Service

### `POST /auth/register`

Создаёт пользователя.

Пример запроса:

```json
{
  "email": "perfilova@example.com",
  "password": "123456"
}
```

### `POST /auth/login`

Проверяет пароль и возвращает JWT.

Пример запроса:

```json
{
  "email": "perfilova@example.com",
  "password": "123456"
}
```

### `GET /auth/me`

Возвращает профиль пользователя по JWT.

JWT передаётся через заголовок:

```text
Authorization: Bearer <access_token>
```

## Web Service

Web Service предоставляет HTML-страницу с двумя формами: форма для вставки и сохранения JWT и форма для отправки промпта к модели.

Если токен отсутствует, истёк или неверен, Web Service отказывает в доступе к отправке запроса.

JWT не создаётся в Web Service. Web Service только проверяет токен, выпущенный Auth Service.

## Роль Redis

Redis используется для хранения состояния Web Service.

В проекте JWT сохраняется по ключу, связанному с клиентской сессией:

```text
client:<client_id>:jwt
```

Redis также используется как backend результатов Celery.

## Роль RabbitMQ и Celery

RabbitMQ используется как брокер задач Celery.

Web Service не вызывает OpenRouter напрямую внутри HTTP-обработчика. Вместо этого он публикует задачу:

```text
llm_request
```

Celery worker забирает задачу из RabbitMQ, вызывает OpenRouter через отдельный клиент и возвращает результат.

## Тестирование

### Auth Service

```bash
cd auth_service
uv run pytest
```

Результат:

```text
7 passed
```

Покрывается:

- хеширование паролей;
- проверка паролей;
- создание JWT;
- декодирование JWT;
- регистрация пользователя;
- логин;
- `/auth/me`;
- повторная регистрация;
- неверный пароль;
- запрос без токена.

### Web Service

```bash
cd web_service
uv run pytest
```

Результат:

```text
6 passed
```

Покрывается:

- проверка валидного JWT;
- отклонение невалидного JWT;
- формирование Redis-ключа;
- мок OpenRouter-клиента;
- поведение при отсутствии OpenRouter API key;
- вызов OpenRouter через Celery-задачу.

## Подтверждение работы

Для сдачи приложены скриншоты:

1. Swagger Auth Service с endpoint-ами `/auth/register`, `/auth/login`, `/auth/me`.
2. Успешная регистрация пользователя.
3. Успешный логин и получение JWT.
4. Успешный вызов `/auth/me` по JWT.
5. Web Service: начальная HTML-страница.
6. Web Service: JWT сохранён.
7. Web Service: запрос поставлен в очередь.
8. Web Service: ответ модели отображён на странице.
9. RabbitMQ Overview с активными connections, queues и consumers.
10. RabbitMQ queue `celery` с подключённым consumer.
11. Успешный запуск тестов Auth Service.
12. Успешный запуск тестов Web Service.

## Вывод

В проекте реализовано:

1. Auth Service и Web Service разделены на два независимых сервиса.
2. JWT выпускается только в Auth Service.
3. Web Service только проверяет JWT.
4. Web Service не обращается к базе Auth Service.
5. Пользовательские пароли хешируются.
6. JWT содержит поля `sub`, `role`, `iat`, `exp`.
7. Redis используется для хранения состояния.
8. RabbitMQ используется как брокер Celery.
9. LLM-запрос выполняется асинхронно через Celery worker.
10. OpenRouter вызывается отдельным клиентом.
11. HTML-интерфейс реализован через Jinja.
12. Есть unit и интеграционные тесты.