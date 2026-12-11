#!/usr/bin/env python3
"""Tell Bing and the other IndexNow search engines which pages changed.

ChatGPT search and Microsoft Copilot answer from web search indexes that include Bing's, so a
page Bing has not crawled yet cannot be cited there. IndexNow lets the site announce new,
updated and deleted pages as soon as they are live instead of waiting for the next crawl. One
request to api.indexnow.org is shared with every participating engine (Bing, Naver, Yandex,
Seznam, Yep).

The engines confirm the site owns the request by fetching the key file at the site root:
<key>.txt, whose content is the key itself. The key is public by design.

Usage:
  python scripts/indexnow.py --since <git-ref>  # pages added, changed or deleted after <git-ref>
  python scripts/indexnow.py --all              # every URL in sitemap.xml
  Add --wait to poll the live site until the deploy has the change, --dry-run to only print.

For local tests only: INDEXNOW_ENDPOINT replaces the submission URL and INDEXNOW_CHECK_ORIGIN
replaces the origin that --wait polls. Submitted URLs always use the public origin.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_ORIGIN = "https://hornsbychiropractor.com"
ENDPOINT = os.environ.get("INDEXNOW_ENDPOINT", "https://api.indexnow.org/indexnow")
CHECK_ORIGIN = os.environ.get("INDEXNOW_CHECK_ORIGIN", PUBLIC_ORIGIN).rstrip("/")
USER_AGENT = "hornsbychiropractor-indexnow/1.0"
KEY_FILE_RE = re.compile(r"^[0-9a-f]{32}\.txt$")
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
MAX_URLS_PER_REQUEST = 10_000
# Folders that are never served as pages (see .assetsignore).
NOT_SERVED = ("scripts/", ".github/", "assets/")
RETRYABLE = {429, 500, 502, 503, 504}
REJECTIONS = {
    400: "bad request",
    403: "key not valid: the key file is missing or does not contain the key",
    422: "URLs do not belong to the host, or the key does not match the protocol",
    429: "too many requests",
}


def log(message: str) -> None:
    print(message, flush=True)


def find_key() -> tuple[str, Path]:
    """Return the IndexNow key and its file: the root <key>.txt whose content is the key."""
    matches = [
        path for path in sorted(REPO_ROOT.iterdir())
        if path.is_file() and KEY_FILE_RE.match(path.name)
        and path.read_text(encoding="utf-8").strip() == path.stem
    ]
    if len(matches) != 1:
        raise SystemExit(f"Expected one IndexNow key file at the site root, found {len(matches)}.")
    return matches[0].stem, matches[0]


def page_url(rel_path: str) -> str | None:
    """Return the public URL a repository file is served at, or None if it is not a page."""
    rel_path = rel_path.replace("\\", "/")
    if rel_path.startswith(NOT_SERVED):
        return None
    if rel_path != "index.html" and not rel_path.endswith("/index.html"):
        return None
    return f"{PUBLIC_ORIGIN}/{rel_path[: -len('index.html')]}"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, check=True, capture_output=True, text=True
    ).stdout


def changed_pages(since: str) -> tuple[list[str], list[str], set[str]]:
    """Return (page URLs to submit, URLs of newly added pages, every changed path) after `since`."""
    fields = git("diff", "--name-status", "--no-renames", "-z", since, "HEAD").split("\0")
    urls: list[str] = []
    added: list[str] = []
    paths: set[str] = set()
    for status, path in zip(fields[0::2], fields[1::2]):
        paths.add(path)
        url = page_url(path)
        if url and url not in urls:
            urls.append(url)
            if status.startswith("A"):
                added.append(url)
    return urls, added, paths


def sitemap_urls() -> list[str]:
    root = ET.parse(REPO_ROOT / "sitemap.xml").getroot()
    urls = [(loc.text or "").strip() for loc in root.iter(f"{SITEMAP_NS}loc")]
    return list(dict.fromkeys(url for url in urls if url))


def fetch_live(path: str) -> tuple[int, bytes]:
    """GET a path from the live site, bypassing caches. Returns (status, body); status 0 on error."""
    url = f"{CHECK_ORIGIN}{path}{'&' if '?' in path else '?'}indexnow-check={int(time.time())}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, b""
    except (urllib.error.URLError, OSError):
        return 0, b""


def key_is_live(key: str) -> Callable[[], bool]:
    def check() -> bool:
        status, body = fetch_live(f"/{key}.txt")
        return status == 200 and body.decode("utf-8", "replace").strip() == key
    return check


def page_is_live(url: str) -> Callable[[], bool]:
    path = urlsplit(url).path
    return lambda: fetch_live(path)[0] == 200


def wait_for_deploy(checks: dict[str, Callable[[], bool]], timeout: float, interval: float = 15) -> bool:
    """Poll until every check passes. Returns False if some are still failing at the deadline."""
    deadline = time.monotonic() + timeout
    pending = dict(checks)
    while True:
        for name, check in list(pending.items()):
            if check():
                log(f"Live: {name}")
                del pending[name]
        if not pending:
            return True
        if time.monotonic() >= deadline:
            log("Still not live: " + ", ".join(pending))
            return False
        time.sleep(interval)


def submit(key: str, urls: list[str]) -> None:
    host = urlsplit(PUBLIC_ORIGIN).netloc
    for start in range(0, len(urls), MAX_URLS_PER_REQUEST):
        batch = urls[start : start + MAX_URLS_PER_REQUEST]
        payload = json.dumps({
            "host": host,
            "key": key,
            "keyLocation": f"{PUBLIC_ORIGIN}/{key}.txt",
            "urlList": batch,
        }).encode("utf-8")
        for attempt in range(1, 4):
            request = urllib.request.Request(ENDPOINT, data=payload, method="POST", headers={
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": USER_AGENT,
            })
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    log(f"IndexNow accepted {len(batch)} URL(s): HTTP {response.status}")
                    break
            except urllib.error.HTTPError as error:
                detail = error.read().decode("utf-8", "replace").strip()[:300]
                if error.code in RETRYABLE and attempt < 3:
                    log(f"IndexNow answered HTTP {error.code}; retrying in {30 * attempt}s")
                    time.sleep(30 * attempt)
                    continue
                reason = REJECTIONS.get(error.code, "unexpected response")
                raise SystemExit(f"IndexNow rejected the request: HTTP {error.code} ({reason}) {detail}")
            except (urllib.error.URLError, OSError) as error:
                if attempt < 3:
                    log(f"Could not reach IndexNow ({error}); retrying in {30 * attempt}s")
                    time.sleep(30 * attempt)
                    continue
                raise SystemExit(f"Could not reach IndexNow: {error}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Notify IndexNow search engines about changed pages.")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--all", action="store_true", help="submit every URL in sitemap.xml")
    scope.add_argument("--since", metavar="GIT_REF", help="submit pages added, changed or deleted after this commit")
    parser.add_argument("--wait", action="store_true", help="wait until the live site serves the change")
    parser.add_argument("--timeout", type=float, default=900, help="seconds --wait may take (default 900)")
    parser.add_argument("--settle", type=float, default=90,
                        help="with --wait, seconds allowed for a deploy that has no new page to check (default 90)")
    parser.add_argument("--dry-run", action="store_true", help="only print the URLs")
    args = parser.parse_args(argv)

    key, key_path = find_key()
    added: list[str] = []
    key_is_new = False
    if args.all:
        urls = sitemap_urls()
    else:
        urls, added, paths = changed_pages(args.since)
        key_is_new = key_path.name in paths
        if key_is_new:
            log("The IndexNow key file is new in these commits, so every sitemap URL is submitted once.")
            urls = list(dict.fromkeys(urls + sitemap_urls()))

    if not urls:
        log("No page was added, changed or deleted; nothing to submit.")
        return 0
    log(f"{len(urls)} URL(s) to submit:")
    for url in urls:
        log(f"  {url}")
    if args.dry_run:
        return 0

    if args.wait:
        if not args.all and not added and not key_is_new:
            # Only changed pages: nothing new can show that the deploy finished, so allow it time.
            log(f"Allowing {args.settle:.0f}s for the deploy to finish.")
            time.sleep(args.settle)
        checks = {"key file": key_is_live(key)}
        checks.update({urlsplit(url).path: page_is_live(url) for url in added})
        if not wait_for_deploy(checks, args.timeout):
            log("The live site does not serve these changes yet. Check the Cloudflare deploy, then re-run.")
            return 1

    submit(key, urls)
    return 0


if __name__ == "__main__":
    sys.exit(main())
