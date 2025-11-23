# 🚀 Руководство по развертыванию проекта на сервере

## 📋 Содержание

1. [Подготовка сервера](#подготовка-сервера)
2. [Настройка DNS](#настройка-dns)
3. [Установка Traefik (обратный прокси)](#установка-traefik)
4. [Подготовка проекта](#подготовка-проекта)
5. [Настройка переменных окружения](#настройка-переменных-окружения)
6. [Развертывание проекта](#развертывание-проекта)
7. [Проверка работы](#проверка-работы)
8. [Автоматический деплой (опционально)](#автоматический-деплой)

---

## 🖥️ Подготовка сервера

### Требования к серверу:

- **ОС**: Ubuntu 20.04+ или Debian 11+ (рекомендуется)
- **RAM**: минимум 2GB (рекомендуется 4GB+)
- **CPU**: минимум 2 ядра
- **Диск**: минимум 20GB свободного места
- **Доступ**: SSH доступ с правами root или sudo

### 1. Подключитесь к серверу

```bash
ssh root@ваш-сервер-ip
# или
ssh пользователь@ваш-сервер-ip
```

### 2. Обновите систему

```bash
apt update && apt upgrade -y
```

### 3. Установите Docker

```bash
# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Добавьте текущего пользователя в группу docker
usermod -aG docker $USER

# Установите Docker Compose
apt install docker-compose-plugin -y

# Проверьте установку
docker --version
docker compose version
```

### 4. Установите Git (если нужно)

```bash
apt install git -y
```

---

## 🌐 Настройка DNS

### Что нужно сделать:

1. **Купите домен** (например, на Namecheap, GoDaddy, или у любого регистратора)

2. **Настройте DNS записи** в панели управления доменом:

   Добавьте A-записи, указывающие на IP вашего сервера:
   
   ```
   @                    A     ваш-ip-сервера
   *.ваш-домен.com      A     ваш-ip-сервера
   ```
   
   Например, если ваш домен `myproject.com` и IP сервера `123.45.67.89`:
   
   ```
   @                    A     123.45.67.89
   *.myproject.com      A     123.45.67.89
   ```

3. **Подождите распространения DNS** (обычно 5-60 минут)

4. **Проверьте DNS** (с вашего компьютера):
   
   ```bash
   nslookup api.myproject.com
   nslookup dashboard.myproject.com
   ```

---

## 🔧 Установка Traefik

Traefik - это обратный прокси, который будет обрабатывать HTTPS сертификаты и маршрутизацию.

### 1. Создайте директорию для Traefik

```bash
mkdir -p /root/code/traefik-public/
cd /root/code/traefik-public/
```

### 2. Скопируйте файл Traefik на сервер

**С вашего локального компьютера:**

```bash
# Если у вас есть файл docker-compose.traefik.yml
scp docker-compose.traefik.yml root@ваш-сервер:/root/code/traefik-public/

# Или используйте rsync
rsync -a docker-compose.traefik.yml root@ваш-сервер:/root/code/traefik-public/
```

**Или создайте файл прямо на сервере:**

```bash
nano /root/code/traefik-public/docker-compose.traefik.yml
```

Вставьте содержимое из `docker-compose.traefik.yml` вашего проекта.

### 3. Создайте Docker сеть

```bash
docker network create traefik-public
```

### 4. Настройте переменные окружения для Traefik

```bash
# Имя пользователя для базовой аутентификации Traefik
export USERNAME=admin

# Пароль для базовой аутентификации
export PASSWORD=ваш-надежный-пароль

# Создайте хешированный пароль
export HASHED_PASSWORD=$(openssl passwd -apr1 $PASSWORD)

# Проверьте хеш
echo $HASHED_PASSWORD

# Ваш домен
export DOMAIN=myproject.com

# Email для Let's Encrypt (для получения SSL сертификатов)
export EMAIL=admin@myproject.com
```

### 5. Запустите Traefik

```bash
cd /root/code/traefik-public/
docker compose -f docker-compose.traefik.yml up -d
```

### 6. Проверьте, что Traefik работает

```bash
docker compose -f docker-compose.traefik.yml ps
```

Должен быть запущен контейнер Traefik.

---

## 📦 Подготовка проекта

### Вариант 1: Клонирование из Git (рекомендуется)

```bash
# Создайте директорию для проекта
mkdir -p /root/code/my-project
cd /root/code/my-project

# Клонируйте репозиторий
git clone https://github.com/ваш-username/my-project.git .

# Или если репозиторий приватный
git clone git@github.com:ваш-username/my-project.git .
```

### Вариант 2: Загрузка через SCP

**С вашего локального компьютера:**

```bash
# Создайте архив проекта (исключая ненужные файлы)
tar --exclude='.git' \
    --exclude='node_modules' \
    --exclude='.venv' \
    --exclude='htmlcov' \
    -czf my-project.tar.gz my-project/

# Загрузите на сервер
scp my-project.tar.gz root@ваш-сервер:/root/code/

# На сервере распакуйте
ssh root@ваш-сервер
cd /root/code/
tar -xzf my-project.tar.gz
cd my-project
```

---

## ⚙️ Настройка переменных окружения

### 1. Создайте файл `.env` на сервере

```bash
cd /root/code/my-project
nano .env
```

### 2. Заполните переменные окружения

```bash
# ============================================
# ОСНОВНЫЕ НАСТРОЙКИ
# ============================================

# Окружение: production, staging, local
ENVIRONMENT=production

# Ваш домен
DOMAIN=myproject.com

# Имя проекта (отображается в API документации)
PROJECT_NAME=My Project

# Имя стека (используется в Docker Compose labels)
# Должно быть уникальным, без пробелов и точек
STACK_NAME=my-project

# ============================================
# БЕЗОПАСНОСТЬ
# ============================================

# Секретный ключ для JWT токенов
# СГЕНЕРИРУЙТЕ НОВЫЙ! Не используйте "changethis"!
SECRET_KEY=ваш-сгенерированный-секретный-ключ

# Пароль первого суперпользователя
# СГЕНЕРИРУЙТЕ НОВЫЙ! Не используйте "changethis"!
FIRST_SUPERUSER_PASSWORD=ваш-надежный-пароль

# Email первого суперпользователя
FIRST_SUPERUSER=admin@myproject.com

# ============================================
# БАЗА ДАННЫХ
# ============================================

POSTGRES_SERVER=db
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=ваш-надежный-пароль-для-бд
POSTGRES_DB=app

# ============================================
# CORS (разрешенные домены для API)
# ============================================

# Разделите запятыми, например:
# BACKEND_CORS_ORIGINS=https://dashboard.myproject.com,https://www.myproject.com
BACKEND_CORS_ORIGINS=https://dashboard.myproject.com

# ============================================
# EMAIL (SMTP)
# ============================================

# Настройки для отправки email
# Можно использовать Mailgun, SendGrid, Gmail и т.д.
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_TLS=true
SMTP_SSL=false
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=noreply@myproject.com
EMAILS_FROM_NAME=My Project

# ============================================
# FRONTEND
# ============================================

# URL фронтенда
FRONTEND_HOST=https://dashboard.myproject.com

# ============================================
# DOCKER IMAGES
# ============================================

# Имена образов Docker
DOCKER_IMAGE_BACKEND=backend
DOCKER_IMAGE_FRONTEND=frontend
TAG=latest

# ============================================
# МОНИТОРИНГ (опционально)
# ============================================

# Sentry DSN для отслеживания ошибок (опционально)
# SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
```

### 3. Сгенерируйте секретные ключи

**На вашем локальном компьютере или на сервере:**

```bash
# Генерация SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Генерация POSTGRES_PASSWORD
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Генерация FIRST_SUPERUSER_PASSWORD
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Скопируйте сгенерированные значения в файл `.env`.

### 4. Установите права доступа

```bash
chmod 600 .env  # Только владелец может читать/писать
```

---

## 🚀 Развертывание проекта

### 1. Перейдите в директорию проекта

```bash
cd /root/code/my-project
```

### 2. Убедитесь, что файл `.env` заполнен

```bash
cat .env | grep -v "^#" | grep -v "^$"
```

### 3. Запустите проект

```bash
# Используйте docker-compose.yml (БЕЗ override для production)
docker compose -f docker-compose.yml up -d --build
```

### 4. Проверьте статус контейнеров

```bash
docker compose ps
```

Все контейнеры должны быть в статусе "Up" или "Healthy".

### 5. Проверьте логи (если есть проблемы)

```bash
# Логи всех сервисов
docker compose logs

# Логи конкретного сервиса
docker compose logs backend
docker compose logs frontend
docker compose logs db
docker compose logs prestart
```

---

## ✅ Проверка работы

### 1. Проверьте доступность API

```bash
# С сервера
curl http://localhost:8000/api/v1/utils/health-check/

# Или через браузер откройте:
# https://api.myproject.com/api/v1/utils/health-check/
```

### 2. Проверьте API документацию

Откройте в браузере:
- **Swagger UI**: `https://api.myproject.com/docs`
- **ReDoc**: `https://api.myproject.com/redoc`

### 3. Проверьте фронтенд

Откройте в браузере:
- **Dashboard**: `https://dashboard.myproject.com`

### 4. Проверьте Traefik Dashboard

Откройте в браузере:
- **Traefik UI**: `https://traefik.myproject.com`

### 5. Проверьте базу данных (Adminer)

Откройте в браузере:
- **Adminer**: `https://adminer.myproject.com`

Войдите с данными из `.env`:
- **Система**: PostgreSQL
- **Сервер**: `db`
- **Пользователь**: `postgres` (или из POSTGRES_USER)
- **Пароль**: из POSTGRES_PASSWORD
- **База данных**: `app` (или из POSTGRES_DB)

---

## 🔄 Обновление проекта

### Когда нужно обновить проект:

1. **Код изменился** (новые функции, исправления)
2. **Новые миграции БД**
3. **Обновление зависимостей**

### Процесс обновления:

```bash
cd /root/code/my-project

# 1. Получите последние изменения из Git
git pull origin main  # или master, или ваша ветка

# 2. Пересоберите образы
docker compose -f docker-compose.yml build

# 3. Остановите старые контейнеры
docker compose -f docker-compose.yml down

# 4. Запустите новые контейнеры
docker compose -f docker-compose.yml up -d

# 5. Проверьте логи
docker compose logs -f
```

---

## 🔐 Безопасность

### Важные моменты:

1. ✅ **Измените все пароли** с "changethis" на надежные
2. ✅ **Используйте HTTPS** (Traefik автоматически настроит SSL)
3. ✅ **Ограничьте доступ к серверу** (настройте firewall)
4. ✅ **Регулярно обновляйте систему** и Docker
5. ✅ **Делайте бэкапы базы данных**

### Настройка Firewall (UFW)

```bash
# Установите UFW
apt install ufw -y

# Разрешите SSH
ufw allow 22/tcp

# Разрешите HTTP и HTTPS
ufw allow 80/tcp
ufw allow 443/tcp

# Включите firewall
ufw enable

# Проверьте статус
ufw status
```

### Бэкап базы данных

```bash
# Создайте скрипт для бэкапа
nano /root/backup-db.sh
```

Содержимое скрипта:

```bash
#!/bin/bash
BACKUP_DIR="/root/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

docker compose -f /root/code/my-project/docker-compose.yml exec -T db \
  pg_dump -U postgres app > $BACKUP_DIR/backup_$DATE.sql

# Удалите бэкапы старше 7 дней
find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
```

Сделайте скрипт исполняемым:

```bash
chmod +x /root/backup-db.sh
```

Добавьте в cron (ежедневный бэкап в 3:00):

```bash
crontab -e
```

Добавьте строку:

```
0 3 * * * /root/backup-db.sh
```

---

## 🤖 Автоматический деплой (GitHub Actions)

Для автоматического деплоя при каждом push в репозиторий:

### 1. Настройте GitHub Secrets

В вашем репозитории GitHub:
1. Перейдите в **Settings** → **Secrets and variables** → **Actions**
2. Добавьте следующие секреты:

   - `DOMAIN_PRODUCTION` - ваш домен
   - `STACK_NAME_PRODUCTION` - имя стека
   - `SECRET_KEY` - секретный ключ
   - `FIRST_SUPERUSER` - email админа
   - `FIRST_SUPERUSER_PASSWORD` - пароль админа
   - `POSTGRES_PASSWORD` - пароль БД
   - `EMAILS_FROM_EMAIL` - email для отправки
   - И другие переменные из `.env`

### 2. Установите GitHub Actions Runner на сервере

```bash
# Создайте пользователя для GitHub Actions
adduser github
usermod -aG docker github

# Переключитесь на пользователя github
su - github
cd ~

# Скачайте и установите runner
# Инструкции: https://docs.github.com/en/actions/hosting-your-own-runners
```

### 3. Настройте workflow

Workflow файлы уже есть в `.github/workflows/`. Они автоматически будут деплоить при:
- **Staging**: при push в ветку `master`
- **Production**: при создании release

---

## 🐛 Решение проблем

### Проблема: Контейнеры не запускаются

```bash
# Проверьте логи
docker compose logs

# Проверьте, что все переменные окружения установлены
docker compose config
```

### Проблема: Traefik не может получить SSL сертификат

1. Проверьте DNS записи:
   ```bash
   nslookup api.myproject.com
   ```

2. Проверьте, что порты 80 и 443 открыты:
   ```bash
   ufw status
   ```

3. Проверьте логи Traefik:
   ```bash
   docker compose -f /root/code/traefik-public/docker-compose.traefik.yml logs
   ```

### Проблема: База данных не подключается

```bash
# Проверьте, что контейнер БД запущен
docker compose ps db

# Проверьте логи БД
docker compose logs db

# Проверьте подключение
docker compose exec db psql -U postgres -d app -c "SELECT 1;"
```

### Проблема: Миграции не применяются

```bash
# Войдите в контейнер backend
docker compose exec backend bash

# Проверьте текущую версию миграций
alembic current

# Примените миграции вручную
alembic upgrade head
```

---

## 📊 Мониторинг

### Просмотр логов в реальном времени

```bash
# Все сервисы
docker compose logs -f

# Конкретный сервис
docker compose logs -f backend
```

### Проверка использования ресурсов

```bash
# Использование ресурсов контейнерами
docker stats

# Использование диска
df -h

# Использование памяти
free -h
```

---

## 📝 Чеклист перед деплоем

- [ ] Сервер подготовлен (Docker установлен)
- [ ] DNS записи настроены и работают
- [ ] Traefik установлен и запущен
- [ ] Файл `.env` заполнен со всеми переменными
- [ ] Все пароли изменены с "changethis"
- [ ] Секретные ключи сгенерированы
- [ ] Firewall настроен
- [ ] Проект загружен на сервер
- [ ] Контейнеры запущены и работают
- [ ] SSL сертификаты получены
- [ ] API доступен по HTTPS
- [ ] Фронтенд доступен по HTTPS
- [ ] Бэкапы настроены

---

## 🎉 Готово!

После выполнения всех шагов ваш проект будет доступен по адресам:

- **API**: `https://api.myproject.com`
- **Dashboard**: `https://dashboard.myproject.com`
- **API Docs**: `https://api.myproject.com/docs`
- **Adminer**: `https://adminer.myproject.com`
- **Traefik**: `https://traefik.myproject.com`

**Удачи с развертыванием! 🚀**

