# Tol Mol Ke Bol — Price Comparison

A full-stack price comparison platform that searches and compares prices across **Amazon**, **Flipkart**, **Myntra**, **AJIO**, **Croma**, **HealthKart** and 90+ partner stores, so users find the lowest price and you earn affiliate commissions.

## What This Project Does

1. User searches for a physical product (e.g., "Whey Protein 1kg")
2. Backend queries SerpAPI's Google Shopping engine for Indian product results
3. Results are filtered to partner stores and sorted by price (cheapest first, marked "Lowest Price")
4. User clicks **Buy Now** → backend redirects to the **exact product page** with affiliate tracking:
   - **Amazon** → product URL + your Amazon Associates tag
   - **Other stores** → your EarnKaro profit link for that product (EarnKaro converter API), else a Cuelinks deep link, else the plain product page

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 19 + Vite 8 | SPA with client-side routing |
| HTTP Client | Axios | API calls with request cancellation |
| Backend | FastAPI (Python) | Async API server |
| Database | Supabase (Postgres) | Search cache, affiliate stores, click tracking, reports |
| Auth | Supabase Auth | Email + password signup with 6-digit email code |
| External API | SerpAPI (Google Shopping) | Product data and prices |
| Monetization | Amazon Associates, EarnKaro, Cuelinks | Product-level affiliate links |
| Deployment | Vercel (frontend) + Render (backend) | Free tier hosting |

## Project Structure

```
├── backend/
│   ├── auth.py              # Login check (require_user) and admin check (require_admin)
│   ├── main.py              # FastAPI app, /search, SerpAPI integration
│   ├── affiliate.py         # /api/affiliate/redirect (Buy Now) + admin endpoints
│   ├── affiliate_config.py  # Per-store affiliate config (Amazon tag, EarnKaro links)
│   ├── earnkaro.py          # Amazon tagging + EarnKaro converter API
│   ├── cuelinks.py          # Cuelinks deep links
│   ├── stores_catalog.py    # Authorized store directory
│   ├── supabase_client.py   # Async Supabase REST (PostgREST) client
│   ├── database.py          # Search cache (optional; search works without it)
│   ├── sync_stores.py       # Seeds affiliate_stores from the catalog
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── supabase.js      # Supabase client (Auth only)
│   │   ├── context/AuthContext.jsx
│   │   ├── components/      # Navbar, ProductCard (Buy Now)
│   │   └── pages/           # Home, Login, Signup, Admin, AffiliateVerification
│   ├── vercel.json          # SPA rewrite + security headers
│   └── package.json
├── supabase/schema.sql      # Full database schema — run once in Supabase
└── migrations/              # Historical InsForge migrations (not used)
```

## How Search Works

```
User submits query
  → Frontend sends GET /search?q=basmati+rice
  → Backend checks Supabase search_cache (skipped if the database is unreachable)
  → If cache miss: calls SerpAPI Google Shopping (gl=in, hl=en)
  → Filters results to partner stores, uses extracted_price for accurate pricing
  → Deduplicates by title + store, sorts cheapest first
  → Looks up store links for the top 5 products (about 6 SerpAPI calls per search)
  → Caches results in search_cache for 24 hours
```

SerpAPI returns `price` (display string) and `extracted_price` (float). The backend uses `extracted_price` for sorting and comparison.

## How Buy Now Works

1. The frontend links to `/api/affiliate/redirect?store=…&url=<product url>`.
2. The backend only follows URLs on the store's own domain (look-alike hosts are rejected), strips other affiliates' tracking parameters, and builds the affiliate link:
   - Amazon: `?tag=<AMAZON_ASSOCIATE_TAG>`
   - Others: EarnKaro converter (`EARNKARO_API_TOKEN`) → Cuelinks (`CUELINKS_CID`) → plain product page
3. It returns an HTTP 302 redirect. The database is optional here: the store on/off check gives up after 2s, and the click is logged to `click_tracking` in the background, so a slow or missing database never blocks the redirect.

