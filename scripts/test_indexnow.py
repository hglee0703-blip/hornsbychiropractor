"""Check the IndexNow helper against temporary git repositories and a local HTTP endpoint."""

from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indexnow

SITE = indexnow.PUBLIC_ORIGIN
KEY = "0123456789abcdef0123456789abcdef"
SITEMAP = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"  <url><loc>{SITE}/</loc></url>\n"
    f"  <url><loc>{SITE}/about/</loc></url>\n"
    "</urlset>\n"
)


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def write(root: Path, rel: str, text: str = "x") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def commit(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD")


class PageUrlTest(unittest.TestCase):
    def test_maps_served_pages_to_public_urls(self):
        self.assertEqual(indexnow.page_url("index.html"), f"{SITE}/")
        self.assertEqual(indexnow.page_url("blog/neck-pain/index.html"), f"{SITE}/blog/neck-pain/")
        self.assertEqual(indexnow.page_url("ko/services/index.html"), f"{SITE}/ko/services/")

    def test_skips_files_that_are_not_pages(self):
        for path in ("404.html", "styles.css", "sitemap.xml", "robots.txt", "scripts/index.html",
                     ".github/index.html", "assets/blog-images/index.html", "blog/index.htm"):
            self.assertIsNone(indexnow.page_url(path), path)


class RepositoryTest(unittest.TestCase):
    def test_site_has_one_valid_key_file(self):
        key, path = indexnow.find_key()
        self.assertRegex(key, r"^[0-9a-f]{32}$")
        self.assertEqual(path.read_text(encoding="utf-8").strip(), key)

    def test_sitemap_urls_are_unique_public_urls(self):
        urls = indexnow.sitemap_urls()
        self.assertTrue(urls)
        self.assertEqual(len(urls), len(set(urls)))
        self.assertTrue(all(url.startswith(f"{SITE}/") for url in urls))


class ChangedPagesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q")
        write(self.root, "index.html")
        write(self.root, "blog/old-post/index.html")
        write(self.root, "sitemap.xml", SITEMAP)
        self.first = commit(self.root, "first")
        self.patch = patch.object(indexnow, "REPO_ROOT", self.root)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_reports_added_changed_and_deleted_pages(self):
        write(self.root, "index.html", "changed")
        write(self.root, "blog/new-post/index.html")
        (self.root / "blog/old-post/index.html").unlink()
        write(self.root, "assets/picture.webp")
        commit(self.root, "second")

        urls, added, paths = indexnow.changed_pages(self.first)

        self.assertEqual(sorted(urls), sorted([f"{SITE}/", f"{SITE}/blog/new-post/", f"{SITE}/blog/old-post/"]))
        self.assertEqual(added, [f"{SITE}/blog/new-post/"])
        self.assertIn("assets/picture.webp", paths)

    def test_no_page_changes_submit_nothing(self):
        write(self.root, f"{KEY}.txt", KEY)
        base = commit(self.root, "add key")
        write(self.root, "styles.css")
        commit(self.root, "css only")
        with patch.object(indexnow, "submit") as submit, redirect_stdout(io.StringIO()):
            self.assertEqual(indexnow.main(["--since", base]), 0)
        submit.assert_not_called()

    def test_new_key_file_submits_whole_sitemap_once(self):
        write(self.root, f"{KEY}.txt", KEY)
        write(self.root, "blog/new-post/index.html")
        commit(self.root, "add key")
        with patch.object(indexnow, "submit") as submit, redirect_stdout(io.StringIO()):
            self.assertEqual(indexnow.main(["--since", self.first]), 0)
        key, urls = submit.call_args.args
        self.assertEqual(key, KEY)
        self.assertEqual(sorted(urls), sorted([f"{SITE}/blog/new-post/", f"{SITE}/", f"{SITE}/about/"]))

    def test_existing_key_file_submits_only_changes(self):
        write(self.root, f"{KEY}.txt", KEY)
        base = commit(self.root, "add key")
        write(self.root, "blog/new-post/index.html")
        commit(self.root, "new post")
        with patch.object(indexnow, "submit") as submit, redirect_stdout(io.StringIO()):
            self.assertEqual(indexnow.main(["--since", base]), 0)
        self.assertEqual(submit.call_args.args, (KEY, [f"{SITE}/blog/new-post/"]))


class Recorder(BaseHTTPRequestHandler):
    status = 200
    bodies: list = []

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        Recorder.bodies.append((self.headers.get("Content-Type"), json.loads(self.rfile.read(length))))
        self.send_response(Recorder.status)
        self.end_headers()

    def log_message(self, *args):
        pass


class SubmitTest(unittest.TestCase):
    def setUp(self):
        Recorder.bodies = []
        Recorder.status = 200
        self.server = HTTPServer(("127.0.0.1", 0), Recorder)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        endpoint = f"http://127.0.0.1:{self.server.server_port}/indexnow"
        self.patch = patch.object(indexnow, "ENDPOINT", endpoint)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.server.shutdown()
        self.server.server_close()

    def test_sends_protocol_payload(self):
        with redirect_stdout(io.StringIO()):
            indexnow.submit(KEY, [f"{SITE}/", f"{SITE}/about/"])
        content_type, body = Recorder.bodies[0]
        self.assertTrue(content_type.startswith("application/json"))
        self.assertEqual(body, {
            "host": "hornsbychiropractor.com",
            "key": KEY,
            "keyLocation": f"{SITE}/{KEY}.txt",
            "urlList": [f"{SITE}/", f"{SITE}/about/"],
        })

    def test_rejected_key_stops_with_reason(self):
        Recorder.status = 403
        with self.assertRaises(SystemExit) as raised:
            indexnow.submit(KEY, [f"{SITE}/"])
        self.assertIn("HTTP 403", str(raised.exception))
        self.assertEqual(len(Recorder.bodies), 1)


class WaitTest(unittest.TestCase):
    def test_waits_until_every_check_passes(self):
        calls = {"n": 0}

        def becomes_live():
            calls["n"] += 1
            return calls["n"] >= 3

        with redirect_stdout(io.StringIO()):
            self.assertTrue(indexnow.wait_for_deploy({"page": becomes_live, "key": lambda: True}, 5, interval=0))
        self.assertEqual(calls["n"], 3)

    def test_gives_up_at_the_deadline(self):
        with redirect_stdout(io.StringIO()):
            self.assertFalse(indexnow.wait_for_deploy({"page": lambda: False}, 0, interval=0))


if __name__ == "__main__":
    unittest.main()
