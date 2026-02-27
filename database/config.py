from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Находим путь к папке Tribe (корень проекта)
# .parent.parent означает: из database/config.py подняться на 2 уровня вверх
BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / ".env"

# Загружаем конкретный файл
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    # Выведем путь, по которому мы искали файл, чтобы ты мог проверить
    raise ValueError(f"Критическая ошибка: DATABASE_URL не найдена! \nИскал файл .env по пути: {env_path}")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Зависимость для получения сессии БД в роутах
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()