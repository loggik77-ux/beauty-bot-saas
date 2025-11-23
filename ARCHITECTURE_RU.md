# 🏗️ Архитектура проекта - Визуальное руководство

## 📐 Общая архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                        КЛИЕНТ (Frontend)                     │
│                    React + TypeScript                        │
└───────────────────────┬───────────────────────────────────────┘
                        │ HTTP/HTTPS
                        │ Authorization: Bearer <token>
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  main.py                                             │   │
│  │  - Создает FastAPI app                               │   │
│  │  - Настраивает CORS                                  │   │
│  │  - Подключает роутеры                                │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  api/main.py (Роутер)                                │   │
│  │  - Объединяет все роутеры                            │   │
│  │  - /api/v1/login/*                                   │   │
│  │  - /api/v1/users/*                                   │   │
│  │  - /api/v1/items/*                                   │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  api/routes/* (Эндпоинты)                            │   │
│  │  - login.py    → Авторизация                         │   │
│  │  - users.py    → Управление пользователями           │   │
│  │  - items.py    → Управление элементами               │   │
│  │  - utils.py    → Утилиты                             │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  api/deps.py (Зависимости)                           │   │
│  │  - get_db()              → Сессия БД                 │   │
│  │  - get_current_user()    → Текущий пользователь      │   │
│  │  - get_current_superuser() → Суперпользователь       │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  crud.py (Бизнес-логика)                             │   │
│  │  - create_user()                                      │   │
│  │  - get_user_by_email()                                │   │
│  │  - authenticate()                                      │   │
│  │  - create_item()                                      │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  models.py (SQLModel)                                │   │
│  │  - User, Item (модели БД)                            │   │
│  │  - UserCreate, ItemCreate (схемы валидации)         │   │
│  │  - UserPublic, ItemPublic (схемы ответов)           │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│                  ▼                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  core/db.py (Подключение к БД)                       │   │
│  │  - engine (SQLModel engine)                          │   │
│  │  - init_db() (создание суперпользователя)           │   │
│  └───────────────┬──────────────────────────────────────┘   │
└──────────────────┼───────────────────────────────────────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │   PostgreSQL БД      │
        │   - users            │
        │   - items            │
        └──────────────────────┘
```

---

## 🔐 Поток авторизации

### 1. Регистрация нового пользователя

```
Клиент
  │
  │ POST /api/v1/users/signup
  │ {email, password, full_name}
  ▼
api/routes/users.py::register_user()
  │
  │ crud.get_user_by_email() → Проверка существования
  │
  │ crud.create_user()
  │   │
  │   ├─→ security.get_password_hash() → Хеширование пароля
  │   │
  │   └─→ User(email, hashed_password, ...) → Создание модели
  │       │
  │       └─→ session.add() → Добавление в БД
  │           │
  │           └─→ session.commit() → Сохранение
  │
  └─→ UserPublic (без пароля) → Возврат клиенту
```

### 2. Вход в систему (получение токена)

```
Клиент
  │
  │ POST /api/v1/login/access-token
  │ {username: email, password}
  ▼
api/routes/login.py::login_access_token()
  │
  │ crud.authenticate()
  │   │
  │   ├─→ crud.get_user_by_email() → Поиск пользователя
  │   │
  │   └─→ security.verify_password() → Проверка пароля
  │       │
  │       └─→ bcrypt.verify() → Сравнение хешей
  │
  │ security.create_access_token()
  │   │
  │   ├─→ jwt.encode({sub: user_id, exp: ...}, SECRET_KEY)
  │   │
  │   └─→ JWT токен (строка)
  │
  └─→ Token(access_token, token_type) → Возврат клиенту
```

### 3. Использование токена для доступа

```
Клиент
  │
  │ GET /api/v1/users/me
  │ Headers: Authorization: Bearer <token>
  ▼
FastAPI автоматически вызывает:
  │
  ├─→ OAuth2PasswordBearer → Извлечение токена из заголовка
  │
  └─→ api/deps.py::get_current_user()
      │
      ├─→ jwt.decode(token, SECRET_KEY) → Декодирование
      │   │
      │   └─→ {sub: user_id, exp: ...}
      │
      ├─→ session.get(User, user_id) → Загрузка из БД
      │
      ├─→ Проверка user.is_active → Активен ли пользователь
      │
      └─→ User объект → Передача в эндпоинт
          │
          ▼
      api/routes/users.py::read_user_me(current_user)
          │
          └─→ UserPublic → Возврат клиенту
```

---

## 📊 Поток данных при создании элемента

```
Клиент
  │
  │ POST /api/v1/items/
  │ Headers: Authorization: Bearer <token>
  │ Body: {title: "...", description: "..."}
  ▼
api/routes/items.py::create_item()
  │
  ├─→ deps.get_current_user() → Получение пользователя из токена
  │
  ├─→ ItemCreate (валидация через Pydantic)
  │   │
  │   └─→ Проверка: title (обязательно), description (опционально)
  │
  ├─→ Item.model_validate(item_in, update={"owner_id": current_user.id})
  │   │
  │   └─→ Создание объекта Item с owner_id
  │
  ├─→ session.add(item) → Добавление в сессию
  │
  ├─→ session.commit() → Сохранение в БД
  │   │
  │   └─→ PostgreSQL INSERT
  │
  ├─→ session.refresh(item) → Обновление объекта (получение id)
  │
  └─→ ItemPublic → Возврат клиенту
```

---

## 🔄 Поток обновления элемента

```
Клиент
  │
  │ PUT /api/v1/items/{id}
  │ Headers: Authorization: Bearer <token>
  │ Body: {title: "новое название"}
  ▼
api/routes/items.py::update_item()
  │
  ├─→ deps.get_current_user() → Получение пользователя
  │
  ├─→ session.get(Item, id) → Загрузка элемента из БД
  │   │
  │   └─→ Проверка существования
  │
  ├─→ Проверка прав доступа
  │   │
  │   ├─→ Если суперпользователь → OK
  │   └─→ Если обычный пользователь → проверка owner_id
  │
  ├─→ item_in.model_dump(exclude_unset=True) → Только измененные поля
  │
  ├─→ item.sqlmodel_update(update_dict) → Обновление объекта
  │
  ├─→ session.add(item) → Добавление в сессию
  │
  ├─→ session.commit() → Сохранение в БД
  │   │
  │   └─→ PostgreSQL UPDATE
  │
  ├─→ session.refresh(item) → Обновление объекта
  │
  └─→ ItemPublic → Возврат клиенту
```

---

## 🗄️ Структура базы данных

```
┌─────────────────────────────────┐
│         Таблица: user           │
├─────────────────────────────────┤
│ id              UUID (PK)      │
│ email           VARCHAR(255)    │
│ hashed_password VARCHAR         │
│ is_active       BOOLEAN         │
│ is_superuser    BOOLEAN         │
│ full_name       VARCHAR(255)    │
└─────────────────────────────────┘
           │
           │ 1:N (один ко многим)
           │
           ▼
┌─────────────────────────────────┐
│         Таблица: item           │
├─────────────────────────────────┤
│ id              UUID (PK)       │
│ title           VARCHAR(255)     │
│ description     VARCHAR(255)     │
│ owner_id        UUID (FK)       │ ← Ссылка на user.id
└─────────────────────────────────┘
```

**Связь:**
- Один пользователь может иметь много элементов
- Один элемент принадлежит одному пользователю
- При удалении пользователя удаляются все его элементы (CASCADE)

---

## 🔒 Система прав доступа

```
                    ┌─────────────────┐
                    │   Эндпоинт      │
                    └────────┬────────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
                ▼            ▼            ▼
        ┌───────────┐  ┌──────────┐  ┌──────────────┐
        │ Публичный │  │ Требует  │  │ Только       │
        │ (нет      │  │ авториз. │  │ суперпольз.  │
        │ проверки) │  │          │  │              │
        └───────────┘  └────┬─────┘  └──────┬───────┘
                            │               │
                            ▼               ▼
                    ┌──────────────┐  ┌──────────────┐
                    │ get_current_ │  │ get_current_ │
                    │ user()       │  │ active_      │
                    │              │  │ superuser()  │
                    └──────┬───────┘  └──────┬───────┘
                           │                 │
                           ▼                 ▼
                    ┌──────────────┐  ┌──────────────┐
                    │ Проверка     │  │ Проверка     │
                    │ токена       │  │ is_superuser │
                    │              │  │ == True      │
                    └──────────────┘  └──────────────┘
```

---

## 📧 Поток отправки email

```
Эндпоинт (например, password-recovery)
  │
  │ utils.generate_password_reset_token()
  │   │
  │   └─→ jwt.encode({sub: email, exp: ...}, SECRET_KEY)
  │
  │ utils.generate_reset_password_email()
  │   │
  │   ├─→ utils.render_email_template()
  │   │   │
  │   │   └─→ Jinja2 рендеринг HTML из шаблона
  │   │
  │   └─→ EmailData(html_content, subject)
  │
  │ utils.send_email()
  │   │
  │   ├─→ emails.Message() → Создание сообщения
  │   │
  │   └─→ message.send() → Отправка через SMTP
  │       │
  │       └─→ SMTP сервер (Gmail, SendGrid и т.д.)
```

---

## 🔄 Миграции базы данных

```
Разработчик изменяет models.py
  │
  │ (добавляет поле, меняет тип и т.д.)
  ▼
alembic revision --autogenerate -m "описание"
  │
  ├─→ Alembic сравнивает модели с текущей БД
  │
  └─→ Создает файл миграции в alembic/versions/
      │
      └─→ Python файл с SQL командами
          │
          ▼
alembic upgrade head
  │
  ├─→ Применяет миграцию к БД
  │
  └─→ Выполняет SQL команды (ALTER TABLE, CREATE TABLE и т.д.)
```

---

## 🧪 Тестирование

```
Тест (pytest)
  │
  ├─→ conftest.py → Настройка тестовой БД
  │
  ├─→ Создание тестовых данных
  │
  ├─→ Вызов эндпоинта через TestClient
  │
  ├─→ Проверка ответа
  │
  └─→ Очистка (rollback транзакции)
```

---

## 🚀 Деплой (упрощенная схема)

```
GitHub Repository
  │
  │ (push кода)
  ▼
GitHub Actions (CI/CD)
  │
  ├─→ Запуск тестов
  │
  ├─→ Сборка Docker образов
  │
  └─→ Деплой на сервер
      │
      ├─→ docker compose up -d
      │
      ├─→ prestart контейнер → Миграции БД
      │
      └─→ backend контейнер → Запуск FastAPI
```

---

## 📝 Резюме архитектуры

**Слои (от клиента к БД):**

1. **API Layer** (`api/routes/`) - Эндпоинты, валидация запросов
2. **Dependency Layer** (`api/deps.py`) - Авторизация, сессии БД
3. **Business Logic Layer** (`crud.py`) - Бизнес-логика
4. **Data Layer** (`models.py`, `core/db.py`) - Модели, подключение к БД
5. **Database** (PostgreSQL) - Хранение данных

**Принципы:**
- ✅ Разделение ответственности (каждый слой делает свое)
- ✅ Dependency Injection (автоматическое внедрение зависимостей)
- ✅ Type Safety (типизация через Pydantic)
- ✅ Security First (хеширование паролей, JWT токены)

---

**Теперь вы видите полную картину! 🎯**

