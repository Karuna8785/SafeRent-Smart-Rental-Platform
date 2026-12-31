from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    phone = Column(String(30), nullable=True)
    location = Column(String(120), nullable=True)
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(500), nullable=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    verification_status = Column(String(30), default="unverified", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    role = relationship("Role", back_populates="users")
    products = relationship("Product", back_populates="owner", cascade="all, delete-orphan")
    borrower_bookings = relationship(
        "Booking", foreign_keys="Booking.borrower_id", back_populates="borrower"
    )
    owner_bookings = relationship(
        "Booking", foreign_keys="Booking.owner_id", back_populates="owner"
    )
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
