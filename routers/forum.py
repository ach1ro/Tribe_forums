from urllib import request

from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
import json

# Импорты из вашего проекта
from database.config import get_db
from database.models import User, Forum, Post, forum_followers, UserRole
# Импортируем зависимость получения текущего пользователя из вашего users.py
from .users import get_current_user

router = APIRouter(prefix="/forum", tags=["forum"])
templates = Jinja2Templates(directory="templates")


@router.post("/{forum_id}/posts/create")
async def create_post(
        forum_id: int,
        title: str = Form(...),
        content: str = Form(...),
        # Ожидаем массив ссылок (может прийти как строка JSON или несколько полей)
        media_links_raw: Optional[str] = Form(None, alias="media_links"),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # 1. Проверка авторизации
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходимо войти в аккаунт")

    # 2. Проверка существования форума
    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Форум не найден")

    # 3. Middleware-проверка: подписан ли пользователь на форум?
    is_following = db.query(forum_followers).filter(
        forum_followers.c.user_id == current_user.id,
        forum_followers.c.forum_id == forum_id
    ).first()

    if not is_following:
        raise HTTPException(
            status_code=403,
            detail="Только участники племени могут создавать посты. Сначала подпишитесь."
        )

    # 4. Обработка массива ссылок
    media_links = []
    if media_links_raw:
        try:
            media_links = json.loads(media_links_raw)
        except json.JSONDecodeError:
            media_links = [media_links_raw]  # Если пришла одна строка

    # 5. Создание поста
    new_post = Post(
        forum_id=forum_id,
        author_id=current_user.id,
        title=title,
        content=content,
        media_links=media_links
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return RedirectResponse(url=f"/forum/{forum_id}", status_code=303)

def check_moderator_rights(user: User, resource_author_id: int):
    """
    Разрешает удаление, если пользователь:
    1. Админ или Модератор (глобально)
    2. Автор контента
    """
    if user.role in [UserRole.ADMIN, UserRole.MODERATOR]:
        return True
    if user.id == resource_author_id:
        return True
    return False

@router.delete("/posts/{post_id}/delete")
async def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    # Проверка прав: Автор ИЛИ (Модератор/Админ)
    is_author = post.author_id == current_user.id
    is_staff = current_user.role in [UserRole.MODERATOR, UserRole.ADMIN]

    if not (is_author or is_staff):
        raise HTTPException(status_code=403, detail="Недостаточно прав для удаления")

    db.delete(post)
    db.commit()

    return {"status": "success", "message": "Пост удален"}

@router.get("/{forum_id}", response_class=HTMLResponse)
async def get_forum_page(
    request: Request,
    forum_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Племя не найдено")

    # Проверяем, подписан ли пользователь
    is_following = False
    if current_user:
        is_following = db.query(forum_followers).filter(
            forum_followers.c.user_id == current_user.id,
            forum_followers.c.forum_id == forum_id
        ).first() is not None

    posts = db.query(Post).filter(Post.forum_id == forum_id).order_by(Post.created_at.desc()).all()

    return templates.TemplateResponse("forum_detail.html", {
        "request": request,
        "forum": forum,
        "posts": posts,
        "user": current_user,
        "is_following": is_following
    })


@router.post("/{forum_id}/follow")
async def follow_forum(
        forum_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # 1. Проверка авторизации
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходимо войти в аккаунт")

    # 2. Поиск форума
    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Племя не найдено")

    # 3. Проверка, не подписан ли уже (чтобы не дублировать)
    if forum not in current_user.followed_forums:
        current_user.followed_forums.append(forum)
        db.commit()
        return {"status": "success", "message": "Вы вступили в племя"}

    return {"status": "info", "message": "Вы уже состоите в этом племени"}


@router.post("/{forum_id}/unfollow")
async def unfollow_forum(
        forum_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходимо войти в аккаунт")

    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Племя не найдено")

    # 4. Удаление из списка подписок
    if forum in current_user.followed_forums:
        current_user.followed_forums.remove(forum)
        db.commit()
        return {"status": "success", "message": "Вы покинули племя"}

    return {"status": "error", "message": "Вы не состоите в этом племени"}