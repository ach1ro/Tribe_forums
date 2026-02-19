from fastapi import APIRouter, Request, Form, Depends, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os
import shutil

from database.config import get_db
from database.models import User
from database.utils import get_user_from_token

router = APIRouter(prefix="/profile", tags=["profile"])
templates = Jinja2Templates(directory="templates")

# Зависимость для защиты роутов: проверяет, залогинен ли юзер
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return None
    email = get_user_from_token(token)
    if not email:
        return None
    return db.query(User).filter(User.email == email).first()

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

    # Обработка аватарки
    if avatar and avatar.filename:
        os.makedirs("static/avatars", exist_ok=True)
        file_path = f"static/avatars/{user.id}_{avatar.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(avatar.file, buffer)
        user.avatar_url = f"/{file_path}"

    if username: user.username = username
    if bio: user.bio = bio

    db.commit()
    return RedirectResponse(url="/profile", status_code=303)