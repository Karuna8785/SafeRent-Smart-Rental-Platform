from datetime import datetime, timezone
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    borrower_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    pricing_tier = Column(String(20), default="daily", nullable=False)
    total_amount = Column(Float, nullable=False)
    deposit_amount = Column(Float, default=0.0, nullable=False)
    status = Column(String(30), default="pending", nullable=False, index=True)
    pickup_note = Column(String(255), nullable=True)
    return_note = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    product = relationship("Product", back_populates="bookings")
    borrower = relationship("User", foreign_keys=[borrower_id], back_populates="borrower_bookings")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owner_bookings")
    payment = relationship("Payment", back_populates="booking", uselist=False, cascade="all, delete-orphan")
    deposit = relationship("Deposit", back_populates="booking", uselist=False, cascade="all, delete-orphan")
    damage_reports = relationship("DamageReport", back_populates="booking", cascade="all, delete-orphan")
