# 🚀 Быстрая шпаргалка по FastAPI проекту

## 📋 Основные концепции

### 1. Dependency Injection (Внедрение зависимостей)

FastAPI использует систему зависимостей для:
- Получения сессии БД
- Авторизации пользователя
- Проверки прав доступа

**Пример:**
```python
def my_endpoint(
    session: SessionDep,           # Автоматически создается сессия БД
    current_user: CurrentUser       # Автоматически загружается пользователь
):
    # session и current_user уже готовы к использованию
    pass
```

---

### 2. Типы схем (Pydantic Models)

| Схема | Назначение | Пример |
|-------|-----------|--------|
| `*Base` | Базовые поля (переиспользование) | `UserBase` |
| `*Create` | Данные для создания | `UserCreate` (с password) |
| `*Update` | Данные для обновления | `UserUpdate` (все поля опциональны) |
| `*` (table=True) | Модель БД | `User` (с id, hashed_password) |
| `*Public` | Данные для API | `UserPublic` (без пароля) |

---

### 3. Типы эндпоинтов

| Метод | Назначение | Пример |
|-------|-----------|--------|
| `GET` | Получить данные | `GET /users/me` |
| `POST` | Создать ресурс | `POST /users/` |
| `PUT` | Полное обновление | `PUT /items/{id}` |
| `PATCH` | Частичное обновление | `PATCH /users/me` |
| `DELETE` | Удалить ресурс | `DELETE /items/{id}` |

---

### 4. Уровни доступа

```python
# Публичный (без авторизации)
@router.post("/signup")
def signup(...):
    ...

# Требует авторизации
@router.get("/me")
def get_me(current_user: CurrentUser):
    ...

# Только суперпользователь
@router.get("/users/")
def get_users(
    current_user: CurrentUser = Depends(get_current_active_superuser)
):
    ...
```

---

## 🔄 Типичные паттерны кода

### Создание ресурса
```python
@router.post("/", response_model=ItemPublic)
def create_item(
    *, session: SessionDep, current_user: CurrentUser, item_in: ItemCreate
) -> Any:
    # 1. Создаем объект из входных данных
    item = Item.model_validate(item_in, update={"owner_id": current_user.id})
    
    # 2. Добавляем в сессию
    session.add(item)
    
    # 3. Сохраняем в БД
    session.commit()
    
    # 4. Обновляем объект (получаем id и т.д.)
    session.refresh(item)
    
    # 5. Возвращаем
    return item
```

### Получение списка с пагинацией
```python
@router.get("/", response_model=ItemsPublic)
def read_items(
    session: SessionDep, skip: int = 0, limit: int = 100
) -> Any:
    # 1. Подсчет общего количества
    count_statement = select(func.count()).select_from(Item)
    count = session.exec(count_statement).one()
    
    # 2. Получение данных с пагинацией
    statement = select(Item).offset(skip).limit(limit)
    items = session.exec(statement).all()
    
    # 3. Возврат с метаданными
    return ItemsPublic(data=items, count=count)
```

### Обновление ресурса
```python
@router.put("/{id}", response_model=ItemPublic)
def update_item(
    *,
    session: SessionDep,
    id: uuid.UUID,
    item_in: ItemUpdate,
) -> Any:
    # 1. Получаем объект из БД
    item = session.get(Item, id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # 2. Обновляем только переданные поля
    update_dict = item_in.model_dump(exclude_unset=True)
    item.sqlmodel_update(update_dict)
    
    # 3. Сохраняем
    session.add(item)
    session.commit()
    session.refresh(item)
    
    return item
```

### Удаление ресурса
```python
@router.delete("/{id}")
def delete_item(
    session: SessionDep, id: uuid.UUID
) -> Message:
    item = session.get(Item, id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    session.delete(item)
    session.commit()
    
    return Message(message="Item deleted successfully")
```

---

## 🔐 Авторизация - пошагово

### Шаг 1: Получение токена
```http
POST /api/v1/login/access-token
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=secret123
```

**Ответ:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Шаг 2: Использование токена
```http
GET /api/v1/users/me
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

**Ответ:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "is_active": true,
  "is_superuser": false,
  "full_name": "John Doe"
}
```

---

## 📊 Структура JWT токена

JWT токен содержит:
```json
{
  "sub": "user-uuid-here",  // ID пользователя
  "exp": 1234567890          // Время истечения
}
```

Токен подписывается `SECRET_KEY` из конфигурации.

---

## 🗄️ Работа с БД через SQLModel

### SELECT (выборка)
```python
# Получить один объект
user = session.get(User, user_id)

# Получить по условию
statement = select(User).where(User.email == email)
user = session.exec(statement).first()

# Получить все
statement = select(User)
users = session.exec(statement).all()
```

### INSERT (вставка)
```python
user = User(email="test@example.com", hashed_password="...")
session.add(user)
session.commit()
session.refresh(user)  # Получить сгенерированный ID
```

### UPDATE (обновление)
```python
user = session.get(User, user_id)
user.email = "new@example.com"
session.add(user)
session.commit()
```

### DELETE (удаление)
```python
user = session.get(User, user_id)
session.delete(user)
session.commit()
```

---

## 🧪 Тестирование через Swagger UI

1. Запустите проект: `docker compose up -d`
2. Откройте: http://localhost:8000/docs
3. Нажмите "Authorize" (замочек)
4. Введите токен (полученный через `/login/access-token`)
5. Тестируйте эндпоинты прямо в браузере!

---

## ⚡ Быстрые команды

```bash
# Запуск
docker compose up -d

# Остановка
docker compose down

# Логи
docker compose logs -f backend

# Вход в контейнер
docker compose exec backend bash

# Миграции
docker compose exec backend bash
alembic revision --autogenerate -m "описание"
alembic upgrade head

# Тесты
docker compose exec backend bash scripts/tests-start.sh
```

---

## 🎯 Чеклист для нового функционала

- [ ] Добавлена модель в `models.py`
- [ ] Создана миграция и применена
- [ ] Добавлены CRUD функции в `crud.py`
- [ ] Создан роутер в `api/routes/`
- [ ] Роутер подключен в `api/main.py`
- [ ] Протестировано через `/docs`
- [ ] Добавлены тесты (опционально)

---

## 🔍 Отладка

### Проблема: "User not found"
- Проверьте, что токен валидный
- Проверьте, что пользователь существует в БД
- Проверьте, что `user_id` в токене правильный

### Проблема: "Could not validate credentials"
- Токен истек (проверьте `ACCESS_TOKEN_EXPIRE_MINUTES`)
- Токен неверный
- `SECRET_KEY` изменился

### Проблема: "Inactive user"
- Пользователь существует, но `is_active=False`
- Нужно активировать через админку или БД

### Проблема: "Not enough privileges"
- Пользователь не суперпользователь (`is_superuser=False`)
- Нужны права суперпользователя для этого эндпоинта

---

## 📝 Полезные ссылки

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/v1/utils/health-check/

---

**Готово к работе! 🎉**

