-- Tol Mol Ke Bol: Reports RPC function
-- Run via: npx @insforge/cli db query < migrations/002_reports_rpc.sql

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
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Grant execute to anon and authenticated
GRANT EXECUTE ON FUNCTION public.get_reports() TO anon;
GRANT EXECUTE ON FUNCTION public.get_reports() TO authenticated;
GRANT EXECUTE ON FUNCTION public.get_reports() TO service_role;
