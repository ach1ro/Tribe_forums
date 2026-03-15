from datetime import datetime, timedelta

from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import re
import random
from fastapi.responses import JSONResponse

from database.config import get_db
from database.email_service import send_verification_email
from database.models import User, RefreshToken
from database.utils import hash_password, verify_password, create_access_token, create_tokens, get_user_from_token
import os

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

        new_user = User(
            username=username,
            user_tag=user_tag,
            email=email,
            hashed_password=hash_password(password),
            is_active=False  # Пока не подтвердит почту
        )

        # 5. Подготовка данных
        hashed_pw = hash_password(password)
        code = str(random.randint(100000, 999999))
        new_user.registration_code = code
        # Устанавливаем срок 24 часа
        new_user.registration_at = datetime.utcnow() + timedelta(hours=24)
        db.commit()

        # 6. Отправка письма
        email_sent = send_verification_email(email, code)
        if not email_sent:
            return templates.TemplateResponse("register.html", {
                "request": request, "error": "Не удалось отправить письмо. Проверьте email.",
                "email": email, "username": username, "user_tag": user_tag
            })

        user_tag = user_tag.strip().replace(" ", "")

        # Перед сохранением в БД:
        if not user_tag.startswith("#"):
            user_tag = f"#{user_tag}"

        if len(user_tag) < 4:
            return templates.TemplateResponse("profile.html", {
                "request": request,
                "error": "Тег должен содержать минимум 3 символа после #"
            })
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

    if user.is_banned:
        response = templates.TemplateResponse("login.html", {"request": request,
                                                             "error": "Ваш аккаунт заблокирован за нарушение правил."})
        # Принудительно зачищаем куки, если они вдруг остались
        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")
        return response

    # 2. Проверка активации (подтверждения почты) и бана
    if not user.is_active:
        if user.registration_code:
            # Если есть код регистрации — просим подтвердить почту
            return templates.TemplateResponse("verify.html", {"request": request, "email": email, "error": "Подтвердите почту"})
        else:
             # Если кода нет, но аккаунт неактивен — это бан
            return templates.TemplateResponse("login.html",{"request": request, "error": "Ваш аккаунт заблокирован за нарушение правил."})


    access_token, refresh_token, refresh_expire = create_tokens(user.email)
    # Сохраняем refresh_token в базу
    new_refresh = RefreshToken(
        token=refresh_token,
        user_id=user.id,
        expires_at=refresh_expire
    )
    db.add(new_refresh)
    db.commit()

    # Кладем оба токена в HttpOnly куки (это безопаснее всего)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True)
    return response

@router.get("/refresh")
async def refresh_session(request: Request, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        return RedirectResponse(url="/auth/login")

    # Проверка в БД
    db_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not db_token or db_token.expires_at < datetime.utcnow():
        return RedirectResponse(url="/auth/login")

    # Генерируем новый access_token
    from database.utils import create_tokens # импорт внутри, чтобы избежать циклов
    user = db.query(User).filter(User.id == db_token.user_id).first()
    new_access, _, _ = create_tokens(user.email)

    # Редиректим обратно, откуда пришли, или на главную
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=new_access, httponly=True)
    return response




@router.post("/verify")
async def verify_code(
        request: Request,
        email: str = Form(...),
        code: str = Form(...),
        db: Session = Depends(get_db)
):
    # 1. Поиск пользователя по email и коду
    user = db.query(User).filter(User.email == email, User.registration_code == code).first()

    if not user:
        return templates.TemplateResponse("verify.html", {"request": request, "email": email, "error": "Неверный код"})

    # 2. Активация аккаунта
    user.is_active = True
    user.registration_code = None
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
        email: str = Form(None),
        db: Session = Depends(get_db)
):
    if not email or email.strip() == "":
        return JSONResponse(
            status_code=400,
            content={"error": "Введите Email перед отправкой кода"}
        )

    user = db.query(User).filter(User.email == email).first()

    if not user:
        return templates.TemplateResponse("verify.html",
                                          {"request": request, "email": email, "error": "Пользователь не найден"})

    # Генерируем новый код
    new_code = str(random.randint(100000, 999999))
    user.registration_code = new_code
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




# --- ВОССТАНОВЛЕНИЕ ПАРОЛЯ ---




@router.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return templates.TemplateResponse("forgot_password.html", {"request": request})

# routers/auth.py

@router.post("/reset-password")
async def reset_password(
    request: Request,
    email: str = Form(...),
    code: str = Form(...),
    new_password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        return templates.TemplateResponse("forgot_password.html", {
            "request": request, "error": "Пользователь не найден"
        })

    # 1. Проверяем, существует ли код вообще
    if not user.reset_password_code or user.reset_password_code != code:
        return templates.TemplateResponse("forgot_password.html", {
            "request": request, "email": email, "error": "Неверный код восстановления"
        })

    # 2. ПРОВЕРКА СРОКА ДЕЙСТВИЯ (Главное исправление)
    if datetime.utcnow() > user.reset_password_at:
        return templates.TemplateResponse("forgot_password.html", {
            "request": request, "email": email,
            "error": "Срок действия кода истек (30 мин). Запросите новый код."
        })

    # 3. Если всё ок, меняем пароль и ОБНУЛЯЕМ код, чтобы его нельзя было юзать второй раз
    user.hashed_password = hash_password(new_password)
    user.reset_password_code = None
    user.reset_password_at = None
    db.commit()

    return RedirectResponse(url="/auth/login?msg=password_updated", status_code=303)