from fastapi import APIRouter, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.config import get_db
from database.models import User, Forum, Post, UserRole
from routers.users import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")

# Зависимость для проверки прав админа
async def admin_required(current_user: User = Depends(get_current_user)):
    if not current_user or current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для вождей племени.")
    return current_user

@router.get("/", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required)
):
    # Собираем статистику для дашборда
    stats = {
        "users_count": db.query(User).count(),
        "forums_count": db.query(Forum).count(),
        "posts_count": db.query(Post).count(),
    }
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "admin": admin,
        "stats": stats
    })

@router.get("/forums", response_class=HTMLResponse)
async def manage_forums(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required)
):
    forums = db.query(Forum).all()
    return templates.TemplateResponse("admin/forums.html", {
        "request": request,
        "forums": forums
    })

@router.post("/forums/create")
async def admin_create_forum(
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required)
):
    new_forum = Forum(title=title, description=description, category=category)
    db.add(new_forum)
    db.commit()
    return RedirectResponse(url="/admin/forums", status_code=303)