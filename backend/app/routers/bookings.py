import math
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user
from app.database import get_db
from app.models import Availability, Booking, Deposit, Notification, Payment, Product, User
from app.schemas.booking import BookingAction, BookingCreate, BookingOut
from app.services.serializers import serialize_booking

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


def _has_overlapping_booking(db: Session, product_id: int, start_date, end_date) -> bool:
    overlapping_booking = (
        db.query(Booking)
        .filter(
            Booking.product_id == product_id,
            Booking.status.in_(["pending", "approved", "picked_up"]),
            and_(Booking.start_date <= end_date, Booking.end_date >= start_date),
        )
        .first()
    )
    if overlapping_booking:
        return True

    overlapping_block = (
        db.query(Availability)
        .filter(
            Availability.product_id == product_id,
            Availability.status.in_(["booked", "blocked", "pending"]),
            and_(Availability.start_date <= end_date, Availability.end_date >= start_date),
        )
        .first()
    )
    return overlapping_block is not None


def _compute_rental_total(product: Product, start_date, end_date, pricing_tier: str) -> float:
    days = (end_date - start_date).days + 1
    if pricing_tier == "weekly" and days >= 7:
        weeks = math.floor(days / 7)
        rem_days = days % 7
        return round(weeks * product.weekly_price + rem_days * product.daily_price, 2)
    return round(days * product.daily_price, 2)


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if not product.is_available:
        raise HTTPException(status_code=400, detail="Product is currently unavailable")
    if product.owner_id == current_user.id:
        raise HTTPException(status_code=400, detail="Owners cannot rent their own listing")
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="End date must be on or after start date")

    if _has_overlapping_booking(db, product.id, payload.start_date, payload.end_date):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Selected dates overlap with an existing booking or blocked window",
        )

    total_amount = _compute_rental_total(product, payload.start_date, payload.end_date, payload.pricing_tier)
    booking = Booking(
        product_id=product.id,
        borrower_id=current_user.id,
        owner_id=product.owner_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        pricing_tier=payload.pricing_tier,
        total_amount=total_amount,
        deposit_amount=product.security_deposit,
        status="pending",
        pickup_note=payload.pickup_note,
    )
    db.add(booking)
    db.flush()

    db.add(
        Availability(
            product_id=product.id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            status="pending",
            note=f"Booking #{booking.id}",
        )
    )
    db.add(
        Payment(
            booking_id=booking.id,
            payer_id=current_user.id,
            amount=total_amount,
            payment_method=payload.payment_method,
            status="paid",
            transaction_ref=f"TXN-{uuid.uuid4().hex[:8].upper()}",
        )
    )
    db.add(
        Deposit(
            booking_id=booking.id,
            amount=product.security_deposit,
            status="held",
            deduction_amount=0.0,
            notes="Security deposit held pending owner approval",
        )
    )
    db.add(
        Notification(
            user_id=product.owner_id,
            title="New Rental Request",
            message=f"{current_user.full_name} requested {product.title} ({payload.start_date} to {payload.end_date}).",
        )
    )
    db.commit()

    booking = (
        db.query(Booking)
        .options(
            joinedload(Booking.product),
            joinedload(Booking.borrower),
            joinedload(Booking.owner),
            joinedload(Booking.payment),
            joinedload(Booking.deposit),
        )
        .filter(Booking.id == booking.id)
        .first()
    )
    return serialize_booking(booking)


