-- Migration: create-affiliate-tables

CREATE TABLE IF NOT EXISTS public.affiliate_stores (
    id SERIAL PRIMARY KEY,
    store_name TEXT NOT NULL UNIQUE,
    affiliate_type TEXT NOT NULL CHECK (affiliate_type IN ('Amazon', 'EarnKaro')),
    affiliate_base_url TEXT NOT NULL,
    status BOOLEAN NOT NULL DEFAULT true,
    priority INTEGER NOT NULL DEFAULT 0,
    tracking_parameters JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.click_tracking (
    id SERIAL PRIMARY KEY,
    user_id UUID,
    product TEXT NOT NULL,
    store TEXT NOT NULL,
    category TEXT,
    device TEXT,
    referral_source TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.affiliate_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Insert default settings
INSERT INTO public.affiliate_settings (key, value) VALUES
('amazon_tracking_id', ''),
('earnkaro_affiliate_id', '')
ON CONFLICT (key) DO NOTHING;

-- Insert default stores based on the user's list
INSERT INTO public.affiliate_stores (store_name, affiliate_type, affiliate_base_url) VALUES
('Amazon', 'Amazon', 'https://www.amazon.in/s?k='),
('Flipkart', 'EarnKaro', 'https://www.flipkart.com/search?q='),
('Myntra', 'EarnKaro', 'https://www.myntra.com/'),
('AJIO', 'EarnKaro', 'https://www.ajio.com/search/?text='),
('Meesho', 'EarnKaro', 'https://www.meesho.com/search?q='),
('Nykaa', 'EarnKaro', 'https://www.nykaa.com/search/result/?q='),
('BigBasket', 'EarnKaro', 'https://www.bigbasket.com/ps/?q='),
('Blinkit', 'EarnKaro', 'https://blinkit.com/s/?q='),
('Instamart', 'EarnKaro', 'https://www.swiggy.com/instamart/search?custom_back=true&query='),
('Zepto', 'EarnKaro', 'https://www.zeptonow.com/search?q='),
('Tata Cliq', 'EarnKaro', 'https://www.tatacliq.com/search/?searchCategory=all&text='),
('Reliance Digital', 'EarnKaro', 'https://www.reliancedigital.in/search?q='),
('Croma', 'EarnKaro', 'https://www.croma.com/search/?q='),
('FirstCry', 'EarnKaro', 'https://www.firstcry.com/search?q='),
('Decathlon', 'EarnKaro', 'https://www.decathlon.in/search?query='),
('Vijay Sales', 'EarnKaro', 'https://www.vijaysales.com/search?q='),
('JioMart', 'EarnKaro', 'https://www.jiomart.com/search/'),
('IKEA India', 'EarnKaro', 'https://www.ikea.com/in/en/search/?q='),
('Snapdeal', 'EarnKaro', 'https://www.snapdeal.com/search?keyword=')
ON CONFLICT (store_name) DO NOTHING;
