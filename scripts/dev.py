"""Dependency-free, repeatable setup and checks for this static website."""

import argparse
from pathlib import Path
import subprocess
import sys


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup_parser = commands.add_parser("setup", help="Configure this clone")
    setup_parser.add_argument(
        "--private-dir", type=Path, default=ROOT.parent / "sandormehes-private"
    )
    commands.add_parser("check", help="Check the runtime and changed-file whitespace")
    args = parser.parse_args()
    check_python()
    if args.command == "setup":
        setup(args.private_dir)
    else:
        check()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        sys.exit(1)
