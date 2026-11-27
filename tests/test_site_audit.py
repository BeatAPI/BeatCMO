"""site-audit crawler: robots rules for AI crawlers, sitemap parsing, page extraction,
BeatAPI /v1/web/read metadata preservation, bidirectional hreflang + self-referencing canonicals,
findings, content signals, and a local crawl of the Northpeak AI SaaS fixture site."""
from __future__ import annotations

import functools
import gzip
import http.server
import importlib.util
import io
import json
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "site-audit" / "scripts" / "crawl_audit.py"
SITE = ROOT / "tests" / "fixtures" / "site-audit" / "site"

_spec = importlib.util.spec_from_file_location("crawl_audit", SCRIPT)
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)


def fixture(rel):
    return (SITE / rel).read_text(encoding="utf-8")


def fake_response(url, html, status=200, headers=None, chain=None):
    hdrs = {"content-type": "text/html; charset=utf-8"}
    hdrs.update(headers or {})
    return {
        "url": url, "requested_url": url, "final_url": url, "status": status, "headers": hdrs,
        "body": html.encode("utf-8"), "chain": chain or [], "first_ttfb_ms": 20, "ttfb_ms": 20,
        "total_ms": 25, "error": None, "truncated": False,
    }


def make_audit():
    args = SimpleNamespace(
        mode="full", max_pages=None, timeout=5.0, delay=0.0, concurrency=1, max_minutes=1.0,
        quiet=True, no_psi=True, psi_templates=0, psi_timeout=1.0, no_bot_check=True,
        compare=None, rendered=None, render=None, render_limit=0, url="https://northpeak.example/",
    )
    return ca.Audit(args)


ROBOTS = """# sample
User-agent: *
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php
Disallow: /*.pdf$

User-agent: GPTBot
User-agent: CCBot
Disallow: /

user-agent: perplexitybot
sitemap: https://northpeak.example/sitemap.xml
disallow: /blog/
Allow: /blog/public-

User-agent: ClaudeBot
Disallow: /
Allow: /
"""


class IdentityAndHygiene(unittest.TestCase):
    def test_tool_token_and_locked_beatapi_origin(self):
        self.assertEqual(ca.TOOL_TOKEN, "BeatCMOSiteAudit")
        self.assertIn("BeatCMOSiteAudit", ca.TOOL_UA)
        self.assertEqual(ca.BEATAPI_WEB_READ_ENDPOINT, "https://api.beatapi.io/v1/web/read")


class RobotsForAiBots(unittest.TestCase):
    def setUp(self):
        self.robots = ca.Robots(ROBOTS)

    def test_named_group_blocks_gptbot_and_shared_group_blocks_ccbot(self):
        pol = self.robots.policy("GPTBot", ["/", "/features/"])
        self.assertEqual(pol["state"], "blocked")
        self.assertTrue(pol["named_group"])
        self.assertEqual(pol["root_rule"], "Disallow: /")
        self.assertEqual(self.robots.policy("CCBot")["state"], "blocked")

    def test_unnamed_bot_follows_the_star_group(self):
        pol = self.robots.policy("OAI-SearchBot", ["/", "/features/"])
        self.assertEqual(pol["state"], "allowed")
        self.assertFalse(pol["named_group"])
        self.assertIn("/wp-admin/", pol["disallowed_paths"])
        self.assertFalse(self.robots.check("OAI-SearchBot", "/wp-admin/options.php")[0])
        self.assertTrue(self.robots.check("OAI-SearchBot", "/wp-admin/admin-ajax.php")[0], "longest match wins")

    def test_case_insensitive_agent_and_sitemap_line_inside_a_group(self):
        self.assertFalse(self.robots.check("PerplexityBot", "/blog/how-to")[0])
        self.assertTrue(self.robots.check("PerplexityBot", "/blog/public-notes")[0])
        self.assertEqual(self.robots.policy("PerplexityBot", ["/", "/blog/a"])["state"], "partial")
        self.assertIn("https://northpeak.example/sitemap.xml", self.robots.sitemaps)

    def test_tie_goes_to_allow(self):
        self.assertTrue(self.robots.check("ClaudeBot", "/anything")[0])

    def test_wildcard_and_end_anchor(self):
        self.assertFalse(self.robots.check("Googlebot", "/files/spec.pdf")[0])
        self.assertTrue(self.robots.check("Googlebot", "/files/spec.pdf?v=2")[0])

    def test_no_robots_means_everything_allowed(self):
        empty = ca.Robots("")
        self.assertEqual(empty.policy("GPTBot")["state"], "allowed")
        self.assertEqual(empty.policy("GPTBot")["follows"], "no rules")

    def test_cloudflare_managed_block_and_content_signals(self):
        text = (
            "# BEGIN Cloudflare Managed content\nUser-Agent: *\nContent-signal: search=yes, ai-train=no\nAllow: /\n\n"
            "User-agent: ClaudeBot\nDisallow: /\n# END Cloudflare Managed Content\n"
        )
        r = ca.Robots(text)
        self.assertTrue(r.cloudflare_managed)
        self.assertEqual(r.content_signals, ["search=yes, ai-train=no"])
        self.assertEqual(r.policy("ClaudeBot")["state"], "blocked")
        self.assertEqual(r.policy("Claude-SearchBot")["state"], "allowed")


SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://northpeak.example/</loc><lastmod>2026-10-01</lastmod></url>
  <url><loc>https://northpeak.example/features/</loc><lastmod>2026-10-02</lastmod></url>
  <url><loc>/old-offer/</loc></url>
</urlset>"""


class SitemapParse(unittest.TestCase):
    def test_urlset(self):
        out = ca.parse_sitemap(SITEMAP.encode(), "https://northpeak.example/sitemap.xml")
        self.assertEqual(out["kind"], "urlset")
        self.assertEqual(out["url_count"], 3)
        self.assertEqual(out["lastmod"], 2)
        self.assertEqual([u["loc"] for u in out["urls"]][-1], "https://northpeak.example/old-offer/")
        self.assertEqual(out["errors"], [])

    def test_index_and_gzip(self):
        index = (
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            "<sitemap><loc>https://northpeak.example/pages.xml.gz</loc></sitemap></sitemapindex>"
        )
        out = ca.parse_sitemap(gzip.compress(index.encode()), "https://northpeak.example/sitemap.xml")
        self.assertEqual(out["kind"], "sitemapindex")
        self.assertEqual(out["children"], ["https://northpeak.example/pages.xml.gz"])

    def test_html_and_entities_are_refused(self):
        html_doc = ca.parse_sitemap(b"<!doctype html><html><body>Not found</body></html>", "https://northpeak.example/sitemap.xml")
        self.assertIsNone(html_doc["kind"])
        self.assertIn("HTML", html_doc["errors"][0])
        evil = ca.parse_sitemap(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><urlset/>', "https://northpeak.example/s.xml")
        self.assertIsNone(evil["kind"])
        self.assertIn("DOCTYPE", evil["errors"][0])


class PageExtraction(unittest.TestCase):
    def test_title_meta_and_canonical(self):
        page = ca.extract_page("https://northpeak.example/", fixture("index.html"))
        self.assertEqual(page["title"], "Northpeak AI | Workflow Automation SaaS")
        self.assertTrue(page["description"].startswith("Sample AI workflow automation SaaS site"))
        self.assertEqual(page["canonical_html"], ["/"])
        self.assertTrue(page["viewport"])
        self.assertEqual(page["lang"], "en")
        self.assertEqual(page["h1_count"], 1)
        self.assertFalse(page["noindex"])
        self.assertIn("4155550100", page["tel"])
        self.assertEqual(page["schema"]["orgs"][0]["name"], "Northpeak AI")
        nav = [l for l in page["links_internal"] if l["pos"] == "nav"]
        self.assertEqual(len(nav), 4)
        self.assertEqual(sum(1 for i in page["images"] if i["alt"] is None), 1)

    def test_noindex_from_meta_and_scoped_header(self):
        old = ca.extract_page("https://northpeak.example/old-offer/", fixture("old-offer/index.html"))
        self.assertTrue(old["noindex"])
        self.assertEqual(old["robots_meta"], ["noindex", "follow"])
        html_doc = "<html><head><title>x</title></head><body><p>hi</p></body></html>"
        self.assertTrue(ca.extract_page("https://n.example/a", html_doc, {"x-robots-tag": "googlebot: noindex"})["noindex"])
        self.assertFalse(ca.extract_page("https://n.example/a", html_doc, {"x-robots-tag": "otherbot: noindex, nofollow"})["noindex"])
        self.assertTrue(ca.extract_page("https://n.example/a", html_doc, {"x-robots-tag": "noindex"})["noindex"])

    def test_challenge_markers_ignore_normal_pages_with_recaptcha(self):
        normal = {"status": 200, "headers": {}, "body": b"<html>" + b"x" * 5000 + b"<script src='https://www.google.com/recaptcha/api.js'></script></html>"}
        self.assertIsNone(ca.challenge_markers(normal))
        blocked = {"status": 403, "headers": {}, "body": b"<html><body>Please complete the captcha</body></html>"}
        self.assertTrue(ca.challenge_markers(blocked))
        cf = {"status": 403, "headers": {"cf-mitigated": "challenge"}, "body": b""}
        self.assertIn("Cloudflare", ca.challenge_markers(cf))

    def test_js_shell_is_detected_but_a_small_static_page_is_not(self):
        shell = (
            '<html><head><title>App</title></head><body><div id="root"></div>'
            '<script src="/static/app.js"></script></body></html>'
        )
        self.assertTrue(ca.extract_page("https://n.example/", shell)["js_shell"])
        small = "<html><head><title>Tiny</title></head><body><h1>Hello</h1><p>A short static page.</p></body></html>"
        self.assertFalse(ca.extract_page("https://n.example/", small)["js_shell"])


class BeatApiWebReadAndHreflang(unittest.TestCase):
    def test_beatapi_web_read_parses_results_preserves_head_schema_and_logs_failed(self):
        audit = make_audit()
        audit.host = "northpeak.example"
        audit.origin = "https://northpeak.example"
        audit.home_url = "https://northpeak.example/"
        audit.robots_by_host = {"northpeak.example": ca.Robots("")}

        shell_html = (
            '<!doctype html><html lang="en"><head>'
            '<title>Northpeak Pricing | $99/mo</title>'
            '<meta name="description" content="Transparent SaaS workflow pricing.">'
            '<link rel="canonical" href="https://northpeak.example/pricing/">'
            '<script type="application/ld+json">{"@context":"https://schema.org","@type":"SoftwareApplication","name":"Northpeak AI"}</script>'
            '</head><body><nav><a href="/features/">Features</a></nav><div id="root"></div>'
            '<script src="/app.js"></script></body></html>'
        )
        fail_html = (
            '<!doctype html><html lang="en"><head><title>Docs</title>'
            '<link rel="canonical" href="https://northpeak.example/docs/"></head>'
            '<body><div id="root"></div><script src="/docs.js"></script></body></html>'
        )
        audit.record_page("https://northpeak.example/pricing/", fake_response("https://northpeak.example/pricing/", shell_html), 1, "link")
        audit.record_page("https://northpeak.example/docs/", fake_response("https://northpeak.example/docs/", fail_html), 1, "link")
        self.assertTrue(audit.pages["https://northpeak.example/pricing/"]["js_shell"])

        def fake_urlopen(req, timeout=90):
            payload = json.loads(req.data.decode("utf-8"))
            target_url = payload["urls"][0]

            class Resp:
                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return False

                def read(self):
                    if target_url.endswith("/pricing/"):
                        return json.dumps({
                            "object": "web.read",
                            "request_id": "req_wr_1",
                            "results": [
                                {
                                    "url": target_url,
                                    "title": "Rendered Pricing Title",
                                    "content": "# Simple SaaS Pricing\n\nStarter costs $99/mo and saves 38% of ops handoff time across 120 teams.",
                                    "truncated": False,
                                }
                            ],
                            "failed": [],
                        }).encode("utf-8")
                    return json.dumps({
                        "object": "web.read",
                        "request_id": "req_wr_2",
                        "results": [],
                        "failed": [{"url": target_url, "reason": "blocked"}],
                    }).encode("utf-8")

            return Resp()

        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".env").write_text("BEATAPI_API_KEY=sk-audit-test\n", encoding="utf-8")
            applied = audit.render_with_beatapi(limit=5, urlopen=fake_urlopen, root=tmp)

        self.assertEqual(applied, 1)
        pricing = audit.pages["https://northpeak.example/pricing/"]
        # CRITICAL: original HTML <title>, <meta description>, <link rel="canonical">, nav links, and JSON-LD MUST remain intact!
        self.assertEqual(pricing["title"], "Northpeak Pricing | $99/mo")
        self.assertEqual(pricing["description"], "Transparent SaaS workflow pricing.")
        self.assertEqual(pricing["canonical_html"], ["https://northpeak.example/pricing/"])
        self.assertIn("SoftwareApplication", pricing["schema"]["types"])
        self.assertEqual(len(pricing["links_internal"]), 1)
        # Preserve original js_shell diagnostic while marking rendered content attached
        self.assertTrue(pricing["js_shell"])
        self.assertTrue(pricing["js_shell_rendered"])
        self.assertGreaterEqual(pricing["word_count"], 12)
        self.assertEqual(pricing["h1_count"], 1)
        # Failed URL reason must appear in both notes and not_checked
        self.assertTrue(any("blocked" in n for n in audit.notes))
        self.assertTrue(any("docs/" in nc["what"] for nc in audit.not_checked))

    def test_hreflang_validates_reciprocity_codes_and_self_referencing_canonicals(self):
        # 1. Clean reciprocal EN + JA cluster with x-default and self-referencing canonicals passes
        clean = make_audit()
        clean.host = "northpeak.example"
        clean.origin = "https://northpeak.example"
        clean.home_url = "https://northpeak.example/"
        clean.robots_by_host = {"northpeak.example": ca.Robots("")}
        en_ok = (
            '<!doctype html><html lang="en"><head><title>Northpeak AI</title>'
            '<link rel="canonical" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="en" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="ja" href="https://northpeak.example/ja/">'
            '<link rel="alternate" hreflang="x-default" href="https://northpeak.example/">'
            '</head><body><main><h1>Workflow automation</h1></main></body></html>'
        )
        ja_ok = (
            '<!doctype html><html lang="ja"><head><title>Northpeak AI 日本語</title>'
            '<link rel="canonical" href="https://northpeak.example/ja/">'
            '<link rel="alternate" hreflang="en" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="ja" href="https://northpeak.example/ja/">'
            '<link rel="alternate" hreflang="x-default" href="https://northpeak.example/">'
            '</head><body><main><h1>ワークフロー自動化</h1></main></body></html>'
        )
        clean.record_page("https://northpeak.example/", fake_response("https://northpeak.example/", en_ok), 0, "home")
        clean.record_page("https://northpeak.example/ja/", fake_response("https://northpeak.example/ja/", ja_ok), 1, "link")
        clean.site = {"robots": {"state": "present", "url": "https://northpeak.example/robots.txt", "sitemaps_declared": []},
                      "sitemap": {"state": "present", "files": [], "url_count": 2, "truncated": False}}
        clean.sitemap_urls = {"https://northpeak.example/", "https://northpeak.example/ja/"}
        clean.prepare()
        findings_ok, fine_ok = clean.analyze()
        self.assertNotIn("hreflang_issues", {f["id"] for f in findings_ok})
        self.assertIn("hreflang_issues", {f["id"] for f in fine_ok})

        # 2. Broken JA page pointing canonical at English root + using 'jp' typo + missing return link FAILS
        broken = make_audit()
        broken.host = "northpeak.example"
        broken.origin = "https://northpeak.example"
        broken.home_url = "https://northpeak.example/"
        broken.robots_by_host = {"northpeak.example": ca.Robots("")}
        en_bad = (
            '<!doctype html><html lang="en"><head><title>Northpeak AI</title>'
            '<link rel="canonical" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="en" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="jp" href="https://northpeak.example/ja/">'
            '<link rel="alternate" hreflang="x-default" href="https://northpeak.example/">'
            '</head><body><main><h1>Workflow automation</h1></main></body></html>'
        )
        ja_bad = (
            '<!doctype html><html lang="ja"><head><title>Northpeak AI 日本語</title>'
            '<link rel="canonical" href="https://northpeak.example/">'
            '<link rel="alternate" hreflang="ja" href="https://northpeak.example/ja/">'
            '</head><body><main><h1>ワークフロー自動化</h1></main></body></html>'
        )
        broken.record_page("https://northpeak.example/ja/", fake_response("https://northpeak.example/ja/", ja_bad), 1, "link")
        broken.record_page("https://northpeak.example/", fake_response("https://northpeak.example/", en_bad), 0, "home")
        broken.site = {"robots": {"state": "present", "url": "https://northpeak.example/robots.txt", "sitemaps_declared": []},
                       "sitemap": {"state": "present", "files": [], "url_count": 2, "truncated": False}}
        broken.sitemap_urls = {"https://northpeak.example/", "https://northpeak.example/ja/"}
        broken.prepare()
        findings_bad, _ = broken.analyze()
        by_id = {f["id"]: f for f in findings_bad}
        self.assertIn("hreflang_issues", by_id)
        self.assertEqual(by_id["hreflang_issues"]["count"], 2)
        details = " | ".join(e["detail"] for e in by_id["hreflang_issues"]["examples"])
        self.assertIn("non-self-referencing canonical", details)
        self.assertIn("jp", details)
        self.assertIn("doesn't link back", details)

        # 3. Missing x-default and reciprocal return link mismatch specifically flagged
        noreturn = make_audit()
        noreturn.host = "northpeak.example"
        noreturn.origin = "https://northpeak.example"
        noreturn.home_url = "https://northpeak.example/"
        noreturn.robots_by_host = {"northpeak.example": ca.Robots("")}
        ja_noreturn = (
            '<!doctype html><html lang="ja"><head><title>Northpeak AI 日本語</title>'
            '<link rel="canonical" href="https://northpeak.example/ja/">'
            '<link rel="alternate" hreflang="ja" href="https://northpeak.example/ja/">'
            '</head><body><main><h1>ワークフロー自動化</h1></main></body></html>'
        )
        noreturn.record_page("https://northpeak.example/", fake_response("https://northpeak.example/", en_ok), 0, "home")
        noreturn.record_page("https://northpeak.example/ja/", fake_response("https://northpeak.example/ja/", ja_noreturn), 1, "link")
        noreturn.site = clean.site
        noreturn.sitemap_urls = clean.sitemap_urls
        noreturn.prepare()
        findings_nr, _ = noreturn.analyze()
        nr_details = " | ".join(e["detail"] for e in {f["id"]: f for f in findings_nr}["hreflang_issues"]["examples"])
        self.assertIn("no x-default", nr_details)
        self.assertIn("doesn't link back", nr_details)


class ContentSignals(unittest.TestCase):
    def test_article_signals(self):
        page = ca.extract_page(
            "https://northpeak.example/blog/workflow-automation-cost/",
            fixture("blog/workflow-automation-cost/index.html"),
        )
        sig = page["signals"]
        self.assertEqual(sig["question_headings"], 3)
        self.assertEqual(sig["answer_capsules"], 1, "only the first answer is short, self-contained and link-light")
        self.assertGreaterEqual(sig["stats"], 4)
        self.assertGreaterEqual(sig["quotations"], 1)
        self.assertEqual(sig["cited_sources"], 1)
        self.assertEqual(sig["visible_date"], "October 20, 2026")
        self.assertEqual(sig["newest_date"], "2026-10-20")
        self.assertEqual(sig["author"], "Dana Reyes")
        self.assertEqual(len(page["schema"]["parse_errors"]), 1)
        self.assertIn("BlogPosting", page["schema"]["types"])

    def test_dates_parse_without_guessing(self):
        self.assertEqual(str(ca.parse_date("Sept 3, 2026")), "2026-09-03")
        self.assertEqual(str(ca.parse_date("3 March 2025")), "2025-03-03")
        self.assertIsNone(ca.parse_date("03/04/2025"))


class Findings(unittest.TestCase):
    def build(self):
        audit = make_audit()
        audit.host = "northpeak.example"
        audit.origin = "https://northpeak.example"
        audit.home_url = "https://northpeak.example/"
        audit.robots_by_host = {"northpeak.example": ca.Robots("User-agent: *\nDisallow: /wp-admin/\n")}
        pages = {
            "https://northpeak.example/": fixture("index.html"),
            "https://northpeak.example/features/": fixture("features/index.html"),
            "https://northpeak.example/old-offer/": fixture("old-offer/index.html"),
            "https://northpeak.example/blog/workflow-automation-cost/": fixture("blog/workflow-automation-cost/index.html"),
        }
        for url, html_doc in pages.items():
            audit.record_page(url, fake_response(url, html_doc), 0 if url.endswith(".example/") else 1, "link")
        audit.record_page(
            "https://northpeak.example/contact/",
            fake_response("https://northpeak.example/contact/", "Not found", status=404),
            1,
            "link",
        )
        audit.sitemap_urls = {
            "https://northpeak.example/",
            "https://northpeak.example/features/",
            "https://northpeak.example/old-offer/",
        }
        audit.site = {
            "robots": {"state": "present", "url": "https://northpeak.example/robots.txt", "sitemaps_declared": ["x"]},
            "sitemap": {"state": "present", "files": [], "url_count": 3, "truncated": False},
        }
        audit.prepare()
        return audit

    def test_noindex_in_sitemap_is_reported_with_its_evidence(self):
        findings, _ = self.build().analyze()
        by_id = {f["id"]: f for f in findings}
        self.assertIn("noindex_in_sitemap", by_id)
        f = by_id["noindex_in_sitemap"]
        self.assertEqual(f["urls"], ["https://northpeak.example/old-offer/"])
        self.assertEqual(f["severity"], "high")
        self.assertIn("meta robots: noindex, follow", f["examples"][0]["detail"])
        self.assertNotIn("noindex_pages", by_id)

    def test_broken_nav_link_and_fine_list(self):
        findings, fine = self.build().analyze()
        by_id = {f["id"]: f for f in findings}
        self.assertEqual(by_id["broken_internal_links"]["severity"], "critical")
        self.assertIn("https://northpeak.example/contact/", by_id["broken_internal_links"]["urls"])
        fine_ids = {x["id"] for x in fine}
        self.assertIn("robots_blocks_google", fine_ids)
        self.assertNotIn("robots_blocks_google", by_id)
        for f in findings:
            self.assertTrue(f["observation"], f["id"])
            self.assertIn(f["severity"], ca.SEVERITY_ORDER)

    def test_calibrated_severities(self):
        self.assertEqual(ca.CHECKS["llms_txt_missing"]["severity"], "info")
        self.assertEqual(ca.CHECKS["no_structured_data"]["severity"], "info")
        self.assertEqual(ca.CHECKS["title_length"]["severity"], "low")
        self.assertEqual(ca.CHECKS["robots_blocks_google"]["severity"], "critical")
        self.assertEqual(ca.CHECKS["noindex_key_pages"]["severity"], "critical")

    def test_cwv_ratings_and_compare(self):
        self.assertEqual(ca.Audit.rate("lcp_ms", 2600), "needs improvement")
        self.assertEqual(ca.Audit.rate("cls", 0.3), "poor")
        old = {
            "generated_at": "a",
            "findings": [
                {"id": "x", "severity": "high", "title": "X", "count": 3},
                {"id": "y", "severity": "low", "title": "Y", "count": 1},
            ],
        }
        new = {
            "findings": [
                {"id": "x", "severity": "high", "title": "X", "count": 1},
                {"id": "z", "severity": "critical", "title": "Z", "count": 1},
            ],
        }
        ch = ca.compare(old, new)
        self.assertEqual([c["id"] for c in ch["new"]], ["z"])
        self.assertEqual([c["id"] for c in ch["resolved"]], ["y"])
        self.assertEqual(ch["changed"][0]["count"], [3, 1])


class AutoCompare(unittest.TestCase):
    def test_auto_compare_picks_the_same_site_only(self):
        root = Path(tempfile.mkdtemp())
        for folder, url in (
            ("site-audit-northpeak-example-2026-11-01", "https://www.northpeak.example/"),
            ("site-audit-other-example-2026-11-10", "https://other.example/"),
        ):
            (root / "campaigns" / folder).mkdir(parents=True)
            (root / "campaigns" / folder / "findings.json").write_text(
                json.dumps({"final_url": url, "findings": []}),
                encoding="utf-8",
            )
        cwd = os.getcwd()
        os.chdir(root)
        try:
            found = ca.find_previous(Path("campaigns/site-audit-northpeak-example-2026-11-16"), "northpeak.example")
        finally:
            os.chdir(cwd)
        self.assertEqual(found.parent.name, "site-audit-northpeak-example-2026-11-01")


class _FixtureHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path.endswith((".txt", ".xml")) and (SITE / path.lstrip("/")).is_file():
            body = (SITE / path.lstrip("/")).read_text(encoding="utf-8").replace("{{BASE}}", f"http://{self.headers['Host']}").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain" if path.endswith(".txt") else "application/xml")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_HEAD(self):
        super().do_HEAD()


class TinyCrawl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(_FixtureHandler, directory=str(SITE))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def run_crawl(self, out, *extra):
        with redirect_stdout(io.StringIO()):
            code = ca.main([self.base + "/", "--out", out, "--no-psi", "--delay", "0", "--quiet", "--max-minutes", "1", *extra])
        self.assertEqual(code, 0)
        return json.loads((Path(out) / "findings.json").read_text(encoding="utf-8"))

    def test_crawl_finds_the_planted_problems(self):
        out = tempfile.mkdtemp()
        data = self.run_crawl(out)
        by_id = {f["id"]: f for f in data["findings"]}
        self.assertIn(self.base + "/old-offer/", by_id["noindex_in_sitemap"]["urls"])
        self.assertTrue({self.base + "/contact/", self.base + "/gone/"} <= set(by_id["broken_internal_links"]["urls"]))
        self.assertIn(self.base + "/features/agent-workflows", by_id["internal_links_to_redirects"]["urls"])
        self.assertEqual(data["site"]["sitemap"]["state"], "present")
        self.assertEqual(data["site"]["sitemap"]["url_count"], 6)
        self.assertEqual(data["site"]["ai_crawlers"]["GPTBot"]["state"], "blocked")
        self.assertEqual(data["site"]["ai_crawlers"]["OAI-SearchBot"]["state"], "allowed")
        self.assertEqual(data["site"]["edge_check"]["bots"]["OAI-SearchBot"]["verdict"], "allowed")
        self.assertIn("Core Web Vitals", [n["what"] for n in data["not_checked"]])
        self.assertTrue((Path(out) / "pages.jsonl").is_file())
        again = self.run_crawl(tempfile.mkdtemp(), "--compare", str(Path(out) / "findings.json"))
        self.assertIn("changes", again)
        self.assertEqual(again["changes"]["new"], [])
        self.assertEqual(again["changes"]["resolved"], [])


if __name__ == "__main__":
    unittest.main()
