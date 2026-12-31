from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    product_id: int
    booking_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)


class ReviewOut(BaseModel):
    id: int
    product_id: int
    booking_id: Optional[int] = None
    reviewer_id: int
    reviewer_name: str
    rating: int
    comment: Optional[str] = None
    created_at: datetime


class DamageReportCreate(BaseModel):
    booking_id: int
    severity: str = Field(default="minor", pattern="^(minor|moderate|severe)$")
    description: str = Field(..., min_length=5, max_length=1500)
    estimated_cost: float = Field(default=0.0, ge=0)


class DamageReportResolve(BaseModel):
    status: str = Field(..., pattern="^(under_review|resolved)$")
    admin_notes: Optional[str] = None


class DamageReportOut(BaseModel):
    id: int
    booking_id: int
    product_id: int
    product_title: str
    reporter_id: int
    reporter_name: str
    severity: str
    description: str
    estimated_cost: float
    status: str
    admin_notes: Optional[str] = None
    created_at: datetime
