from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from requests import Session
from starlette.staticfiles import StaticFiles
from database.config import engine, get_db
from database.models import Base, User
from database.utils import get_user_from_token
from routers import auth, users

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(auth.router) # Подключаем маршруты авторизации
app.include_router(users.router)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    user_obj = None  # Создаем переменную для объекта пользователя

    if token:
        email = get_user_from_token(token)
        if email:
            db_user = db.query(User).filter(User.email == email).first()
            if db_user:
                user_obj = db_user  # Сохраняем весь объект пользователя

    # Передаем user_obj вместо display_name
    return templates.TemplateResponse("index.html", {"request": request, "user": user_obj})