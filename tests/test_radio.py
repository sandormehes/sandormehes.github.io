"""Verify radio publishing, content validation, and truthful playback states."""

from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.radio import generate, render, validate


class Elements(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.elements = []
        self.feed(content)

    def handle_starttag(self, tag, attributes):
        self.elements.append((tag, dict(attributes)))


def catalog():
    return {
        "show": {
            "title": "Test radio", "description": "A test description.",
            "source_name": "Test station", "source_url": "https://example.com/show",
        },
        "episodes": [{
            "slug": "test-episode", "title": "Test episode", "date": "2026-12-01",
            "source_url": "https://example.com/episode",
            "tracklist": [{"artist": "Artist", "title": "Track"}],
        }],
    }


class RadioTests(unittest.TestCase):
    def test_archive_order_dates_and_episode_navigation(self):
        raw = catalog()
        older = deepcopy(raw["episodes"][0])
        older.update(slug="older-episode", title="Older episode", date="2025-01-02")
        raw["episodes"].insert(0, older)
        pages = render(validate(raw))
        archive = pages["radio/index.html"]
        self.assertLess(archive.index('href="/radio/test-episode/"'), archive.index('href="/radio/older-episode/"'))
        self.assertIn('datetime="2026-12-01">01 Dec 2026', archive)
        newer = pages["radio/test-episode/index.html"]
        self.assertIn('href="/radio/older-episode/"', newer)
        self.assertIn('href="/radio/test-episode/"', pages["radio/older-episode/index.html"])

    def test_missing_audio_and_metadata_are_not_fabricated(self):
        raw = catalog()
        raw["episodes"][0].update(date=None, tracklist=[])
        page = render(validate(raw))["radio/test-episode/index.html"]
        tags = Elements(page).elements
        self.assertFalse(any(tag == "audio" for tag, _ in tags))
        self.assertNotIn("<dt>Broadcast", page)
        self.assertNotIn("<dt>Duration", page)
        self.assertIn("Recording not available yet.", page)
        self.assertIn("Tracklist not available yet.", page)

    def test_mixcloud_replaces_listening_link_only_for_show_urls(self):
        raw = catalog()
        episode = raw["episodes"][0]
        episode["listen_url"] = "https://www.mixcloud.com/zreehun/test-tone/"
        pages = render(validate(raw))
        page = pages["radio/test-episode/index.html"]
        frames = [attrs for tag, attrs in Elements(page).elements if tag == "iframe"]
        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0]["src"], "https://player-widget.mixcloud.com/?mini=1&feed=%2Fzreehun%2Ftest-tone%2F")
        self.assertNotIn("Listen to the recording", page)
        self.assertNotIn("frame-src", pages["radio/index.html"])
        episode["listen_url"] = "https://www.mixcloud.com.example.org/user/show/"
        page = render(validate(raw))["radio/test-episode/index.html"]
        self.assertNotIn("<iframe", page)
        self.assertIn("Listen to the recording", page)

    def test_native_audio_requires_deliberate_playback(self):
        raw = catalog()
        raw["episodes"][0]["audio_url"] = "https://example.com/recording.mp3"
        page = render(validate(raw))["radio/test-episode/index.html"]
        audio = [attrs for tag, attrs in Elements(page).elements if tag == "audio"]
        self.assertEqual(len(audio), 1)
        self.assertIn("controls", audio[0])
        self.assertEqual(audio[0]["preload"], "none")
        self.assertNotIn("autoplay", audio[0])

    def test_untrusted_text_stays_text_and_partial_lists_are_labelled(self):
        raw = catalog()
        raw["episodes"][0].update(title='<script>alert("title")</script>', tracklist_complete=False)
        raw["episodes"][0]["tracklist"][0]["artist"] = '<img src=x onerror="alert(1)">'
        page = render(validate(raw))["radio/test-episode/index.html"]
        tags = Elements(page).elements
        self.assertEqual([attrs["src"].split("?")[0] for tag, attrs in tags if tag == "script"], ["/assets/js/zree.js"])
        self.assertFalse(any("onerror" in attrs for _, attrs in tags))
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("Selected tracks", page)
        self.assertNotIn("track-number", page)

    def test_invalid_dates_slugs_and_unsafe_urls_are_rejected(self):
        for field, value in (("date", "2026-02-30"), ("slug", "../../index"), ("audio_url", "javascript:alert(1)"), ("audio_url", "/__private__/recording.mp3"), ("source_url", "https://user:password@example.com/")):
            raw = catalog()
            raw["episodes"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate(raw)
        raw = catalog()
        raw["episodes"].append(deepcopy(raw["episodes"][0]))
        with self.assertRaises(ValueError):
            validate(raw)

    def test_generation_is_repeatable_and_detects_stale_pages(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "catalog.json"
            source.write_text(json.dumps(catalog()))
            self.assertEqual(generate(source, root), (1, 2))
            self.assertEqual(generate(source, root), (1, 0))
            self.assertEqual(generate(source, root, check=True), (1, 0))
            episode = root / "radio/test-episode/index.html"
            episode.write_text(episode.read_text().replace("Test episode", "Stale page"))
            with self.assertRaises(ValueError):
                generate(source, root, check=True)
            generate(source, root)
            source.write_text(json.dumps({**catalog(), "episodes": []}))
            with self.assertRaises(ValueError):
                generate(source, root)
            self.assertTrue(episode.exists())

    def test_generation_preserves_manual_pages_and_invalid_input_writes_nothing(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "catalog.json"
            raw = catalog()
            raw["episodes"][0]["slug"] = "../outside"
            source.write_text(json.dumps(raw))
            with self.assertRaises(ValueError):
                generate(source, root)
            self.assertFalse((root / "radio").exists())
            source.write_text(json.dumps(catalog()))
            archive = root / "radio/index.html"
            archive.parent.mkdir()
            archive.write_text("Manually maintained page")
            with self.assertRaises(ValueError):
                generate(source, root)
            self.assertEqual(archive.read_text(), "Manually maintained page")


if __name__ == "__main__":
    unittest.main()
