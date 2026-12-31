# SafeRent – Smart Rental & Borrowing Platform

SafeRent is a full-stack peer-to-peer rental and borrowing marketplace where local owners list unused items (cameras, calculators, laptops, books, tools, project equipment) and borrowers search, check real-time availability, and rent them for a selected duration.

## Problem & Solution

Many people buy expensive equipment for short-term needs—leaving items unused afterward—while traditional rentals suffer from opaque availability and manual booking. SafeRent centralizes:
- **Smart Availability Calendar** with overlapping booking prevention
- **Role-Based Workflows** for **Borrowers**, **Item Owners**, and **Admins**
- **Security Deposit & Payment Tracking** through request, approval, pickup, and return
- **Damage Reporting, Reviews & Verification** to keep local peer-to-peer lending safe

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | React.js, Tailwind CSS, Lucide React, FullCalendar |
| Backend | Python FastAPI, SQLAlchemy, Pydantic |
| Database | MySQL (with SQLite local dev fallback) |
| Auth | JWT (`python-jose` / `PyJWT`) + `bcrypt` |
| Media | Cloudinary (with local static upload fallback) |
| Testing | `pytest`, `httpx`, Vitest / Vite Build |

## Color Palette

- **Dark Green**: `#12372A`
- **Forest Green**: `#436850`
- **Sage Green**: `#ADBC9F`
- **Cream**: `#FBF7EF`
- **Gold**: `#E9B44C`

## Database Schema (11 Tables)

1. `roles` – Borrower, Item Owner, Admin
2. `users` – Accounts, location, verification status
3. `categories` – Cameras, Calculators, Electronics, Books, Tools, Project Equipment
4. `products` – Listings, daily/weekly pricing, deposit, location, images
5. `availability` – Blocked/booked/pending date windows
6. `bookings` – Rental requests, statuses (`pending`, `approved`, `picked_up`, `returned`, `rejected`, `cancelled`)
7. `payments` – Rental fee payment records
8. `deposits` – Security deposit lifecycle (`held`, `released`, `deducted`)
9. `reviews` – Ratings and written reviews
10. `damage_reports` – Reported issues and admin resolution
11. `notifications` – In-app status alerts

## Quick Start

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

By default, the backend uses SQLite (`saferent.db`) for zero-config local startup and seeds demo categories, roles, users, and listings automatically. To use **MySQL**, set `DATABASE_URL=mysql+pymysql://user:password@localhost:3306/saferent` in `backend/.env` and optionally run `backend/schema.sql`.

### 2. Frontend (React + Vite + Tailwind + FullCalendar)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

### Demo Accounts (Seeded)

- **Admin**: `admin@saferent.local` / `Admin@123`
- **Item Owner**: `owner@saferent.local` / `Owner@123`
- **Borrower**: `borrower@saferent.local` / `Borrower@123`
