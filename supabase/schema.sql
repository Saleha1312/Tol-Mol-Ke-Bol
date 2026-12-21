-- Tol Mol Ke Bol: full Supabase schema (replaces the InsForge migrations/).
-- Run once in Supabase: SQL Editor -> New query -> paste -> Run.
-- Safe to re-run.
--
-- Access model: the FastAPI backend uses the service_role (secret) key, which
-- bypasses RLS. RLS is on with no anon/authenticated policies, so the public
-- anon key used by the frontend (for login only) cannot read or write these
-- tables.

-- 1. Tables ---------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.search_cache (
    query     TEXT PRIMARY KEY,
    results   JSONB NOT NULL,
    cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.affiliate_stores (
    id                  SERIAL PRIMARY KEY,
    store_name          TEXT NOT NULL UNIQUE,
    affiliate_type      TEXT NOT NULL,
    affiliate_base_url  TEXT NOT NULL,
    status              BOOLEAN NOT NULL DEFAULT true,
    priority            INTEGER NOT NULL DEFAULT 0,
    tracking_parameters JSONB DEFAULT '{}'::jsonb,
    category            TEXT NOT NULL DEFAULT 'Marketplaces',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.click_tracking (
    id                SERIAL PRIMARY KEY,
    user_id           TEXT,
    product           TEXT NOT NULL,
    store             TEXT NOT NULL,
    category          TEXT,
    device            TEXT,
    referral_source   TEXT,
    affiliate_network TEXT,
    click_value       NUMERIC DEFAULT 0.0,
    redirect_strategy TEXT,
    search_query      TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
-- Columns the redirect handler writes (missing from the InsForge schema).
ALTER TABLE public.click_tracking ADD COLUMN IF NOT EXISTS redirect_strategy TEXT;
ALTER TABLE public.click_tracking ADD COLUMN IF NOT EXISTS search_query TEXT;
CREATE INDEX IF NOT EXISTS click_tracking_created_at_idx ON public.click_tracking (created_at);

CREATE TABLE IF NOT EXISTS public.affiliate_settings (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO public.affiliate_settings (key, value) VALUES
    ('amazon_tracking_id', 'saleha1312-21'),
    ('earnkaro_affiliate_id', '5181614')
ON CONFLICT (key) DO NOTHING;

-- 2. Row Level Security: on, no public policies --------------------------

ALTER TABLE public.search_cache       ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.affiliate_stores   ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.click_tracking     ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.affiliate_settings ENABLE ROW LEVEL SECURITY;

-- Table privileges: only the backend's service_role may use the tables.
-- (New Supabase projects don't grant API roles access to tables by default.)
GRANT USAGE ON SCHEMA public TO service_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON
    public.search_cache, public.affiliate_stores,
    public.click_tracking, public.affiliate_settings
TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO service_role;
REVOKE ALL ON
    public.search_cache, public.affiliate_stores,
    public.click_tracking, public.affiliate_settings
FROM anon, authenticated;

-- 3. Reports function (Admin page) ---------------------------------------

CREATE OR REPLACE FUNCTION public.get_reports()
RETURNS JSON AS $$
DECLARE
    result JSON;
    v_total_clicks BIGINT;
    v_active_stores BIGINT;
    v_clicks_by_store JSON;
    v_clicks_by_network JSON;
    v_top_products JSON;
    v_top_categories JSON;
BEGIN
    -- Total clicks
    SELECT COUNT(*) INTO v_total_clicks FROM public.click_tracking;

    -- Active stores
    SELECT COUNT(*) INTO v_active_stores FROM public.affiliate_stores WHERE status = true;

    -- Clicks by store
    SELECT COALESCE(json_agg(row_to_json(t)), '[]'::json)
    INTO v_clicks_by_store
    FROM (
        SELECT store, COUNT(*) as clicks
        FROM public.click_tracking
        GROUP BY store
        ORDER BY clicks DESC
        LIMIT 15
    ) t;

    -- Clicks by affiliate network
    SELECT COALESCE(json_agg(row_to_json(t)), '[]'::json)
    INTO v_clicks_by_network
    FROM (
        SELECT COALESCE(affiliate_network, 'EarnKaro') as network,
               COUNT(*) as clicks,
               COALESCE(SUM(click_value), COUNT(*) * 10.0) as estimated_revenue
        FROM public.click_tracking
        GROUP BY COALESCE(affiliate_network, 'EarnKaro')
    ) t;

    -- Top products
    SELECT COALESCE(json_agg(row_to_json(t)), '[]'::json)
    INTO v_top_products
    FROM (
        SELECT product, store, COALESCE(category, 'General') as category, COUNT(*) as clicks
        FROM public.click_tracking
        GROUP BY product, store, COALESCE(category, 'General')
        ORDER BY clicks DESC
        LIMIT 15
    ) t;

    -- Top categories
    SELECT COALESCE(json_agg(row_to_json(t)), '[]'::json)
    INTO v_top_categories
    FROM (
        SELECT COALESCE(category, 'General') as category, COUNT(*) as clicks
        FROM public.click_tracking
        GROUP BY COALESCE(category, 'General')
        ORDER BY clicks DESC
    ) t;

    -- Build final result
    result := json_build_object(
        'total_clicks', v_total_clicks,
        'active_stores', v_active_stores,
        'clicks_by_store', v_clicks_by_store,
        'clicks_by_network', v_clicks_by_network,
        'top_products', v_top_products,
        'top_categories', v_top_categories
    );

    RETURN result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER SET search_path = public;

REVOKE ALL ON FUNCTION public.get_reports() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.get_reports() TO service_role;

-- 4. Stores are seeded from backend/stores_catalog.py:
--      cd backend && python sync_stores.py
