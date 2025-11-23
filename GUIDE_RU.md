# 📚 Подробное руководство по FastAPI шаблону проекта

## 🎯 Общая структура проекта

Это **full-stack** приложение, состоящее из:
- **Backend**: FastAPI (Python) с PostgreSQL
- **Frontend**: React + TypeScript (не рассматриваем в этом руководстве)
- **База данных**: PostgreSQL
- **Контейнеризация**: Docker Compose

---

## 📁 Структура Backend (что нужно знать)

### 🔷 Основные директории:

```
backend/
├── app/                    # Основной код приложения
│   ├── api/               # API эндпоинты (роуты)
│   ├── core/              # Ядро приложения (конфиг, БД, безопасность)
│   ├── alembic/           # Миграции базы данных
│   ├── models.py          # Модели данных (SQLModel)
│   ├── crud.py            # CRUD операции
│   ├── utils.py           # Утилиты (email, токены)
│   └── main.py            # Точка входа приложения
├── tests/                 # Тесты
└── pyproject.toml         # Зависимости проекта
```

---

## 🔑 Ключевые файлы и их назначение

### 1. `backend/app/main.py` - Точка входа приложения

**Что делает:**
- Создает экземпляр FastAPI приложения
- Настраивает CORS (разрешает запросы с фронтенда)
- Подключает все роутеры API
- Настраивает Sentry для мониторинга ошибок (опционально)

**Что менять:**
- Обычно **НЕ ТРОГАЕМ**, если не нужно добавить глобальные middleware или изменить базовые настройки

---

### 2. `backend/app/core/config.py` - Конфигурация приложения

**Что делает:**
- Хранит все настройки приложения (из переменных окружения `.env`)
- Настройки базы данных, JWT токенов, email, CORS и т.д.

**Важные переменные:**
- `SECRET_KEY` - секретный ключ для JWT токенов
- `ACCESS_TOKEN_EXPIRE_MINUTES` - время жизни токена (по умолчанию 8 дней)
- `FIRST_SUPERUSER` - email первого администратора
- `FIRST_SUPERUSER_PASSWORD` - пароль первого администратора
- `POSTGRES_*` - настройки базы данных
- `SMTP_*` - настройки для отправки email

**Что менять:**
- **НЕ МЕНЯЕМ** напрямую, настройки берутся из `.env` файла
- Если нужно добавить новую настройку - добавляем поле в класс `Settings`

---

### 3. `backend/app/core/security.py` - Безопасность и авторизация

**Что делает:**
- `create_access_token()` - создает JWT токен для пользователя
- `verify_password()` - проверяет пароль
- `get_password_hash()` - хеширует пароль (bcrypt)

**Что менять:**
- Обычно **НЕ МЕНЯЕМ**, это стандартные функции безопасности

---

### 4. `backend/app/core/db.py` - Подключение к базе данных

**Что делает:**
- Создает подключение к PostgreSQL через SQLModel
- Функция `init_db()` - создает первого суперпользователя при первом запуске

**Что менять:**
- Обычно **НЕ МЕНЯЕМ**

---

### 5. `backend/app/models.py` - Модели данных (ВАЖНО!)

**Что делает:**
- Определяет структуру данных (таблицы в БД и схемы для API)
- Использует **SQLModel** (комбинация Pydantic + SQLAlchemy)

**Основные модели:**

#### User (Пользователь):
- `UserBase` - базовые поля (email, is_active, is_superuser, full_name)
- `UserCreate` - данные для создания пользователя (включая password)
- `UserRegister` - данные для регистрации (публичный эндпоинт)
- `UserUpdate` - данные для обновления (админом)
- `UserUpdateMe` - данные для обновления своего профиля
- `User` - модель таблицы в БД (с `id`, `hashed_password`)
- `UserPublic` - данные, возвращаемые через API (без пароля)

#### Item (Элемент/Запись):
- `ItemBase` - базовые поля (title, description)
- `ItemCreate` - данные для создания
- `ItemUpdate` - данные для обновления
- `Item` - модель таблицы в БД (с `id`, `owner_id`)
- `ItemPublic` - данные, возвращаемые через API

