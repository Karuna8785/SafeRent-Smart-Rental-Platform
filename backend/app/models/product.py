from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    title = Column(String(180), nullable=False, index=True)
    description = Column(Text, nullable=False)
    daily_price = Column(Float, nullable=False)
    weekly_price = Column(Float, nullable=False)
    security_deposit = Column(Float, default=0.0, nullable=False)
    location = Column(String(120), nullable=False, index=True)
    condition_note = Column(String(120), default="Good", nullable=False)
    image_url = Column(String(500), nullable=True)
    gallery_urls = Column(Text, nullable=True)
    is_available = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    owner = relationship("User", back_populates="products")
    category = relationship("Category", back_populates="products")
    availability_slots = relationship("Availability", back_populates="product", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="product", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="product", cascade="all, delete-orphan")
