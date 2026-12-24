"""Public portfolio navigation, content and playback contracts."""

import json
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from scripts import portfolio
from test_site import Page


class PortfolioTests(unittest.TestCase):
    def test_pages_match_sources_and_navigation(self):
        for path, html in portfolio.render():
            with self.subTest(page=path):
                self.assertEqual(html, path.read_text(encoding="utf-8"))
                tags = Page(path).tags
                self.assertEqual(sum(t == "h1" for t, _ in tags), 1)
                self.assertEqual([a["href"] for t, a in tags if t == "a" and "aria-current" in a],
                                 [] if path.parent == portfolio.ROOT else [f"/{path.parent.name}/"])

    def test_homepage_combines_dated_activity_across_catalogs(self):
        data = {
            "performances": [{"date": "2026-01-03", "title": "Gig", "url": "/music/"},
                             {"date": "2026-01-01", "title": "Older", "url": "/music/"}],
            "productions": [{"date": "2026-01-02", "title": "Record", "url": "/music/"}],
        }
        catalog = {
            "show": {"title": "Show", "source_name": "Station"},
            "episodes": [{"date": None}, {"date": "2026-01-04", "slug": "one", "title": "A & B"}],
        }
        result = portfolio.latest_activity(data, catalog)
        self.assertEqual(result.count("<li>"), 3)
        self.assertIn('href="/radio/one/"', result)
        self.assertLess(result.index("A &amp; B"), result.index("Gig"))
        self.assertLess(result.index("Gig"), result.index("Record"))
        self.assertNotIn("Older", result)

    def test_main_navigation_destinations(self):
        for path in [portfolio.ROOT / "index.html", *portfolio.ROOT.glob("*/index.html"),
                     *portfolio.ROOT.glob("projects/*/index.html"), *portfolio.ROOT.glob("radio/*/index.html")]:
            with self.subTest(path=path):
                tags = Page(path).tags
                start = next(i for i, (_, attrs) in enumerate(tags) if attrs.get("id") == "site-nav")
                links = [attrs["href"] for tag, attrs in tags[start:] if tag == "a"][:6]
                if path.parent == portfolio.ROOT:
                    links = ["/" + link if link.startswith("#") else link for link in links]
                self.assertEqual(links, ["/music/", "/radio/", "/instruments/", "/projects/", "/about/", "/#contact"])

    def test_sitemap_covers_the_artist_pages(self):
        tree = ET.fromstring(portfolio.sitemap())
        links = [node.text for node in tree.findall(".//{*}loc")]
        self.assertEqual(len(links), len(set(links)))
        pages = [portfolio.ROOT / "index.html"]
        for directory in ("radio", "projects", "music", "instruments", "about"):
            pages.extend((portfolio.ROOT / directory).rglob("index.html"))
        expected = {portfolio.ORIGIN + "/" + page.relative_to(portfolio.ROOT).as_posix().removesuffix("index.html")
                    for page in pages}
        self.assertEqual(set(links), expected)

    def test_homepage_feature_is_independent_of_music(self):
        data = {"mixes": [], "featured_episode": "two", "performances": [], "productions": []}
        episodes = [{"slug": slug, "date": None, "audio_url": "",
                     "listen_url": f"https://www.mixcloud.com/artist/{slug}/"} for slug in ("one", "two")]
        original = portfolio.Path.read_text

        def read(path, **kwargs):
            return json.dumps(data) if path.name == "music.json" else original(path, **kwargs)

        with patch.object(portfolio.Path, "read_text", read), patch.object(
                portfolio.radio, "validate", return_value={"episodes": episodes}):
            pages = dict(portfolio.render())
            self.assertIn('href="/radio/two/">Listen', pages[portfolio.ROOT / "index.html"])
            music = pages[portfolio.ROOT / "music/index.html"]
            for marker in ('id="mixes"', 'frame-src', 'mixcloud', '/radio/two/'):
                self.assertNotIn(marker, music)
            data["mixes"] = [{"title": "Standalone", "listen_url": "https://www.mixcloud.com/artist/set/"}]
            music = dict(portfolio.render())[portfolio.ROOT / "music/index.html"]
            self.assertIn("feed=%2Fartist%2Fset%2F", music)
            self.assertIn("frame-src", music)
            self.assertNotIn("autoplay", music.lower())

    def test_radio_mixes_are_rejected(self):
        link = "https://www.mixcloud.com/artist/show/"
        catalog = {"episodes": [{"listen_url": link, "audio_url": ""}]}
        for mix in ({"episode": "show"}, {"title": "Show", "listen_url": link + "?ref=test"}):
            with self.assertRaises(ValueError):
                portfolio.standalone_mixes({"mixes": [mix]}, catalog)

    def test_feature_selection_validation(self):
        data = {"featured_episode": "one"}
        with self.assertRaises(ValueError):
            portfolio.featured_episode(data, {"episodes": []})
        with self.assertRaises(ValueError):
            portfolio.featured_episode(data, {"episodes": [{"slug": "one", "audio_url": "", "listen_url": ""}]})
        self.assertIsNone(portfolio.featured_episode({}, {"episodes": []}))

    def test_releases_are_optional_and_escaped(self):
        data = {"mixes": [], "performances": [], "productions": []}
        self.assertNotIn('id="productions"', portfolio.music_body(data, {"episodes": []}))
        data["productions"].append({"title": "<demo>", "date": "2000-01-01", "url": "https://example.org/"})
        result = portfolio.music_body(data, {"episodes": []})
        self.assertIn("&lt;demo&gt;", result)
        data["productions"][0]["url"] = "javascript:void(0)"
        with self.assertRaises(ValueError):
            portfolio.music_body(data, {"episodes": []})

    def test_published_pages_keep_private_artwork_out(self):
        for path, html in portfolio.render():
            with self.subTest(page=path):
                self.assertNotIn("/__private__/", html)
                self.assertEqual("data-artwork-slot" in html,
                                 path.parent.name in {"music", "instruments", "projects"})

    def test_booking_address_matches_press_copy(self):
        press = (portfolio.ROOT / "content/press.txt").read_text(encoding="utf-8")
        for path in ("index.html", "about/index.html"):
            tags = Page(portfolio.ROOT / path).tags
            emails = [a["href"][7:] for t, a in tags if t == "a" and a["href"].startswith("mailto:")]
            self.assertEqual(len(emails), 1)
            self.assertIn(emails[0], press.splitlines())

    def test_instrument_clips_have_names_and_local_sources(self):
        tags = Page(portfolio.ROOT / "instruments/index.html").tags
        clips = [a for t, a in tags if t == "audio"]
        self.assertEqual(len(clips), 7)
        times = [a["datetime"] for t, a in tags if t == "time"]
        self.assertEqual(times, ["PT48S", "PT47S", "PT3S", "PT20S", "PT5S", "PT5S", "PT10S"])
        for clip in clips:
            self.assertTrue(clip["src"].startswith("/publications/"))
            self.assertTrue(clip["aria-label"])
