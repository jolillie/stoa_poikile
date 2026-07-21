#!/usr/bin/env python3
"""Prepare and verify a fresh Stoa Poikile clone without network access."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> None:
    print(f"+ {' '.join(args)}", flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> None:
    if sys.version_info < (3, 11):
        raise SystemExit("Stoa Poikile requires Python 3.11 or newer.")
    run(sys.executable, "-m", "stoa", "build")
    run(sys.executable, "-m", "stoa", "validate")
    run(sys.executable, "-m", "unittest", "discover", "-s", "tests")
    print("Stoa Poikile is ready. Open this folder in Codex and invoke a skill.")


if __name__ == "__main__":
    main()
