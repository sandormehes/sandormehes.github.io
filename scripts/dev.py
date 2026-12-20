"""Dependency-free, repeatable setup and checks for this static website."""

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def check_python() -> None:
    expected = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    actual = ".".join(map(str, sys.version_info[:3]))
    if actual != expected:
        raise ValueError(
            f"Use Python {expected} for this project; this interpreter is {actual}. "
            "See docs/DEVELOPMENT.md for installation and interpreter selection."
        )
    print(f"Python {actual}: OK", flush=True)


def setup(private_dir: Path) -> None:
    if git("branch", "--show-current") != "zree":
        raise ValueError("Switch to zree before running setup: git switch zree")
    private_dir = private_dir.expanduser().resolve()
    if private_dir.is_relative_to(ROOT):
        raise ValueError("The private workspace must be outside the Git checkout.")
    for folder in ("artwork", "mockups"):
        (private_dir / folder).mkdir(parents=True, exist_ok=True)
    for key, value in (
        ("pull.ff", "only"),
        ("push.default", "simple"),
        ("remote.origin.push", "refs/heads/zree:refs/heads/zree"),
        ("core.autocrlf", "false"),
    ):
        git("config", "--local", "--replace-all", key, value)
    print(f"Private artwork: {private_dir / 'artwork'}")
    print(f"Private mockups: {private_dir / 'mockups'}")
    print("Clone configured: fast-forward-only pulls; default pushes target zree.")


def check() -> None:
    git("diff", "--check")
    git("diff", "--cached", "--check")
    print("Changed-file whitespace: OK")


def preview_handler(directory: Path, private_artwork: Path | None):
    """Serve the site with one optional local artwork module, without copying it."""

    class PreviewHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def end_headers(self):
            # The preview should always reflect edits to local CSS, JS and media.
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def send_head(self):
            path = urlsplit(self.path).path
            module_available = private_artwork is not None and private_artwork.is_file()
            if path.startswith("/__private__/"):
                if path != "/__private__/hero.js" or not module_available:
                    self.send_error(404)
                    return None
                content = private_artwork.read_bytes()
                content_type = "text/javascript; charset=utf-8"
            elif module_available and (
                path in ("/", "/index.html", "/music/", "/music/index.html",
                         "/instruments/", "/instruments/index.html", "/projects/", "/projects/index.html",
                         "/projects/dead-reference/", "/projects/dead-reference/index.html") or
                path.startswith("/radio/") and (path.endswith("/") or path.endswith("/index.html"))
            ):
                page = directory / "index.html" if path in ("/", "/index.html") else Path(self.translate_path(path))
                if page.is_dir():
                    page = page / "index.html"
                if not page.is_file() or not page.resolve().is_relative_to(directory.resolve()):
                    return super().send_head()
                content = page.read_bytes()
                if (path not in ("/", "/index.html") and b" data-artwork>" not in content
                        and b" data-artwork-slot>" not in content):
                    return super().send_head()
                script = b'<script type="module" src="/__private__/hero.js"></script>\n'
                published = b'<script src="/assets/js/plate.js" defer></script>'
                if published in content:
                    content = content.replace(published, script.rstrip(), 1)
                else:
                    content = content.replace(b"</body>", script + b"</body>", 1)
                content_type = "text/html; charset=utf-8"
            else:
                return super().send_head()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            return BytesIO(content)

    return PreviewHandler


def serve(port: int, private_dir: Path, without_private_artwork: bool) -> None:
    if not 0 < port < 65536:
        raise ValueError("The port must be between 1 and 65535.")
    private_dir = private_dir.expanduser().resolve()
    if private_dir.is_relative_to(ROOT):
        raise ValueError("The private workspace must be outside the Git checkout.")
    artwork = None if without_private_artwork else private_dir / "artwork" / "hero.js"
    handler = preview_handler(ROOT, artwork)
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Preview: http://127.0.0.1:{port}/", flush=True)
        if artwork is not None and artwork.is_file():
            print(f"Local artwork: {artwork} (served in memory; never copied into Git)", flush=True)
        else:
            print("Using the tracked Plate III artwork.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nPreview stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup_parser = commands.add_parser("setup", help="Configure this clone")
    setup_parser.add_argument(
        "--private-dir", type=Path, default=ROOT.parent / "sandormehes-private"
    )
    commands.add_parser("check", help="Check the runtime and changed-file whitespace")
    serve_parser = commands.add_parser("serve", help="Preview the site on this computer")
    serve_parser.add_argument("--port", type=int, default=8000)
    serve_parser.add_argument(
        "--private-dir", type=Path, default=ROOT.parent / "sandormehes-private"
    )
    mode = serve_parser.add_mutually_exclusive_group()
    mode.add_argument("--private-artwork", action="store_true", help="Preview a local artwork override")
    mode.add_argument("--without-private-artwork", action="store_true", help="Use tracked artwork (default)")
    args = parser.parse_args()
    check_python()
    if args.command == "setup":
        setup(args.private_dir)
    elif args.command == "check":
        check()
    else:
        serve(args.port, args.private_dir, not args.private_artwork)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        sys.exit(1)