**Что менять:**
- ✅ **ЭТО ОСНОВНОЙ ФАЙЛ ДЛЯ ИЗМЕНЕНИЙ!**
- Добавляйте новые модели здесь
- Изменяйте существующие модели
- После изменений нужно создать миграцию (см. раздел про миграции)

---

### 6. `backend/app/crud.py` - CRUD операции (ВАЖНО!)

**Что делает:**
- Содержит функции для работы с базой данных
- Разделяет бизнес-логику от API роутов

**Основные функции:**
- `create_user()` - создание пользователя
- `update_user()` - обновление пользователя
- `get_user_by_email()` - получение пользователя по email
- `authenticate()` - проверка email/пароля
- `create_item()` - создание элемента

**Что менять:**
- ✅ **ДОБАВЛЯЙТЕ СЮДА** функции для работы с вашими моделями
- Например: `get_item_by_id()`, `update_item()`, `delete_item()` и т.д.

---

### 7. `backend/app/api/deps.py` - Зависимости (Dependency Injection)

**Что делает:**
- `get_db()` - создает сессию базы данных для каждого запроса
- `get_current_user()` - получает текущего пользователя из JWT токена
- `get_current_active_superuser()` - проверяет, что пользователь - суперпользователь

**Как работает авторизация:**
1. Клиент отправляет запрос с заголовком `Authorization: Bearer <token>`
2. FastAPI автоматически извлекает токен через `OAuth2PasswordBearer`
3. `get_current_user()` декодирует JWT токен и получает `user_id`
4. Загружает пользователя из БД
5. Проверяет, что пользователь активен
6. Возвращает объект `User`

**Что менять:**
- Обычно **НЕ МЕНЯЕМ**, но можно добавить свои зависимости
- Например: `get_current_moderator()` для модераторов

---

### 8. `backend/app/api/main.py` - Роутер API

**Что делает:**
- Объединяет все роутеры в один
- Подключает роутеры: login, users, items, utils
- Роутер `private` доступен только в режиме разработки

**Что менять:**
- ✅ **ДОБАВЛЯЙТЕ СЮДА** новые роутеры, если создаете новые модули

---

### 9. `backend/app/api/routes/` - Эндпоинты API

#### `login.py` - Авторизация и восстановление пароля

**Эндпоинты:**

1. **POST `/api/v1/login/access-token`** - Вход в систему
   - Принимает: `username` (email) и `password` (OAuth2 форма)
   - Возвращает: JWT токен
   - Логика: проверяет email/пароль, создает токен

2. **POST `/api/v1/login/test-token`** - Проверка токена
   - Требует: авторизацию (токен)
   - Возвращает: данные текущего пользователя

3. **POST `/api/v1/password-recovery/{email}`** - Восстановление пароля
   - Отправляет email с токеном для сброса пароля
   - Генерирует JWT токен с email пользователя

4. **POST `/api/v1/reset-password/`** - Сброс пароля
   - Принимает: токен и новый пароль
   - Проверяет токен, обновляет пароль

#### `users.py` - Управление пользователями

**Эндпоинты:**

1. **GET `/api/v1/users/`** - Список всех пользователей
   - Требует: права суперпользователя
   - Параметры: `skip`, `limit` (пагинация)

2. **POST `/api/v1/users/`** - Создание пользователя (админом)
   - Требует: права суперпользователя
   - Отправляет email с данными для входа

3. **GET `/api/v1/users/me`** - Получить свой профиль
   - Требует: авторизацию

4. **PATCH `/api/v1/users/me`** - Обновить свой профиль
   - Требует: авторизацию
   - Можно изменить: email, full_name

5. **PATCH `/api/v1/users/me/password`** - Изменить свой пароль
   - Требует: авторизацию
   - Нужен текущий пароль для подтверждения

6. **DELETE `/api/v1/users/me`** - Удалить свой аккаунт
   - Требует: авторизацию
   - Суперпользователи не могут удалить себя

