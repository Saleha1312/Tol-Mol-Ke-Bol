# AGENTS.md

## Supabase backend

This project uses [Supabase](https://supabase.com) for its Postgres database and authentication (it moved off InsForge, which is shutting down).

- **Schema:** `supabase/schema.sql` is the single source of truth. Run it in the Supabase SQL Editor; it is safe to re-run. `migrations/` holds the old InsForge history and is not used.
- **Backend:** `backend/supabase_client.py` talks to Supabase's REST API (PostgREST) with the service_role / secret key. That key bypasses RLS and must never reach the frontend.
- **Frontend:** `frontend/src/supabase.js` uses the public anon key for Auth only. All tables have RLS on with no anon/authenticated policies.
- **Credentials:** backend reads `backend/.env`; frontend reads `frontend/.env.local`. Never hardcode or commit keys.

Key patterns:

- Inserts take an array of records: `client.insert("table", records=[{...}])`.
- Upserts need `on_conflict="<unique column>"` unless the conflict target is the primary key.
- The database is optional on the request path: search and Buy Now must keep working if Supabase is slow or unreachable.
