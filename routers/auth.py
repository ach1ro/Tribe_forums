from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import re
import random
from database.config import get_db
from database.email_service import send_verification_email
from database.models import User
from database.utils import hash_password, verify_password, create_access_token
import os


# Находим путь к папке templates относительно корня
base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
templates = Jinja2Templates(directory=os.path.join(base_path, "templates"))

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="templates")


def validate_password(password: str):
    if len(password) < 8:
        return "Пароль слишком короткий (минимум 8 символов)"
    if not re.search(r"[A-Z]", password):
        return "Пароль должен содержать хотя бы одну заглавную букву"
    if not re.search(r"[0-9]", password):
        return "Пароль должен содержать хотя бы одну цифру"
    return None






# --- GET СТРАНИЦЫ ---






@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})






# --- POST ОБРАБОТКА ---




@router.post("/register")
async def register_user(
        request: Request,
        username: str = Form(...),
        user_tag: str = Form(...),
        email: str = Form(...),
        password: str = Form(...),
        db: Session = Depends(get_db)
):
    try:
        # 1. Форматируем тег (чтобы всегда начинался с #)
        formatted_tag = user_tag if user_tag.startswith("#") else f"#{user_tag}"

        # 2. Валидация пароля
        error = validate_password(password)
        if error:
            return templates.TemplateResponse("register.html", {
                "request": request, "error": error, "email": email, "username": username, "user_tag": user_tag
            })

        # 3. Проверка уникальности Email
        if db.query(User).filter(User.email == email).first():
            return templates.TemplateResponse("register.html", {
                "request": request, "error": "Пользователь с такой почтой уже есть",
                "email": email, "username": username, "user_tag": user_tag
            })

        # 4. Проверка уникальности Тега
        if db.query(User).filter(User.user_tag == formatted_tag).first():
            return templates.TemplateResponse("register.html", {
                "request": request, "error": "Этот тег уже занят",
                "email": email, "username": username, "user_tag": user_tag
            })

        # 5. Подготовка данных
        hashed_pw = hash_password(password)
        code = str(random.randint(100000, 999999))

        # 6. Отправка письма
        email_sent = send_verification_email(email, code)
        if not email_sent:
            return templates.TemplateResponse("register.html", {
                "request": request, "error": "Не удалось отправить письмо. Проверьте email.",
                "email": email, "username": username, "user_tag": user_tag
            })

        # 7. Сохранение пользователя с новыми полями
        new_user = User(
            username=username,
            user_tag=formatted_tag,
            email=email,
            hashed_password=hashed_pw,
            verification_code=code,
            is_active=False
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        print(f"Код подтверждения для {email}: {code}")
        return templates.TemplateResponse("verify.html", {"request": request, "email": email})

    except Exception as e:
        print(f"ПРОИЗОШЛА ОШИБКА: {e}")
        return HTMLResponse(content=f"Ошибка сервера: {e}", status_code=500)


@router.post("/login")
async def login_user(
        request: Request,
        email: str = Form(...),
        password: str = Form(...),
        db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()

    # 1. Проверка существования и пароля
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Неверная почта или пароль"})

    # 2. Проверка активации (подтверждения почты)
    if not user.is_active:
        return templates.TemplateResponse("verify.html",
                                          {"request": request, "email": email, "error": "Подтвердите почту"})

    # 3. Создание токена доступа (JWT)
    token = create_access_token(data={"sub": user.email})

    # 4. Перенаправление на главную с установкой куки
    response = RedirectResponse(url="/", status_code=303)

    # Устанавливаем куку: httponly=True защищает от кражи токена скриптами
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=2592000  # Срок жизни куки (например, 30 дней в секундах)
    )

    return response


@router.post("/verify")
async def verify_code(
        request: Request,
        email: str = Form(...),
        code: str = Form(...),
        db: Session = Depends(get_db)
):
    # 1. Поиск пользователя по email и коду
    user = db.query(User).filter(User.email == email, User.verification_code == code).first()

    if not user:
        return templates.TemplateResponse("verify.html", {"request": request, "email": email, "error": "Неверный код"})

    # 2. Активация аккаунта
    user.is_active = True
    user.verification_code = None
    db.commit()

    # 3. Автоматическая авторизация: создание токена
    token = create_access_token(data={"sub": user.email})

    # 4. Перенаправление на главную страницу с установкой куки
    response = RedirectResponse(url="/", status_code=303)

    # Устанавливаем куку (httponly=True для безопасности)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=2592000  # Токен будет валиден 30 дней
    )

    return response


@router.post("/resend")
async def resend_code(
        request: Request,
        email: str = Form(...),
        db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        return templates.TemplateResponse("verify.html",
                                          {"request": request, "email": email, "error": "Пользователь не найден"})

    # Генерируем новый код
    new_code = str(random.randint(100000, 999999))
    user.verification_code = new_code
    db.commit()

    # Отправка письма
    send_verification_email(email, new_code)

    return templates.TemplateResponse("verify.html", {
        "request": request,
        "email": email,
        "msg": "Новый код отправлен на вашу почту!"
    })

@router.get("/check-tag")
async def check_tag(tag: str, db: Session = Depends(get_db)):
    # Проверяем, начинается ли с #, если нет — добавляем для поиска
    formatted_tag = tag if tag.startswith("#") else f"#{tag}"
    user = db.query(User).filter(User.user_tag == formatted_tag).first()
    return {"available": user is None}

@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response