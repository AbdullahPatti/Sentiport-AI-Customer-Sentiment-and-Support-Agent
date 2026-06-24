from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=True)
    hashed_password = Column(String, nullable=False)
    auth_token_hash = Column(String, unique=True, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    complaints = relationship('Complaints', back_populates='user', cascade='all, delete-orphan')


class Complaints(Base):
    __tablename__ = 'complaints'

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(255), nullable=False)
    complaint_text = Column(Text, nullable=False)
    complaint_type = Column(String)
    sentiment = Column(String)
    urgency_score = Column(Float)
    status = Column(String, default='new')
    draft_response = Column(Text)
    driver_id = Column(String, nullable=True)
    route_id = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship('User', back_populates='complaints')
