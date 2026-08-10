-- Migration: create-search-cache-table
CREATE TABLE IF NOT EXISTS public.search_cache (
    query TEXT PRIMARY KEY,
    results JSONB NOT NULL,
    cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
