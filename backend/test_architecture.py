"""Offline verification of the affiliate architecture.

Run: python test_architecture.py  (no DB or network required)
"""

from urllib.parse import urlparse

from stores_catalog import (
    STORES,
    TARGET_STORES,
    AFFILIATE_LINKS,
    STORE_DISPLAY_NAMES,
    STORE_URLS,
    STORE_PROVIDERS,
)
from affiliate_config import STORE_AFFILIATE, get_affiliate_link, get_provider
from affiliate import resolve_store_key
from main import detect_store_key, detect_store_from_hostname, build_store_link, is_forbidden_query, unwrap_direct_url

ALLOWED_LINK_HOSTS = {"bitli.in", "fktr.in", "myntr.it", "ajiio.in", "www.amazon.in"}


def run_tests():
    print(f"=== 1. Catalog integrity ({len(STORES)} stores) ===")
    assert len(TARGET_STORES) == len(set(TARGET_STORES)), "Duplicate store keys"

    # Every store must have a valid EarnKaro or Amazon affiliate link
    for key in TARGET_STORES:
        link = AFFILIATE_LINKS[key]
        host = urlparse(link).hostname
        assert host in ALLOWED_LINK_HOSTS, f"{key}: unexpected affiliate host {host}"
    links = list(AFFILIATE_LINKS.values())
    assert len(links) == len(set(links)), "Duplicate affiliate links"
    print("All stores have a unique EarnKaro profit link.")

    # Every store must have an affiliate provider
    for key in TARGET_STORES:
        assert key in STORE_PROVIDERS, f"{key}: missing affiliate_provider"
    print("All stores have affiliate providers.")

    # Stores with no affiliate link must not exist
    for banned in ["bigbasket", "blinkit", "zepto", "swiggy", "jiomart", "pepperfry", "pharmeasy"]:
        assert banned not in TARGET_STORES, f"{banned} has no affiliate link and must be removed"
    print("Non-affiliate stores (BigBasket, Blinkit, Zepto...) are excluded.")

    print("=== 2. Config-driven verification ===")
    # Every store in STORES must also exist in affiliate_config
    for key in TARGET_STORES:
        assert key in STORE_AFFILIATE, f"{key}: missing from affiliate_config.py"
        config = STORE_AFFILIATE[key]
        assert "provider" in config, f"{key}: missing provider in config"
        assert "earnkaro_link" in config, f"{key}: missing earnkaro_link in config"
        assert "search_supported" in config, f"{key}: missing search_supported in config"
    print(f"All {len(TARGET_STORES)} stores present in affiliate_config.py with required fields.")

    # Config helpers work correctly
    assert get_provider("amazon") == "amazon"
    assert get_provider("flipkart") == "earnkaro"
    assert get_affiliate_link("flipkart") == "https://fktr.in/ea52t9A"
    assert get_affiliate_link("myntra") == "https://myntr.it/brCcD4D"
    print("Config helper functions return correct values.")

    print("=== 2. Forbidden query shield ===")
    for q in ["best personal loan in india", "hdfc credit card apply", "cheap hotels in goa",
              "delhi to mumbai flight tickets", "mutual funds sip calculator"]:
        assert is_forbidden_query(q), f"Failed to block: {q}"
    for q in ["basmati rice 5kg", "whey protein healthkart", "decathlon running shoes", "sugar cosmetics lipstick"]:
        assert not is_forbidden_query(q), f"Incorrectly blocked: {q}"
    print("Forbidden/allowed queries classified correctly.")

    print("=== 3. Store detection & URL unwrapping ===")
    assert detect_store_key("Whey Protein 1kg", "HealthKart") == "healthkart"
    assert detect_store_key("Running Shoes", "Decathlon India") == "decathlon"
    assert detect_store_key("Slim Fit Jeans", "Levi's") == "levi"
    # 'hp' is short: must not match inside unrelated seller names
    assert detect_store_key("Shampoo 200ml", "Shampoo World") is None
    assert detect_store_key("Pavilion Laptop", "HP") == "hp"
    # Amazon now has affiliate tracking via deep links
    assert detect_store_key("iPhone 15", "Amazon.in") == "amazon"
    assert detect_store_from_hostname("www.flipkart.com") == "flipkart"
    assert detect_store_from_hostname("www.amazon.in") == "amazon"

    # URL unwrapping
    google_redir = "https://www.google.com/url?url=https%3A%2F%2Fwww.flipkart.com%2Fapple-iphone-15-black-128-gb%2Fp%2Fitm6ac6485515ae4"
    unwrapped = unwrap_direct_url(google_redir)
    assert "flipkart.com" in unwrapped
    assert detect_store_from_hostname(google_redir) == "flipkart"
    print("Detection and Google URL unwrapping match target stores.")

    print("=== 4. Buy Now redirect resolution ===")
    for key in TARGET_STORES:
        display = STORE_DISPLAY_NAMES[key]
        resolved = resolve_store_key(display)
        assert resolved == key, f"Display name '{display}' resolved to {resolved}, expected {key}"
    assert resolve_store_key("Flipkart") == "flipkart"
    assert AFFILIATE_LINKS[resolve_store_key("Flipkart")] == "https://fktr.in/ea52t9A"
    assert AFFILIATE_LINKS[resolve_store_key("Myntra")] == "https://myntr.it/brCcD4D"
    assert resolve_store_key("Amazon") == "amazon"
    assert resolve_store_key("SomeRandomShop") is None
    print("Every display name resolves to its EarnKaro link.")

    print("=== 5. Result link building ===")
    fk = build_store_link("flipkart", "Sony Headphones", "")
    assert "flipkart.com/search" in fk
    # store with no search template falls back to original link
    assert build_store_link("dyson", "V15 Vacuum", "https://example.com/x") == "https://example.com/x"
    assert "dyson" not in STORE_URLS
    print("Search links build correctly; unknown templates fall back.")

    print("\n=== ALL ARCHITECTURE VERIFICATION TESTS PASSED SUCCESSFULLY! ===")


if __name__ == "__main__":
    run_tests()
