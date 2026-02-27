from sqlalchemy import Column, Integer, String, Boolean, DateTime
from .config import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False)
    user_tag = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=False)
    registration_code = Column(String, nullable=True)
    registration_at = Column(DateTime, nullable=True)  # Время истечения (24ч)
    reset_password_code = Column(String, nullable=True)
    reset_password_at = Column(DateTime, nullable=True)  # Время истечения (30 мин)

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