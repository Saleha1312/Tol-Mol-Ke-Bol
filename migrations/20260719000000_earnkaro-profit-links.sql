-- Migration: earnkaro-profit-links
-- Buy Now now redirects to pre-generated EarnKaro profit links (bitli.in /
-- fktr.in / myntr.it / ajiio.in). affiliate_base_url stores the profit link
-- itself. Every store without an EarnKaro affiliate link is removed —
-- including Amazon, BigBasket, Blinkit, Zepto, Swiggy Instamart, JioMart,
-- Pepperfry, PharmEasy, VLCC, Sirona, Mivi, Campus, Beyoung.

-- 1. Full resync: only affiliate-linked stores are authorized.
DELETE FROM public.affiliate_stores;

-- Cached search results still reference removed stores (Amazon, BigBasket,
-- Blinkit, Zepto...) — flush so fresh searches only surface partner stores.
DELETE FROM public.search_cache;

-- 2. Seed every EarnKaro-linked store. status=true, affiliate_type='EarnKaro'.
INSERT INTO public.affiliate_stores (store_name, affiliate_type, affiliate_base_url, category, priority, status) VALUES
-- MARKETPLACES
('Flipkart', 'EarnKaro', 'https://fktr.in/ea52t9A', 'Marketplaces', 100, true),
('Myntra', 'EarnKaro', 'https://myntr.it/brCcD4D', 'Marketplaces', 96, true),
('Meesho', 'EarnKaro', 'https://bitli.in/PjPutDj', 'Marketplaces', 94, true),
('AJIO', 'EarnKaro', 'https://ajiio.in/7gUkBQo', 'Marketplaces', 92, true),
('Tata Cliq', 'EarnKaro', 'https://bitli.in/oOctlc2', 'Marketplaces', 90, true),
('Shopsy', 'EarnKaro', 'https://bitli.in/xEllTPv', 'Marketplaces', 88, true),
('Moglix', 'EarnKaro', 'https://bitli.in/QNVjCfs', 'Marketplaces', 80, true),
('The Luxury Closet', 'EarnKaro', 'https://bitli.in/bdQSYSQ', 'Marketplaces', 75, true),
('IGP', 'EarnKaro', 'https://bitli.in/xzUzqhN', 'Marketplaces', 70, true),
-- ELECTRONICS
('Croma', 'EarnKaro', 'https://bitli.in/sxUXh17', 'Electronics', 90, true),
('Reliance Digital', 'EarnKaro', 'https://bitli.in/s9gfugc', 'Electronics', 88, true),
('Dell', 'EarnKaro', 'https://bitli.in/i8t6Pzx', 'Electronics', 85, true),
('HP', 'EarnKaro', 'https://bitli.in/ySZPSA6', 'Electronics', 85, true),
('Acer', 'EarnKaro', 'https://bitli.in/5usvo5V', 'Electronics', 83, true),
('Realme', 'EarnKaro', 'https://bitli.in/2apu405', 'Electronics', 83, true),
('Oppo', 'EarnKaro', 'https://bitli.in/wqFfnJL', 'Electronics', 83, true),
('Boat', 'EarnKaro', 'https://bitli.in/jHW11eh', 'Electronics', 85, true),
('Noise', 'EarnKaro', 'https://bitli.in/WUuqkRl', 'Electronics', 82, true),
('Havells', 'EarnKaro', 'https://bitli.in/gncDk6M', 'Electronics', 80, true),
('Dyson', 'EarnKaro', 'https://bitli.in/h20Qee1', 'Electronics', 80, true),
-- BEAUTY & PERSONAL CARE
('Dot & Key', 'EarnKaro', 'https://bitli.in/x0lb0ZG', 'Beauty', 88, true),
('mCaffeine', 'EarnKaro', 'https://bitli.in/zN580h0', 'Beauty', 85, true),
('The Derma Co', 'EarnKaro', 'https://bitli.in/U4GnB30', 'Beauty', 85, true),
('Plum', 'EarnKaro', 'https://bitli.in/xO9T7Y2', 'Beauty', 85, true),
('Foxtale', 'EarnKaro', 'https://bitli.in/luNY6ss', 'Beauty', 85, true),
('Sugar', 'EarnKaro', 'https://bitli.in/9dqqmLc', 'Beauty', 85, true),
('Swiss Beauty', 'EarnKaro', 'https://bitli.in/FytEgve', 'Beauty', 83, true),
('WOW Skin Science', 'EarnKaro', 'https://bitli.in/rscCZVi', 'Beauty', 83, true),
('Bella Vita', 'EarnKaro', 'https://bitli.in/tD4nKc6', 'Beauty', 82, true),
('Aqualogica', 'EarnKaro', 'https://bitli.in/iIcHnhW', 'Beauty', 82, true),
('Hyphen', 'EarnKaro', 'https://bitli.in/yA8q0aA', 'Beauty', 80, true),
('Conscious Chemist', 'EarnKaro', 'https://bitli.in/OJcY39D', 'Beauty', 80, true),
('COSIQ', 'EarnKaro', 'https://bitli.in/97PX0Qw', 'Beauty', 78, true),
('Asaya', 'EarnKaro', 'https://bitli.in/0baNQjs', 'Beauty', 78, true),
('Soulflower', 'EarnKaro', 'https://bitli.in/agze2wl', 'Beauty', 78, true),
('Brillare', 'EarnKaro', 'https://bitli.in/kbGbU0z', 'Beauty', 78, true),
('Kindlife', 'EarnKaro', 'https://bitli.in/jBYkouC', 'Beauty', 76, true),
('The Man Company', 'EarnKaro', 'https://bitli.in/T301c75', 'Beauty', 82, true),
('Ustraa', 'EarnKaro', 'https://bitli.in/8gI3N9p', 'Beauty', 80, true),
('Yaan', 'EarnKaro', 'https://bitli.in/IG9MVeY', 'Beauty', 72, true),
('Sanfe', 'EarnKaro', 'https://bitli.in/017B61t', 'Beauty', 76, true),
('BBLUNT', 'EarnKaro', 'https://bitli.in/0ZQxuFE', 'Beauty', 76, true),
('Ghar Soaps', 'EarnKaro', 'https://bitli.in/Rpj2qJ0', 'Beauty', 74, true),
('Perfora', 'EarnKaro', 'https://bitli.in/qEOU5Bv', 'Beauty', 74, true),
('Beneude', 'EarnKaro', 'https://bitli.in/FmP8cPs', 'Beauty', 70, true),
('JiViSa', 'EarnKaro', 'https://bitli.in/h5hm0C7', 'Beauty', 70, true),
('Ounce', 'EarnKaro', 'https://bitli.in/LFDHI7W', 'Beauty', 70, true),
('Neesh', 'EarnKaro', 'https://bitli.in/h70hQmC', 'Beauty', 70, true),
('N4N Care', 'EarnKaro', 'https://bitli.in/o9HNsu4', 'Beauty', 68, true),
-- HEALTH & WELLNESS
('HealthKart', 'EarnKaro', 'https://bitli.in/uTAePFa', 'Health', 90, true),
('MuscleBlaze', 'EarnKaro', 'https://bitli.in/88YVA7D', 'Health', 88, true),
('Netmeds', 'EarnKaro', 'https://bitli.in/zSh5bgn', 'Health', 88, true),
('Truemeds', 'EarnKaro', 'https://bitli.in/kxY7ZJE', 'Health', 86, true),
('HK Vitals', 'EarnKaro', 'https://bitli.in/pTr7Fvb', 'Health', 84, true),
('HyugaLife', 'EarnKaro', 'https://bitli.in/Mdwit54', 'Health', 84, true),
('Nutrabay', 'EarnKaro', 'https://bitli.in/0ckpbRc', 'Health', 84, true),
('True Basics', 'EarnKaro', 'https://bitli.in/7l4t1rT', 'Health', 82, true),
('Neuherbs', 'EarnKaro', 'https://bitli.in/b1cPmY0', 'Health', 80, true),
('Zandu Care', 'EarnKaro', 'https://bitli.in/4WXr8H5', 'Health', 80, true),
('Kapiva', 'EarnKaro', 'https://bitli.in/7omtuEk', 'Health', 80, true),
('Kerala Ayurveda', 'EarnKaro', 'https://bitli.in/BDzkR1k', 'Health', 78, true),
('Luxury Ayurveda', 'EarnKaro', 'https://bitli.in/HP6nf2K', 'Health', 74, true),
('Gritzo', 'EarnKaro', 'https://bitli.in/GOa56Qu', 'Health', 76, true),
('Nutrioburst', 'EarnKaro', 'https://bitli.in/uuJvXNn', 'Health', 70, true),
('AGEasy', 'EarnKaro', 'https://bitli.in/4Fs8MCd', 'Health', 70, true),
('Fytika', 'EarnKaro', 'https://bitli.in/7t69qGA', 'Health', 70, true),
('Gabit', 'EarnKaro', 'https://bitli.in/mmExM6J', 'Health', 70, true),
('Neuro', 'EarnKaro', 'https://bitli.in/IsHCwmr', 'Health', 66, true),
-- GROCERY & FOOD
('True Elements', 'EarnKaro', 'https://bitli.in/kwp7fXU', 'Grocery', 82, true),
('Zoff', 'EarnKaro', 'https://bitli.in/pHm2f3t', 'Grocery', 78, true),
('Rage Coffee', 'EarnKaro', 'https://bitli.in/WlaZEVZ', 'Grocery', 78, true),
('City Gold Tea', 'EarnKaro', 'https://bitli.in/SW0U8po', 'Grocery', 70, true),
('Nutslane', 'EarnKaro', 'https://bitli.in/V1Wvz8S', 'Grocery', 70, true),
('Ramam Seeds', 'EarnKaro', 'https://bitli.in/V33B8JB', 'Grocery', 68, true),
-- FASHION & ACCESSORIES
('Levi''s', 'EarnKaro', 'https://bitli.in/klyGF3b', 'Fashion', 88, true),
('Libas', 'EarnKaro', 'https://bitli.in/x1pqfLH', 'Fashion', 86, true),
('XYXX', 'EarnKaro', 'https://bitli.in/OJ3kqhN', 'Fashion', 84, true),
('Neeman''s', 'EarnKaro', 'https://bitli.in/hN0ph1N', 'Fashion', 82, true),
('DailyObjects', 'EarnKaro', 'https://bitli.in/2MDhGEm', 'Fashion', 82, true),
('Mokobara', 'EarnKaro', 'https://bitli.in/KKMoVHJ', 'Fashion', 80, true),
('Jaypore', 'EarnKaro', 'https://bitli.in/Mt0CZEN', 'Fashion', 78, true),
('Linen Club', 'EarnKaro', 'https://bitli.in/XmiNavg', 'Fashion', 76, true),
('House of Koala', 'EarnKaro', 'https://bitli.in/YMLd3a3', 'Fashion', 74, true),
('STRCH', 'EarnKaro', 'https://bitli.in/7nScfVQ', 'Fashion', 72, true),
('Rigo', 'EarnKaro', 'https://bitli.in/255M6yu', 'Fashion', 72, true),
('Salty', 'EarnKaro', 'https://bitli.in/SDfg4r4', 'Fashion', 72, true),
('Tiara', 'EarnKaro', 'https://bitli.in/NfR1aar', 'Fashion', 70, true),
('Bagline', 'EarnKaro', 'https://bitli.in/B4s2Qc7', 'Fashion', 70, true),
('Hammel', 'EarnKaro', 'https://bitli.in/COUBWlT', 'Fashion', 70, true),
('XY Life', 'EarnKaro', 'https://bitli.in/gb61Mer', 'Fashion', 68, true),
-- BABY & KIDS
('FirstCry', 'EarnKaro', 'https://bitli.in/VDFCU4g', 'Baby', 90, true),
('Baby Forest', 'EarnKaro', 'https://bitli.in/xwu1qKa', 'Baby', 80, true),
('The Moms Co', 'EarnKaro', 'https://bitli.in/gwzjuHo', 'Baby', 80, true),
('Loop Hoop', 'EarnKaro', 'https://bitli.in/DxHs0EB', 'Baby', 68, true),
-- HOME
('Koparo', 'EarnKaro', 'https://bitli.in/7zO0ywg', 'Home', 78, true),
('BECO', 'EarnKaro', 'https://bitli.in/nbimgAs', 'Home', 76, true),
-- SPORTS
('Decathlon', 'EarnKaro', 'https://bitli.in/wv697VO', 'Sports', 90, true)

ON CONFLICT (store_name) DO UPDATE SET
    affiliate_type = EXCLUDED.affiliate_type,
    affiliate_base_url = EXCLUDED.affiliate_base_url,
    category = EXCLUDED.category,
    priority = EXCLUDED.priority,
    status = EXCLUDED.status;
