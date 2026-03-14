from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from database.config import engine, get_db
from database.models import Base, User, Forum
from database.utils import get_user_from_token, SECRET_KEY, ALGORITHM
from routers import auth, users, forum
from fastapi import Request
from fastapi.responses import RedirectResponse
from jose import jwt, JWTError
from routers.users import get_current_user
from routers import admin
import traceback
from fastapi.responses import PlainTextResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(auth.router) # Подключаем маршруты авторизации
app.include_router(users.router)
app.include_router(forum.router)
app.include_router(admin.router)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    forums = db.query(Forum).all()
    # Всё! FastAPI сам проверит куки, найдет юзера в базе и положит в переменную user
    return templates.TemplateResponse("index.html", {"request": request, "user": user, "forums": forums})


# main.py

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    path = request.url.path

    # 1. Расширенный список публичных путей (чтобы не было зацикливания)
    PUBLIC_PATHS = [
        "/static",
        "/auth",
        "/docs",
        "/openapi.json",
        "/favicon.ico"
    ]

    if any(path.startswith(p) for p in PUBLIC_PATHS) or path == "/":
        return await call_next(request)

    access_token = request.cookies.get("access_token")
    refresh_token = request.cookies.get("refresh_token")

    if not access_token:
        return RedirectResponse(url="/auth/login")

    try:
        # Декодируем один раз здесь
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        # СОХРАНЯЕМ данные в state, чтобы Dependency (get_current_user) их просто забрал
        request.state.user_email = payload.get("sub")

        return await call_next(request)

    except JWTError:
        # Если access истек, пытаемся обновить (ваша текущая логика)
        if refresh_token:
            return RedirectResponse(url=f"/auth/refresh?redirect={path}")
        return RedirectResponse(url="/auth/login")


@app.middleware("http")
async def catch_all_exceptions_middleware(request: Request, call_next):
    try:
        # Пытаемся обработать запрос как обычно
        return await call_next(request)
    except Exception as e:
        # ЕСЛИ ГДЕ-ТО ПРОИЗОШЛА ОШИБКА - ПЕЧАТАЕМ ЕЁ В КОНСОЛЬ
        print("\n" + "🚨" * 20)
        print(f"🔥 ПРОИЗОШЛА ОШИБКА ПРИ ЗАПРОСЕ: {request.url}")
        print("🚨" * 20)

        traceback.print_exc()  # Выведет весь путь ошибки (Traceback) в консоль PyCharm

        print("🚨" * 20 + "\n")

        # Возвращаем простой текст в браузер, чтобы было понятно, что перехватчик сработал
        return PlainTextResponse(f"Критическая ошибка сервера: {str(e)}", status_code=500)