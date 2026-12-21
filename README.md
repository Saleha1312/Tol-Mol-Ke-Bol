# Tol Mol Ke Bol — Price Comparison

A full-stack price comparison platform that searches and compares prices across **Flipkart**, **Myntra**, **AJIO**, **Croma**, **HealthKart** and 90+ EarnKaro partner stores — so users find the lowest price and you earn affiliate commissions.

## What This Project Does

1. User searches for a physical product (e.g., "Whey Protein 1kg")
2. Backend queries SerpAPI's Google Shopping engine for Indian product results
3. Results are filtered to only show EarnKaro partner stores (stores without an affiliate link are excluded)
4. Products are sorted by price (cheapest first, highlighted with "Lowest Price")
5. User clicks "Buy Now" → backend redirects to that store's pre-generated EarnKaro profit link (bitli.in / fktr.in / myntr.it / ajiio.in) → you earn commission

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 19 + Vite 8 | SPA with client-side routing |
| HTTP Client | Axios | JWT-aware API calls with request cancellation |
| Backend | FastAPI (Python) | Async API server |
| Database | MongoDB Atlas | User auth + search result caching (1hr TTL) |
| External API | SerpAPI (Google Shopping) | Product data and prices |
| Auth | JWT (python-jose + bcrypt) | Secure signup/login |
| Monetization | EarnKaro profit links | Pre-generated deeplinks per store (backend/stores_catalog.py) |
| Deployment | Vercel (frontend) + Render (backend) | Free tier hosting |

## Features

- **Price Comparison** — Search across 5 stores simultaneously
- **Lowest Price Highlight** — Cheapest product is always visually marked
- **Accurate Pricing** — Uses SerpAPI's `extracted_price` field for correct numeric prices
- **Store-Specific Links** — "Buy Now" redirects to the actual store's search page
- **Search Caching** — MongoDB caches results for 1 hour (instant repeat searches)
- **Async Backend** — Non-blocking httpx client (no thread starvation)
- **Request Cancellation** — Frontend AbortController cancels stale searches
- **JWT Authentication** — Secure signup, login, and protected routes
- **Responsive Design** — Works on mobile, tablet, and desktop
- **Affiliate Monetization** — Every Buy Now click routes through your EarnKaro profit link via the backend `/api/affiliate/redirect` endpoint

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI app, /search endpoint, SerpAPI integration
│   ├── auth.py              # JWT signup/login/me routes
│   ├── database.py          # MongoDB connection, collections, index init
│   ├── requirements.txt     # Pinned Python dependencies
│   └── .env.example         # Template for environment variables
├── frontend/
│   ├── src/
│   │   ├── api.js           # Axios instance with JWT interceptor
│   │   ├── context/AuthContext.jsx  # Auth state management
│   │   ├── components/
│   │   │   ├── Navbar.jsx   # Navigation with auth-aware links
│   │   │   └── ProductCard.jsx  # Product card with price + Buy Now
│   │   ├── pages/
│   │   │   ├── Home.jsx     # Search UI + product grid
│   │   │   ├── Login.jsx    # Login form
│   │   │   └── Signup.jsx   # Signup form
│   │   ├── App.jsx          # Router + layout
│   │   ├── main.jsx         # Entry point
│   │   └── index.css        # Full design system
│   ├── index.html           # Main entry point
│   ├── vercel.json          # SPA rewrite + security headers
│   └── package.json
├── .gitignore
└── README.md
```

## How Search Works

### Data Flow

```
User submits query
  → Frontend sends GET /search?q=basmati+rice
  → Backend checks MongoDB search_cache (1hr TTL)
  → If cache miss: calls SerpAPI Google Shopping (gl=in, hl=en)
  → Filters results to target stores only
  → Uses extracted_price (numeric) for accurate pricing
  → Builds clean store search URLs with trimmed product titles
  → Deduplicates results by title + store
  → Returns sorted list (cheapest first)
  → Caches results in MongoDB for future requests
```

### Price Extraction

SerpAPI returns two price fields:
- `price` — string like `"₹120"` or `"₹120 - ₹150"` (used for display)
- `extracted_price` — clean float like `120` (used for sorting and comparison)

The backend uses `extracted_price` as the source of truth. This avoids regex parsing errors on price ranges, unusual formatting, or missing currency symbols.

### Store Links

SerpAPI's `shopping_results` does not include direct store URLs. The backend:
1. Checks `inline_shopping_results` for direct store links (sponsored listings)
2. Falls back to constructing store search URLs with a cleaned product title
3. Strips noise from titles ("Pack of 2", "Best Seller", "Free Delivery", etc.)

### Caching

- First search for a query hits SerpAPI (~2s)
- Results cached in MongoDB `search_cache` collection with 1-hour TTL
- Repeat searches return instantly (~10ms)
- Drop cache: `db.search_cache.drop()`

## How Affiliate Monetization Works

### Affiliate Architecture

The platform uses a context-aware affiliate routing system:
- **Amazon Stores**: Generates Amazon Associates affiliate links securely using the Amazon Tracking ID stored in the backend.
- **Other Stores (Flipkart, Myntra, BigBasket, etc.)**: Generates EarnKaro affiliate links using the stored EarnKaro ID.
- **Extensibility**: The system dynamically loads affiliate configurations from the database (`affiliate_stores`), allowing the easy addition of Impact, Admitad, or other networks in the future.

### Earning Commission & Tracking

When a user clicks "Buy Now":
1. The frontend hits a backend redirect endpoint (`/api/affiliate/redirect`).
2. When the database is reachable, the backend logs the click in the `click_tracking` table (product, store, and device metadata) in the background. If it isn't (for example `INSFORGE_API_KEY` is missing or InsForge is down), the click isn't logged but the redirect still happens.
3. The backend generates the affiliate link based on the specific store and issues an HTTP 302 redirect.
4. The link includes `rel="nofollow sponsored"` attributes and opens in a new tab for SEO compliance.
5. If the user makes a purchase within the affiliate cookie window (typically 24 hours), you earn a commission.

### Admin Panel Management
Administrators can securely manage the affiliate infrastructure:
- Configure Amazon Tracking ID and EarnKaro Affiliate ID.
- Toggle individual affiliate links or completely disable monetization.
- Review click tracking reports (Total clicks, clicks by store, top products, etc.).

## Local Development

### Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB Atlas account (free tier works)
- SerpAPI account (optional — mock data fallback available)

### Backend

```bash
cd backend
pip install -r requirements.txt
```

Create `backend/.env`:

```env
MONGODB_URI=mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/<db>?retryWrites=true&w=majority
JWT_SECRET=<generate-a-random-64-char-hex-string>
SERPAPI_API_KEY=              # Optional — falls back to mock data if empty
FRONTEND_URL=http://localhost:5173
ENVIRONMENT=development
```

Start the server:

```bash
uvicorn main:app --reload
```

Backend runs at `http://127.0.0.1:8000`. Swagger UI at `/docs`.

### Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the dev server:

```bash
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Deployment

### Backend → Render

1. Go to [render.com](https://render.com) → **New Web Service**
2. Connect your GitHub repo
3. Settings:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn main:app -w 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT`
4. Set environment variables:

| Key | Value |
|-----|-------|
| `MONGODB_URI` | Your MongoDB Atlas connection string |
| `JWT_SECRET` | A strong random secret (64+ chars) |
| `SERPAPI_API_KEY` | Your SerpAPI key |
| `FRONTEND_URL` | Your Vercel URL (e.g., `https://tol-mol-ke-bol.vercel.app`) |
| `ENVIRONMENT` | `production` |

> **Note:** Use `-w 2` workers for Render free tier (512MB RAM). More workers will cause OOM kills.

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) → **New Project** → Import from GitHub
2. Settings:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
3. Set environment variables:

| Key | Value |
|-----|-------|
| `VITE_API_BASE_URL` | Your Render URL (e.g., `https://tol-mol-ke-bol.onrender.com`) |

### MongoDB Atlas

1. Create a free cluster at [cloud.mongodb.com](https://cloud.mongodb.com)
2. **Network Access** → Add IP `0.0.0.0/0` (allow from anywhere for Render)
3. **Database Access** → Create a user with read/write permissions
4. Copy the connection string into `MONGODB_URI`
5. The backend auto-creates indexes on startup (unique email, search cache TTL)

## Environment Variables

### Backend

| Variable | Required | Description |
|----------|----------|-------------|
| `MONGODB_URI` | Yes | MongoDB Atlas connection string |
| `JWT_SECRET` | Yes | Secret key for signing JWT tokens (64+ char hex string) |
| `SERPAPI_API_KEY` | No | SerpAPI key (falls back to mock data if empty) |
| `FRONTEND_URL` | Yes | Frontend URL for CORS (e.g., `https://tol-mol-ke-bol.vercel.app`) |
| `ENVIRONMENT` | No | `production` or `development` (default: `development`) |
| `DB_NAME` | No | MongoDB database name (default: `tol_mol_ke_bol`) |

### Frontend

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_API_BASE_URL` | Yes | Backend API URL (e.g., `https://tol-mol-ke-bol.onrender.com`) |

## API Endpoints

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | Health check |
| GET | `/search?q=rice` | No | Search & compare prices (max 200 chars) |
| POST | `/api/auth/signup` | No | Create account (name, email, password) |
| POST | `/api/auth/login` | No | Log in, returns JWT + user info |
| GET | `/api/auth/me` | Yes | Get current user profile |

## Security Measures

- **JWT Secret Validation** — Backend crashes on startup if `JWT_SECRET` is missing or is the default value
- **Email Uniqueness** — MongoDB unique index on `users.email` prevents duplicate accounts
- **Query Length Limit** — Search queries capped at 200 characters
- **CORS Restrictions** — Only allows the configured `FRONTEND_URL` in production
- **Security Headers** — Vercel config sets `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`
- **Request Cancellation** — Frontend cancels stale requests to prevent race conditions
- **Error Handling** — SerpAPI network errors return empty results instead of crashing

## Performance Optimizations

| Optimization | Before | After |
|-------------|--------|-------|
| SerpAPI call | Blocking `requests.get()` | Async `httpx.AsyncClient` |
| Repeat searches | ~2s (fresh API call) | ~10ms (MongoDB cache) |
| Stale requests | Both resolve, last wins | AbortController cancels old |
| Price parsing | Regex on string `price` | Direct `extracted_price` float |
| Product titles | Full SEO spam in URLs | Clean noise-stripped queries |
| React keys | Array index (unstable) | `store-title-index` (stable) |
| datetime | Deprecated `utcnow()` | `datetime.now(timezone.utc)` |

## Known Limitations

- **SerpAPI Coverage** — Quick commerce platforms (Blinkit, Zepto, Instamart) have limited Google Shopping catalog in India. Some searches may not return results for all stores.
- **Search URLs, Not Product URLs** — "Buy Now" redirects to the store's search page with a cleaned query, not the exact product page. This is because SerpAPI does not provide direct store product URLs.
- **Affiliate Cookie Duration** — Affiliate cookies (Amazon, EarnKaro) have strict durations (often 24 hours). If a user returns after that window, no commission is earned.
- **Rate Limits** — SerpAPI has usage limits. No rate limiting is implemented on the backend yet.
- **No Email Validation** — Signup accepts any string as email (no server-side format validation).

## License

This project is for personal use.
