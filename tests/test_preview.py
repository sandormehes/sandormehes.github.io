"""The local artwork preview must not leak other private files or change source."""

from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.dev import preview_handler


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.site = self.base / "site"
        self.site.mkdir()
        self.page = b"<!doctype html><body>Site content</body>"
        (self.site / "index.html").write_bytes(self.page)
        (self.site / "archive.html").write_bytes(b"Historical content")
        self.private = self.base / "private"
        self.private.mkdir()
        self.artwork = self.private / "hero.js"
        self.artwork.write_bytes(b"// private artwork module")
        (self.private / "unpublished.png").write_bytes(b"private draft")

    @contextmanager
    def server(self, artwork):
        handler = preview_handler(self.site, artwork)
        handler.log_message = lambda *args: None
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        except PermissionError:
            # Restricted environments can exercise the same HTTP handler without
            # binding a TCP port. Keep the normal loopback path on CI.
            with self.socket_pair_server(handler) as base:
                yield base
            return
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    @contextmanager
    def socket_pair_server(self, handler):
        threads = []

        def connect(connection):
            client, peer = socket.socketpair()
            connection.sock = client

            def respond():
                with peer:
                    handler(peer, ("127.0.0.1", 0), None)

            thread = Thread(target=respond, daemon=True)
            threads.append(thread)
            thread.start()

        try:
            with patch.object(HTTPConnection, "connect", connect):
                yield "http://127.0.0.1:8000"
        finally:
            for thread in threads:
                thread.join(timeout=3)
                self.assertFalse(thread.is_alive())

    def test_artwork_is_optional_and_source_is_unchanged(self):
        for artwork in (None, self.private / "missing.js"):
            with self.subTest(artwork=artwork), self.server(artwork) as base:
                with urlopen(base + "/") as response:
                    self.assertEqual(response.read(), self.page)
                with self.assertRaises(HTTPError) as error:
                    urlopen(base + "/__private__/hero.js")
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
        self.assertEqual((self.site / "index.html").read_bytes(), self.page)

    def test_only_the_fixed_module_is_served(self):
        with self.server(self.artwork) as base:
            with urlopen(base + "/__private__/hero.js") as response:
                self.assertEqual(response.read(), self.artwork.read_bytes())
                self.assertIn("javascript", response.headers["Content-Type"])
            for path in ("/__private__/", "/__private__/unpublished.png", "/__private__/../private/unpublished.png"):
                with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                    urlopen(base + path)
                self.assertEqual(error.exception.code, 404)
                error.exception.close()

    def test_injection_is_in_memory_and_only_for_homepage(self):
        with self.server(self.artwork) as base:
            for path in ("/", "/index.html", "/?preview=1"):
                with urlopen(base + path) as response:
                    content = response.read()
                    self.assertIn(b'src="/__private__/hero.js"', content)
                    self.assertEqual(int(response.headers["Content-Length"]), len(content))
                    self.assertEqual(response.headers["Cache-Control"], "no-store")
            with urlopen(base + "/archive.html") as response:
                self.assertEqual(response.read(), b"Historical content")
        self.assertEqual((self.site / "index.html").read_bytes(), self.page)
        self.assertEqual(sorted(path.name for path in self.site.iterdir()), ["archive.html", "index.html"])

    def test_section_artwork_requires_allowed_route_and_slot(self):
        for route in ("radio", "music", "instruments", "projects", "projects/dead-reference", "about"):
            page = self.site / route / "index.html"
            page.parent.mkdir(parents=True)
            page.write_bytes(b"<body><header data-artwork-slot></header></body>")
        with self.server(self.artwork) as base:
            for route in ("radio", "music", "instruments", "projects", "projects/dead-reference", "about"):
                for suffix in ("/", "/index.html"):
                    with urlopen(f"{base}/{route}{suffix}") as response:
                        self.assertEqual(b"/__private__/hero.js" in response.read(), route not in {"about", "music"})
            (self.site / "instruments/index.html").write_bytes(self.page)
            with urlopen(base + "/instruments/") as response:
                self.assertEqual(response.read(), self.page)
        with self.server(None) as base:
            with urlopen(base + "/radio/") as response:
                self.assertNotIn(b"/__private__/", response.read())

    def test_private_preview_replaces_plate_without_loading_two_renderers(self):
        public = b'<body><script src="/assets/js/plate.js" defer></script></body>'
        (self.site / "index.html").write_bytes(public)
        with self.server(self.artwork) as base:
            with urlopen(base + "/") as response:
                html = response.read()
                self.assertNotIn(b"plate.js", html)
                self.assertEqual(html.count(b"/__private__/hero.js"), 1)
        with self.server(None) as base:
            with urlopen(base + "/") as response:
                self.assertEqual(response.read(), public)

    def test_head_matches_get_without_a_body(self):
        with self.server(self.artwork) as base:
            for path in ("/", "/__private__/hero.js"):
                with urlopen(base + path) as response:
                    length = len(response.read())
                with urlopen(Request(base + path, method="HEAD")) as response:
                    self.assertEqual(int(response.headers["Content-Length"]), length)
                    self.assertEqual(response.read(), b"")

    def test_artwork_is_only_added_to_episode_pages_that_have_a_slot(self):
        archive = self.site / "radio" / "index.html"
        archive.parent.mkdir()
        archive.write_bytes(b'<body><span data-artwork-caption>Published artwork</span></body>')
        episode = self.site / "radio" / "test-episode" / "index.html"
        episode.parent.mkdir()
        episode.write_bytes(b'<body><figure data-artwork></figure></body>')
        with self.server(self.artwork) as base:
            for path in ("/radio/test-episode/", "/radio/test-episode/index.html"):
                with urlopen(base + path) as response:
                    self.assertIn(b'src="/__private__/hero.js"', response.read())
            with urlopen(base + "/radio/") as response:
                self.assertEqual(response.read(), archive.read_bytes())
        self.assertNotIn(b"/__private__/", episode.read_bytes())


if __name__ == "__main__":
    unittest.main()
