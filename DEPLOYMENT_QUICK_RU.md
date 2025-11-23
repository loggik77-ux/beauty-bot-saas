# ⚡ Быстрая шпаргалка по деплою

## 🚀 Минимальные шаги для деплоя

### 1. Подготовка сервера (5 минут)

```bash
# Подключитесь к серверу
ssh root@ваш-сервер-ip

# Установите Docker
curl -fsSL https://get.docker.com -o get-docker.sh && sh get-docker.sh
apt install docker-compose-plugin -y
```

### 2. Настройка DNS (5 минут)

В панели управления доменом добавьте:
```
@                    A    ваш-ip
*.ваш-домен.com     A    ваш-ip
```

### 3. Установка Traefik (10 минут)

```bash
# Создайте директорию
mkdir -p /root/code/traefik-public
cd /root/code/traefik-public

# Скопируйте docker-compose.traefik.yml на сервер
# (используйте scp с вашего компьютера)

# Создайте сеть
docker network create traefik-public

# Настройте переменные
export USERNAME=admin
export PASSWORD=ваш-пароль
export HASHED_PASSWORD=$(openssl passwd -apr1 $PASSWORD)
export DOMAIN=ваш-домен.com
export EMAIL=ваш-email@example.com

# Запустите
docker compose -f docker-compose.traefik.yml up -d
```

### 4. Загрузка проекта (5 минут)

```bash
# Вариант 1: Git
cd /root/code
git clone ваш-репозиторий my-project
cd my-project

# Вариант 2: SCP
# С вашего компьютера:
# scp -r my-project root@сервер:/root/code/
```

### 5. Настройка .env (10 минут)

```bash
cd /root/code/my-project
nano .env
```

**Минимальные обязательные переменные:**

```bash
ENVIRONMENT=production
DOMAIN=ваш-домен.com
PROJECT_NAME=My Project
STACK_NAME=my-project

# Сгенерируйте на вашем компьютере:
# python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=сгенерированный-ключ
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=надежный-пароль
POSTGRES_PASSWORD=надежный-пароль-бд

BACKEND_CORS_ORIGINS=https://dashboard.ваш-домен.com
FRONTEND_HOST=https://dashboard.ваш-домен.com

DOCKER_IMAGE_BACKEND=backend
DOCKER_IMAGE_FRONTEND=frontend
TAG=latest
```

### 6. Запуск проекта (5 минут)

```bash
cd /root/code/my-project
docker compose -f docker-compose.yml up -d --build
```

### 7. Проверка (2 минуты)

```bash
# Проверьте статус
docker compose ps

# Проверьте логи
docker compose logs backend

# Откройте в браузере:
# https://api.ваш-домен.com/docs
```

---

## 🔄 Обновление проекта

```bash
cd /root/code/my-project
git pull
docker compose -f docker-compose.yml build
docker compose -f docker-compose.yml down
docker compose -f docker-compose.yml up -d
```

---

## 🐛 Быстрое решение проблем

### Контейнеры не запускаются
```bash
docker compose logs
docker compose ps
```

### Traefik не работает
```bash
cd /root/code/traefik-public
docker compose -f docker-compose.traefik.yml logs
docker compose -f docker-compose.traefik.yml ps
```

### База данных не подключается
```bash
docker compose exec db psql -U postgres -d app -c "SELECT 1;"
```

### Миграции не применяются
```bash
docker compose exec backend alembic upgrade head
```

---

## 📋 Чеклист

- [ ] Docker установлен
- [ ] DNS настроен
- [ ] Traefik запущен
- [ ] .env заполнен
- [ ] Пароли изменены
- [ ] Проект загружен
- [ ] Контейнеры запущены
- [ ] HTTPS работает

---

**Подробная инструкция**: см. `DEPLOYMENT_RU.md`

