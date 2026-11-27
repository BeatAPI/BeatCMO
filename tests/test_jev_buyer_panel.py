"""Unit tests for skills/launch-stress-test/scripts/jev_buyer_panel.py (model:jev-1.14 contract)."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "launch-stress-test" / "scripts" / "jev_buyer_panel.py"

spec = importlib.util.spec_from_file_location("jev_buyer_panel", SCRIPT)
jev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jev)


def sample_panel_spec():
    return {
        "stimulus": {
            "headline": "Automate cross-team ops handoffs in 4 minutes",
            "offer": "14-day self-serve trial · Starter $79/mo for up to 10 builders",
            "proof": "SOC 2 Type II · Cuts manual status chasing by 6.4 hrs/week across 140 SaaS teams",
        },
        "personas": [
            {"name": "Cold Skeptic RevOps Lead", "role": "VP RevOps at 60-person B2B SaaS", "current_tool": "Zapier + Linear"},
            {"name": "Budget-Conscious Founder", "role": "Seed-stage AI SaaS Founder", "current_tool": "Slack + Notion"},
        ],
    }


class JevBuyerPanelTest(unittest.TestCase):
    def test_locked_production_origin(self):
        self.assertEqual(jev.BEATAPI_RUN_URL, "https://api.beatapi.io/v1/capabilities/run")
        self.assertEqual(jev.MODEL_REFERENCE, "model:jev-1.14")

    def test_default_questions_match_verified_jev_schema(self):
        jev.validate_questions(jev.DEFAULT_QUESTIONS)
        self.assertEqual(jev.DEFAULT_QUESTIONS["cta_click"]["type"], "noul")
        self.assertEqual(jev.DEFAULT_QUESTIONS["self_serve_pay"]["type"], "noul")
        self.assertEqual(jev.DEFAULT_QUESTIONS["top_objection"]["type"], "choice")
        self.assertIsInstance(jev.DEFAULT_QUESTIONS["top_objection"]["criteria"], dict)
        self.assertEqual(jev.DEFAULT_QUESTIONS["differentiation_clarity"]["type"], "score")
        self.assertIsInstance(jev.DEFAULT_QUESTIONS["differentiation_clarity"]["criteria"], list)

    def test_rejects_hallucinated_likelihood_type_and_bad_criteria(self):
        with self.assertRaises(jev.SchemaValidationError):
            jev.validate_questions({"bad_q": {"type": "likelihood", "instructions": "Will they buy?"}})

        with self.assertRaises(jev.SchemaValidationError):
            jev.validate_questions({"bad_choice": {"type": "choice", "instructions": "Pick one", "criteria": ["a", "b"]}})

        with self.assertRaises(jev.SchemaValidationError):
            jev.validate_questions({
                "too_many_labels": {
                    "type": "score",
                    "instructions": "Rate 1-11",
                    "criteria": [f"{i} - level" for i in range(1, 12)],
                }
            })

    def test_dry_run_emits_valid_beatapi_requests_with_zero_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            res = jev.run_panel(sample_panel_spec(), dry_run=True, out_dir=out_dir)
            self.assertEqual(res["mode"], "dry-run")
            self.assertEqual(len(res["requests"]), 2)
            req0 = res["requests"][0]
            self.assertEqual(req0["reference"], "model:jev-1.14")
            self.assertIn("state", req0["input"])
            self.assertIn("questions", req0["input"])
            md = (out_dir / "buyer-panel.md").read_text(encoding="utf-8")
            self.assertIn("SIMULATED BUYER-PANEL SIGNALS", md)

    def test_live_simulated_execution_and_brand_env_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "brands" / "northpeak").mkdir(parents=True)
            (root / "brands" / "active").write_text("northpeak\n", encoding="utf-8")
            (root / "brands" / "northpeak" / ".env").write_text("BEATAPI_API_KEY=sk-brand-isolated-99\n", encoding="utf-8")

            seen_keys = []
            responses = iter([
                {
                    "data": {
                        "output": {
                            "cta_click": 0.68,
                            "self_serve_pay": 0.41,
                            "top_objection": "switching_cost",
                            "differentiation_clarity": 4,
                        }
                    }
                },
                {
                    "data": {
                        "status": "queued",
                        "task_id": "task_jev_2",
                    },
                    "poll_after_seconds": 0.01,
                },
                {
                    "data": {
                        "status": "succeeded",
                        "output": {
                            "cta_click": 0.52,
                            "self_serve_pay": 0.35,
                            "top_objection": "switching_cost",
                            "differentiation_clarity": 3,
                        },
                    }
                },
            ])

            def fake_transport(payload, key, timeout):
                seen_keys.append(key)
                return next(responses)

            out_dir = root / "panel-out"
            res = jev.run_panel(
                sample_panel_spec(),
                dry_run=False,
                out_dir=out_dir,
                root=str(root),
                transport=fake_transport,
                sleep_fn=lambda _: None,
            )
            self.assertEqual(seen_keys[0], "sk-brand-isolated-99")
            self.assertEqual(res["aggregates"]["mean_cta_click"], 0.6)
            self.assertEqual(res["aggregates"]["mean_self_serve_pay"], 0.38)
            self.assertEqual(res["aggregates"]["dominant_objection"], "switching_cost")
            md = (out_dir / "buyer-panel.md").read_text(encoding="utf-8")
            self.assertIn("SIMULATED BUYER-PANEL SIGNALS", md)
            self.assertNotIn("sk-brand-isolated-99", md)

    def test_official_noul_envelope_single_label_score_assets_and_cli_aliases(self):
        # Reject raw URL string in assets (model:jev-1.14 requires Base64 image object)
        bad_spec = sample_panel_spec()
        bad_spec["assets"] = {"hero": "https://cdn.example.com/hero.png"}
        with self.assertRaises(jev.SchemaValidationError):
            jev.validate_panel_spec(bad_spec)

        valid_asset = {"type": "image", "format": "png", "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB"}
        spec_obj = sample_panel_spec()
        spec_obj["assets"] = {"hero_screenshot": valid_asset}
        spec_obj["questions"] = {
            "cta_click": {"type": "noul", "instructions": "Will they click?"},
            "self_serve_pay": {"type": "noul", "instructions": "Will they pay?"},
            "single_anchor": {"type": "score", "instructions": "Anchor check", "criteria": ["1 - clear"]},
        }
        responses = iter([
            {"data": {"output": {"cta_click": {"noul": 0.68}, "self_serve_pay": {"noul": 0.0}, "single_anchor": {"score": 0}}}},
            {"data": {"output": {"cta_click": {"noul": 0.32}, "self_serve_pay": {"noul": 0.4}, "single_anchor": {"score": 0}}}},
        ])
        seen_payloads = []

        def fake_transport(payload, key, timeout):
            seen_payloads.append(payload)
            return next(responses)

        with tempfile.TemporaryDirectory() as tmp:
            res = jev.run_panel(spec_obj, dry_run=False, key="sk-test", transport=fake_transport, sleep_fn=lambda _: None)
            self.assertEqual(seen_payloads[0]["input"]["assets"], {"hero_screenshot": valid_asset})
            self.assertEqual(res["aggregates"]["mean_cta_click"], 0.5)
            self.assertEqual(res["aggregates"]["mean_self_serve_pay"], 0.2)

            spec_file = Path(tmp) / "panel-input.json"
            out_json = Path(tmp) / "panel-results.json"
            spec_file.write_text(json.dumps(spec_obj), encoding="utf-8")
            rc = jev.main(["--input", str(spec_file), "--dry-run", "--output", str(out_json)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_json.is_file())


if __name__ == "__main__":
    unittest.main()
