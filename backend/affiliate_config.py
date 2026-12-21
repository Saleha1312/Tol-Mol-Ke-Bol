"""Central affiliate configuration — single source of truth.

Each store maps to:
    - earnkaro_link: EarnKaro profit link (homepage redirect)
    - search_template: Store search URL template with {q} placeholder
    - search_supported: Whether the store's EarnKaro link supports search params
    - provider: "amazon" or "earnkaro"

Flow:
    1. Amazon → search URL + Associates tag (product name searched)
    2. Stores with search_supported=True → EarnKaro link + search params
    3. Stores with search_supported=False → EarnKaro link (homepage fallback)
"""

# ── Amazon Associates ──────────────────────────────────────────────────

import os
AMAZON_TAG = os.getenv("AMAZON_ASSOCIATE_TAG", "saleha1312-21")
AMAZON_SEARCH_URL = f"https://www.amazon.in/s?k={{q}}&tag={AMAZON_TAG}"

# ── Store Affiliate Config ────────────────────────────────────────────
# To add a new store: just add an entry here. That's it.

STORE_AFFILIATE = {
    # ── MARKETPLACES ─────────────────────────────────────────────────
    "amazon": {
        "provider": "amazon",
        "earnkaro_link": None,
        "search_template": AMAZON_SEARCH_URL,
        "search_supported": True,
    },
    "flipkart": {
        "provider": "earnkaro",
        "earnkaro_link": "https://fktr.in/ea52t9A",
        "search_template": "https://www.flipkart.com/search?q={q}",
        "search_supported": False,
    },
    "myntra": {
        "provider": "earnkaro",
        "earnkaro_link": "https://myntr.it/brCcD4D",
        "search_template": "https://www.myntra.com/search?q={q}",
        "search_supported": False,
    },
    "meesho": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/PjPutDj",
        "search_template": "https://www.meesho.com/search?q={q}",
        "search_supported": False,
    },
    "ajio": {
        "provider": "earnkaro",
        "earnkaro_link": "https://ajiio.in/7gUkBQo",
        "search_template": "https://www.ajio.com/search/?text={q}",
        "search_supported": False,
    },
    "tatacliq": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/oOctlc2",
        "search_template": "https://www.tatacliq.com/search/?searchCategory=all&text={q}",
        "search_supported": False,
    },
    "shopsy": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/xEllTPv",
        "search_template": "https://www.shopsy.in/search?q={q}",
        "search_supported": False,
    },
    "moglix": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/QNVjCfs",
        "search_template": "https://www.moglix.com/search?q={q}",
        "search_supported": False,
    },
    "theluxurycloset": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/bdQSYSQ",
        "search_template": "https://theluxurycloset.com/search?q={q}",
        "search_supported": False,
    },
    "igp": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/xzUzqhN",
        "search_template": "https://www.igp.com/search?q={q}",
        "search_supported": False,
    },

    # ── ELECTRONICS ──────────────────────────────────────────────────
    "croma": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/sxUXh17",
        "search_template": "https://www.croma.com/search/?q={q}",
        "search_supported": False,
    },
    "reliancedigital": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/s9gfugc",
        "search_template": "https://www.reliancedigital.in/search?q={q}",
        "search_supported": False,
    },
    "dell": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/i8t6Pzx",
        "search_template": "https://www.dell.com/en-in/search/{q}",
        "search_supported": False,
    },
    "hp": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/ySZPSA6",
        "search_template": "https://www.hp.com/in-en/shop/catalogsearch/result/?q={q}",
        "search_supported": False,
    },
    "acer": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/5usvo5V",
        "search_template": "https://store.acer.com/en-in/catalogsearch/result/?q={q}",
        "search_supported": False,
    },
    "realme": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/2apu405",
        "search_template": "https://www.realme.com/in/search?query={q}",
        "search_supported": False,
    },
    "oppo": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/wqFfnJL",
        "search_template": "https://www.oppo.com/in/search/?q={q}",
        "search_supported": False,
    },
    "boat": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/jHW11eh",
        "search_template": "https://www.boat-lifestyle.com/search?q={q}",
        "search_supported": False,
    },
    "noise": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/WUuqkRl",
        "search_template": "https://www.gonoise.com/search?q={q}",
        "search_supported": False,
    },
    "havells": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/gncDk6M",
        "search_template": "https://www.havells.com/search?q={q}",
        "search_supported": False,
    },
    "dyson": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/h20Qee1",
        "search_template": "",
        "search_supported": False,
    },

    # ── BEAUTY & PERSONAL CARE ───────────────────────────────────────
    "dotandkey": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/x0lb0ZG",
        "search_template": "https://www.dotandkey.com/search?q={q}",
        "search_supported": False,
    },
    "mcaffeine": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/zN580h0",
        "search_template": "https://www.mcaffeine.com/search?q={q}",
        "search_supported": False,
    },
    "thedermaco": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/U4GnB30",
        "search_template": "https://thedermaco.com/search?q={q}",
        "search_supported": False,
    },
    "plumgoodness": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/xO9T7Y2",
        "search_template": "https://plumgoodness.com/search?q={q}",
        "search_supported": False,
    },
    "foxtale": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/luNY6ss",
        "search_template": "https://foxtale.in/search?q={q}",
        "search_supported": False,
    },
    "sugarcosmetics": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/9dqqmLc",
        "search_template": "https://in.sugarcosmetics.com/search?q={q}",
        "search_supported": False,
    },
    "swissbeauty": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/FytEgve",
        "search_template": "https://swissbeauty.in/search?q={q}",
        "search_supported": False,
    },
    "buywow": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/rscCZVi",
        "search_template": "https://www.buywow.in/search?q={q}",
        "search_supported": False,
    },
    "bellavita": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/tD4nKc6",
        "search_template": "https://bellavitaorganic.com/search?q={q}",
        "search_supported": False,
    },
    "aqualogica": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/iIcHnhW",
        "search_template": "https://aqualogica.in/search?q={q}",
        "search_supported": False,
    },
    "hyphen": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/yA8q0aA",
        "search_template": "https://letshyphen.com/search?q={q}",
        "search_supported": False,
    },
    "consciouschemist": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/OJcY39D",
        "search_template": "https://consciouschemist.com/search?q={q}",
        "search_supported": False,
    },
    "mycosiq": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/97PX0Qw",
        "search_template": "https://mycosiq.com/search?q={q}",
        "search_supported": False,
    },
    "asaya": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/0baNQjs",
        "search_template": "https://asaya.in/search?q={q}",
        "search_supported": False,
    },
    "soulflower": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/agze2wl",
        "search_template": "https://www.soulflower.biz/search?q={q}",
        "search_supported": False,
    },
    "brillare": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/kbGbU0z",
        "search_template": "https://www.brillare.co.in/search?q={q}",
        "search_supported": False,
    },
    "kindlife": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/jBYkouC",
        "search_template": "https://www.kindlife.in/search?q={q}",
        "search_supported": False,
    },
    "themancompany": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/T301c75",
        "search_template": "https://www.themancompany.com/search?q={q}",
        "search_supported": False,
    },
    "ustraa": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/8gI3N9p",
        "search_template": "https://www.ustraa.com/search?q={q}",
        "search_supported": False,
    },
    "yaan": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/IG9MVeY",
        "search_template": "",
        "search_supported": False,
    },
    "sanfe": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/017B61t",
        "search_template": "https://sanfe.in/search?q={q}",
        "search_supported": False,
    },
    "bblunt": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/0ZQxuFE",
        "search_template": "https://bblunt.com/search?q={q}",
        "search_supported": False,
    },
    "gharsoaps": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/Rpj2qJ0",
        "search_template": "https://gharsoaps.com/search?q={q}",
        "search_supported": False,
    },
    "perfora": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/qEOU5Bv",
        "search_template": "",
        "search_supported": False,
    },
    "beneude": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/FmP8cPs",
        "search_template": "",
        "search_supported": False,
    },
    "jivisa": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/h5hm0C7",
        "search_template": "",
        "search_supported": False,
    },
    "ounce": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/LFDHI7W",
        "search_template": "",
        "search_supported": False,
    },
    "neesh": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/h70hQmC",
        "search_template": "",
        "search_supported": False,
    },
    "n4n": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/o9HNsu4",
        "search_template": "",
        "search_supported": False,
    },

    # ── HEALTH & WELLNESS ────────────────────────────────────────────
    "healthkart": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/uTAePFa",
        "search_template": "https://www.healthkart.com/search?searchTerm={q}",
        "search_supported": False,
    },
    "muscleblaze": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/88YVA7D",
        "search_template": "https://www.muscleblaze.com/search?searchTerm={q}",
        "search_supported": False,
    },
    "netmeds": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/zSh5bgn",
        "search_template": "https://www.netmeds.com/catalogsearch/result?q={q}",
        "search_supported": False,
    },
    "truemeds": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/kxY7ZJE",
        "search_template": "https://www.truemeds.in/search?q={q}",
        "search_supported": False,
    },
    "hkvitals": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/pTr7Fvb",
        "search_template": "https://www.hkvitals.com/search?searchTerm={q}",
        "search_supported": False,
    },
    "hyugalife": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/Mdwit54",
        "search_template": "https://hyugalife.com/search?q={q}",
        "search_supported": False,
    },
    "nutrabay": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/0ckpbRc",
        "search_template": "https://nutrabay.com/search?q={q}",
        "search_supported": False,
    },
    "truebasics": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/7l4t1rT",
        "search_template": "https://www.truebasics.com/search?searchTerm={q}",
        "search_supported": False,
    },
    "neuherbs": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/b1cPmY0",
        "search_template": "https://www.neuherbs.com/search?q={q}",
        "search_supported": False,
    },
    "zandu": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/4WXr8H5",
        "search_template": "https://zanducare.com/search?q={q}",
        "search_supported": False,
    },
    "kapiva": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/7omtuEk",
        "search_template": "https://kapiva.in/search?q={q}",
        "search_supported": False,
    },
    "keralaayurveda": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/BDzkR1k",
        "search_template": "https://www.keralaayurveda.biz/search?q={q}",
        "search_supported": False,
    },
    "luxuryayurveda": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/HP6nf2K",
        "search_template": "",
        "search_supported": False,
    },
    "gritzo": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/GOa56Qu",
        "search_template": "https://www.gritzo.com/search?searchTerm={q}",
        "search_supported": False,
    },
    "nutrioburst": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/uuJvXNn",
        "search_template": "",
        "search_supported": False,
    },
    "ageasy": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/4Fs8MCd",
        "search_template": "",
        "search_supported": False,
    },
    "fytika": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/7t69qGA",
        "search_template": "",
        "search_supported": False,
    },
    "gabit": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/mmExM6J",
        "search_template": "https://gabit.com/search?q={q}",
        "search_supported": False,
    },
    "neuro": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/IsHCwmr",
        "search_template": "",
        "search_supported": False,
    },

    # ── GROCERY & FOOD ───────────────────────────────────────────────
    "trueelements": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/kwp7fXU",
        "search_template": "https://www.true-elements.com/search?q={q}",
        "search_supported": False,
    },
    "zoff": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/pHm2f3t",
        "search_template": "https://zofffoods.com/search?q={q}",
        "search_supported": False,
    },
    "ragecoffee": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/WlaZEVZ",
        "search_template": "https://www.ragecoffee.com/search?q={q}",
        "search_supported": False,
    },
    "citygold": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/SW0U8po",
        "search_template": "",
        "search_supported": False,
    },
    "nutslane": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/V1Wvz8S",
        "search_template": "",
        "search_supported": False,
    },
    "ramam": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/V33B8JB",
        "search_template": "",
        "search_supported": False,
    },

    # ── FASHION & ACCESSORIES ────────────────────────────────────────
    "levi": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/klyGF3b",
        "search_template": "https://www.levi.in/search?q={q}",
        "search_supported": False,
    },
    "libas": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/x1pqfLH",
        "search_template": "https://www.libas.in/search?q={q}",
        "search_supported": False,
    },
    "xyxx": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/OJ3kqhN",
        "search_template": "https://xyxxcrew.com/search?q={q}",
        "search_supported": False,
    },
    "neemans": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/hN0ph1N",
        "search_template": "https://neemans.com/search?q={q}",
        "search_supported": False,
    },
    "dailyobjects": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/2MDhGEm",
        "search_template": "https://www.dailyobjects.com/search?q={q}",
        "search_supported": False,
    },
    "mokobara": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/KKMoVHJ",
        "search_template": "https://mokobara.com/search?q={q}",
        "search_supported": False,
    },
    "jaypore": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/Mt0CZEN",
        "search_template": "https://www.jaypore.com/search?q={q}",
        "search_supported": False,
    },
    "linenclub": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/XmiNavg",
        "search_template": "",
        "search_supported": False,
    },
    "houseofkoala": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/YMLd3a3",
        "search_template": "",
        "search_supported": False,
    },
    "strch": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/7nScfVQ",
        "search_template": "",
        "search_supported": False,
    },
    "rigo": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/255M6yu",
        "search_template": "",
        "search_supported": False,
    },
    "salty": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/SDfg4r4",
        "search_template": "",
        "search_supported": False,
    },
    "tiara": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/NfR1aar",
        "search_template": "",
        "search_supported": False,
    },
    "bagline": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/B4s2Qc7",
        "search_template": "",
        "search_supported": False,
    },
    "hammel": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/COUBWlT",
        "search_template": "",
        "search_supported": False,
    },
    "xylife": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/gb61Mer",
        "search_template": "",
        "search_supported": False,
    },

    # ── BABY & KIDS ──────────────────────────────────────────────────
    "firstcry": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/VDFCU4g",
        "search_template": "https://www.firstcry.com/search?q={q}",
        "search_supported": False,
    },
    "babyforest": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/xwu1qKa",
        "search_template": "https://babyforest.in/search?q={q}",
        "search_supported": False,
    },
    "themomsco": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/gwzjuHo",
        "search_template": "https://www.themomsco.com/search?q={q}",
        "search_supported": False,
    },
    "loophoop": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/DxHs0EB",
        "search_template": "",
        "search_supported": False,
    },

    # ── HOME ─────────────────────────────────────────────────────────
    "koparo": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/7zO0ywg",
        "search_template": "https://www.koparoclean.com/search?q={q}",
        "search_supported": False,
    },
    "beco": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/nbimgAs",
        "search_template": "https://letsbeco.com/search?q={q}",
        "search_supported": False,
    },

    # ── SPORTS ───────────────────────────────────────────────────────
    "decathlon": {
        "provider": "earnkaro",
        "earnkaro_link": "https://bitli.in/wv697VO",
        "search_template": "https://www.decathlon.in/search?query={q}",
        "search_supported": False,
    },
}


# ── Helper functions ───────────────────────────────────────────────────

def get_affiliate_link(store_key: str) -> str:
    """Get the EarnKaro affiliate link for a store."""
    config = STORE_AFFILIATE.get(store_key, {})
    return config.get("earnkaro_link", "")


def get_search_template(store_key: str) -> str:
    """Get the search URL template for a store."""
    config = STORE_AFFILIATE.get(store_key, {})
    return config.get("search_template", "")


def is_search_supported(store_key: str) -> bool:
    """Check if a store's affiliate link supports search parameters."""
    config = STORE_AFFILIATE.get(store_key, {})
    return config.get("search_supported", False)


def get_provider(store_key: str) -> str:
    """Get the affiliate provider for a store."""
    config = STORE_AFFILIATE.get(store_key, {})
    return config.get("provider", "earnkaro")


def get_all_store_keys() -> list:
    """Get all registered store keys."""
    return list(STORE_AFFILIATE.keys())
