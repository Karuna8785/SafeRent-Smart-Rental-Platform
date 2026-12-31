from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models import Availability, Booking, Product, User
from app.schemas.product import AvailabilityBlockCreate, AvailabilitySlotOut

router = APIRouter(prefix="/api/availability", tags=["Availability"])


@router.get("/{product_id}", response_model=List[AvailabilitySlotOut])
def get_product_availability(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    slots = (
        db.query(Availability)
        .filter(Availability.product_id == product_id)
        .order_by(Availability.start_date.asc())
        .all()
    )

    # Also include active pending/approved/picked_up bookings if not yet reflected
    active_bookings = (
        db.query(Booking)
        .filter(
            Booking.product_id == product_id,
            Booking.status.in_(["pending", "approved", "picked_up"]),
        )
        .all()
    )
    existing_ranges = {(s.start_date, s.end_date, s.status) for s in slots}
    result = list(slots)
    for b in active_bookings:
        mapped_status = "pending" if b.status == "pending" else "booked"
        if (b.start_date, b.end_date, mapped_status) not in existing_ranges:
            result.append(
                AvailabilitySlotOut(
                    id=100000 + b.id,
                    product_id=product_id,
                    start_date=b.start_date,
                    end_date=b.end_date,
                    status=mapped_status,
                    note=f"Booking #{b.id} ({b.status})",
                )
            )
    return result


@router.post("/{product_id}/block", response_model=AvailabilitySlotOut, status_code=status.HTTP_201_CREATED)
def block_availability(
    product_id: int,
    payload: AvailabilityBlockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    role_name = current_user.role.name if current_user.role else ""
    if product.owner_id != current_user.id and role_name != "admin":
        raise HTTPException(status_code=403, detail="Only the item owner can manage availability")
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="End date must be on or after start date")

    slot = Availability(
        product_id=product_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=payload.status,
        note=payload.note,
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot
