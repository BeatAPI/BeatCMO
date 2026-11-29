"""Regression tests for BeatCMO v1.0.1 dual-audit fixes (Carbon + Astra)."""
from __future__ import annotations

import filecmp
import gzip
import json
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(ROOT / "_system" / "scripts"))
sys.path.insert(0, str(SKILLS / "site-audit" / "scripts"))
sys.path.insert(0, str(SKILLS / "growth-diagnosis" / "scripts"))
sys.path.insert(0, str(SKILLS / "launch-stress-test" / "scripts"))

import beatapi_env  # noqa: E402
import capability  # noqa: E402
import check_client_html  # noqa: E402
import check_evidence  # noqa: E402
import check_keywords  # noqa: E402
import crawl_audit  # noqa: E402
import jev_buyer_panel  # noqa: E402
import route  # noqa: E402
import social_metrics  # noqa: E402


class TestV101Fixes(unittest.TestCase):
    def test_all_skills_with_claude_skill_dir_explain_non_claude_fallback(self):
        missing = []
        for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
            txt = skill_md.read_text(encoding="utf-8")
            if "CLAUDE_SKILL_DIR" in txt and "outside Claude Code" not in txt and "this skill's folder" not in txt:
                missing.append(skill_md.parent.name)
        self.assertEqual(missing, [], f"Skills missing non-Claude fallback note for CLAUDE_SKILL_DIR: {missing}")

    def test_all_30_skill_licenses_match_root_license_bytes(self):
        root_lic = ROOT / "LICENSE"
        mismatches = []
        for skill_dir in sorted(p.parent for p in SKILLS.glob("*/SKILL.md")):
            sk_lic = skill_dir / "LICENSE"
            if not sk_lic.is_file() or not filecmp.cmp(root_lic, sk_lic, shallow=False):
                mismatches.append(skill_dir.name)
        self.assertEqual(mismatches, [], f"Skill LICENSE files out of sync with root LICENSE: {mismatches}")

    def test_crawl_audit_render_with_beatapi_default_urlopen_no_nameerror(self):
        from types import SimpleNamespace
        args = SimpleNamespace(
            mode="full", max_pages=None, timeout=5.0, delay=0.0, concurrency=1, max_minutes=1.0,
            quiet=True, no_psi=True, psi_templates=0, psi_timeout=1.0, no_bot_check=True,
            compare=None, rendered=None, render=None, render_limit=0, url="https://example.com/",
        )
        auditor = crawl_audit.Audit(args)
        with tempfile.TemporaryDirectory() as tmp:
            # Zero-key, no injected opener: must NOT raise NameError on beatapi_env alias
            count = auditor.render_with_beatapi(limit=1, urlopen=None, root=tmp)
            self.assertEqual(count, 0)

    def test_crawl_audit_bounded_deflate_and_gzip_sitemap(self):
        small_deflate = zlib.compress(b"hello world")
        self.assertEqual(crawl_audit._decode_body(small_deflate, {"content-encoding": "deflate"}), b"hello world")
        xml_bytes = b'<?xml version="1.0"?><urlset><url><loc>https://example.com/</loc></url></urlset>'
        gz_xml = gzip.compress(xml_bytes)
        parsed = crawl_audit.parse_sitemap(gz_xml, "https://example.com/sitemap.xml")
        self.assertEqual([u["loc"] for u in parsed["urls"]], ["https://example.com/"])

    def test_render_html_invalid_id_exits_cleanly_without_nameerror(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "render-data.json"
            cfg.write_text(json.dumps({"id": "../escape"}), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SKILLS / "growth-diagnosis" / "scripts" / "render_html.py"),
                 str(cfg), "--out-dir", tmp],
                capture_output=True, text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("Invalid report id", res.stderr)
            self.assertNotIn("NameError", res.stderr)

    def test_normalize_x_posts_to_social_metrics_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_x = Path(tmp) / "x.json"
            norm_list = Path(tmp) / "norm.json"
            norm_metrics = Path(tmp) / "norm_metrics.json"
            raw_x.write_text(
                json.dumps({
                    "user": {"screen_name": "acme_dev"},
                    "timeline": [{
                        "tweet_id": "123456",
                        "created_at": "Sat Nov 28 06:00:02 +0000 2026",
                        "text": "Shipped v1 today",
                        "views": "1500",
                        "favorites": 40,
                        "replies": 5,
                        "retweets": 10,
                    }],
                }),
                encoding="utf-8",
            )
            r1 = subprocess.run(
                [sys.executable, str(SKILLS / "growth-diagnosis" / "scripts" / "normalize_x_posts.py"),
                 str(raw_x), "--out", str(norm_list)],
                capture_output=True, text=True,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            # Bare list from normalize_x_posts.py must cleanly feed social_metrics.analyze()
            res_from_list = social_metrics.analyze(json.loads(norm_list.read_text(encoding="utf-8")))
            self.assertEqual(res_from_list["groups"][0]["posts_n"], 1)
            self.assertEqual(res_from_list["groups"][0]["views_median"], 1500)

            r2 = subprocess.run(
                [sys.executable, str(SKILLS / "growth-diagnosis" / "scripts" / "normalize_x_posts.py"),
                 str(raw_x), "--out", str(norm_metrics), "--metrics-format"],
                capture_output=True, text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            res_from_wrapped = social_metrics.analyze(json.loads(norm_metrics.read_text(encoding="utf-8")))
            self.assertEqual(res_from_wrapped["groups"][0]["posts_n"], 1)

    def test_check_evidence_catches_sub100_percent_and_eur_currency(self):
        rd = {"verdict": "Observed conversion was 47% while CAC hit €450."}
        claims = check_evidence.extract_report_metrics(rd)
        digits = {d for _, d in claims}
        self.assertIn("47", digits)
        self.assertIn("450", digits)

    def test_check_keywords_no_volume_col_returns_none_and_parses_zh_magnitudes(self):
        self.assertIsNone(check_keywords._find_volume_col_index(["Exact Query", "Top 10 Rivals", "Status"]))
        self.assertEqual(check_keywords._find_volume_col_index(["Exact Query", "Monthly Volume", "Status"]), 1)
        self.assertEqual(check_keywords._parse_ints("1.2万"), [12000])
        self.assertEqual(check_keywords._parse_ints("2亿"), [200000000])

    def test_check_client_html_narrowed_zh_bans_allow_normal_commerce_words(self):
        self.assertNotIn("实付", check_client_html.BANNED_ZH)
        self.assertNotIn("采集", check_client_html.BANNED_ZH)
        self.assertIn("本次实付", check_client_html.BANNED_ZH)
        self.assertIn("接口采集", check_client_html.BANNED_ZH)

    def test_jev_buyer_panel_fails_on_zero_valid_answers(self):
        spec = {
            "stimulus": "Unified AI API gateway with verified 50% lower model pricing.",
            "personas": [{"id": "p1", "name": "Founder", "role": "CEO", "state": "Evaluates AI tools for SaaS"}],
        }
        def empty_transport(_payload, _key, _timeout):
            return {"status": "completed", "data": {"answers": {}}}
        with self.assertRaises(RuntimeError):
            jev_buyer_panel.run_panel(
                spec,
                key="sk-test",
                dry_run=False,
                transport=empty_transport,
            )

    def test_brand_slug_validation_blocks_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                beatapi_env.resolve_brand_dir(tmp, slug="../outside")
            with self.assertRaises(ValueError):
                beatapi_env.resolve_brand_dir(tmp, slug="a/b")
            self.assertEqual(beatapi_env.resolve_brand_dir(tmp, slug="acme-co"), Path(tmp) / "brands" / "acme-co")

    def test_route_chinese_triggers_and_ai_search_in_traffic_and_missing_skills(self):
        ranked = route.match_request("帮我做一个增长诊断", SKILLS)
        self.assertTrue(ranked and ranked[0]["skill"] == "growth-diagnosis", f"Expected growth-diagnosis, got {ranked}")
        traffic_skills = [sk for stage in route.GOAL_SEQUENCES["traffic"][1] for sk, _ in stage]
        self.assertIn("ai-search", traffic_skills)
        # Partial skills dir reports missing_skills
        with tempfile.TemporaryDirectory() as tmp:
            partial = Path(tmp) / "skills"
            (partial / "growth-diagnosis").mkdir(parents=True)
            (partial / "growth-diagnosis" / "SKILL.md").write_text(
                (SKILLS / "growth-diagnosis" / "SKILL.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            plan = route.build_goal_plan("diagnose", Path(tmp) / "brand", {"environment": "unknown", "capabilities": {}}, partial)
            self.assertIn("site-audit", plan["missing_skills"])
            self.assertIn("performance-review", plan["missing_skills"])

    def test_capability_detects_codex_cursor_and_gemini_hosts(self):
        for env_map, expected in (
            ({"CODEX_THREAD_ID": "t-1"}, "codex"),
            ({"CURSOR_AGENT": "1"}, "cursor"),
            ({"GEMINI_CLI": "1"}, "gemini-cli"),
        ):
            m = capability.build_manifest(env=env_map, root=tempfile.mkdtemp())
            self.assertEqual(m["environment"], expected)
            self.assertTrue(m["capabilities"]["web-scrape"]["available"])


if __name__ == "__main__":
    unittest.main()
