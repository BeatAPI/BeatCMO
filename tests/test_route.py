from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "_system" / "scripts"
SKILLS = Path(__file__).resolve().parents[1] / "skills"
sys.path.insert(0, str(SCRIPTS))
import route  # noqa: E402


def run(args, env=None, cwd=None):
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "route.py"),
            "--skills-dir",
            str(SKILLS),
            *args,
        ],
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd or tempfile.mkdtemp(),
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


class Route(unittest.TestCase):
    def test_leads_from_empty_dir_prepends_foundation(self):
        plan = run(["--goal", "leads"], env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(plan["workflow"], "Free-Tool & Lead Acquisition")
        stage_zero = {step["skill"] for step in plan["sequence"] if step["stage"] == 0}
        self.assertTrue({"brand-voice", "positioning-angles"} & stage_zero)

    def test_exactly_one_advisor_line_without_keys(self):
        plan = run(["--goal", "traffic"], env={"PATH": "/usr/bin:/bin"})
        self.assertIsNotNone(plan["advisor"])
        self.assertIn("toolset", plan["advisor"])
        self.assertIn("BEATAPI_API_KEY", plan["advisor"]["line"])

    def test_beatapi_grounding_and_no_internal_names(self):
        plan = run(
            ["--goal", "leads"],
            env={
                "PATH": "/usr/bin:/bin",
                "CLAUDECODE": "1",
                "BEATAPI_API_KEY": "sk-test-key",
            },
        )
        providers = {
            provider
            for step in plan["sequence"]
            for provider in step["grounding"]["via"]
        }
        self.assertIn("beatapi", providers)
        self.assertNotIn("br" + "ain", json.dumps(plan).lower())
        self.assertNotIn("sk-test-key", json.dumps(plan))

    def test_task_mode(self):
        plan = run(["--task", "seo-content"], env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(plan["mode"], "task")
        self.assertEqual(plan["sequence"][0]["skill"], "seo-content")

    def test_all_brands(self):
        root = Path(tempfile.mkdtemp())
        for slug in ("acme", "northwind"):
            (root / "brands" / slug).mkdir(parents=True)
            (root / "brands" / slug / "brand.yaml").write_text(
                "brand:\n  slug: {0}\n".format(slug)
            )
        plan = run(
            ["--goal", "convert", "--all-brands", "--root", str(root)],
            env={"PATH": "/usr/bin:/bin"},
        )
        self.assertEqual(plan["mode"], "all-brands")
        self.assertEqual(
            [entry["brand"] for entry in plan["plans"]], ["acme", "northwind"]
        )

    def test_all_brands_overlay_client_env_over_capabilities_file(self):
        root = Path(tempfile.mkdtemp())
        providers = {"acme": "KIT_API_KEY=acme\n", "northwind": "BEEHIIV_API_KEY=northwind\n"}
        for slug, env_file in providers.items():
            client = root / "brands" / slug
            client.mkdir(parents=True)
            (client / "brand.yaml").write_text("brand:\n  slug: {0}\n".format(slug))
            (client / ".env").write_text(env_file)
        manifest = root / "capabilities.json"
        manifest.write_text(json.dumps({"environment": "unknown", "capabilities": {}}))

        plan = run(
            [
                "--goal",
                "leads",
                "--all-brands",
                "--root",
                str(root),
                "--capabilities",
                str(manifest),
            ],
            env={"PATH": "/usr/bin:/bin"},
        )
        by_brand = {entry["brand"]: entry for entry in plan["plans"]}

        def esp_provider(entry):
            return next(
                provider
                for step in entry["sequence"]
                if step["skill"] == "email-sequences"
                for provider in step["grounding"]["via"]
            )

        self.assertEqual(esp_provider(by_brand["acme"]), "kit")
        self.assertEqual(esp_provider(by_brand["northwind"]), "beehiiv")

    def test_all_nine_goals_close_loop_with_performance_review_and_valid_skills(self):
        on_disk = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
        removed = {"onboarding-cro", "paywall-upgrade-cro", "free-tool-strategy", "meta-ads"}
        self.assertEqual(len(route.GOAL_SEQUENCES), 9)

        expected = {
            "diagnose": "growth-diagnosis",
            "traffic": "keyword-research",
            "leads": "lead-magnet",
            "convert": "direct-response-copy",
            "saas-cro": "plg-activation-and-paywall",
            "authority": "brand-voice",
            "launch": "launch-stress-test",
            "retain": "churn-and-referrals",
            "unsure": "positioning-angles",
        }
        for goal, expected_skill in expected.items():
            with self.subTest(goal=goal):
                plan = run(["--goal", goal], env={"PATH": "/usr/bin:/bin"})
                skills = [step["skill"] for step in plan["sequence"]]
                self.assertIn(expected_skill, skills)
                self.assertEqual(skills[-1], "performance-review")
                self.assertEqual(set(skills) & removed, set())
                self.assertTrue(set(skills) <= on_disk, f"unknown skills in {goal}: {set(skills) - on_disk}")
                self.assertEqual(plan["bet_tracking"]["review_skill"], "performance-review")
                self.assertEqual(plan["bet_tracking"]["learnings_writer"], "performance-review")
                self.assertIsNotNone(plan["advisor"])

        for toolset, skill_list in route.CAP_ENHANCES.items():
            self.assertEqual(set(skill_list) & removed, set(), toolset)
            self.assertTrue(set(skill_list) <= on_disk, f"{toolset} names nonexistent skills: {set(skill_list) - on_disk}")

    def test_request_mode_ranks_skills(self):
        plan = run(["--request", "write a welcome email sequence"], env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(plan["mode"], "request")
        self.assertEqual(plan["matches"][0]["skill"], "email-sequences")

    def test_cap_enhances_only_public_keys(self):
        import capability

        self.assertTrue(set(route.CAP_ENHANCES) <= set(capability.CAPABILITY_ORDER))

    def test_advisor_clears_when_goal_keys_present(self):
        plan = run(
            ["--goal", "launch"],
            env={"PATH": "/usr/bin:/bin", "CLAUDECODE": "1"},
        )
        self.assertEqual(plan["advisor"]["toolset"], "creative")
        self.assertIn("BEATAPI_API_KEY", plan["advisor"]["line"])
        plan_with_keys = run(
            ["--goal", "launch"],
            env={
                "PATH": "/usr/bin:/bin",
                "CLAUDECODE": "1",
                "BEATAPI_API_KEY": "sk-test",
                "KIT_API_KEY": "k",
                "META_ACCESS_TOKEN": "m",
            },
        )
        self.assertIsNone(plan_with_keys["advisor"])


if __name__ == "__main__":
    unittest.main()
