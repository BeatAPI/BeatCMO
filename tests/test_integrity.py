"""Repository-wide structural integrity, cross-reference, registry, count, and packaging guards."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(ROOT / "_system" / "scripts"))
import capability  # noqa: E402
import route  # noqa: E402

REMOVED_SKILLS = {
    "free-tool-strategy",
    "meta-ads",
    "onboarding-cro",
    "paywall-upgrade-cro",
    "reviews",
    "local-seo",
}

HOST_SLASH_COMMANDS = {
    "plugin",
    "schedule",
    "permissions",
    "help",
    "clear",
    "compact",
}

DOC_SURFACES = [
    ROOT / "README.md",
    ROOT / "README.zh-CN.md",
    ROOT / "SYSTEM-GUIDE.md",
    ROOT / "TOOLS.md",
    ROOT / "CHANGELOG.md",
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".claude-plugin" / "marketplace.json",
    ROOT / "_system" / "scripts" / "install.sh",
    ROOT / "_system" / "scripts" / "route.py",
    ROOT / "skills" / "start-here" / "SKILL.md",
]


class RepoIntegrityTests(unittest.TestCase):
    def test_no_removed_skill_references_anywhere_in_docs_or_skills(self):
        scan_files = (
            list(SKILLS.rglob("*.md"))
            + list((ROOT / "automations").rglob("*.md"))
            + list((ROOT / "_system").rglob("*.md"))
            + DOC_SURFACES
        )
        pattern = re.compile(r"(?<![A-Za-z0-9_-])/(" + "|".join(sorted(REMOVED_SKILLS)) + r")\b")
        hits = []
        for path in scan_files:
            text = path.read_text(encoding="utf-8")
            for m in pattern.finditer(text):
                line_no = text.count("\n", 0, m.start()) + 1
                hits.append(f"{path.relative_to(ROOT)}:{line_no} -> /{m.group(1)}")
        self.assertEqual(hits, [], "Dead/removed skill references found:\n" + "\n".join(hits))

    def test_relative_skill_file_references_exist_on_disk(self):
        # Match explicit relative paths like references/foo.md, modes/bar.md, scripts/baz.py, automations/routines/x.md
        rel_re = re.compile(
            r"(?:(?:\$\{CLAUDE_SKILL_DIR\}/\.\./([a-z0-9-]+)/(references|modes|scripts)/([A-Za-z0-9_./-]+?\.(?:json|mjs|md|py|sh|js)))"
            r"|(?:\$\{CLAUDE_SKILL_DIR\}/(references|modes|scripts)/([A-Za-z0-9_./-]+?\.(?:json|mjs|md|py|sh|js)))"
            r"|(?<![A-Za-z0-9_./-])(references|modes|scripts)/([A-Za-z0-9_./-]+?\.(?:json|mjs|md|py|sh|js))"
            r"|(?<![A-Za-z0-9_./-])(automations/[A-Za-z0-9_./-]+?\.(?:json|md)))"
        )
        missing = []
        for md in sorted(list(SKILLS.rglob("*.md")) + list((ROOT / "automations").rglob("*.md"))):
            text = md.read_text(encoding="utf-8")
            # Determine owning skill directory if inside skills/<name>/...
            skill_dir = None
            if SKILLS in md.parents:
                rel_parts = md.relative_to(SKILLS).parts
                if rel_parts:
                    skill_dir = SKILLS / rel_parts[0]

            for m in rel_re.finditer(text):
                token = m.group(0)
                if "<" in token or "{" in token.replace("${CLAUDE_SKILL_DIR}", ""):
                    continue
                if m.group(1):
                    target = SKILLS / m.group(1) / m.group(2) / m.group(3)
                elif m.group(4) and skill_dir:
                    target = skill_dir / m.group(4) / m.group(5)
                elif m.group(6) and skill_dir:
                    subdir, rel_name = m.group(6), m.group(7)
                    # Check owning skill first; allow start-here/references/... or sibling mention like "/keyword-research's references/..."
                    target = skill_dir / subdir / rel_name
                    if not target.is_file():
                        # Check if line explicitly names another skill (e.g., `/ai-search's references/aeo-facts.md` or `start-here/references/...`)
                        line_start = text.rfind("\n", 0, m.start()) + 1
                        line_end = text.find("\n", m.end())
                        line = text[line_start : len(text) if line_end == -1 else line_end]
                        other_matches = [
                            SKILLS / other / subdir / rel_name
                            for other in (p.parent.name for p in SKILLS.glob("*/SKILL.md"))
                            if other in line and (SKILLS / other / subdir / rel_name).is_file()
                        ]
                        if other_matches:
                            target = other_matches[0]
                elif m.group(8):
                    target = ROOT / m.group(8)
                else:
                    continue

                if not target.is_file():
                    line_no = text.count("\n", 0, m.start()) + 1
                    missing.append(f"{md.relative_to(ROOT)}:{line_no} -> {token} (expected {target.relative_to(ROOT)})")

        self.assertEqual(missing, [], "Broken relative file references:\n" + "\n".join(missing))

    def test_creative_roles_all_exist_in_model_registry(self):
        registry_text = (SKILLS / "creative" / "references" / "MODEL_REGISTRY.md").read_text(encoding="utf-8")
        # Extract role names from markdown table first column `| **role-name** |` or `| `role-name` |`
        registry_roles = set(re.findall(r"\|\s*(?:\*\*|`)+([a-z][a-z0-9-]+)(?:\*\*|`)+\s*\|", registry_text))
        self.assertGreaterEqual(len(registry_roles), 15)

        # Check backticked role tokens referenced beside "role" in creative docs
        role_ref_re = re.compile(r"\brole\s+`([a-z][a-z0-9-]+)`|`([a-z][a-z0-9-]+)`\s+role\b")
        unknown = []
        for md in [
            SKILLS / "creative" / "SKILL.md",
            SKILLS / "creative" / "references" / "model-routing.md",
            *sorted((SKILLS / "creative" / "modes").glob("*.md")),
        ]:
            text = md.read_text(encoding="utf-8")
            for m in role_ref_re.finditer(text):
                role_name = m.group(1) or m.group(2)
                if role_name not in registry_roles:
                    unknown.append(f"{md.relative_to(ROOT)} -> {role_name}")
        self.assertEqual(unknown, [], f"Creative roles missing from MODEL_REGISTRY.md: {unknown}")

    def test_all_skill_enhances_with_toolsets_are_valid(self):
        valid_toolsets = set(capability.CAPABILITY_ORDER)
        bad = []
        for sk in sorted(SKILLS.glob("*/SKILL.md")):
            fm = route._frontmatter(sk.read_text(encoding="utf-8"))
            for ts in re.findall(r"^\s*-\s*toolset:\s*([a-z0-9-]+)\s*$", fm, flags=re.M):
                if ts not in valid_toolsets:
                    bad.append(f"{sk.parent.name}: {ts}")
        self.assertEqual(bad, [], f"Unknown toolsets in enhances_with: {bad}")

    def test_counts_consistent_across_all_ten_manifests_and_docs(self):
        on_disk = sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))
        self.assertEqual(len(on_disk), 30)
        specialist = [s for s in on_disk if s != "start-here"]
        self.assertEqual(len(specialist), 29)
        self.assertEqual(len(route.GOAL_SEQUENCES), 9)

        stale_count_re = re.compile(r"\b(?:28|32|33|38)\s+(?:AI\s+marketing\s+&\s+growth\s+)?(?:specialist\s+|CMO\s+)?skills\b", re.I)
        stale_zh_re = re.compile(r"(?:28|32|33|38)\s*个(?:精锐\s*)?Skill")

        for doc in DOC_SURFACES:
            text = doc.read_text(encoding="utf-8")
            with self.subTest(doc=str(doc.relative_to(ROOT))):
                self.assertIsNone(stale_count_re.search(text), f"Stale skill count in {doc.name}")
                self.assertIsNone(stale_zh_re.search(text), f"Stale ZH skill count in {doc.name}")
                self.assertIn("29", text, f"Expected 29 specialist skills count in {doc.name}")

    def test_package_sh_builds_clean_zip_with_license_and_zh_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                ["bash", str(ROOT / "_system" / "scripts" / "package.sh"), "--output-dir", tmp],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)
            version = (ROOT / "_system" / "VERSION").read_text(encoding="utf-8").strip()
            archive = Path(tmp) / f"BeatCMO-{version}.zip"
            self.assertTrue(archive.is_file())

            with zipfile.ZipFile(archive) as zf:
                names = set(zf.namelist())
                self.assertIn("BeatCMO/LICENSE", names)
                self.assertIn("BeatCMO/README.md", names)
                self.assertIn("BeatCMO/README.zh-CN.md", names)
                self.assertIn("BeatCMO/_system/VERSION", names)
                for sk in SKILLS.glob("*/SKILL.md"):
                    self.assertIn(f"BeatCMO/skills/{sk.parent.name}/SKILL.md", names)
                leaked = [
                    n for n in names
                    if "__pycache__" in n or n.endswith(".pyc") or "/.env" in n or n.startswith("BeatCMO/brands/")
                ]
                self.assertEqual(leaked, [])


if __name__ == "__main__":
    unittest.main()
