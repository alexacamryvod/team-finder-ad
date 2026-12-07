# TeamFinder

TeamFinder — веб-приложение на Django для публикации pet-проектов и поиска участников команды.

## Требования

- Python 3.12
- Docker Desktop с Docker Compose

## Первый запуск

### 1. Склонируйте репозиторий и перейдите в папку проекта

```bash
git clone https://github.com/alexacamryvod/team-finder-ad.git
cd team-finder-ad
```

### 2. Создайте виртуальное окружение и установите зависимости

macOS / Linux:

```bash
python3.12 -m venv venv
source venv/bin/activate
python3 -m pip install -r requirements.txt
```

Windows:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Настройте переменные окружения

Скопируйте пример файла и откройте `.env`:

```bash
cp .env_example .env
```

Установите `POSTGRES_HOST=localhost` и `POSTGRES_PORT=5432`. Замените `DJANGO_SECRET_KEY` на собственный секретный ключ. Для локального запуска оставьте `DJANGO_DEBUG=True`.

Не публикуйте `.env`: в нём находятся секретный ключ и пароль базы данных.

### 4. Запустите PostgreSQL

Убедитесь, что Docker Desktop запущен, затем выполните:

```bash
docker compose up -d db
docker compose ps
```

Контейнер `teamfinder_db` должен быть в состоянии `Up`. Данные PostgreSQL сохраняются в Docker volume `postgres_data` и не удаляются при обычной остановке контейнера.

### 5. Примените миграции и создайте демо-данные

```bash
python3 manage.py migrate
python3 manage.py seed_demo
```

Команда `seed_demo` создаёт три локальные учётные записи и по одному проекту для каждой. Повторный запуск не создаёт дубликаты.

При необходимости создайте учётную запись администратора:

```bash
python3 manage.py createsuperuser
```

### 6. Запустите сайт

```bash
python3 manage.py runserver
```

Откройте [TeamFinder](http://127.0.0.1:8000/).

## Демо-аккаунты

| Email | Пароль |
| --- | --- |
| `demo.alex@example.test` | `TeamFinderDemo2026!` |
| `demo.maria@example.test` | `TeamFinderDemo2026!` |
| `demo.ivan@example.test` | `TeamFinderDemo2026!` |

Эти аккаунты предназначены только для локальной проверки. Не используйте их на публичном сервере.

## Основные страницы и сценарии проверки

- Регистрация: `/users/register/`
- Вход: `/users/login/`
- Список проектов: `/projects/list/`
- Список пользователей: `/users/list/`
- Избранные проекты: `/projects/favorites/`
- Создание проекта: `/projects/create-project/`
- Смена пароля: `/users/change-password/`
- Панель администратора: `/admin/`

Для проверки создайте проект, добавьте его в избранное, присоединитесь к проекту под другой учётной записью, отредактируйте профиль и проверьте фильтры списка пользователей.
