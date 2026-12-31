from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.security import require_roles
from app.database import get_db
from app.models import Booking, DamageReport, Notification, Product, User
from app.schemas.auth import UserOut
from app.schemas.product import ProductOut
from app.schemas.review import DamageReportOut, DamageReportResolve
from app.services.serializers import serialize_damage_report, serialize_product, serialize_user

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/stats")
def get_admin_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    return {
        "total_users": db.query(User).count(),
        "pending_verifications": db.query(User).filter(User.verification_status == "pending").count(),
        "total_products": db.query(Product).count(),
        "total_bookings": db.query(Booking).count(),
        "open_damage_reports": db.query(DamageReport).filter(DamageReport.status != "resolved").count(),
    }


@router.get("/users", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    users = db.query(User).options(joinedload(User.role)).order_by(User.created_at.desc()).all()
    return [serialize_user(u) for u in users]


@router.post("/users/{user_id}/verify", response_model=UserOut)
def verify_user(
    user_id: int,
    status_value: str = "verified",
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    if status_value not in ("verified", "rejected"):
        raise HTTPException(status_code=400, detail="Invalid verification status")
    user = db.query(User).options(joinedload(User.role)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.verification_status = status_value
    db.add(
        Notification(
            user_id=user.id,
            title="Verification Status Updated",
            message=f"Your SafeRent verification status is now: {status_value}.",
        )
    )
    db.commit()
    db.refresh(user)
    return serialize_user(user)


@router.post("/users/{user_id}/toggle-active", response_model=UserOut)
def toggle_user_active(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    user = db.query(User).options(joinedload(User.role)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return serialize_user(user)


@router.get("/products", response_model=List[ProductOut])
def admin_list_products(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    products = (
        db.query(Product)
        .options(joinedload(Product.owner), joinedload(Product.category))
        .order_by(Product.created_at.desc())
        .all()
    )
    return [serialize_product(p, db) for p in products]


@router.get("/damage-reports", response_model=List[DamageReportOut])
def admin_list_damage_reports(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    reports = (
        db.query(DamageReport)
        .options(joinedload(DamageReport.product), joinedload(DamageReport.reporter))
        .order_by(DamageReport.created_at.desc())
        .all()
    )
    return [serialize_damage_report(r) for r in reports]


@router.post("/damage-reports/{report_id}/resolve", response_model=DamageReportOut)
def resolve_damage_report(
    report_id: int,
    payload: DamageReportResolve,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin"])),
):
    report = (
        db.query(DamageReport)
        .options(joinedload(DamageReport.product), joinedload(DamageReport.reporter))
        .filter(DamageReport.id == report_id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=404, detail="Damage report not found")
    report.status = payload.status
    report.admin_notes = payload.admin_notes
    db.commit()
    db.refresh(report)
    return serialize_damage_report(report)
