from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user
from app.database import get_db
from app.models import Booking, DamageReport, Notification, User
from app.schemas.review import DamageReportCreate, DamageReportOut
from app.services.serializers import serialize_damage_report

router = APIRouter(prefix="/api/damage-reports", tags=["Damage Reports"])


@router.post("", response_model=DamageReportOut, status_code=status.HTTP_201_CREATED)
def create_damage_report(
    payload: DamageReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == payload.booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if current_user.id not in (booking.borrower_id, booking.owner_id):
        raise HTTPException(status_code=403, detail="Not authorized to report damage for this booking")

    report = DamageReport(
        booking_id=booking.id,
        product_id=booking.product_id,
        reporter_id=current_user.id,
        severity=payload.severity,
        description=payload.description,
        estimated_cost=payload.estimated_cost,
        status="open",
    )
    db.add(report)
    other_user_id = booking.owner_id if current_user.id == booking.borrower_id else booking.borrower_id
    db.add(
        Notification(
            user_id=other_user_id,
            title="Damage Report Filed",
            message=f"A {payload.severity} damage report was filed for booking #{booking.id}.",
        )
    )
    db.commit()
    db.refresh(report)
    report = (
        db.query(DamageReport)
        .options(joinedload(DamageReport.product), joinedload(DamageReport.reporter))
        .filter(DamageReport.id == report.id)
        .first()
    )
    return serialize_damage_report(report)


@router.get("/my", response_model=List[DamageReportOut])
def my_damage_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = (
        db.query(DamageReport)
        .options(joinedload(DamageReport.product), joinedload(DamageReport.reporter))
        .filter(DamageReport.reporter_id == current_user.id)
        .order_by(DamageReport.created_at.desc())
        .all()
    )
    return [serialize_damage_report(r) for r in reports]
