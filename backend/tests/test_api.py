from datetime import date, timedelta
import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import app


@pytest.fixture(scope="module")
def client():
    db_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saferent.db")
    if os.path.exists(db_file):
        os.remove(db_file)
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def test_health_and_categories(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    cats = client.get("/api/categories")
    assert cats.status_code == 200
    names = [c["name"] for c in cats.json()]
    for expected in ["Cameras", "Calculators", "Electronics", "Books", "Tools", "Project Equipment"]:
        assert expected in names


def test_register_and_role_guards(client: TestClient):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test Borrower",
            "email": "test.borrower@saferent.local",
            "password": "Password123!",
            "location": "Bengaluru",
            "role": "borrower",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]

    # Borrower cannot create a product listing
    prod_res = client.post(
        "/api/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "category_id": 1,
            "title": "Unauthorized Camera",
            "description": "Should fail because role is borrower",
            "daily_price": 500,
            "weekly_price": 2500,
            "security_deposit": 1000,
            "location": "Bengaluru",
        },
    )
    assert prod_res.status_code == 403


def test_owner_listing_and_overlap_prevention_and_lifecycle(client: TestClient):
    owner_token = _login(client, "owner@saferent.local", "Owner@123")
    borrower_token = _login(client, "borrower@saferent.local", "Borrower@123")
    admin_token = _login(client, "admin@saferent.local", "Admin@123")

    # Owner creates a new listing
    create_res = client.post(
        "/api/products",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "category_id": 1,
            "title": "Canon EOS R6 Body",
            "description": "Mirrorless full-frame camera for 4K video and photography.",
            "daily_price": 1400,
            "weekly_price": 7500,
            "security_deposit": 6000,
            "location": "Indiranagar, Bengaluru",
            "condition_note": "Like New",
        },
    )
    assert create_res.status_code == 201, create_res.text
    product_id = create_res.json()["id"]

    # Search & filter finds it
    search_res = client.get("/api/products", params={"q": "Canon EOS R6", "category": "cameras"})
    assert search_res.status_code == 200
    assert any(p["id"] == product_id for p in search_res.json())

    start = (date.today() + timedelta(days=15)).isoformat()
    end = (date.today() + timedelta(days=18)).isoformat()

    # Borrower creates booking
    book_res = client.post(
        "/api/bookings",
        headers={"Authorization": f"Bearer {borrower_token}"},
        json={
            "product_id": product_id,
            "start_date": start,
            "end_date": end,
            "pricing_tier": "daily",
            "pickup_note": "Will pick up at 11 AM",
        },
    )
    assert book_res.status_code == 201, book_res.text
    booking_id = book_res.json()["id"]
    assert book_res.json()["status"] == "pending"

    # Overlapping booking must be rejected with 409 Conflict
    overlap_res = client.post(
        "/api/bookings",
        headers={"Authorization": f"Bearer {borrower_token}"},
        json={
            "product_id": product_id,
            "start_date": (date.today() + timedelta(days=16)).isoformat(),
            "end_date": (date.today() + timedelta(days=20)).isoformat(),
            "pricing_tier": "daily",
        },
    )
    assert overlap_res.status_code == 409

    # Owner approves -> pickup -> return
    app_res = client.post(
        f"/api/bookings/{booking_id}/approve",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert app_res.status_code == 200
    assert app_res.json()["status"] == "approved"

    pick_res = client.post(
        f"/api/bookings/{booking_id}/pickup",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"note": "Handed over with 2 batteries"},
    )
    assert pick_res.status_code == 200
    assert pick_res.json()["status"] == "picked_up"

    ret_res = client.post(
        f"/api/bookings/{booking_id}/return",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"note": "Returned cleanly", "deduction_amount": 0},
    )
    assert ret_res.status_code == 200
    assert ret_res.json()["status"] == "returned"
    assert ret_res.json()["deposit"]["status"] == "released"

    # Damage report + admin resolution
    dmg_res = client.post(
        "/api/damage-reports",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "booking_id": booking_id,
            "severity": "minor",
            "description": "Minor scratch on lens cap.",
            "estimated_cost": 300,
        },
    )
    assert dmg_res.status_code == 201
    report_id = dmg_res.json()["id"]

    res_dmg = client.post(
        f"/api/admin/damage-reports/{report_id}/resolve",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "resolved", "admin_notes": "Waived minor wear"},
    )
    assert res_dmg.status_code == 200
    assert res_dmg.json()["status"] == "resolved"

    # Admin stats
    stats = client.get("/api/admin/stats", headers={"Authorization": f"Bearer {admin_token}"})
    assert stats.status_code == 200
    assert stats.json()["total_products"] >= 9
