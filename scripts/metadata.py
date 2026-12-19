"""Public links and previews for the artist pages."""

from html import escape
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://" + (ROOT / "CNAME").read_text(encoding="utf-8").strip()
DEFAULT_ART = {"url": "/images/fields_of_feedback.jpg", "alt": "Fields of Feedback — monochrome performance artwork"}


def sharing(route, artwork=None):
    image = artwork or DEFAULT_ART
    canonical = escape(ORIGIN + route)
    cover = escape(urljoin(ORIGIN, image["url"]))
    alt = escape(image["alt"])
    return f'''    <link rel="canonical" href="{canonical}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:site_name" content="zree">
    <meta property="og:image" content="{cover}">
    <meta property="og:image:alt" content="{alt}">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="icon" type="image/svg+xml" href="/assets/zree.svg">'''
