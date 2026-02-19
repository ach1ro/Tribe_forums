from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Замени 'user', 'password' и 'dbname' на свои данные из PgAdmin 4
DATABASE_URL = "postgresql://postgres:0978QWER@localhost:5432/tribe_db"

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