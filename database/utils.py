from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv
from fastapi import UploadFile, HTTPException
import uuid
import os
import shutil

ALLOWED_EXTENSIONS = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 МБ

async def process_and_save_image(file: UploadFile, upload_dir: str) -> str:

    # Проверяет файл на безопасность (размер, тип) и сохраняет его на диск.
    # Возвращает путь к сохраненному файлу или вызывает HTTPException.

    if not file or not file.filename:
        return None

    # 1. Проверяем размер файла
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Файл слишком большой (макс. 2МБ)")
    await file.seek(0)  # Сбрасываем указатель файла обратно на начало

    # 2. Проверяем MIME-тип
    if file.content_type not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Разрешены только изображения (jpeg, png, webp)")

    # 3. Сохраняем файл с безопасным именем (uuid)
    ext = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{ext}"

    os.makedirs(upload_dir, exist_ok=True)
    file_path = f"{upload_dir}/{unique_filename}"

    with open(file_path, "wb") as buffer:
        buffer.write(content)  # Сразу пишем прочитанные в память данные, либо используем shutil

    return f"/{file_path}"

load_dotenv()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
REFRESH_TOKEN_EXPIRE_DAYS = 7
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_user_from_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub") # Возвращает email
    except:
        return None

def create_tokens(subject: str):
    access_expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode(
        {"sub": subject, "exp": access_expire, "type": "access"},
        SECRET_KEY, algorithm=ALGORITHM
    )

    refresh_expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = jwt.encode(
        {"sub": subject, "exp": refresh_expire, "type": "refresh"},
        SECRET_KEY, algorithm=ALGORITHM
    )
    return access_token, refresh_token, refresh_expire


def delete_file_from_disk(file_url: str):

    # Физически удаляет файл с жесткого диска
    # file_url: путь в формате '/static/avatars/filename.jpg'
    if not file_url:
        return

    relative_path = file_url.lstrip('/')

    if os.path.exists(relative_path):
        try:
            os.remove(relative_path)
            print(f"Файл {relative_path} успешно удален с диска.")
        except Exception as e:
            print(f"Ошибка при удалении файла {relative_path}: {e}")