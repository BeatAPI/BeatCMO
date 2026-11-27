"""check_banned.sh: built-in public hygiene rules and external PRIVACY_TERMS_FILE injection."""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "_system" / "scripts" / "check_banned.sh"


def scan(text: str, name: str = "skills/x/SKILL.md", terms_content: str | None = None):
    root = Path(tempfile.mkdtemp())
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

    env = dict(os.environ)
    if terms_content is not None:
        terms_file = Path(tempfile.mkdtemp()) / "privacy-terms.env"
        terms_file.write_text(terms_content, encoding="utf-8")
        env["PRIVACY_TERMS_FILE"] = str(terms_file)
    else:
        env["PRIVACY_TERMS_FILE"] = str(root / "nonexistent-privacy-terms.env")

    return subprocess.run(["bash", str(SCRIPT), str(root)], capture_output=True, text=True, env=env)


class BannedTermsTest(unittest.TestCase):
    def test_clean_tree_passes_without_privacy_file(self):
        result = scan("Use BEATAPI_API_KEY for web, SEO, social data, and creative models.\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_script_contains_zero_hardcoded_internal_lists(self):
        script_src = SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("INTERNAL_RE", script_src)

    def test_builtin_public_hygiene_rules_fail_without_privacy_file(self):
        forbidden_samples = (
            "/Us" + "ers/alice/workspace/project",
            "/Us" + "ers/dev_01/",
            "Boring" + " Marketing",
            "Boring" + "SiteAudit",
            "BORING" + "_INSTALL_HOME",
            "hartline" + "plumbing.com",
            "hartline" + ".test",
            "1,000 " + "credits a month",
            "$50 " + "minimum top-up",
            "sends the right people to " + "Boring",
            "open." + "beatapi.io",
            "@beatapi" + "/cli",
            "REPLICATE" + "_API_TOKEN",
            "FIRECRAWL" + "_API_KEY",
            "EXA" + "_API_KEY",
            "DATAFORSEO" + "_LOGIN",
            "SCRAPECREATORS" + "_API_KEY",
            "ANTHROPIC" + "_API_KEY",
            "OPENAI" + "_API_KEY",
            "Fire" + "crawl",
            "Higgs" + "field",
            "boring" + "funnels",
            "boring" + "marketing.com",
            "act" + "_2847561093",
            "AW" + "-9812345670",
        )
        for sample in forbidden_samples:
            with self.subTest(sample=sample):
                res = scan(f"Sample line referencing {sample} in docs.\n")
                self.assertEqual(res.returncode, 1, f"Expected {sample!r} to fail check_banned.sh")

    def test_fake_looking_ad_id_placeholders_pass(self):
        res = scan("META_AD_ACCOUNT_ID=act" + "_123 or act" + "_1234567890, AW" + "-123456789\n")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_external_privacy_terms_file_injection(self):
        terms_env = (
            "PRIV_I='synth_private_alpha|/Us" + "ers/[A-Za-z0-9._-]+'\n"
            "PRIV_S='SynthCaseExact|\\bSynthTokenBeta\\b'\n"
        )
        for hit in ("SYNTH_PRIVATE_ALPHA", "synth_private_alpha", "SynthCaseExact", "SynthTokenBeta"):
            with self.subTest(hit=hit):
                res = scan(f"Contains {hit} in markdown.\n", terms_content=terms_env)
                self.assertEqual(res.returncode, 1)

        # Case-sensitive PRIV_S should not fire when lowercase
        clean = scan("Contains synthcaseexact lowercase only.\n", terms_content=terms_env)
        self.assertEqual(clean.returncode, 0, clean.stdout)


if __name__ == "__main__":
    unittest.main()
