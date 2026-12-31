"""Discover a released dvdnavtex version or apply a validated update."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request

FORMULA = Path("Formula/dvdnavtex.rb")
ARCHIVES = "https://github.com/CraigWatt/dvdnavtex/archive/refs/tags/"
LATEST = "https://api.github.com/repos/CraigWatt/dvdnavtex/releases/latest"
TAG = r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
PIN = re.compile(
    r'^  url "' + re.escape(ARCHIVES) + r'(' + TAG + r')\.tar\.gz"\n'
    r'  sha256 "([a-f0-9]{64})"$', re.MULTILINE
)


# A Homebrew revision only applies to the current upstream version.
REVISION = re.compile(r"^  revision [0-9]+\n", re.MULTILINE)


def current(text):
    pins = PIN.findall(text)
    if len(pins) != 1:
        raise ValueError("Expected one tagged archive and SHA-256 in the formula")
    return pins[0][0]


def version(tag):
    if not re.fullmatch(TAG, tag):
        raise ValueError("Expected a stable vMAJOR.MINOR.PATCH tag")
    return tuple(map(int, tag[1:].split(".")))


def candidate(text, tag, digest):
    if version(tag) <= version(current(text)):
        raise ValueError("Refusing to replace the current or a newer version")
    if not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Invalid SHA-256")
    text = REVISION.sub("", text)
    return PIN.sub(f'  url "{ARCHIVES}{tag}.tar.gz"\n  sha256 "{digest}"', text)


def discover(text, release):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch(TAG, tag):
        print("Skipping non-stable release")
        return None
    if version(tag) <= version(current(text)):
        print(f"Tap already at {current(text)} or newer than {tag}")
        return None
    # Only fetch the expected public archive. Never use a release-supplied URL.
    with urllib.request.urlopen(f"{ARCHIVES}{tag}.tar.gz", timeout=60) as archive:
        data = archive.read(16 * 1024 * 1024 + 1)
    if len(data) > 16 * 1024 * 1024 or not data.startswith(b"\x1f\x8b"):
        raise ValueError("Unexpected source archive")
    return tag, hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", nargs=2, metavar=("TAG", "SHA256"))
    args = parser.parse_args()
    text = FORMULA.read_text()
    if args.apply:
        FORMULA.write_text(candidate(text, *args.apply))
        return

    headers = {"Accept": "application/vnd.github+json"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    request = urllib.request.Request(LATEST, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        update = discover(text, json.load(response))
    if update:
        tag, digest = update
        print(f"Update available: {tag} {digest}")
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                print(f"tag={tag}\nsha256={digest}", file=output)


if __name__ == "__main__":
    main()
