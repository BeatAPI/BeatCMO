"""Trigger check: plain user requests should route to the right BeatCMO skill."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(ROOT / "_system" / "scripts"))
import route  # noqa: E402

REQUESTS = {
    "start-here": ["where do I start with marketing", "set up my business"],
    "growth-diagnosis": ["run a company growth diagnosis and HTML growth report for this site"],
    "site-audit": [
        "run a technical seo audit and crawl my site",
        "are AI crawlers blocked by my robots.txt",
        "is google indexing my pages, check my sitemap",
    ],
    "competitive-intel": ["who am I up against and what are competitors charging"],
    "audience-research": ["who is my audience and what do customers say"],
    "positioning-angles": ["how should I position my product, what's the hook"],
    "brand-voice": ["this sounds generic, make it sound like me"],
    "pricing-strategy": ["help me set SaaS pricing tiers and a value metric"],
    "launch-stress-test": ["run a launch stress test with a buyer panel simulation before launch"],
    "keyword-research": ["what should I write about on our blog"],
    "comparison-pages": ["write a competitor comparison page and X vs Y alternatives page"],
    "i18n-seo": ["design our international multilingual seo and hreflang setup"],
    "seo-content": ["write a blog post about AI workflow automation cost"],
    "programmatic-seo": ["generate pages from data, one for every integration"],
    "ai-search": ["does ChatGPT recommend my business"],
    "landing-page": ["build me a landing page for our SaaS trial offer"],
    "direct-response-copy": ["write a sales page that makes this convert"],
    "plg-activation-and-paywall": [
        "improve onboarding CRO, user activation, and empty state design",
        "design our paywall CRO, reverse trial upgrade, and feature gate design",
    ],
    "churn-and-referrals": ["reduce churn with a cancel flow and build a customer referral program"],
    "lead-magnet": [
        "grow my email list with a free checklist",
        "brainstorm an engineering as marketing free tool strategy and ROI calculator idea",
    ],
    "creative": [
        "generate an image for this campaign",
        "make ads for my SaaS brand, ugc ads and static ads",
        "write hooks for ads and ad concepts for my video ad",
    ],
    "launch-distribution": ["plan our product hunt launch, show hn, and directory submissions"],
    "paid-ads": [
        "write my ads and launch a campaign",
        "is my facebook pixel working, conversions api setup and meta ads preflight",
    ],
    "social-content": ["write me a LinkedIn post"],
    "content-atomizer": ["repurpose this blog post into social posts"],
    "long-form-article": ["write a long article, a playbook with real numbers"],
    "email-sequences": ["write a welcome email sequence"],
    "newsletter": ["draft this week's newsletter edition"],
    "content-decay-and-links": ["run a content decay, keyword cannibalization, and internal linking audit"],
    "performance-review": ["here's my GSC export, how did it perform"],
}


class Triggers(unittest.TestCase):
    def test_every_catalog_skill_has_requests(self):
        on_disk = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
        self.assertEqual(len(on_disk), 30)
        self.assertEqual(sorted(on_disk - set(REQUESTS)), [], "add trigger requests for new skills")
        self.assertEqual(sorted(set(REQUESTS) - on_disk), [], "remove trigger requests for deleted skills")

    def test_no_trigger_phrase_is_shared_by_two_skills(self):
        owners = {}
        for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
            frontmatter = route._frontmatter(skill_md.read_text(encoding="utf-8"))
            for phrase in route._frontmatter_value(frontmatter, "when_to_use").split(","):
                key = " ".join(route._words(phrase))
                if key:
                    owners.setdefault(key, set()).add(skill_md.parent.name)
        shared = {k: sorted(v) for k, v in owners.items() if len(v) > 1}
        self.assertEqual(shared, {}, f"one phrase, one skill: {shared}")

    def test_requests_route_to_expected_skill(self):
        for skill, requests in REQUESTS.items():
            for request in requests:
                with self.subTest(skill=skill, request=request):
                    ranked = route.match_request(request, SKILLS)
                    top = ranked[0]["skill"] if ranked else None
                    self.assertEqual(top, skill, f"{request!r} -> {ranked}")


if __name__ == "__main__":
    unittest.main()
