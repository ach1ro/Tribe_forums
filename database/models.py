from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Table, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .config import Base

class UserRole(str, enum.Enum):
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"

forum_followers = Table(
    "forum_followers",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE")),
    Column("forum_id", Integer, ForeignKey("forums.id", ondelete="CASCADE"))
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False)
    user_tag = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=False)
    is_banned = Column(Boolean, default=False)
    registration_code = Column(String, nullable=True)
    registration_at = Column(DateTime, nullable=True)
    reset_password_code = Column(String, nullable=True)
    reset_password_at = Column(DateTime, nullable=True)
    role = Column(Enum(UserRole), default=UserRole.USER)

    followed_forums = relationship("Forum", secondary="forum_followers", back_populates="followers")
    avatar_url = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    expires_at = Column(DateTime, nullable=False)
    user = relationship("User", back_populates="refresh_tokens")

class Forum(Base):
    __tablename__ = "forums"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(50), unique=True, nullable=False)
    description = Column(String(255))
    avatar_url = Column(String, nullable=True)
    category = Column(String(30), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    topics = relationship("Topic", back_populates="forum", cascade="all, delete-orphan")
    followers = relationship("User", secondary=forum_followers, back_populates="followed_forums")
    creator = relationship("User", foreign_keys=[creator_id])

class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    forum_id = Column(Integer, ForeignKey("forums.id", ondelete="CASCADE"))
    title = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    forum = relationship("Forum", back_populates="topics")
    posts = relationship("Post", back_populates="topic", cascade="all, delete-orphan")

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"))
    author_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    media_links = Column(JSON, nullable=True, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)

    topic = relationship("Topic", back_populates="posts")
    author = relationship("User")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"))
    author_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("Post", back_populates="comments")
    author = relationship("User")