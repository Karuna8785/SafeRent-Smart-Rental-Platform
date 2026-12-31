from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import (
    Availability,
    Booking,
    Category,
    Deposit,
    Notification,
    Payment,
    Product,
    Review,
    Role,
    User,
)


def seed_database(db: Session) -> None:
    if db.query(Role).count() > 0:
        return

    roles = [
        Role(name="borrower", description="Search products, select dates, request rentals and return items."),
        Role(name="owner", description="Add products, set rental price, manage availability and approve requests."),
        Role(name="admin", description="Manage users, listings, verification requests and reported issues."),
    ]
    db.add_all(roles)
    db.flush()
    role_map = {r.name: r.id for r in roles}

    admin = User(
        full_name="Aarav Mehta (Admin)",
        email="admin@saferent.local",
        password_hash=hash_password("Admin@123"),
        phone="+91 98000 00001",
        location="Bengaluru",
        bio="Platform trust & safety administrator.",
        role_id=role_map["admin"],
        verification_status="verified",
        is_active=True,
    )
    owner = User(
        full_name="Priya Sharma",
        email="owner@saferent.local",
        password_hash=hash_password("Owner@123"),
        phone="+91 98000 00002",
        location="Indiranagar, Bengaluru",
        bio="Photographer & maker sharing studio gear and electronics locally.",
        role_id=role_map["owner"],
        verification_status="verified",
        is_active=True,
    )
    borrower = User(
        full_name="Rohan Verma",
        email="borrower@saferent.local",
        password_hash=hash_password("Borrower@123"),
        phone="+91 98000 00003",
        location="Koramangala, Bengaluru",
        bio="Engineering student & weekend creator.",
        role_id=role_map["borrower"],
        verification_status="verified",
        is_active=True,
    )
    db.add_all([admin, owner, borrower])
    db.flush()

    categories_data = [
        {
            "name": "Cameras",
            "slug": "cameras",
            "description": "DSLR, mirrorless bodies, prime lenses, gimbals, and studio lighting.",
            "icon": "camera",
            "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=800&q=80",
        },
        {
            "name": "Calculators",
            "slug": "calculators",
            "description": "Scientific, graphing, and financial calculators for exams and labs.",
            "icon": "calculator",
            "image_url": "https://images.unsplash.com/photo-1587145820266-a5951ee6f620?auto=format&fit=crop&w=800&q=80",
        },
        {
            "name": "Electronics",
            "slug": "electronics",
            "description": "Laptops, tablets, monitors, audio interfaces, and peripherals.",
            "icon": "laptop",
            "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=800&q=80",
        },
        {
            "name": "Books",
            "slug": "books",
            "description": "Textbooks, reference manuals, competitive exam guides, and design books.",
            "icon": "book-open",
            "image_url": "https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&w=800&q=80",
        },
        {
            "name": "Tools",
            "slug": "tools",
            "description": "Cordless drills, multimeters, soldering stations, and home repair kits.",
            "icon": "wrench",
            "image_url": "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=800&q=80",
        },
        {
            "name": "Project Equipment",
            "slug": "project-equipment",
            "description": "Arduino/Raspberry Pi kits, oscilloscopes, 3D printers, and IoT sensors.",
            "icon": "cpu",
            "image_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=80",
        },
    ]
    categories = [Category(**c) for c in categories_data]
    db.add_all(categories)
    db.flush()
    cat_map = {c.slug: c.id for c in categories}

    products_data = [
        {
            "owner_id": owner.id,
            "category_id": cat_map["cameras"],
            "title": "Sony Alpha A7 III Mirrorless Camera + 28-70mm Lens",
            "description": "Full-frame 24.2MP mirrorless camera ideal for weddings, short films, and travel shoots. Includes 2 batteries, 64GB SD card, and padded carry bag.",
            "daily_price": 1200.0,
            "weekly_price": 6800.0,
            "security_deposit": 5000.0,
            "location": "Indiranagar, Bengaluru",
            "condition_note": "Like New",
            "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=900&q=80",
            "is_featured": True,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["calculators"],
            "title": "Casio FX-991EX ClassWiz Scientific Calculator",
            "description": "552-function high-resolution engineering scientific calculator. Permitted in university exams; fresh battery installed.",
            "daily_price": 80.0,
            "weekly_price": 420.0,
            "security_deposit": 500.0,
            "location": "Koramangala, Bengaluru",
            "condition_note": "Excellent",
            "image_url": "https://images.unsplash.com/photo-1587145820266-a5951ee6f620?auto=format&fit=crop&w=900&q=80",
            "is_featured": True,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["electronics"],
            "title": "Apple MacBook Pro 14\" M3 (16GB / 512GB)",
            "description": "High-performance workstation for hackathons, video editing, or temporary remote work. Comes with MagSafe charger and sleeve.",
            "daily_price": 1500.0,
            "weekly_price": 8500.0,
            "security_deposit": 8000.0,
            "location": "HSR Layout, Bengaluru",
            "condition_note": "Like New",
            "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=900&q=80",
            "is_featured": True,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["books"],
            "title": "Designing Data-Intensive Applications + System Design Set",
            "description": "Clean hardcover/paperback bundle for interview prep and distributed systems coursework. Zero markings.",
            "daily_price": 60.0,
            "weekly_price": 300.0,
            "security_deposit": 400.0,
            "location": "Jayanagar, Bengaluru",
            "condition_note": "Good",
            "image_url": "https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&w=900&q=80",
            "is_featured": False,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["tools"],
            "title": "Bosch 18V Cordless Drill & 108-Piece Tool Kit",
            "description": "Complete DIY & furniture assembly power drill kit with masonry, wood, and metal bits plus carrying case.",
            "daily_price": 350.0,
            "weekly_price": 1800.0,
            "security_deposit": 1500.0,
            "location": "Whitefield, Bengaluru",
            "condition_note": "Good",
            "image_url": "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=900&q=80",
            "is_featured": True,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["project-equipment"],
            "title": "Raspberry Pi 5 + IoT Sensor & Breadboard Lab Kit",
            "description": "8GB Raspberry Pi 5 with 35-sensor module pack, jumper wires, OLED display, and active cooler for college/IoT prototypes.",
            "daily_price": 250.0,
            "weekly_price": 1300.0,
            "security_deposit": 1500.0,
            "location": "Indiranagar, Bengaluru",
            "condition_note": "Excellent",
            "image_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80",
            "is_featured": True,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["cameras"],
            "title": "DJI RS 3 Mini 3-Axis Gimbal Stabilizer",
            "description": "Lightweight handheld stabilizer for mirrorless cameras up to 2kg. Great for smooth b-roll and event coverage.",
            "daily_price": 550.0,
            "weekly_price": 2900.0,
            "security_deposit": 2500.0,
            "location": "Indiranagar, Bengaluru",
            "condition_note": "Like New",
            "image_url": "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?auto=format&fit=crop&w=900&q=80",
            "is_featured": False,
        },
        {
            "owner_id": owner.id,
            "category_id": cat_map["electronics"],
            "title": "Texas Instruments TI-84 Plus CE Graphing Calculator",
            "description": "Full-color backlit graphing calculator for AP, SAT, and engineering calculus courses.",
            "daily_price": 120.0,
            "weekly_price": 600.0,
            "security_deposit": 1000.0,
            "location": "Koramangala, Bengaluru",
            "condition_note": "Excellent",
            "image_url": "https://images.unsplash.com/photo-1611532736597-de2d4265fba3?auto=format&fit=crop&w=900&q=80",
            "is_featured": False,
        },
    ]

    products = [Product(**p) for p in products_data]
    db.add_all(products)
    db.flush()

    today = date.today()
    booked_start = today + timedelta(days=5)
    booked_end = today + timedelta(days=9)

    sample_booking = Booking(
        product_id=products[0].id,
        borrower_id=borrower.id,
        owner_id=owner.id,
        start_date=booked_start,
        end_date=booked_end,
        pricing_tier="daily",
        total_amount=6000.0,
        deposit_amount=products[0].security_deposit,
        status="approved",
        pickup_note="Pickup at 10 AM near Indiranagar Metro.",
    )
    db.add(sample_booking)
    db.flush()

    db.add(
        Availability(
            product_id=products[0].id,
            start_date=booked_start,
            end_date=booked_end,
            status="booked",
            note=f"Booking #{sample_booking.id}",
        )
    )
    db.add(
        Payment(
            booking_id=sample_booking.id,
            payer_id=borrower.id,
            amount=sample_booking.total_amount,
            payment_method="card",
            status="paid",
            transaction_ref="TXN-SR-1001",
        )
    )
    db.add(
        Deposit(
            booking_id=sample_booking.id,
            amount=sample_booking.deposit_amount,
            status="held",
            deduction_amount=0.0,
            notes="Held for upcoming camera rental",
        )
    )

    completed_start = today - timedelta(days=12)
    completed_end = today - timedelta(days=9)
    completed_booking = Booking(
        product_id=products[1].id,
        borrower_id=borrower.id,
        owner_id=owner.id,
        start_date=completed_start,
        end_date=completed_end,
        pricing_tier="daily",
        total_amount=320.0,
        deposit_amount=products[1].security_deposit,
        status="returned",
        pickup_note="Picked up on campus",
        return_note="Returned in perfect condition",
    )
    db.add(completed_booking)
    db.flush()

    db.add(
        Payment(
            booking_id=completed_booking.id,
            payer_id=borrower.id,
            amount=completed_booking.total_amount,
            payment_method="upi",
            status="paid",
            transaction_ref="TXN-SR-1000",
        )
    )
    db.add(
        Deposit(
            booking_id=completed_booking.id,
            amount=completed_booking.deposit_amount,
            status="released",
            deduction_amount=0.0,
            notes="Returned without damage; deposit released",
        )
    )
    db.add(
        Review(
            product_id=products[1].id,
            booking_id=completed_booking.id,
            reviewer_id=borrower.id,
            rating=5,
            comment="Super clean calculator and smooth pickup from Priya!",
        )
    )
    db.add(
        Notification(
            user_id=borrower.id,
            title="Booking Approved",
            message=f"Your rental request for {products[0].title} has been approved.",
        )
    )
    db.commit()
