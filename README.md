# 👻 Tribe - Forum & Community Platform

Tribe — это платформа для создания сообществ, форумов и обсуждений. Проект разработан на стеке FastAPI + PostgreSQL.

## Технологии
- **Backend:** Python 3.11, FastAPI, SQLAlchemy
- **Database:** PostgreSQL 17
- **Frontend:** HTML, TailwindCSS, Jinja2
- **Auth:** JWT, Hashing (bcrypt), подтверждение по Email (SMTP)
- **Инфраструктура:** Docker, Docker Compose

## Как запустить локально (в 1 клик через Docker)

1. Клонируйте репозиторий:
\`\`\`bash
git clone https://github.com/ach1ro/tribe.git
cd tribe
\`\`\`
2. Создайте файл `.env` в корне проекта по примеру файла `.env.example`.
3. Запустите Docker Compose:
\`\`\`bash
docker-compose up -d --build
\`\`\`
4. Приложение будет доступно по адресу `http://localhost:8000`