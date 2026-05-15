from fastapi import APIRouter, Request, Depends, HTTPException, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.config import get_db
from database.models import User, Forum, Post, UserRole
from database.utils import delete_file_from_disk
from routers.users import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")

# Зависимость для проверки прав админа
async def admin_required(current_user: User = Depends(get_current_user)):
    if not current_user or current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для вождей племени.")
    return current_user

# Зависимость для проверки прав модератора или админа
async def staff_required(current_user: User = Depends(get_current_user)):
    if not current_user or current_user.role not in [UserRole.ADMIN, UserRole.MODERATOR]:
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для модераторов и вождей.")
    return current_user


@router.get("/", response_class=HTMLResponse)
async def admin_dashboard(
        request: Request,
        db: Session = Depends(get_db),
        staff: User = Depends(staff_required)
):
    # Получаем все форумы и пользователей для единой панели
    forums = db.query(Forum).all()
    users = db.query(User).all()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": staff,
        "forums": forums,
        "users": users
    })


@router.post("/users/{user_id}/change-role")
async def change_user_role(
        user_id: int,
        role: str = Form(...),
        db: Session = Depends(get_db),
        admin: User = Depends(admin_required)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Нельзя изменить роль самому себе!")

    # Проверяем, что переданная роль существует в Enum
    try:
        new_role = UserRole(role)
    except ValueError:
        raise HTTPException(status_code=400, detail="Недопустимая роль")

    user.role = new_role
    db.commit()
    return {"status": "success", "new_role": user.role}

@router.get("/forums", response_class=HTMLResponse)
async def manage_forums(
    request: Request,
    db: Session = Depends(get_db),
    staff: User = Depends(staff_required)
):
    forums = db.query(Forum).all()
    return templates.TemplateResponse("admin/forums.html", {
        "request": request,
        "user": staff,
        "forums": forums
    })

@router.post("/forums/create")
async def admin_create_forum(
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db),
    staff: User = Depends(staff_required)
):
    new_forum = Forum(title=title, description=description, category=category, creator_id=staff.id)
    db.add(new_forum)
    db.commit()
    return RedirectResponse(url="/admin", status_code=303)


@router.delete("/forums/{forum_id}")
async def delete_forum(
        forum_id: int,
        db: Session = Depends(get_db),
        staff: User = Depends(staff_required)
):
    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Форум не найден")

    if forum and forum.avatar_url:
        delete_file_from_disk(forum.avatar_url)

    db.delete(forum)
    db.commit()
    return {"status": "success"}


@router.get("/users", response_class=HTMLResponse)
async def manage_users(
        request: Request,
        db: Session = Depends(get_db),
        staff: User = Depends(staff_required)
):
    users = db.query(User).all()
    return templates.TemplateResponse("admin/users.html", {
        "request": request,
        "users": users,
        "user": staff
    })


@router.post("/users/{user_id}/toggle-status")
async def toggle_user_status(
        user_id: int,
        db: Session = Depends(get_db),
        staff: User = Depends(staff_required)
):
    user = db.query(User).filter(User.id == user_id).first()
    if user.role == "admin":
        raise HTTPException(status_code=400, detail="Нельзя заблокировать вождя!")

    user.is_banned = not user.is_banned
    db.commit()
    return {"status": "success", "new_status": user.is_banned}