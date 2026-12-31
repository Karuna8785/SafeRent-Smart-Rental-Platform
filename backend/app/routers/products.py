import json
from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user, require_roles
from app.core.storage import save_uploaded_image
from app.database import get_db
from app.models import Category, Product, User
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate
from app.services.serializers import serialize_product

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("", response_model=List[ProductOut])
def list_products(
    q: Optional[str] = Query(default=None, description="Search by name or description"),
    category: Optional[str] = Query(default=None, description="Category slug or ID"),
    location: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    available_only: bool = Query(default=False),
    featured_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(Product).options(joinedload(Product.owner), joinedload(Product.category))

    if q:
        like_term = f"%{q.strip()}%"
        query = query.filter(or_(Product.title.ilike(like_term), Product.description.ilike(like_term)))
    if category:
        if category.isdigit():
            query = query.filter(Product.category_id == int(category))
        else:
            query = query.join(Category).filter(Category.slug == category.lower())
    if location:
        query = query.filter(Product.location.ilike(f"%{location.strip()}%"))
    if min_price is not None:
        query = query.filter(Product.daily_price >= min_price)
    if max_price is not None:
        query = query.filter(Product.daily_price <= max_price)
    if available_only:
        query = query.filter(Product.is_available.is_(True))
    if featured_only:
        query = query.filter(Product.is_featured.is_(True))

    products = query.order_by(Product.is_featured.desc(), Product.created_at.desc()).all()
    return [serialize_product(p, db) for p in products]


@router.get("/my/listings", response_model=List[ProductOut])
def my_listings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    products = (
        db.query(Product)
        .options(joinedload(Product.owner), joinedload(Product.category))
        .filter(Product.owner_id == current_user.id)
        .order_by(Product.created_at.desc())
        .all()
    )
    return [serialize_product(p, db) for p in products]


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = (
        db.query(Product)
        .options(joinedload(Product.owner), joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product(product, db)


@router.post("/upload-image")
async def upload_product_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    url = await save_uploaded_image(file)
    return {"url": url}


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["owner", "admin"])),
):
    category = db.query(Category).filter(Category.id == payload.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    product = Product(
        owner_id=current_user.id,
        category_id=payload.category_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        daily_price=payload.daily_price,
        weekly_price=payload.weekly_price,
        security_deposit=payload.security_deposit,
        location=payload.location.strip(),
        condition_note=payload.condition_note,
        image_url=payload.image_url or category.image_url,
        gallery_urls=json.dumps(payload.gallery_urls or []),
        is_available=True,
        is_featured=payload.is_featured,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    product = (
        db.query(Product)
        .options(joinedload(Product.owner), joinedload(Product.category))
        .filter(Product.id == product.id)
        .first()
    )
    return serialize_product(product, db)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = (
        db.query(Product)
        .options(joinedload(Product.owner), joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    role_name = current_user.role.name if current_user.role else ""
    if product.owner_id != current_user.id and role_name != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to update this listing")

    for field in (
        "category_id",
        "title",
        "description",
        "daily_price",
        "weekly_price",
        "security_deposit",
        "location",
        "condition_note",
        "image_url",
        "is_available",
        "is_featured",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(product, field, val)

    db.commit()
    db.refresh(product)
    return serialize_product(product, db)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    role_name = current_user.role.name if current_user.role else ""
    if product.owner_id != current_user.id and role_name != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this listing")
    db.delete(product)
    db.commit()
