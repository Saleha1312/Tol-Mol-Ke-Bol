"""Cuelinks deep links: wrap any store product URL with your Cuelinks ID.

Format: https://linksredirect.com/?cid=<CID>&source=linkkit&url=<encoded url>

No API call is needed. Find your CID in any link Cuelinks makes for you
(use the long link, not the clnk.in short one) and set it in backend/.env:

    CUELINKS_CID=12345
"""

import os
from typing import Optional
from urllib.parse import urlencode

from dotenv import load_dotenv  # pyrefly: ignore [missing-import]

load_dotenv()

CUELINKS_CID = os.getenv("CUELINKS_CID", "").strip()


def cuelinks_product_link(url: str, subid: Optional[str] = None) -> Optional[str]:
    """Return the Cuelinks-tracked version of a product URL, or None if no CID is set."""
    if not CUELINKS_CID or not url:
        return None
    params = {"cid": CUELINKS_CID, "source": "linkkit"}
    if subid:
        params["subid"] = subid[:50]  # shows up in your Cuelinks reports
    params["url"] = url
    return "https://linksredirect.com/?" + urlencode(params)
