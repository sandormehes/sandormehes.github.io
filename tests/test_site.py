"""Offline publication checks for the artist site and historical pages."""

from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://" + (ROOT / "CNAME").read_text().strip() + "/"
PAGES = sorted([*ROOT.glob("*.html"), *(p for section in ("radio", "projects", "download", "music", "instruments", "about")
                                         for p in (ROOT / section).rglob("*.html"))])


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.relative_to(ROOT): Page(p).tags for p in PAGES}

    def test_content_policy_and_scripts(self):
        for path, tags in self.pages.items():
            with self.subTest(page=path):
                policy = None
                for tag, attrs in tags:
                    if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
                        rules = [s.split() for s in attrs["content"].split(";") if s.strip()]
                        policy = {key: values for key, *values in rules}
                        for key in ("default-src", "base-uri", "object-src", "form-action"):
                            self.assertEqual(policy[key], ["'none'"])
                        self.assertIn(policy.get("script-src", ["'none'"]), [["'self'"], ["'none'"]])
                    if tag in ("script", "link", "body"):
                        self.assertIsNotNone(policy)
                    self.assertNotIn(tag, ("base", "form", "object", "embed", "style"))
                    self.assertFalse(any(k.startswith("on") or k == "style" for k in attrs))
                    if tag == "iframe":
                        self.assertTrue(path == Path("music/index.html") or
                                        (path.parts[0] == "radio" and len(path.parts) == 3))
                        self.assertNotIn("autoplay", attrs["src"].lower())
                        self.assertNotIn("allow", attrs)
                        self.assertEqual(policy["frame-src"], ["https://player-widget.mixcloud.com"])
                        self.assertTrue(attrs["src"].startswith("https://player-widget.mixcloud.com/?mini=1&feed="))
                        self.assertTrue(attrs["title"])
                        self.assertNotIn("srcdoc", attrs)
                    if tag == "script":
                        self.assertEqual(policy.get("script-src"), ["'self'"])
                        self.assertIn(urlsplit(attrs["src"]).path, ("assets/js/zree.js", "/assets/js/zree.js", "/assets/js/plate.js", "/assets/js/archive.js"))
                    if "data-embed" in attrs:
                        self.assertTrue(attrs["data-embed"].startswith("https://www.youtube-nocookie.com/embed/"))
                        self.assertEqual(policy["frame-src"], ["https://www.youtube-nocookie.com"])
                        self.assertTrue(attrs["href"].startswith("https://www.youtube.com/"))
                self.assertIsNotNone(policy)

    def test_local_files_and_anchors(self):
        for path, tags in self.pages.items():
            for tag, attrs in tags:
                for key in ("href", "src"):
                    if not attrs.get(key):
                        continue
                    url = urlsplit(urljoin(ORIGIN + path.as_posix(), attrs[key]))
                    with self.subTest(page=path, link=attrs[key]):
                        if url.netloc != urlsplit(ORIGIN).netloc:
                            if tag == "a":
                                self.assertIn(url.scheme, ("https", "http", "mailto", "tel"))
                            else:
                                self.assertEqual(url.scheme, "https")
                                self.assertIn(tag, ("img", "audio", "iframe"))
                                if tag == "img":
                                    self.assertEqual(url.netloc, "media.lahmacun.hu")
                            continue
                        target = Path(unquote(url.path).lstrip("/"))
                        if (ROOT / target).is_dir():
                            target /= "index.html"
                        self.assertTrue((ROOT / target).is_file(), target)
                        if url.fragment and target in self.pages:
                            self.assertIn(unquote(url.fragment), {a.get("id") for _, a in self.pages[target]})

    def test_artist_page_metadata(self):
        for path, tags in self.pages.items():
            if path.name != "index.html":
                continue
            with self.subTest(path=path):
                expected = ORIGIN + path.as_posix().removesuffix("index.html")
                canonical = [a["href"] for t, a in tags if t == "link" and a.get("rel") == "canonical"]
                self.assertEqual(canonical, [expected])
                meta = {a["property"]: a["content"] for t, a in tags if t == "meta" and "property" in a}
                self.assertEqual(meta["og:url"], expected)
                self.assertTrue(meta["og:title"].strip())
                self.assertTrue(meta["og:description"].strip())
                self.assertTrue(any(t == "link" and a.get("rel") == "icon" and
                                    a.get("href") == "/assets/zree.svg" for t, a in tags))
                self.assertTrue(meta["og:image:alt"])
                image = urlsplit(meta["og:image"])
                self.assertEqual(image.scheme, "https")
                if image.netloc == urlsplit(ORIGIN).netloc:
                    self.assertTrue((ROOT / unquote(image.path).lstrip("/")).is_file())

    def test_plate_is_loaded_once_only_on_approved_pages(self):
        expected = {"index.html", "music/index.html", "instruments/index.html", "projects/index.html",
                    "projects/dead-reference/index.html", "radio/index.html"}
        found = set()
        for path, tags in self.pages.items():
            scripts = [a for t, a in tags if t == "script" and a["src"] == "/assets/js/plate.js"]
            if scripts:
                self.assertEqual(len(scripts), 1, path)
                self.assertIn("defer", scripts[0])
                self.assertTrue(any("data-artwork" in a or "data-artwork-slot" in a for _, a in tags))
                found.add(path.as_posix())
        self.assertEqual(found, expected)

    def test_artist_page_layout(self):
        for path, tags in self.pages.items():
            if path.name != "index.html" or path == Path("index.html"):
                continue
            with self.subTest(page=path):
                main = next(a for t, a in tags if t == "main")
                self.assertIn("artist-page", main["class"].split())
                headings = [a for t, a in tags if t == "header" and "page-heading" in a.get("class", "").split()]
                self.assertEqual(len(headings), 1)
                detail = len(path.parts) > 2
                self.assertEqual("detail-heading" in headings[0]["class"].split(), detail)
                self.assertEqual("data-artwork-slot" in headings[0],
                                 path.parts[0] != "about" and not (detail and path.parts[0] == "radio"))

    def test_archive_media(self):
        clips = []
        videos = []
        for path, tags in self.pages.items():
            for tag, attrs in tags:
                if tag in ("audio", "video"):
                    self.assertIn("controls", attrs)
                    self.assertNotIn("autoplay", attrs)
                    self.assertEqual(attrs.get("preload"), "none")
                if tag == "audio" and path.parent == Path("."):
                    self.assertTrue(attrs["aria-label"])
                    clips.append(attrs["src"])
                if "data-embed" in attrs:
                    videos.append(attrs["data-embed"])
        self.assertEqual(len(clips), 43)
        self.assertEqual(len(set(videos)), 7)
