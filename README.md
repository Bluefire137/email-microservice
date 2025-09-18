# Email Service

gRPC-микросервис для отправки писем по шаблонам и получения статистики по каждому email.
Поддерживает хранение логов отправленных писем в PostgreSQL и тестовую интеграцию с Mailhog.

---

## Возможности

* Отправка email по шаблонам:

  * `welcome` — приветственное письмо
  * `notification` — уведомления
* Поддержка отправки на **несколько получателей**
* Логирование отправленных писем в PostgreSQL
* Проверка дубликатов (не отправляет одинаковые письма дважды)
* Получение статистики по email:

  * общее количество писем
  * количество писем по каждому шаблону
* Тестовый SMTP через Mailhog (просмотр писем в браузере)

---

## Стек

* Python 3.12
* gRPC
* SQLAlchemy + PostgreSQL
* Docker + docker-compose
* Mailhog (SMTP для тестирования)

---

## Структура проекта

```
email_service/
├── client/              # gRPC-клиент для тестов
├── generated/           # сгенерированные gRPC файлы
├── proto/               # .proto контракт
├── src/
│   ├── email_templates/ # реализация шаблонов
│   ├── database.py      # подключение к PostgreSQL
│   ├── models.py        # SQLAlchemy-модели
│   ├── service.py       # gRPC-сервис
│   ├── server.py        # точка входа сервера
│   └── email_sender.py  # отправка писем через SMTP
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Запуск

### 1. Локально (без Docker)

Требуется установленный PostgreSQL и Mailhog.

```bash
# Установить зависимости
pip install -r requirements.txt

# Поднять сервер
python -m src.server
```

Mailhog:

```bash
docker run -d -p 1025:1025 -p 8025:8025 mailhog/mailhog
```

После этого письма можно смотреть в браузере:
[http://localhost:8025](http://localhost:8025)

---

### 2. В Docker

```bash
docker-compose up --build
```

Поднимутся три контейнера:

* **db** (Postgres)
* **smtp** (Mailhog)
* **server** (gRPC-сервис)

---

## Тестирование клиента

Выполняется через `client/client.py`:

```bash
python -m client.client --host localhost --port 50051
```

Пример вывода:

```
1. Testing email sending...
  ✓ test@example.com: Success
  ✓ user1@example.com: Success
  ✓ user2@example.com: Success

2. Testing email statistics...
Stats for test@example.com:
  Total emails: 1
  By template: {'welcome': 1}
Stats for user1@example.com:
  Total emails: 1
  By template: {'notification': 1}
Stats for user2@example.com:
  Total emails: 1
  By template: {'notification': 1}

3. Testing error cases...
Expected error: INVALID_ARGUMENT - Template 'nonexistent' not found
Expected error: INVALID_ARGUMENT - Missing required parameters: ['company_name']
```

---

## gRPC API

### Метод `SendEmail`

Отправка email.

**Запрос:**

```proto
message SendEmailRequest {
  string template_name = 1;
  repeated string recipient_emails = 2;
  map<string, string> template_data = 3;
}
```

**Ответ:**

```proto
message EmailResult {
  string email = 1;
  bool success = 2;
  string error_message = 3;
}

message SendEmailResponse {
  repeated EmailResult results = 1;
}
```

---

### Метод `GetEmailStats`

Получение статистики по email.

**Запрос:**

```proto
message EmailStatsRequest {
  string email = 1;
}
```

**Ответ:**

```proto
message EmailStatsResponse {
  string email = 1;
  int32 total_emails = 2;
  map<string, int32> template_stats = 3;
}
```

---