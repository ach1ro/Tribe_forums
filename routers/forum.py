import traceback
from urllib import request
import os
import shutil
import uuid

from fastapi import APIRouter, Request, Form, Depends, HTTPException, Query, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
import json

# Импорты из вашего проекта
from database.config import get_db
from database.models import User, Forum, Post, forum_followers, UserRole, Topic, Comment
# Импортируем зависимость получения текущего пользователя из вашего users.py
from .users import get_current_user

router = APIRouter(prefix="/forum", tags=["forum"])
templates = Jinja2Templates(directory="templates")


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

@router.post("/posts/{post_id}/delete")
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

    forum_id = post.topic.forum_id
    topic_id = post.topic_id

    db.delete(post)
    db.commit()

    return RedirectResponse(url=f"/forum/{forum_id}?topic_id={topic_id}", status_code=303)


@router.post("/create")
async def create_forum_user(
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    avatar: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    title = title[:50]
    description = description[:255]
    category = category[:30]

    if db.query(Forum).filter(Forum.title == title).first():
        raise HTTPException(status_code=400, detail="Форум с таким названием уже существует")

    avatar_url = None
    if avatar and avatar.filename:
        ext = avatar.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{ext}"
        os.makedirs("static/forums", exist_ok=True)
        file_path = f"static/forums/{unique_filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(avatar.file, buffer)
        avatar_url = f"/{file_path}"

    new_forum = Forum(
        title=title,
        description=description,
        category=category,
        creator_id=current_user.id,
        avatar_url=avatar_url
    )
    db.add(new_forum)
    db.commit()
    db.refresh(new_forum)

    current_user.followed_forums.append(new_forum)
    db.commit()

    return RedirectResponse(url=f"/forum/{new_forum.id}", status_code=303)

@router.post("/{forum_id}/edit")
async def edit_forum(
    forum_id: int,
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    avatar: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Форум не найден")

    if not (current_user.role in [UserRole.ADMIN, UserRole.MODERATOR] or current_user.id == forum.creator_id):
        raise HTTPException(status_code=403, detail="Нет прав на редактирование")

    title = title[:50]
    description = description[:255]
    category = category[:30]

    if title != forum.title and db.query(Forum).filter(Forum.title == title).first():
        raise HTTPException(status_code=400, detail="Форум с таким названием уже существует")

    forum.title = title
    forum.description = description
    forum.category = category

    if avatar and avatar.filename:
        ext = avatar.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{ext}"
        os.makedirs("static/forums", exist_ok=True)
        file_path = f"static/forums/{unique_filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(avatar.file, buffer)
        forum.avatar_url = f"/{file_path}"

    db.commit()
    return RedirectResponse(url=f"/forum/{forum.id}", status_code=303)

@router.get("/{forum_id}", response_class=HTMLResponse)
async def get_forum_page(
        request: Request,
        forum_id: int,
        topic_id: Optional[int] = Query(None),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        forum = db.query(Forum).filter(Forum.id == forum_id).first()
        if not forum:
            raise HTTPException(status_code=404, detail="Племя не найдено")

        is_following = False
        if current_user:
            is_following = db.query(forum_followers).filter(
                forum_followers.c.user_id == current_user.id,
                forum_followers.c.forum_id == forum_id
            ).first() is not None

        # Получаем все темы форума
        topics = db.query(Topic).filter(Topic.forum_id == forum_id).all()

        active_topic = None
        if topics:
            if topic_id:
                active_topic = next((t for t in topics if t.id == topic_id), topics[0])
            else:
                active_topic = topics[0]

        posts = []
        if active_topic:
            posts = db.query(Post).filter(Post.topic_id == active_topic.id).order_by(Post.created_at.desc()).all()

        can_create_topic = False
        if current_user:
            can_create_topic = (
                    current_user.role in [UserRole.ADMIN, UserRole.MODERATOR] or
                    current_user.id == forum.creator_id
            )

        return templates.TemplateResponse("forum_detail.html", {
            "request": request,
            "forum": forum,
            "topics": topics,
            "active_topic": active_topic,
            "posts": posts,
            "user": current_user,
            "is_following": is_following,
            "can_create_topic": can_create_topic
        })

    except Exception as e:
        error_trace = traceback.format_exc()
        html_content = f"""
        <html>
            <body style="background-color: #222; color: #fff; padding: 20px; font-family: sans-serif;">
                <h2 style="color: #ff4444;">Критическая ошибка сервера!</h2>
                <pre style="background: #111; padding: 20px; border: 1px solid #ff4444; border-radius: 10px; overflow-x: auto;">{error_trace}</pre>
            </body>
        </html>
        """
        return {"status": "ok", "forum_title": forum.title, "topics_count": len(topics)}

@router.post("/{forum_id}/topics/create")
async def create_topic(
    forum_id: int,
    title: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходимо войти в аккаунт")

    forum = db.query(Forum).filter(Forum.id == forum_id).first()
    if not forum:
        raise HTTPException(status_code=404, detail="Форум не найден")

    # Проверка прав: Создатель, Админ или Модератор
    if not (current_user.role in [UserRole.ADMIN, UserRole.MODERATOR] or current_user.id == forum.creator_id):
        raise HTTPException(status_code=403, detail="У вас нет прав на создание тем в этом форуме")

    new_topic = Topic(forum_id=forum_id, title=title)
    db.add(new_topic)
    db.commit()
    db.refresh(new_topic)

    return RedirectResponse(url=f"/forum/{forum_id}?topic_id={new_topic.id}", status_code=303)

@router.post("/{forum_id}/topics/{topic_id}/posts/create")
async def create_post(
        forum_id: int,
        topic_id: int,
        title: str = Form(...),
        content: str = Form(...),
        image: UploadFile = File(None),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходимо войти в аккаунт")

    if len(title) > 100:
        title = title[:100]
    if len(content) > 4000:
        content = content[:4000]

    is_following = db.query(forum_followers).filter(
        forum_followers.c.user_id == current_user.id,
        forum_followers.c.forum_id == forum_id
    ).first()

    if not is_following:
        raise HTTPException(status_code=403, detail="Только участники племени могут создавать посты.")

    media_links = []
    if image and image.filename:
        ext = image.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{ext}"
        os.makedirs("static/posts", exist_ok=True)
        file_path = f"static/posts/{unique_filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        media_links.append(f"/{file_path}")

    new_post = Post(
        topic_id=topic_id, # Теперь привязываем к теме!
        author_id=current_user.id,
        title=title,
        content=content,
        media_links=media_links
    )

    db.add(new_post)
    db.commit()

    return RedirectResponse(url=f"/forum/{forum_id}?topic_id={topic_id}", status_code=303)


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
        raise HTTPException(status_code=404, detail="Форум не найден")

    # 3. Проверка, не подписан ли уже (чтобы не дублировать)
    if forum not in current_user.followed_forums:
        current_user.followed_forums.append(forum)
        db.commit()
        return {"status": "success", "message": "Вы вступили в форум"}

    return {"status": "info", "message": "Вы уже состоите в этом форуме"}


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
        raise HTTPException(status_code=404, detail="Форум не найден")

    # 4. Удаление из списка подписок
    if forum in current_user.followed_forums:
        current_user.followed_forums.remove(forum)
        db.commit()
        return {"status": "success", "message": "Вы покинули форум"}

    return {"status": "error", "message": "Вы не состоите в этом форуме"}


# --- УДАЛЕНИЕ ТЕМЫ ---
@router.post("/topics/{topic_id}/delete")
async def delete_topic(
        topic_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Тема не найдена")

    forum = topic.forum

    # Проверка прав: Создатель форума, Админ или Модератор
    if not (current_user.id == forum.creator_id or current_user.role in [UserRole.ADMIN, UserRole.MODERATOR]):
        raise HTTPException(status_code=403, detail="Нет прав на удаление темы")

    db.delete(topic)
    db.commit()

    return RedirectResponse(url=f"/forum/{forum.id}", status_code=303)


# --- СТРАНИЦА ПОСТА С КОММЕНТАРИЯМИ ---
@router.get("/post/{post_id}", response_class=HTMLResponse)
async def get_post_page(
        request: Request,
        post_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    return templates.TemplateResponse("post_detail.html", {
        "request": request,
        "post": post,
        "user": current_user,
        "forum": post.topic.forum
    })


# --- СОЗДАНИЕ КОММЕНТАРИЯ ---
@router.post("/posts/{post_id}/comments/create")
async def create_comment(
        post_id: int,
        content: str = Form(...),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    content = content.replace('\r\n', '\n')
    # ДОБАВЛЕНО: Ограничение длины комментария на сервере
    if len(content) > 4000:
        content = content[:4000]  # Обрезаем до 4000 символов (или можешь выкидывать ошибку)

    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    new_comment = Comment(
        post_id=post_id,
        author_id=current_user.id,
        content=content
    )
    db.add(new_comment)
    db.commit()

    return RedirectResponse(url=f"/forum/post/{post_id}", status_code=303)

# --- УДАЛЕНИЕ КОММЕНТАРИЯ ---
@router.post("/comments/{comment_id}/delete")
async def delete_comment(
        comment_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    # Проверка прав: Автор комментария, Админ или Модератор
    if not (current_user.id == comment.author_id or current_user.role in [UserRole.ADMIN, UserRole.MODERATOR]):
        raise HTTPException(status_code=403, detail="Нет прав на удаление")

    post_id = comment.post_id
    db.delete(comment)
    db.commit()

    return RedirectResponse(url=f"/forum/post/{post_id}", status_code=303)