7. **POST `/api/v1/users/signup`** - Регистрация (публичный)
   - Не требует авторизации
   - Создает обычного пользователя (не суперпользователя)

8. **GET `/api/v1/users/{user_id}`** - Получить пользователя по ID
   - Обычные пользователи могут получить только себя
   - Суперпользователи могут получить любого

9. **PATCH `/api/v1/users/{user_id}`** - Обновить пользователя (админом)
   - Требует: права суперпользователя

10. **DELETE `/api/v1/users/{user_id}`** - Удалить пользователя (админом)
    - Требует: права суперпользователя

#### `items.py` - Управление элементами

**Эндпоинты:**

1. **GET `/api/v1/items/`** - Список элементов
   - Требует: авторизацию
   - Обычные пользователи видят только свои элементы
   - Суперпользователи видят все элементы
   - Параметры: `skip`, `limit` (пагинация)

2. **GET `/api/v1/items/{id}`** - Получить элемент по ID
   - Требует: авторизацию
   - Обычные пользователи могут получить только свои элементы

3. **POST `/api/v1/items/`** - Создать элемент
   - Требует: авторизацию
   - Автоматически привязывается к текущему пользователю

4. **PUT `/api/v1/items/{id}`** - Обновить элемент
   - Требует: авторизацию
   - Обычные пользователи могут обновить только свои элементы

5. **DELETE `/api/v1/items/{id}`** - Удалить элемент
   - Требует: авторизацию
   - Обычные пользователи могут удалить только свои элементы

#### `utils.py` - Утилиты

1. **POST `/api/v1/utils/test-email/`** - Отправить тестовый email
   - Требует: права суперпользователя

2. **GET `/api/v1/utils/health-check/`** - Проверка здоровья API
   - Публичный эндпоинт (без авторизации)

#### `private.py` - Приватные эндпоинты (только для разработки)

- Доступен только если `ENVIRONMENT=local`
- Используется для тестирования

**Что менять:**
- ✅ **ЭТО ОСНОВНОЕ МЕСТО ДЛЯ ДОБАВЛЕНИЯ НОВЫХ ЭНДПОИНТОВ**
- Создавайте новые файлы роутов здесь
- Или добавляйте эндпоинты в существующие файлы

---

### 10. `backend/app/utils.py` - Утилиты

**Что делает:**
- `send_email()` - отправка email через SMTP
- `generate_password_reset_token()` - создание токена для сброса пароля
- `verify_password_reset_token()` - проверка токена
- `generate_reset_password_email()` - генерация HTML письма
- `generate_new_account_email()` - генерация письма о новом аккаунте
- `generate_test_email()` - генерация тестового письма

**Что менять:**
- Добавляйте свои утилиты здесь
- Или создавайте новые файлы с утилитами

---

### 11. `backend/app/initial_data.py` - Начальные данные

**Что делает:**
- Создает первого суперпользователя при первом запуске
- Запускается автоматически через `backend_pre_start.py`

**Что менять:**
- Можно добавить создание других начальных данных
- Например: категории, настройки по умолчанию и т.д.

---

## 🔐 Как работает авторизация (пошагово)

### 1. Регистрация / Создание пользователя

```
Пользователь → POST /api/v1/users/signup
              {email, password, full_name}
              ↓
         crud.create_user()
              ↓
    Пароль хешируется (bcrypt)
              ↓
    Сохраняется в БД
              ↓
    Возвращается UserPublic (без пароля)
```

### 2. Вход в систему

```
Пользователь → POST /api/v1/login/access-token
              {username: email, password}
              ↓
         crud.authenticate()
              ↓
    Проверка email и пароля
              ↓
    security.create_access_token(user.id)
              ↓
    Создается JWT токен с user_id
              ↓
    Возвращается {access_token, token_type: "bearer"}
```

### 3. Использование токена

