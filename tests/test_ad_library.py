"""Ad Library puller: parsing, BeatAPI /v1/web/read contract handling, filtering, and output."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "creative" / "scripts" / "ad_library.py"
FIXTURES = ROOT / "tests" / "fixtures" / "ad-library"

spec = importlib.util.spec_from_file_location("ad_library", SCRIPT)
ad_library = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ad_library)


def run(argv, env=None, fetch=None, root="."):
    """Run main() with a clean environment and captured output."""
    out = io.StringIO()
    old = dict(os.environ)
    os.environ.pop("BEATAPI_API_KEY", None)
    os.environ.update(env or {})
    try:
        with contextlib.redirect_stdout(out):
            kwargs = {"root": root}
            if fetch:
                kwargs["fetch"] = fetch
            code = ad_library.main(argv, **kwargs)
    finally:
        os.environ.clear()
        os.environ.update(old)
    return code, out.getvalue()


class Markdown(unittest.TestCase):
    def setUp(self):
        self.ads = ad_library.parse_markdown((FIXTURES / "search.md").read_text(encoding="utf-8"))
        self.by_id = {a["library_id"]: a for a in self.ads}

    def test_every_card_in_page_order(self):
        self.assertEqual(
            [a["library_id"] for a in self.ads],
            ["1000000000000001", "1000000000000002", "1000000000000003", "1000000000000004"],
        )

    def test_start_dates_and_flags(self):
        video = self.by_id["1000000000000002"]
        self.assertEqual(video["started"].isoformat(), "2026-07-30")
        self.assertEqual(video["media_type"], "video")
        self.assertTrue(video["multiple_versions"])
        self.assertEqual(self.by_id["1000000000000003"]["multiple_versions"], False)

    def test_advertiser_text_cta_and_link(self):
        still = self.by_id["1000000000000004"]
        self.assertEqual(still["advertiser"], "Roastcraft")
        self.assertTrue(still["primary_text"].startswith("Taste your way through great coffee."))
        self.assertEqual(still["headline"], "Start Discovering")
        self.assertEqual(still["cta"], "Shop Now")
        self.assertEqual(still["link_url"], "https://www.roastcraft.example/pages/discovery-trial")
        self.assertEqual(len(still["image_urls"]), 1)
        self.assertIn("s600x600", still["image_urls"][0])

    def test_creator_running_a_brands_ad(self):
        ad = self.by_id["1000000000000003"]
        self.assertEqual(ad["advertiser"], "Harborline")
        self.assertEqual(ad["via"], "sample_creator")
        self.assertEqual(ad["cta"], "Book now")

    def test_video_text_stops_before_player_message(self):
        self.assertNotIn("trouble playing", self.by_id["1000000000000002"]["primary_text"])


class EmbeddedJson(unittest.TestCase):
    def setUp(self):
        self.ads = ad_library.parse_raw_html((FIXTURES / "search.html").read_text(encoding="utf-8"))
        self.by_id = {a["library_id"]: a for a in self.ads}

    def test_video_links_and_poster(self):
        ad = self.by_id["1000000000000002"]
        self.assertEqual(ad["media_type"], "video")
        self.assertEqual(ad["page_id"], "2000000000000001")
        self.assertTrue(ad["video_urls"] and ad["video_urls"][0].startswith("https://video"))
        self.assertTrue(ad["poster_urls"])
        self.assertEqual(ad["same_creative_ads"], 1)

    def test_template_fields_fall_back_to_the_card(self):
        ad = self.by_id["1000000000000002"]
        self.assertTrue(ad["primary_text"].startswith("Discover extraordinary coffees"))
        self.assertEqual(ad["headline"], "Discover New Coffee")

    def test_dynamic_creative_is_not_a_carousel(self):
        self.assertEqual(self.by_id["1000000000000004"]["media_type"], "image")

    def test_json_wins_over_markdown(self):
        md = (FIXTURES / "search.md").read_text(encoding="utf-8")
        raw = (FIXTURES / "search.html").read_text(encoding="utf-8")
        ads = ad_library.parse_page({"markdown": md, "rawHtml": raw})
        self.assertEqual({a["source"] for a in ads}, {"json"})
        self.assertEqual(ad_library.parse_page({"markdown": md, "rawHtml": ""})[0]["source"], "markdown")


class BeatApiWebReadContract(unittest.TestCase):
    def test_locked_origin_and_payload_shape(self):
        self.assertEqual(ad_library.BEATAPI_WEB_READ_URL, "https://api.beatapi.io/v1/web/read")
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps({
                    "object": "web.read",
                    "request_id": "req_live_01",
                    "results": [
                        {
                            "url": "https://www.facebook.com/ads/library/?q=coffee",
                            "title": "Meta Ad Library",
                            "content": (FIXTURES / "search.md").read_text(encoding="utf-8"),
                            "truncated": False,
                        }
                    ],
                    "failed": [],
                }).encode("utf-8")

        def fake_urlopen(req, timeout=180):
            captured["url"] = req.full_url
            captured["body"] = json.loads(req.data.decode("utf-8"))
            return FakeResp()

        page = ad_library.beatapi_web_read(
            "https://www.facebook.com/ads/library/?q=coffee",
            "sk-test-01",
            urlopen=fake_urlopen,
        )
        self.assertEqual(captured["url"], "https://api.beatapi.io/v1/web/read")
        self.assertEqual(captured["body"], {"urls": ["https://www.facebook.com/ads/library/?q=coffee"], "format": "markdown"})
        self.assertNotIn("wait_ms", captured["body"])
        ads = ad_library.parse_page(page)
        self.assertEqual(len(ads), 4)

    def test_from_file_parses_official_beatapi_results_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            saved_json = Path(tmp) / "web_read_response.json"
            saved_json.write_text(
                json.dumps({
                    "object": "web.read",
                    "request_id": "req_saved_02",
                    "results": [
                        {
                            "url": ad_library.search_url("Roastcraft Coffee"),
                            "title": "Ad Library",
                            "content": (FIXTURES / "search.md").read_text(encoding="utf-8"),
                            "truncated": True,
                        }
                    ],
                    "failed": [],
                }),
                encoding="utf-8",
            )
            out_dir = Path(tmp) / "out"
            code, out = run([
                "Roastcraft Coffee",
                "--from-file", str(saved_json),
                "--out", str(out_dir),
                "--no-download",
                "--as-of", "2026-11-16",
            ])
            self.assertEqual(code, 0, out)
            index = json.loads((out_dir / "index.json").read_text(encoding="utf-8"))
            self.assertEqual(index["count"], 4)
            self.assertTrue(index["truncated"])

    def test_failed_web_read_raises_pull_error_not_zero_ads(self):
        with tempfile.TemporaryDirectory() as tmp:
            failed_json = Path(tmp) / "failed.json"
            failed_json.write_text(
                json.dumps({
                    "object": "web.read",
                    "request_id": "req_fail_03",
                    "results": [],
                    "failed": [{"url": "https://www.facebook.com/ads/library/", "error": "upstream timeout"}],
                }),
                encoding="utf-8",
            )
            code, out = run(["Roastcraft Coffee", "--from-file", str(failed_json)])
            self.assertEqual(code, 1)
            self.assertIn("upstream timeout", out)
            self.assertNotIn("held 0 ads", out)

    def test_clean_zero_ads_page_distinguished_from_failure(self):
        def fake_fetch(url, key):
            return {
                "url": url,
                "title": "Meta Ad Library",
                "markdown": "# Meta Ad Library\nNo ads match your search criteria.",
                "rawHtml": "",
                "truncated": True,
            }

        with tempfile.TemporaryDirectory() as tmp:
            code, out = run(
                ["NonexistentSaaSBrandXYZ", "--out", tmp, "--no-download"],
                env={"BEATAPI_API_KEY": "sk-test"},
                fetch=fake_fetch,
            )
            self.assertEqual(code, 0)
            self.assertIn("Page fetched cleanly via BeatAPI Web Read, and 0 active ad cards matched", out)
            self.assertIn("truncated", out)


class Filters(unittest.TestCase):
    def test_advertiser_exact_name_then_contains(self):
        ads = ad_library.parse_markdown((FIXTURES / "search.md").read_text(encoding="utf-8"))
        self.assertEqual(
            [a["library_id"] for a in ad_library.filter_advertiser(ads, "roastcraft")],
            ["1000000000000002", "1000000000000004"],
        )
        self.assertEqual(len(ad_library.filter_advertiser(ads, "gearbin")), 1)
        self.assertEqual(ad_library.filter_advertiser(ads, "nobody here"), [])

    def test_search_url_is_the_working_form(self):
        self.assertEqual(
            ad_library.search_url("coffee subscription"),
            "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=US"
            "&q=coffee%20subscription&search_type=keyword_unordered&media_type=all"
            "&sort_data[mode]=total_impressions&sort_data[direction]=desc",
        )


class Cli(unittest.TestCase):
    def test_no_key_prints_the_url_and_fetches_nothing(self):
        def boom(*args, **kwargs):
            raise AssertionError("no network without a key")

        with tempfile.TemporaryDirectory() as tmp:
            code, out = run(["coffee subscription"], fetch=boom, root=tmp)
            self.assertEqual(code, 0)
            self.assertIn("q=coffee%20subscription", out)
            self.assertIn("BEATAPI_API_KEY", out)

    def test_resolves_key_from_brand_dotenv_when_process_env_unset(self):
        seen = {}

        def fake_fetch(url, key):
            seen["key"] = key
            return {
                "markdown": (FIXTURES / "search.md").read_text(encoding="utf-8"),
                "rawHtml": "",
                "truncated": False,
            }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("BEATAPI_API_KEY=sk-root-key\n", encoding="utf-8")
            (root / "brands" / "client_a").mkdir(parents=True)
            (root / "brands" / "active").write_text("client_a\n", encoding="utf-8")
            (root / "brands" / "client_a" / ".env").write_text("BEATAPI_API_KEY=sk-client-a-key\n", encoding="utf-8")
            out_dir = root / "out"
            code, _ = run(["Roastcraft Coffee", "--out", str(out_dir), "--no-download"], fetch=fake_fetch, root=str(root))
            self.assertEqual(code, 0)
            self.assertEqual(seen["key"], "sk-client-a-key")

    def test_from_file_writes_index_and_board(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run([
                "Roastcraft Coffee", "--from-file", str(FIXTURES / "search.md"), "--advertiser", "Roastcraft",
                "--out", tmp, "--no-download", "--as-of", "2026-11-16",
            ])
            self.assertEqual(code, 0)
            index = json.loads(Path(tmp, "index.json").read_text(encoding="utf-8"))
            self.assertEqual(index["count"], 2)
            first = index["ads"][0]
            self.assertEqual(first["days_running"], 109)
            self.assertEqual(first["ad_library_url"], "https://www.facebook.com/ads/library/?id=1000000000000002")
            board = Path(tmp, "board.html").read_text(encoding="utf-8")
            self.assertIn("109 days", board)
            self.assertIn("Start Discovering", board)

    def test_key_is_never_printed_or_saved(self):
        secret = "sk-beatapi-test-secret-0042"
        seen = {}

        def fake_fetch(url, key):
            seen["key"], seen["url"] = key, url
            return {
                "markdown": (FIXTURES / "search.md").read_text(encoding="utf-8"),
                "rawHtml": (FIXTURES / "search.html").read_text(encoding="utf-8"),
            }

        with tempfile.TemporaryDirectory() as tmp:
            code, out = run(
                ["Roastcraft Coffee", "--out", tmp, "--no-download", "--as-of", "2026-11-16"],
                env={"BEATAPI_API_KEY": secret},
                fetch=fake_fetch,
                root=tmp,
            )
            self.assertEqual(code, 0)
            self.assertEqual(seen["key"], secret)
            self.assertIn("q=Roastcraft%20Coffee", seen["url"])
            self.assertNotIn(secret, out)
            for name in ("index.json", "board.html"):
                self.assertNotIn(secret, Path(tmp, name).read_text(encoding="utf-8"))

    def test_pull_failure_points_to_the_page(self):
        def failing(*args, **kwargs):
            raise ad_library.PullError("BeatAPI Web Read returned HTTP 402: insufficient balance")

        with tempfile.TemporaryDirectory() as tmp:
            code, out = run(["Roastcraft Coffee"], env={"BEATAPI_API_KEY": "sk-x"}, fetch=failing, root=tmp)
            self.assertEqual(code, 1)
            self.assertIn("HTTP 402", out)
            self.assertIn("facebook.com/ads/library", out)


if __name__ == "__main__":
    unittest.main()
