import json
from typing import List
from sqlalchemy.orm import Session

from app.models import Booking, Category, DamageReport, Product, Review, User
from app.schemas.auth import UserOut
from app.schemas.booking import BookingOut
from app.schemas.product import CategoryOut, OwnerSummary, ProductOut
from app.schemas.review import DamageReportOut, ReviewOut


def serialize_user(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        location=user.location,
        bio=user.bio,
        avatar_url=user.avatar_url,
        role=user.role.name if user.role else "borrower",
        verification_status=user.verification_status,
        is_active=user.is_active,
        created_at=user.created_at,
    )


def serialize_category(cat: Category, product_count: int = 0) -> CategoryOut:
    return CategoryOut(
        id=cat.id,
        name=cat.name,
        slug=cat.slug,
        description=cat.description,
        icon=cat.icon,
        image_url=cat.image_url,
        product_count=product_count,
    )


def serialize_product(product: Product, db: Session) -> ProductOut:
    reviews = db.query(Review).filter(Review.product_id == product.id).all()
    avg_rating = round(sum(r.rating for r in reviews) / len(reviews), 2) if reviews else 0.0
    gallery: List[str] = []
    if product.gallery_urls:
        try:
            gallery = json.loads(product.gallery_urls)
        except Exception:
            gallery = [u.strip() for u in product.gallery_urls.split(",") if u.strip()]

    return ProductOut(
        id=product.id,
        owner_id=product.owner_id,
        category_id=product.category_id,
        category_name=product.category.name if product.category else "General",
        category_slug=product.category.slug if product.category else "general",
        title=product.title,
        description=product.description,
        daily_price=product.daily_price,
        weekly_price=product.weekly_price,
        security_deposit=product.security_deposit,
        location=product.location,
        condition_note=product.condition_note,
        image_url=product.image_url,
        gallery_urls=gallery,
        is_available=product.is_available,
        is_featured=product.is_featured,
        avg_rating=avg_rating,
        review_count=len(reviews),
        owner=OwnerSummary(
            id=product.owner.id,
            full_name=product.owner.full_name,
            location=product.owner.location,
            verification_status=product.owner.verification_status,
            avatar_url=product.owner.avatar_url,
        ),
        created_at=product.created_at,
    )


def serialize_booking(booking: Booking) -> BookingOut:
    return BookingOut(
        id=booking.id,
        product_id=booking.product_id,
        product_title=booking.product.title if booking.product else "",
        product_image=booking.product.image_url if booking.product else None,
        product_location=booking.product.location if booking.product else "",
        borrower_id=booking.borrower_id,
        borrower_name=booking.borrower.full_name if booking.borrower else "",
        owner_id=booking.owner_id,
        owner_name=booking.owner.full_name if booking.owner else "",
        start_date=booking.start_date,
        end_date=booking.end_date,
        pricing_tier=booking.pricing_tier,
        total_amount=booking.total_amount,
        deposit_amount=booking.deposit_amount,
        status=booking.status,
        pickup_note=booking.pickup_note,
        return_note=booking.return_note,
        payment=booking.payment,
        deposit=booking.deposit,
        created_at=booking.created_at,
    )


def serialize_review(review: Review) -> ReviewOut:
    return ReviewOut(
        id=review.id,
        product_id=review.product_id,
        booking_id=review.booking_id,
        reviewer_id=review.reviewer_id,
        reviewer_name=review.reviewer.full_name if review.reviewer else "Anonymous",
        rating=review.rating,
        comment=review.comment,
        created_at=review.created_at,
    )


def serialize_damage_report(report: DamageReport) -> DamageReportOut:
    return DamageReportOut(
        id=report.id,
        booking_id=report.booking_id,
        product_id=report.product_id,
        product_title=report.product.title if report.product else "",
        reporter_id=report.reporter_id,
        reporter_name=report.reporter.full_name if report.reporter else "",
        severity=report.severity,
        description=report.description,
        estimated_cost=report.estimated_cost,
        status=report.status,
        admin_notes=report.admin_notes,
        created_at=report.created_at,
    )