```
Клиент → GET /api/v1/users/me
         Headers: Authorization: Bearer <token>
              ↓
    deps.get_current_user()
              ↓
    Декодирование JWT токена
              ↓
    Извлечение user_id из токена
              ↓
    Загрузка пользователя из БД
              ↓
    Проверка is_active
              ↓
    Возврат объекта User
```

### 4. Проверка прав суперпользователя

```
Клиент → GET /api/v1/users/
         Headers: Authorization: Bearer <token>
              ↓
    deps.get_current_user() (автоматически)
              ↓
    deps.get_current_active_superuser()
              ↓
    Проверка current_user.is_superuser
              ↓
    Если False → 403 Forbidden
    Если True → выполнение эндпоинта
```

---

## 📊 Схемы данных (Pydantic Models)

### Зачем нужны разные схемы?

1. **UserBase** - базовые поля (переиспользуется)
2. **UserCreate** - для создания (включает password)
3. **User** - модель БД (включает hashed_password, id)
4. **UserPublic** - для API ответов (без пароля)

Это позволяет:
- ✅ Валидацию данных на входе
- ✅ Безопасность (не возвращаем пароли)
- ✅ Гибкость (разные схемы для разных операций)

---

## 🗄️ Работа с базой данных

### SQLModel (ORM)

SQLModel - это комбинация:
- **Pydantic** - для валидации данных
- **SQLAlchemy** - для работы с БД

**Пример модели:**
```python
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(foreign_key="user.id")
    owner: User | None = Relationship(back_populates="items")
```

- `table=True` - создает таблицу в БД
- `Relationship` - связь между таблицами
- `back_populates` - обратная связь

---

## 🔄 Миграции базы данных (Alembic)

### Что такое миграции?

Миграции - это версионирование структуры БД. Когда вы меняете модели, нужно создать миграцию.

### Как работать с миграциями:

1. **Изменили модель** в `models.py`
2. **Создайте миграцию:**
   ```bash
   docker compose exec backend bash
   alembic revision --autogenerate -m "Описание изменений"
   ```
3. **Примените миграцию:**
   ```bash
   alembic upgrade head
   ```

### Файлы миграций:
- Находятся в `backend/app/alembic/versions/`
- **НЕ УДАЛЯЙТЕ** существующие миграции
- Каждая миграция - это Python файл с изменениями

---

## 📝 Что нужно менять при создании своего проекта

### ✅ ОБЯЗАТЕЛЬНО МЕНЯТЬ:

1. **`backend/app/models.py`**
   - Удалите модель `Item` (если не нужна)
   - Добавьте свои модели
   - Измените модель `User` (если нужно)

2. **`backend/app/crud.py`**
   - Удалите функции для `Item` (если не нужны)
   - Добавьте функции для ваших моделей

3. **`backend/app/api/routes/`**
   - Удалите `items.py` (если не нужен)
   - Создайте новые роутеры для ваших моделей
   - Измените существующие роутеры

4. **`.env` файл**
   - Измените `SECRET_KEY` (сгенерируйте новый!)
   - Измените `FIRST_SUPERUSER_PASSWORD`
   - Измените `POSTGRES_PASSWORD`
   - Настройте `PROJECT_NAME`

5. **`backend/app/api/main.py`**
   - Удалите импорт `items` (если не нужен)
   - Добавьте импорты ваших роутеров

### ⚠️ МЕНЯТЬ С ОСТОРОЖНОСТЬЮ:

1. **`backend/app/core/config.py`**
   - Добавляйте новые настройки, если нужно
   - Не удаляйте существующие (могут сломаться)

2. **`backend/app/core/security.py`**
   - Обычно не меняем
   - Только если нужна кастомная логика

3. **`backend/app/api/deps.py`**
   - Добавляйте свои зависимости
   - Не удаляйте существующие

### ❌ НЕ МЕНЯТЬ (если не уверены):

1. **`backend/app/main.py`** - базовая настройка FastAPI
2. **`backend/app/core/db.py`** - подключение к БД
3. **`backend/app/backend_pre_start.py`** - инициализация
4. **Структуру миграций Alembic**

---

## 🚀 Типичный workflow разработки

