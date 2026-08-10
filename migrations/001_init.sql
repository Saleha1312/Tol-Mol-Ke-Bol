-- Tol Mol Ke Bol: Initial schema + seed data
-- Run via: npx @insforge/cli db query < migrations/001_init.sql

-- 1. Base tables
CREATE TABLE IF NOT EXISTS public.search_cache (
    query TEXT PRIMARY KEY,
    results JSONB NOT NULL,
    cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.affiliate_stores (
    id SERIAL PRIMARY KEY,
    store_name TEXT NOT NULL UNIQUE,
    affiliate_type TEXT NOT NULL,
    affiliate_base_url TEXT NOT NULL,
    status BOOLEAN NOT NULL DEFAULT true,
    priority INTEGER NOT NULL DEFAULT 0,
    tracking_parameters JSONB DEFAULT '{}'::jsonb,
    category TEXT NOT NULL DEFAULT 'Marketplaces',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.click_tracking (
    id SERIAL PRIMARY KEY,
    user_id TEXT,
    product TEXT NOT NULL,
    store TEXT NOT NULL,
    category TEXT,
    device TEXT,
    referral_source TEXT,
    affiliate_network TEXT,
    click_value NUMERIC DEFAULT 0.0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.affiliate_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Drop check constraint if it exists
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'affiliate_stores_affiliate_type_check'
    ) THEN
        ALTER TABLE public.affiliate_stores DROP CONSTRAINT affiliate_stores_affiliate_type_check;
    END IF;
END $$;

-- 3. Default settings
INSERT INTO public.affiliate_settings (key, value) VALUES
('amazon_tracking_id', 'tolmolkebol-21'),
('earnkaro_affiliate_id', '')
ON CONFLICT (key) DO NOTHING;

-- 4. Clean up non-whitelisted stores
DELETE FROM public.affiliate_stores
WHERE store_name NOT IN (
    'Amazon', 'Flipkart', 'Meesho', 'Myntra', 'AJIO', 'Tata Cliq',
    'Croma', 'Reliance Digital', 'Dell', 'HP', 'Acer', 'Realme', 'Oppo', 'Boat', 'Noise', 'Mivi', 'Havells',
    'Pepperfry', 'Decathlon', 'FirstCry',
    'HealthKart', 'Nutrabay', 'MuscleBlaze', 'Neuherbs', 'HK Vitals', 'PharmEasy', 'Netmeds',
    'Foxtale', 'Dot & Key', 'Bella Vita', 'WOW Skin Science', 'Plum', 'VLCC', 'Sugar', 'Swiss Beauty', 'Sirona', 'Conscious Chemist', 'COSIQ', 'Asaya',
    'Levi''s', 'Libas', 'Campus', 'Beyoung', 'DailyObjects', 'The Man Company', 'XYXX',
    'BigBasket', 'Blinkit', 'Zepto', 'Swiggy Instamart', 'JioMart'
);

-- 5. Seed / Update all 51 stores
INSERT INTO public.affiliate_stores (store_name, affiliate_type, affiliate_base_url, category, priority) VALUES
-- MARKETPLACES (6)
('Amazon', 'Amazon', 'https://www.amazon.in/s?k=', 'Marketplaces', 100),
('Flipkart', 'EarnKaro', 'https://www.flipkart.com/search?q=', 'Marketplaces', 95),
('Meesho', 'EarnKaro', 'https://www.meesho.com/search?q=', 'Marketplaces', 90),
('Myntra', 'EarnKaro', 'https://www.myntra.com/', 'Marketplaces', 85),
('AJIO', 'EarnKaro', 'https://www.ajio.com/search/?text=', 'Marketplaces', 80),
('Tata Cliq', 'EarnKaro', 'https://www.tatacliq.com/search/?searchCategory=all&text=', 'Marketplaces', 75),

-- ELECTRONICS (11)
('Croma', 'EarnKaro', 'https://www.croma.com/search/?q=', 'Electronics', 90),
('Reliance Digital', 'EarnKaro', 'https://www.reliancedigital.in/search?q=', 'Electronics', 88),
('Dell', 'EarnKaro', 'https://www.dell.com/en-in/search/', 'Electronics', 85),
('HP', 'EarnKaro', 'https://www.hp.com/in-en/shop/catalogsearch/result/?q=', 'Electronics', 85),
('Acer', 'EarnKaro', 'https://store.acer.com/en-in/catalogsearch/result/?q=', 'Electronics', 80),
('Realme', 'EarnKaro', 'https://www.realme.com/in/search?query=', 'Electronics', 82),
('Oppo', 'EarnKaro', 'https://www.oppo.com/in/search/?q=', 'Electronics', 82),
('Boat', 'EarnKaro', 'https://www.boat-lifestyle.com/search?q=', 'Electronics', 85),
('Noise', 'EarnKaro', 'https://www.gonoise.com/search?q=', 'Electronics', 80),
('Mivi', 'EarnKaro', 'https://www.mivi.in/search?q=', 'Electronics', 78),
('Havells', 'EarnKaro', 'https://www.havells.com/search?q=', 'Electronics', 80),

-- HOME (1)
('Pepperfry', 'EarnKaro', 'https://www.pepperfry.com/site_product/search?q=', 'Home', 85),

-- SPORTS (1)
('Decathlon', 'EarnKaro', 'https://www.decathlon.in/search?query=', 'Sports', 90),

-- BABY (1)
('FirstCry', 'EarnKaro', 'https://www.firstcry.com/search?q=', 'Baby', 90),

-- HEALTH (7)
('HealthKart', 'EarnKaro', 'https://www.healthkart.com/search?searchTerm=', 'Health', 90),
('Nutrabay', 'EarnKaro', 'https://nutrabay.com/search?q=', 'Health', 85),
('MuscleBlaze', 'EarnKaro', 'https://www.muscleblaze.com/search?searchTerm=', 'Health', 88),
('Neuherbs', 'EarnKaro', 'https://www.neuherbs.com/search?q=', 'Health', 80),
('HK Vitals', 'EarnKaro', 'https://www.hkvitals.com/search?searchTerm=', 'Health', 82),
('PharmEasy', 'EarnKaro', 'https://pharmeasy.in/search/all?name=', 'Health', 88),
('Netmeds', 'EarnKaro', 'https://www.netmeds.com/catalogsearch/result?q=', 'Health', 88),

-- BEAUTY (12)
('Foxtale', 'EarnKaro', 'https://foxtale.in/search?q=', 'Beauty', 85),
('Dot & Key', 'EarnKaro', 'https://www.dotandkey.com/search?q=', 'Beauty', 85),
('Bella Vita', 'EarnKaro', 'https://bellavitaorganic.com/search?q=', 'Beauty', 82),
('WOW Skin Science', 'EarnKaro', 'https://www.buywow.in/search?q=', 'Beauty', 85),
('Plum', 'EarnKaro', 'https://plumgoodness.com/search?q=', 'Beauty', 85),
('VLCC', 'EarnKaro', 'https://vlccpersonalcare.com/search?q=', 'Beauty', 80),
('Sugar', 'EarnKaro', 'https://in.sugarcosmetics.com/search?q=', 'Beauty', 85),
('Swiss Beauty', 'EarnKaro', 'https://swissbeauty.in/search?q=', 'Beauty', 82),
('Sirona', 'EarnKaro', 'https://www.thesirona.com/search?q=', 'Beauty', 80),
('Conscious Chemist', 'EarnKaro', 'https://consciouschemist.com/search?q=', 'Beauty', 78),
('COSIQ', 'EarnKaro', 'https://mycosiq.com/search?q=', 'Beauty', 78),
('Asaya', 'EarnKaro', 'https://asaya.in/search?q=', 'Beauty', 78),

-- FASHION (7)
('Levi''s', 'EarnKaro', 'https://www.levi.in/search?q=', 'Fashion', 88),
('Libas', 'EarnKaro', 'https://www.libas.in/search?q=', 'Fashion', 85),
('Campus', 'EarnKaro', 'https://www.campusshoes.com/search?q=', 'Fashion', 85),
('Beyoung', 'EarnKaro', 'https://www.beyoung.in/search?q=', 'Fashion', 82),
('DailyObjects', 'EarnKaro', 'https://www.dailyobjects.com/search?q=', 'Fashion', 82),
('The Man Company', 'EarnKaro', 'https://www.themancompany.com/search?q=', 'Fashion', 85),
('XYXX', 'EarnKaro', 'https://xyxxcrew.com/search?q=', 'Fashion', 82),

-- GROCERY (5)
('BigBasket', 'EarnKaro', 'https://www.bigbasket.com/ps/?q=', 'Grocery', 92),
('Blinkit', 'EarnKaro', 'https://blinkit.com/s/?q=', 'Grocery', 92),
('Zepto', 'EarnKaro', 'https://www.zeptonow.com/search?q=', 'Grocery', 92),
('Swiggy Instamart', 'EarnKaro', 'https://www.swiggy.com/instamart/search?custom_back=true&query=', 'Grocery', 90),
('JioMart', 'EarnKaro', 'https://www.jiomart.com/search/', 'Grocery', 88)

ON CONFLICT (store_name) DO UPDATE SET
    category = EXCLUDED.category,
    affiliate_type = EXCLUDED.affiliate_type,
    affiliate_base_url = EXCLUDED.affiliate_base_url,
    priority = EXCLUDED.priority;

-- 6. Enable RLS (optional, but recommended for InsForge)
ALTER TABLE public.search_cache ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.affiliate_stores ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.click_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.affiliate_settings ENABLE ROW LEVEL SECURITY;

-- Allow anon read access to affiliate_stores and settings (public data)
CREATE POLICY "anon_can_read_affiliate_stores" ON public.affiliate_stores
    FOR SELECT TO anon USING (true);

CREATE POLICY "anon_can_read_affiliate_settings" ON public.affiliate_settings
    FOR SELECT TO anon USING (true);

-- Allow authenticated full access (admin operations via API key bypass RLS anyway)
CREATE POLICY "authenticated_full_access_affiliate_stores" ON public.affiliate_stores
    FOR ALL TO authenticated USING (true) WITH CHECK (true);

CREATE POLICY "authenticated_full_access_affiliate_settings" ON public.affiliate_settings
    FOR ALL TO authenticated USING (true) WITH CHECK (true);

CREATE POLICY "authenticated_full_access_click_tracking" ON public.click_tracking
    FOR ALL TO authenticated USING (true) WITH CHECK (true);

CREATE POLICY "authenticated_full_access_search_cache" ON public.search_cache
    FOR ALL TO authenticated USING (true) WITH CHECK (true);

-- Allow service_role full access (API key bypasses RLS, but policies exist for completeness)
CREATE POLICY "service_role_full_access_all" ON public.affiliate_stores
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_full_access_settings" ON public.affiliate_settings
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_full_access_tracking" ON public.click_tracking
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_full_access_cache" ON public.search_cache
    FOR ALL TO service_role USING (true) WITH CHECK (true);
