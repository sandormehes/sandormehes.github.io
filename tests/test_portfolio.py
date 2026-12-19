"""Public portfolio navigation, content and playback contracts."""

import unittest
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
                                 [f"/{path.parent.name}/"])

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

    def test_missing_episode_is_rejected(self):
        with self.assertRaises(ValueError):
            portfolio.music_body({"mixes": [{"episode": "unknown"}]}, {"episodes": []})

    def test_releases_are_optional_and_escaped(self):
        data = {"mixes": [], "performances": [], "productions": []}
        self.assertNotIn('id="productions"', portfolio.music_body(data, {"episodes": []}))
        data["productions"].append({"title": "<demo>", "date": "2000-01-01", "url": "https://example.org/"})
        result = portfolio.music_body(data, {"episodes": []})
        self.assertIn("&lt;demo&gt;", result)
        data["productions"][0]["url"] = "javascript:void(0)"
        with self.assertRaises(ValueError):
            portfolio.music_body(data, {"episodes": []})

    def test_instrument_clips_have_names_and_local_sources(self):
        tags = Page(portfolio.ROOT / "instruments/index.html").tags
        clips = [a for t, a in tags if t == "audio"]
        self.assertEqual(len(clips), 7)
        times = [a["datetime"] for t, a in tags if t == "time"]
        self.assertEqual(times, ["PT48S", "PT47S", "PT3S", "PT20S", "PT5S", "PT5S", "PT10S"])
        for clip in clips:
            self.assertTrue(clip["src"].startswith("/publications/"))
            self.assertTrue(clip["aria-label"])