### 1. Добавление новой функциональности:

```
1. Измените/добавьте модель в models.py
   ↓
2. Создайте миграцию: alembic revision --autogenerate -m "..."
   ↓
3. Примените миграцию: alembic upgrade head
   ↓
4. Добавьте CRUD функции в crud.py
   ↓
5. Создайте роутер в api/routes/
   ↓
6. Подключите роутер в api/main.py
   ↓
7. Протестируйте через /docs (Swagger UI)
```

### 2. Пример: Добавление модели "Post"

**Шаг 1: Модель в `models.py`**
```python
class PostBase(SQLModel):
    title: str = Field(max_length=255)
    content: str

class Post(PostBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    author_id: uuid.UUID = Field(foreign_key="user.id")
    author: User | None = Relationship()

class PostPublic(PostBase):
    id: uuid.UUID
    author_id: uuid.UUID
```

**Шаг 2: CRUD в `crud.py`**
```python
def create_post(*, session: Session, post_in: PostCreate, author_id: uuid.UUID) -> Post:
    db_post = Post.model_validate(post_in, update={"author_id": author_id})
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    return db_post
```

**Шаг 3: Роутер в `api/routes/posts.py`**
```python
router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/", response_model=PostPublic)
def create_post(
    *, session: SessionDep, current_user: CurrentUser, post_in: PostCreate
) -> Any:
    post = crud.create_post(session=session, post_in=post_in, author_id=current_user.id)
    return post
```

**Шаг 4: Подключить в `api/main.py`**
```python
from app.api.routes import posts
api_router.include_router(posts.router)
```

---

## 🔍 Полезные команды

### Запуск проекта:
```bash
docker compose up -d
```

### Просмотр логов:
```bash
docker compose logs -f backend
```

### Вход в контейнер:
```bash
docker compose exec backend bash
```

### Запуск тестов:
```bash
docker compose exec backend bash scripts/tests-start.sh
```

### Создание миграции:
```bash
docker compose exec backend bash
alembic revision --autogenerate -m "Описание"
alembic upgrade head
```

### Генерация секретного ключа:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## 📚 Дополнительные ресурсы

- **FastAPI документация**: https://fastapi.tiangolo.com
- **SQLModel документация**: https://sqlmodel.tiangolo.com
- **Pydantic документация**: https://docs.pydantic.dev
- **Alembic документация**: https://alembic.sqlalchemy.org

---

## ❓ Часто задаваемые вопросы

### Q: Как добавить новое поле в модель User?
A: 
1. Добавьте поле в `UserBase` или `User`
2. Создайте миграцию: `alembic revision --autogenerate -m "Add field to User"`
3. Примените: `alembic upgrade head`

### Q: Как создать эндпоинт только для суперпользователей?
A: Добавьте зависимость:
```python
@router.get("/admin-only")
def admin_endpoint(
    current_user: CurrentUser = Depends(get_current_active_superuser)
):
    ...
```

### Q: Как изменить время жизни токена?
A: В `.env` файле измените `ACCESS_TOKEN_EXPIRE_MINUTES` (в минутах)

### Q: Как отключить отправку email?
A: В `.env` не указывайте `SMTP_HOST` и `EMAILS_FROM_EMAIL`, или оставьте пустыми

### Q: Где хранятся пароли?
A: Пароли хранятся в БД в хешированном виде (bcrypt) в поле `hashed_password`. Никогда не возвращаются через API.

---

## 🎓 Резюме для начинающих

**Основные файлы для работы:**
1. `models.py` - определяете структуру данных
2. `crud.py` - пишете функции для работы с БД
3. `api/routes/` - создаете эндпоинты API
4. `.env` - настраиваете проект

**Типичный цикл:**
1. Модель → 2. Миграция → 3. CRUD → 4. Роутер → 5. Тестирование

**Безопасность:**
- Все пароли хешируются
- JWT токены для авторизации
- Проверка прав доступа через зависимости

**Готово! Теперь вы понимаете структуру проекта! 🚀**