@router.get("/my-requests", response_model=List[BookingOut])
def my_rental_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookings = (
        db.query(Booking)
        .options(
            joinedload(Booking.product),
            joinedload(Booking.borrower),
            joinedload(Booking.owner),
            joinedload(Booking.payment),
            joinedload(Booking.deposit),
        )
        .filter(Booking.borrower_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [serialize_booking(b) for b in bookings]


@router.get("/owner-requests", response_model=List[BookingOut])
def owner_rental_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookings = (
        db.query(Booking)
        .options(
            joinedload(Booking.product),
            joinedload(Booking.borrower),
            joinedload(Booking.owner),
            joinedload(Booking.payment),
            joinedload(Booking.deposit),
        )
        .filter(Booking.owner_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [serialize_booking(b) for b in bookings]


@router.get("/history", response_model=List[BookingOut])
def booking_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookings = (
        db.query(Booking)
        .options(
            joinedload(Booking.product),
            joinedload(Booking.borrower),
            joinedload(Booking.owner),
            joinedload(Booking.payment),
            joinedload(Booking.deposit),
        )
        .filter((Booking.borrower_id == current_user.id) | (Booking.owner_id == current_user.id))
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [serialize_booking(b) for b in bookings]


def _get_booking_or_404(db: Session, booking_id: int) -> Booking:
    booking = (
        db.query(Booking)
        .options(
            joinedload(Booking.product),
            joinedload(Booking.borrower),
            joinedload(Booking.owner),
            joinedload(Booking.payment),
            joinedload(Booking.deposit),
        )
        .filter(Booking.id == booking_id)
        .first()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


def _update_availability_status(db: Session, booking: Booking, new_status: str | None) -> None:
    slots = (
        db.query(Availability)
        .filter(
            Availability.product_id == booking.product_id,
            Availability.start_date == booking.start_date,
            Availability.end_date == booking.end_date,
        )
        .all()
    )
    for slot in slots:
        if new_status is None:
            db.delete(slot)
        else:
            slot.status = new_status


@router.post("/{booking_id}/approve", response_model=BookingOut)
def approve_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = _get_booking_or_404(db, booking_id)
    if booking.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the item owner can approve this request")
    if booking.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending bookings can be approved")

    booking.status = "approved"
    _update_availability_status(db, booking, "booked")
    db.add(
        Notification(
            user_id=booking.borrower_id,
            title="Booking Approved",
            message=f"Your request for {booking.product.title} was approved!",
        )
    )
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/reject", response_model=BookingOut)
def reject_booking(
    booking_id: int,
    payload: BookingAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = _get_booking_or_404(db, booking_id)
    if booking.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the item owner can reject this request")
    if booking.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending bookings can be rejected")

    booking.status = "rejected"
    booking.return_note = payload.note or "Rejected by owner"
    _update_availability_status(db, booking, None)
    if booking.payment:
        booking.payment.status = "refunded"
    if booking.deposit:
        booking.deposit.status = "released"
        booking.deposit.notes = "Released after rejection"
    db.add(
        Notification(
            user_id=booking.borrower_id,
            title="Booking Rejected",
            message=f"Your request for {booking.product.title} was declined.",
        )
    )
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/pickup", response_model=BookingOut)
def confirm_pickup(
    booking_id: int,
    payload: BookingAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = _get_booking_or_404(db, booking_id)
    if booking.owner_id != current_user.id and booking.borrower_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if booking.status != "approved":
        raise HTTPException(status_code=400, detail="Booking must be approved before pickup")

    booking.status = "picked_up"
    if payload.note:
        booking.pickup_note = payload.note
    db.add(
        Notification(
            user_id=booking.borrower_id,
            title="Item Picked Up",
            message=f"Rental period started for {booking.product.title}.",
        )
    )
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/return", response_model=BookingOut)
def confirm_return(
    booking_id: int,
    payload: BookingAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = _get_booking_or_404(db, booking_id)
    if booking.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the owner can confirm item return")
    if booking.status not in ("approved", "picked_up"):
        raise HTTPException(status_code=400, detail="Booking is not active")

    booking.status = "returned"
    booking.return_note = payload.note or "Returned in good condition"
    _update_availability_status(db, booking, None)

    if booking.deposit:
        if payload.deduction_amount > 0:
            booking.deposit.status = "deducted"
            booking.deposit.deduction_amount = min(payload.deduction_amount, booking.deposit.amount)
            booking.deposit.notes = payload.note or "Partial/full deduction applied"
        else:
            booking.deposit.status = "released"
            booking.deposit.deduction_amount = 0.0
            booking.deposit.notes = "Full deposit released on return"

    db.add(
        Notification(
            user_id=booking.borrower_id,
            title="Return Confirmed",
            message=f"{booking.product.title} return confirmed. Deposit status: {booking.deposit.status if booking.deposit else 'released'}.",
        )
    )
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = _get_booking_or_404(db, booking_id)
    if booking.borrower_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the borrower can cancel")
    if booking.status not in ("pending", "approved"):
        raise HTTPException(status_code=400, detail="Cannot cancel at this stage")

    booking.status = "cancelled"
    _update_availability_status(db, booking, None)
    if booking.payment:
        booking.payment.status = "refunded"
    if booking.deposit:
        booking.deposit.status = "released"
        booking.deposit.notes = "Released on cancellation"
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)
