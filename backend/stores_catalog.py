"""Single source of truth for the authorized affiliate store directory.

Every store here has a pre-generated EarnKaro profit link (bitli.in / fktr.in /
myntr.it / ajiio.in). The Buy Now button redirects to that link directly so
every click is commission-tracked. Stores without an affiliate link are not
allowed on the platform.

Entry fields:
    key            - internal detection key (lowercase, alphanumeric)
    display        - store name shown in UI and stored in affiliate_stores
    category       - product category for filter pills
    priority       - redirect match ordering (higher first)
    search_url     - store search template for result links ("" = unknown,
                     fall back to the SerpAPI product link)
    aliases        - extra normalized tokens matched against the SerpAPI
                     source / hostname (key itself is always matched)

NOTE: Affiliate links and providers are sourced from affiliate_config.py
      (the single source of truth). Do NOT hardcode links here.
"""

from affiliate_config import STORE_AFFILIATE

STORES = [
    # ── MARKETPLACES ─────────────────────────────────────────────────────
    ("amazon", "Amazon", "Marketplaces", 100, "https://www.amazon.in/s?k={q}", []),
    ("flipkart", "Flipkart", "Marketplaces", 100, "https://www.flipkart.com/search?q={q}", []),
    ("myntra", "Myntra", "Marketplaces", 96, "https://www.myntra.com/search?q={q}", []),
    ("meesho", "Meesho", "Marketplaces", 94, "https://www.meesho.com/search?q={q}", []),
    ("ajio", "AJIO", "Marketplaces", 92, "https://www.ajio.com/search/?text={q}", []),
    ("tatacliq", "Tata Cliq", "Marketplaces", 90, "https://www.tatacliq.com/search/?searchCategory=all&text={q}", ["cliq"]),
    ("shopsy", "Shopsy", "Marketplaces", 88, "https://www.shopsy.in/search?q={q}", []),
    ("moglix", "Moglix", "Marketplaces", 80, "https://www.moglix.com/search?q={q}", []),
    ("theluxurycloset", "The Luxury Closet", "Marketplaces", 75, "https://theluxurycloset.com/search?q={q}", ["luxurycloset"]),
    ("igp", "IGP", "Marketplaces", 70, "https://www.igp.com/search?q={q}", []),

    # ── ELECTRONICS ──────────────────────────────────────────────────────
    ("croma", "Croma", "Electronics", 90, "https://www.croma.com/search/?q={q}", []),
    ("reliancedigital", "Reliance Digital", "Electronics", 88, "https://www.reliancedigital.in/search?q={q}", []),
    ("dell", "Dell", "Electronics", 85, "https://www.dell.com/en-in/search/{q}", []),
    ("hp", "HP", "Electronics", 85, "https://www.hp.com/in-en/shop/catalogsearch/result/?q={q}", []),
    ("acer", "Acer", "Electronics", 83, "https://store.acer.com/en-in/catalogsearch/result/?q={q}", []),
    ("realme", "Realme", "Electronics", 83, "https://www.realme.com/in/search?query={q}", []),
    ("oppo", "Oppo", "Electronics", 83, "https://www.oppo.com/in/search/?q={q}", []),
    ("boat", "Boat", "Electronics", 85, "https://www.boat-lifestyle.com/search?q={q}", ["boatlifestyle"]),
    ("noise", "Noise", "Electronics", 82, "https://www.gonoise.com/search?q={q}", ["gonoise"]),
    ("havells", "Havells", "Electronics", 80, "https://www.havells.com/search?q={q}", []),
    ("dyson", "Dyson", "Electronics", 80, "", []),

    # ── BEAUTY & PERSONAL CARE ───────────────────────────────────────────
    ("dotandkey", "Dot & Key", "Beauty", 88, "https://www.dotandkey.com/search?q={q}", []),
    ("mcaffeine", "mCaffeine", "Beauty", 85, "https://www.mcaffeine.com/search?q={q}", []),
    ("thedermaco", "The Derma Co", "Beauty", 85, "https://thedermaco.com/search?q={q}", ["dermaco"]),
    ("plumgoodness", "Plum", "Beauty", 85, "https://plumgoodness.com/search?q={q}", ["plum"]),
    ("foxtale", "Foxtale", "Beauty", 85, "https://foxtale.in/search?q={q}", []),
    ("sugarcosmetics", "Sugar", "Beauty", 85, "https://in.sugarcosmetics.com/search?q={q}", ["sugar"]),
    ("swissbeauty", "Swiss Beauty", "Beauty", 83, "https://swissbeauty.in/search?q={q}", []),
    ("buywow", "WOW Skin Science", "Beauty", 83, "https://www.buywow.in/search?q={q}", ["wowskinscience", "wowskin"]),
    ("bellavita", "Bella Vita", "Beauty", 82, "https://bellavitaorganic.com/search?q={q}", ["bellavitaorganic"]),
    ("aqualogica", "Aqualogica", "Beauty", 82, "https://aqualogica.in/search?q={q}", []),
    ("hyphen", "Hyphen", "Beauty", 80, "https://letshyphen.com/search?q={q}", ["letshyphen"]),
    ("consciouschemist", "Conscious Chemist", "Beauty", 80, "https://consciouschemist.com/search?q={q}", []),
    ("mycosiq", "COSIQ", "Beauty", 78, "https://mycosiq.com/search?q={q}", ["cosiq"]),
    ("asaya", "Asaya", "Beauty", 78, "https://asaya.in/search?q={q}", []),
    ("soulflower", "Soulflower", "Beauty", 78, "https://www.soulflower.biz/search?q={q}", []),
    ("brillare", "Brillare", "Beauty", 78, "https://www.brillare.co.in/search?q={q}", []),
    ("kindlife", "Kindlife", "Beauty", 76, "https://www.kindlife.in/search?q={q}", []),
    ("themancompany", "The Man Company", "Beauty", 82, "https://www.themancompany.com/search?q={q}", ["mancompany"]),
    ("ustraa", "Ustraa", "Beauty", 80, "https://www.ustraa.com/search?q={q}", []),
    ("yaan", "Yaan", "Beauty", 72, "", []),
    ("sanfe", "Sanfe", "Beauty", 76, "https://sanfe.in/search?q={q}", []),
    ("bblunt", "BBLUNT", "Beauty", 76, "https://bblunt.com/search?q={q}", []),
    ("gharsoaps", "Ghar Soaps", "Beauty", 74, "https://gharsoaps.com/search?q={q}", []),
    ("perfora", "Perfora", "Beauty", 74, "", []),
    ("beneude", "Beneude", "Beauty", 70, "", []),
    ("jivisa", "JiViSa", "Beauty", 70, "", []),
    ("ounce", "Ounce", "Beauty", 70, "", []),
    ("neesh", "Neesh", "Beauty", 70, "", []),
    ("n4n", "N4N Care", "Beauty", 68, "", ["n4ncare"]),

    # ── HEALTH & WELLNESS ────────────────────────────────────────────────
    ("healthkart", "HealthKart", "Health", 90, "https://www.healthkart.com/search?searchTerm={q}", []),
    ("muscleblaze", "MuscleBlaze", "Health", 88, "https://www.muscleblaze.com/search?searchTerm={q}", []),
    ("netmeds", "Netmeds", "Health", 88, "https://www.netmeds.com/catalogsearch/result?q={q}", []),
    ("truemeds", "Truemeds", "Health", 86, "https://www.truemeds.in/search?q={q}", []),
    ("hkvitals", "HK Vitals", "Health", 84, "https://www.hkvitals.com/search?searchTerm={q}", []),
    ("hyugalife", "HyugaLife", "Health", 84, "https://hyugalife.com/search?q={q}", ["hyuga"]),
    ("nutrabay", "Nutrabay", "Health", 84, "https://nutrabay.com/search?q={q}", []),
    ("truebasics", "True Basics", "Health", 82, "https://www.truebasics.com/search?searchTerm={q}", []),
    ("neuherbs", "Neuherbs", "Health", 80, "https://www.neuherbs.com/search?q={q}", []),
    ("zandu", "Zandu Care", "Health", 80, "https://zanducare.com/search?q={q}", ["zanducare"]),
    ("kapiva", "Kapiva", "Health", 80, "https://kapiva.in/search?q={q}", []),
    ("keralaayurveda", "Kerala Ayurveda", "Health", 78, "https://www.keralaayurveda.biz/search?q={q}", []),
    ("luxuryayurveda", "Luxury Ayurveda", "Health", 74, "", []),
    ("gritzo", "Gritzo", "Health", 76, "https://www.gritzo.com/search?searchTerm={q}", []),
    ("nutrioburst", "Nutrioburst", "Health", 70, "", []),
    ("ageasy", "AGEasy", "Health", 70, "", []),
    ("fytika", "Fytika", "Health", 70, "", []),
    ("gabit", "Gabit", "Health", 70, "https://gabit.com/search?q={q}", []),
    ("neuro", "Neuro", "Health", 66, "", []),

    # ── GROCERY & FOOD ───────────────────────────────────────────────────
    ("trueelements", "True Elements", "Grocery", 82, "https://www.true-elements.com/search?q={q}", []),
    ("zoff", "Zoff", "Grocery", 78, "https://zofffoods.com/search?q={q}", ["zofffoods"]),
    ("ragecoffee", "Rage Coffee", "Grocery", 78, "https://www.ragecoffee.com/search?q={q}", []),
    ("citygold", "City Gold Tea", "Grocery", 70, "", ["citygoldtea"]),
    ("nutslane", "Nutslane", "Grocery", 70, "", []),
    ("ramam", "Ramam Seeds", "Grocery", 68, "", ["ramamseeds"]),

    # ── FASHION & ACCESSORIES ────────────────────────────────────────────
    ("levi", "Levi's", "Fashion", 88, "https://www.levi.in/search?q={q}", ["levis"]),
    ("libas", "Libas", "Fashion", 86, "https://www.libas.in/search?q={q}", []),
    ("xyxx", "XYXX", "Fashion", 84, "https://xyxxcrew.com/search?q={q}", ["xyxxcrew"]),
    ("neemans", "Neeman's", "Fashion", 82, "https://neemans.com/search?q={q}", ["neeman"]),
    ("dailyobjects", "DailyObjects", "Fashion", 82, "https://www.dailyobjects.com/search?q={q}", []),
    ("mokobara", "Mokobara", "Fashion", 80, "https://mokobara.com/search?q={q}", []),
    ("jaypore", "Jaypore", "Fashion", 78, "https://www.jaypore.com/search?q={q}", []),
    ("linenclub", "Linen Club", "Fashion", 76, "", []),
    ("houseofkoala", "House of Koala", "Fashion", 74, "", []),
    ("strch", "STRCH", "Fashion", 72, "", []),
    ("rigo", "Rigo", "Fashion", 72, "", []),
    ("salty", "Salty", "Fashion", 72, "", []),
    ("tiara", "Tiara", "Fashion", 70, "", []),
    ("bagline", "Bagline", "Fashion", 70, "", []),
    ("hammel", "Hammel", "Fashion", 70, "", []),
    ("xylife", "XY Life", "Fashion", 68, "", []),

    # ── BABY & KIDS ──────────────────────────────────────────────────────
    ("firstcry", "FirstCry", "Baby", 90, "https://www.firstcry.com/search?q={q}", []),
    ("babyforest", "Baby Forest", "Baby", 80, "https://babyforest.in/search?q={q}", []),
    ("themomsco", "The Moms Co", "Baby", 80, "https://www.themomsco.com/search?q={q}", ["momsco"]),
    ("loophoop", "Loop Hoop", "Baby", 68, "", []),

    # ── HOME ─────────────────────────────────────────────────────────────
    ("koparo", "Koparo", "Home", 78, "https://www.koparoclean.com/search?q={q}", ["koparoclean"]),
    ("beco", "BECO", "Home", 76, "https://letsbeco.com/search?q={q}", ["letsbeco"]),

    # ── SPORTS ───────────────────────────────────────────────────────────
    ("decathlon", "Decathlon", "Sports", 90, "https://www.decathlon.in/search?query={q}", []),
]

# ── Derived lookups used by main.py ──────────────────────────────────────

TARGET_STORES = [s[0] for s in STORES]
STORE_DISPLAY_NAMES = {s[0]: s[1] for s in STORES}
STORE_CATEGORIES = {s[0]: s[2] for s in STORES}
STORE_PRIORITIES = {s[0]: s[3] for s in STORES}
STORE_URLS = {s[0]: s[4] for s in STORES if s[4]}
STORE_ALIASES = {s[0]: [s[0]] + s[5] for s in STORES}

# Affiliate links and providers sourced from affiliate_config.py
AFFILIATE_LINKS = {}
STORE_PROVIDERS = {}
for s in STORES:
    key = s[0]
    config = STORE_AFFILIATE.get(key, {})
    AFFILIATE_LINKS[key] = config.get("earnkaro_link") or config.get("search_template") or ""
    STORE_PROVIDERS[key] = config.get("provider", "earnkaro")
