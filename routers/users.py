from fastapi import APIRouter, Request, Form, Depends, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os
import shutil
import uuid

from database.config import get_db
from database.models import User
from database.utils import get_user_from_token



ALLOWED_EXTENSIONS = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 2 * 1024 * 1024 # 2 МБ

router = APIRouter(prefix="/profile", tags=["profile"])
templates = Jinja2Templates(directory="templates")


async def get_current_user(request: Request, db: Session = Depends(get_db)):
    email = getattr(request.state, "user_email", None)

    if not email:
        token = request.cookies.get("access_token")
        if not token:
            return None
        from database.utils import get_user_from_token
        email = get_user_from_token(token)

    if not email:
        return None

    user = db.query(User).filter(User.email == email).first()

    if user:
        # 1. Если юзер забанен — моментально превращаем его в "Гостя"
        if user.is_banned:
            return None

        # 2. Если почта не подтверждена
        if not user.is_active:
            return None

    return user



@router.get("/", response_class=HTMLResponse)
async def profile_page(request: Request, user: User = Depends(get_current_user)):
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    return templates.TemplateResponse("profile.html", {"request": request, "user": user})



@router.post("/update")
async def update_profile(
    request: Request,
    username: str = Form(None),
    user_tag: str = Form(None),
    bio: str = Form(None),
    avatar: UploadFile = File(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)

    # Проверка уникальности тега
    if user_tag and user_tag != user.user_tag:
        if db.query(User).filter(User.user_tag == user_tag).first():
            return templates.TemplateResponse("profile.html", {
                "request": request, "user": user, "error": "Этот тег уже занят"
            })
        user.user_tag = user_tag

    if not user_tag.startswith("#"):
        user_tag = f"#{user_tag}"
    user_tag = user_tag.strip().replace(" ", "")

    # Обработка аватарки
    if avatar and avatar.filename:
        # 1. Проверка размера (опционально, но желательно)
        content = await avatar.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Файл слишком большой (макс. 2МБ)")
        await avatar.seek(0)  # Сбрасываем указатель после чтения

        # 2. Проверка MIME-типа
        if avatar.content_type not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Разрешены только изображения (jpg, png, webp)")

        # 3. Генерация безопасного имени
        ext = avatar.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{ext}"
        file_path = f"static/avatars/{unique_filename}"

        os.makedirs("static/avatars", exist_ok=True)
        file_path = f"static/avatars/{unique_filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(avatar.file, buffer)

        user.avatar_url = f"/{file_path}"

    # Валидация никнейма
    if len(username) < 2 or len(username) > 32:
        raise HTTPException(status_code=400, detail="Никнейм должен быть от 2 до 32 символов")

    # Валидация тега
    if len(user_tag) > 15:  # Например, #tag12345
        raise HTTPException(status_code=400, detail="Тег слишком длинный")

    # Валидация описания (Bio)
    # Валидация описания (Bio)
    if bio:
        bio = bio.replace('\r\n', '\n')  # Приводим переносы строк к одному символу
        if len(bio) > 200:
            raise HTTPException(status_code=400, detail="Описание не может превышать 200 символов")

    if username: user.username = username
    if bio: user.bio = bio

    db.commit()
    return RedirectResponse(url="/profile", status_code=303)

@router.get("/{user_id}", response_class=HTMLResponse)
async def public_profile(
        request: Request,
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return templates.TemplateResponse("public_profile.html", {
        "request": request,
        "target_user": target_user,
        "user": current_user
    })