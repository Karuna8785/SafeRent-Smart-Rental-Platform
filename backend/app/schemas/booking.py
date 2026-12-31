from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class BookingCreate(BaseModel):
    product_id: int
    start_date: date
    end_date: date
    pricing_tier: str = Field(default="daily", pattern="^(daily|weekly)$")
    payment_method: str = Field(default="card")
    pickup_note: Optional[str] = None


class BookingAction(BaseModel):
    note: Optional[str] = None
    deduction_amount: float = Field(default=0.0, ge=0)


class PaymentOut(BaseModel):
    id: int
    amount: float
    payment_method: str
    status: str
    transaction_ref: Optional[str] = None

    model_config = {"from_attributes": True}


class DepositOut(BaseModel):
    id: int
    amount: float
    status: str
    deduction_amount: float
    notes: Optional[str] = None

    model_config = {"from_attributes": True}


class BookingOut(BaseModel):
    id: int
    product_id: int
    product_title: str
    product_image: Optional[str] = None
    product_location: str
    borrower_id: int
    borrower_name: str
    owner_id: int
    owner_name: str
    start_date: date
    end_date: date
    pricing_tier: str
    total_amount: float
    deposit_amount: float
    status: str
    pickup_note: Optional[str] = None
    return_note: Optional[str] = None
    payment: Optional[PaymentOut] = None
    deposit: Optional[DepositOut] = None
    created_at: datetime