## Local Development

### Prerequisites

- Python 3.10+, Node.js 18+
- A Supabase project (free tier) — see [Supabase setup](#supabase-setup)
- SerpAPI key

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

`backend/.env`:

```env
SUPABASE_URL=https://<project-ref>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service_role / secret key>   # server only, never in the frontend
SERPAPI_API_KEY=<your key>
FRONTEND_URL=http://localhost:5173
AMAZON_ASSOCIATE_TAG=<your-tag-21>
EARNKARO_API_TOKEN=<EarnKaro converter API token>
CUELINKS_CID=<Cuelinks channel ID>
ADMIN_USER_IDS=<your Supabase user ID>   # comma-separated; empty = nobody is admin
```

Backend runs at `http://127.0.0.1:8000` (Swagger UI at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

`frontend/.env.local`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=https://<project-ref>.supabase.co
VITE_SUPABASE_ANON_KEY=<anon / publishable key>
```

## Supabase Setup

1. Create a project at [supabase.com](https://supabase.com).
2. **SQL Editor** → paste `supabase/schema.sql` → **Run**.
3. Seed the stores: `cd backend && python sync_stores.py`.
4. **Authentication → Emails → Confirm signup** template: include `{{ .Token }}` so signups receive the 6-digit code the Signup page asks for.
5. **Authentication → URL Configuration**: set **Site URL** to your Vercel URL.

6. Choose the admin: sign up on the site with your own account, then copy its **User UID** from **Authentication → Users** and set it as `ADMIN_USER_IDS` on the backend. See [Admin access](#admin-access).

All tables have Row Level Security on with no public policies: only the backend's service_role key can read or write them. The frontend's anon key is used for Auth only.

## Deployment

### Backend → Render

- **Root Directory:** `backend` · **Build:** `pip install -r requirements.txt`
- **Start:** `gunicorn main:app -w 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT`
- Environment: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `SERPAPI_API_KEY`, `FRONTEND_URL`, `AMAZON_ASSOCIATE_TAG`, `EARNKARO_API_TOKEN`, `CUELINKS_CID`, `ADMIN_USER_IDS`

### Frontend → Vercel

- **Root Directory:** `frontend` · **Framework Preset:** Vite
- Environment: `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` (redeploy after changing — Vite bakes them in at build time)

## API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Health check |
| GET | `/search?q=rice` | Search & compare prices (max 200 chars). **Login required** |
| POST | `/verify-prices` | Re-check prices on store pages. **Login required** |
| GET | `/api/affiliate/redirect` | Buy Now redirect with affiliate tracking. Public |
| GET/POST/PUT/DELETE | `/api/affiliate/admin/...` | Store, settings and reports management. **Admin only** |

**Login required** routes need the user's Supabase session token: `Authorization: Bearer <Supabase access token>`. Without a valid one they return `401`. The frontend adds the header automatically after sign up or log in. The backend checks the token's signature with Supabase's published public keys, so searching keeps working if Supabase Auth is briefly unreachable.

### Admin access

**Admin only** routes, and the `/admin` page that uses them, need a login whose Supabase user ID is listed in the backend's `ADMIN_USER_IDS` (comma-separated). They return `401` when not logged in and `403` when the account is not listed. If the variable is unset or empty, nobody is an admin.

Admins are listed by user ID and not by email on purpose: "Confirm email" is off in Supabase, so anyone can sign up with an email address they don't own. Supabase assigns the user ID, and users can't choose or change it. To find yours, open `/admin` while logged in (the "Not allowed" page shows it) or look under **Authentication → Users** in Supabase. It isn't a secret.

## Known Limitations

- **SerpAPI coverage** — some stores have a limited Google Shopping catalog in India.
- **EarnKaro coverage** — the converter doesn't support every store (e.g. Meesho); those fall back to Cuelinks.
- **Affiliate cookie windows** — often 24 hours; later purchases don't earn commission.

## License

This project is for personal use.
