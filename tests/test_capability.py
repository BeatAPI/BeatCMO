from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_system" / "scripts"))
import capability as cap  # noqa: E402


class Manifest(unittest.TestCase):
    def test_baseline_unknown_env(self):
        m = cap.build_manifest(env={}, root=tempfile.mkdtemp())
        expected_order = [
            "web-scrape",
            "web-search",
            "seo-data",
            "social-data",
            "creative",
            "esp",
            "analytics",
            "search-console",
            "ads",
            "social-api",
            "scheduling",
        ]
        self.assertEqual(m["environment"], "unknown")
        self.assertFalse(m["capabilities"]["web-scrape"]["available"])
        self.assertFalse(m["beatapi"]["configured"])
        self.assertEqual(m["beatapi"]["mode"], "none")
        self.assertEqual(cap.CAPABILITY_ORDER, expected_order)
        self.assertEqual(list(m["capabilities"]), expected_order)

    def test_claude_code_baseline_web(self):
        m = cap.build_manifest(env={"CLAUDECODE": "1"}, root=tempfile.mkdtemp())
        self.assertEqual(m["environment"], "claude-code")
        self.assertEqual(m["capabilities"]["web-scrape"]["via"], "webfetch")
        self.assertEqual(m["capabilities"]["web-search"]["via"], "websearch")
        self.assertFalse(m["capabilities"]["seo-data"]["available"])

    def test_single_beatapi_key_unlocks_five_toolsets(self):
        m = cap.build_manifest(
            env={"CLAUDECODE": "1", "BEATAPI_API_KEY": "sk-test-secret-0001"},
            root=tempfile.mkdtemp(),
        )
        self.assertTrue(m["beatapi"]["configured"])
        self.assertEqual(m["beatapi"]["mode"], "api_key")
        for toolset in ("web-scrape", "web-search", "seo-data", "social-data", "creative"):
            self.assertTrue(m["capabilities"][toolset]["available"], toolset)
            self.assertEqual(m["capabilities"][toolset]["via"], "beatapi", toolset)
        self.assertNotIn("sk-test-secret-0001", json.dumps(m))

    def test_mcp_connected_env_or_mcp_json_unlocks_beatapi_without_key_in_env(self):
        m_env = cap.build_manifest(
            env={"CLAUDECODE": "1", "BEATAPI_MCP_CONNECTED": "1"},
            root=tempfile.mkdtemp(),
        )
        self.assertTrue(m_env["beatapi"]["configured"])
        self.assertEqual(m_env["beatapi"]["mode"], "mcp")
        for toolset in ("web-scrape", "web-search", "seo-data", "social-data", "creative"):
            self.assertTrue(m_env["capabilities"][toolset]["available"], toolset)
            self.assertEqual(m_env["capabilities"][toolset]["via"], "beatapi-mcp", toolset)

        root = Path(tempfile.mkdtemp())
        (root / ".mcp.json").write_text(
            json.dumps({"mcpServers": {"beatapi": {"type": "http", "url": "https://beatapi.io/mcp"}}}),
            encoding="utf-8",
        )
        m_cfg = cap.build_manifest(env={}, root=str(root))
        self.assertTrue(m_cfg["beatapi"]["configured"])
        self.assertEqual(m_cfg["beatapi"]["mode"], "mcp")

    def test_no_internal_toolsets(self):
        internal_key = "B" + "RAIN_API_KEY"
        internal_home = "H" + "ERMES_HOME"
        m = cap.build_manifest(
            env={internal_key: "z", internal_home: "/tmp"}, root=tempfile.mkdtemp()
        )
        manifest = json.dumps(m).lower()
        self.assertNotIn("br" + "ain", manifest)
        self.assertNotIn("h" + "ermes", manifest)

    def test_brand_env_overrides_root_env(self):
        root = Path(tempfile.mkdtemp())
        (root / ".env").write_text("KIT_API_KEY=rootkey\n", encoding="utf-8")
        (root / "brands" / "acme").mkdir(parents=True)
        (root / "brands" / "acme" / ".env").write_text("BEEHIIV_API_KEY=brandkey\n", encoding="utf-8")
        (root / "brands" / "active").write_text("acme\n", encoding="utf-8")
        m = cap.build_manifest(env={}, root=str(root), brand_dir="auto")
        self.assertEqual(m["capabilities"]["esp"]["providers"], ["kit", "beehiiv"])
        self.assertIn("brands/acme/.env", m["env_sources"])
        out = json.dumps(m)
        self.assertNotIn("rootkey", out)
        self.assertNotIn("brandkey", out)

    def test_brand_files_include_preferences_and_five_strategy_docs(self):
        for fname in (
            "preferences.md",
            "product-information.md",
            "marketing-strategy.md",
            "competitor-analysis.md",
            "brand-voice.md",
            "content-strategy.md",
        ):
            self.assertIn(fname, cap.BRAND_FILES)

    def test_cli_runs(self):
        r = subprocess.run(
            [sys.executable, str(Path(cap.__file__)), "--json"],
            capture_output=True,
            text=True,
            cwd=tempfile.mkdtemp(),
        )
        self.assertEqual(r.returncode, 0)
        json.loads(r.stdout)


if __name__ == "__main__":
    unittest.main()
