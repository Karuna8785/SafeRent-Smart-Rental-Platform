from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    icon: str
    image_url: Optional[str] = None
    product_count: int = 0

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    category_id: int
    title: str = Field(..., min_length=3, max_length=180)
    description: str = Field(..., min_length=10)
    daily_price: float = Field(..., gt=0)
    weekly_price: float = Field(..., gt=0)
    security_deposit: float = Field(default=0.0, ge=0)
    location: str = Field(..., min_length=2, max_length=120)
    condition_note: str = Field(default="Excellent", max_length=120)
    image_url: Optional[str] = None
    gallery_urls: Optional[List[str]] = None
    is_featured: bool = False


class ProductUpdate(BaseModel):
    category_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    daily_price: Optional[float] = Field(default=None, gt=0)
    weekly_price: Optional[float] = Field(default=None, gt=0)
    security_deposit: Optional[float] = Field(default=None, ge=0)
    location: Optional[str] = None
    condition_note: Optional[str] = None
    image_url: Optional[str] = None
    is_available: Optional[bool] = None
    is_featured: Optional[bool] = None


class OwnerSummary(BaseModel):
    id: int
    full_name: str
    location: Optional[str] = None
    verification_status: str
    avatar_url: Optional[str] = None


class ProductOut(BaseModel):
    id: int
    owner_id: int
    category_id: int
    category_name: str
    category_slug: str
    title: str
    description: str
    daily_price: float
    weekly_price: float
    security_deposit: float
    location: str
    condition_note: str
    image_url: Optional[str] = None
    gallery_urls: List[str] = []
    is_available: bool
    is_featured: bool
    avg_rating: float = 0.0
    review_count: int = 0
    owner: OwnerSummary
    created_at: datetime


class AvailabilityBlockCreate(BaseModel):
    start_date: date
    end_date: date
    status: str = Field(default="blocked", pattern="^(available|booked|pending|blocked)$")
    note: Optional[str] = None


class AvailabilitySlotOut(BaseModel):
    id: int
    product_id: int
    start_date: date
    end_date: date
    status: str
    note: Optional[str] = None

    model_config = {"from_attributes": True}
