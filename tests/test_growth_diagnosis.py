"""End-to-end tests for skills/growth-diagnosis (EN + ZH HTML render, all 3 gates, beatapi_call, normalize_x_posts)."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "growth-diagnosis" / "scripts"

_call_spec = importlib.util.spec_from_file_location("beatapi_call", SCRIPTS / "beatapi_call.py")
beatapi_call = importlib.util.module_from_spec(_call_spec)
_call_spec.loader.exec_module(beatapi_call)


def sample_render_data_en():
    return {
        "id": "northpeak",
        "lang": "en",
        "brand": "BeatCMO",
        "name": "Northpeak AI",
        "domain": "northpeak.example",
        "category": "Multi-Location Workflow Automation SaaS",
        "report_date": "2026-11-26",
        "evidence_date": "2026-11-26",
        "target_keywords": [
            "multi location scheduling software",
            "northpeak alternative",
            "free shift handoff template",
        ],
        "business": {
            "headline": "Northpeak AI is workflow and shift automation software for multi-branch operations teams (Central Entity: automated shift scheduling and cross-location handoff SaaS for operations directors).",
            "lead": "Operations leaders adopt Northpeak AI when spreadsheets and chat threads begin dropping cross-location shift handoffs. None of the top pages on the current marketing site explain this multi-location automation capability clearly to non-branded search visitors.",
            "cards": [
                ["Product", "Automated shift & ops handoffs", "Syncs branch schedules, SOP checklists, and exception alerts across 5 to 200 locations in real time."],
                ["Buyers", "VP Operations & Regional Directors", "Branch managers start the 14-day self-serve trial; regional directors approve annual rollouts."],
                ["Pricing", "$99/location/mo self-serve", "Transparent Starter ($99) and Pro ($169) tiers with zero sales gate and instant workspace provisioning."],
                ["Bottleneck", "Near-zero non-brand search capture", "Over 85% of current signups come from direct URLs and founder referrals rather than commercial search."],
            ],
            "channels": [
                ["Organic Search", "Under-indexed on commercial intent", "Ranks #1 for brand name, but holds 0 top-20 positions across non-brand category and comparison queries."],
                ["Social & Founder Video", "Dormant", "Official X and YouTube accounts published only 2 posts in the past 60 days despite strong product velocity."],
                ["Direct & Customer Referrals", "Primary revenue engine", "Existing multi-branch operators refer peers, validating strong product retention once activated."],
            ],
            "access": [
                ["Self-Serve Trial", "14-day full-feature trial with sample multi-branch workspace, no credit card required"],
                ["Published Tiers", "Starter $99/location/mo, Pro $169/location/mo, Enterprise custom SLA"],
            ],
            "path": ["Commercial Search / Peer Referral", "Comparison or Calculator Page", "14-Day Interactive Trial", "Multi-Location Annual Plan"],
            "path_note": "Adding dedicated comparison tables and an interactive overtime-cost calculator bridges cold commercial searchers straight into the self-serve sandbox.",
            "question": "How should Northpeak AI capture high-intent operations buyers comparing workflow and scheduling platforms over the next 90 days?",
        },
        "verdict": "Northpeak AI has strong self-serve product capabilities and transparent pricing, yet forfeits high-intent buyers because zero comparison pages, workflow calculators, or active founder demos exist.",
        "verdict_action": "Ship five honest competitor comparison pages and one interactive overtime-savings calculator first, then pair them with weekly 60-second workflow walkthroughs.",
        "summary": [
            ["What Works", "Frictionless self-serve trial and clear pricing", "Buyers can inspect exact per-location pricing in plain HTML and reach a populated sandbox in under four minutes."],
            ["Priority Gap", "Zero bottom-of-funnel comparison or calculator pages", "Prospects searching `multi location scheduling software` or `northpeak alternative` land exclusively on rival comparison matrices."],
            ["AI Readiness", "Crawlers allowed, entity schema incomplete", "robots.txt welcomes OAI-SearchBot and PerplexityBot, but missing SoftwareApplication JSON-LD weakens AI citation accuracy."],
        ],
        "seo": {
            "title": "High-intent category and switching searches flow entirely to competitors while free-template demand goes untapped",
            "intro": "In our November 2026 US search sample, Northpeak AI's technical foundation is clean, yet none of the commercial buying queries have a dedicated landing page. Even zero-volume defensive queries like `free shift handoff template` show emerging autocomplete demand.",
            "table": {
                "headers": ["Query", "US Monthly Volume", "Difficulty", "Current Position"],
                "rows": [
                    ["`multi location scheduling software`", 1600, 32, "Not in top 20"],
                    ["`northpeak alternative`", 390, 18, "No comparison page"],
                    ["`free shift handoff template`", 0, 5, "No free tool page"],
                ],
                "note": "US English search sample verified November 2026. Zero-volume long-tail row included to verify zero rendering fidelity.",
            },
            "findings": [
                {
                    "title": "Commercial switching queries have no dedicated destination on northpeak.example",
                    "good": "Server-rendered HTML loads cleanly, canonical tags self-reference properly, and AI search bots face zero firewall blocks.",
                    "gap": "The marketing site contains only 14 pages total and lacks `/vs/` comparison pages, integration pages, and interactive calculators.",
                    "impact": "Operations buyers shortlisting vendors never encounter Northpeak AI during final side-by-side evaluation, inflating paid acquisition pressure.",
                    "action": "Publish 5 structured HTML comparison pages and 1 ungated overtime calculator linked directly into the 14-day trial flow (Priority 01).",
                    "links": [["Homepage", "https://northpeak.example/"], ["Pricing", "https://northpeak.example/pricing"]],
                },
                {
                    "title": "AI assistants lack structured SoftwareApplication schema and an llms.txt index",
                    "gap": "Homepage markup omits SoftwareApplication pricing/feature properties and `/llms.txt` returns 404, forcing assistants to guess plan limits.",
                    "impact": "When buyers ask ChatGPT or Perplexity to compare multi-location scheduling tools, Northpeak AI is omitted or described vaguely.",
                    "action": "Ship `/llms.txt` and complete `Organization` + `SoftwareApplication` JSON-LD on homepage and pricing routes, then re-test 15 buyer prompts in 30 days.",
                    "links": [["Pricing", "https://northpeak.example/pricing"]],
                },
            ],
        },
        "social": {
            "title": "Public social channels look inactive when operations buyers check for proof of product velocity",
            "intro": "B2B SaaS buyers routinely inspect founder X profiles, YouTube walkthroughs, and Reddit threads before migrating mission-critical branch workflows.",
            "findings": [
                {
                    "title": "Two posts in 60 days leave prospects without visual workflow proof",
                    "gap": "Northpeak AI published 2 announcements in 60 days and 0 screen-recorded walkthroughs demonstrating multi-location exception handoffs.",
                    "impact": "Evaluating directors who click social footer links see a quiet timeline and hesitate to invest team onboarding time.",
                    "action": "Record one 60-second screen-plus-founder walkthrough every week showing a real multi-branch scheduling bottleneck solved end to end (Priority 02).",
                }
            ],
        },
        "peers_title": "Direct SaaS peers capture switching buyers through structured comparison tables and ungated calculators",
        "peers": [
            {
                "role": "Direct SaaS Peer",
                "name": "ShiftGrid",
                "facts": [["Starting price", "$89/location"], ["Published /vs/ pages", 0]],
                "seen": "Reviewed ShiftGrid's pricing architecture, template hub, and search footprint in November 2026 ($89/location base tier; 0 localized Spanish pages).",
                "practice": "Publishes side-by-side HTML feature matrices for major incumbents; embeds an ungated labor-cost calculator above the fold that bridges directly into a pre-filled workspace.",
                "lesson": "Northpeak AI can win bottom-of-funnel switching intent rapidly by shipping honest per-location pricing comparisons with real workflow screenshots.",
                "limit": "ShiftGrid relies on a 6-year backlink profile, so Northpeak AI should target specific multi-location and handoff queries rather than broad HR terms.",
            }
        ],
        "peer_takeaway": "Winning SaaS challengers treat comparison matrices and interactive calculators as core product surfaces rather than generic blog content.",
        "actions_title": "Two high-leverage bets and a 30-day retest contract",
        "actions": [
            {
                "title": "Ship 5 live-verified comparison pages and 1 ungated overtime calculator",
                "why": "Directly captures buyers searching `multi location scheduling software`, `northpeak alternative`, and `free shift handoff template` with verifiable pricing and workflow proof.",
                "signal": "Retest in 30–60 days: all 6 URLs indexed, >=3 queries entering top 20, and >2.5% visitor-to-trial start rate.",
            },
            {
                "title": "Ship SoftwareApplication JSON-LD, llms.txt, and weekly 60-second founder walkthroughs",
                "why": "Eliminates AI entity ambiguity for ChatGPT/Perplexity citations while giving evaluating ops leaders visible proof of shipping velocity.",
                "signal": "Retest in 30 days: Rich Results validation clean, `/llms.txt` live, and accurate pricing cited across 15 buyer-intent AI prompts.",
            },
        ],
        "defer": "Defer broad top-of-funnel HR glossary articles and paid display retargeting until comparison pages and the calculator establish baseline trial conversion.",
        "limits": "This diagnosis reflects public web, US search, and public social snapshots as of November 2026. Exact trial-to-paid conversion and cohort retention require first-party analytics verification.",
        "sources": [
            ["Northpeak AI Homepage", "https://northpeak.example/"],
            ["Northpeak AI Pricing", "https://northpeak.example/pricing"],
        ],
    }


def sample_render_data_zh():
    return {
        "id": "northpeak",
        "lang": "zh",
        "brand": "BeatCMO",
        "name": "Northpeak AI",
        "domain": "northpeak.example",
        "category": "多门店排班与跨班次协同 SaaS",
        "report_date": "2026-11-26",
        "evidence_date": "2026-11-26",
        "target_keywords": [
            "multi location scheduling software",
            "northpeak alternative",
            "free shift handoff template",
        ],
        "business": {
            "headline": "Northpeak AI 是面向多门店与多班次运营团队的自动化排班及交接协同 SaaS（核心实体 Central Entity：服务连锁与分布式运营总监的多门店排班与异常交接自动化软件）。",
            "lead": "当门店数量从三五家扩张到几十家时，靠表格和群聊传达调班与交接事项会频繁漏单。Northpeak AI 把排班规则、班次交接清单与超时预警做成开箱即用的自助工作台，但目前官网首页以外几乎没有承接非品牌商业搜索词的专门页面。",
            "cards": [
                ["核心产品", "多门店排班与交接自动化", "实时同步各分店排班表、标准作业清单与异常升级提醒，4 分钟内可跑通示例工作区。"],
                ["目标买家", "运营副总裁与区域总监", "一线店长先发起 14 天自助试用，区域运营负责人验证省时效果后拍板年度订阅。"],
                ["收费模式", "$99/门店/月透明自助定价", "Starter $99、Pro $169 明码标价且无需绑卡即可试用，没有强制销售电话门槛。"],
                ["当前卡点", "非品牌高意图搜索几乎为零", "超过八成注册来自老客户转介绍与直接输入网址，高意图选型流量被竞对拦截。"],
            ],
            "channels": [
                ["自然搜索（SEO / AI 搜索）", "仅品牌词有排名，品类词缺位", "品牌词排第一，但 `multi location scheduling software` 等选型词均未进前 20。"],
                ["公开社媒与创始人演示", "长期沉寂", "过去 60 天官方账号仅发帖 2 条，缺少直观的多门店交接实操演示视频。"],
                ["老客户口碑与直接访问", "当前核心收入来源", "多门店客户激活后留存稳健并主动推荐同行，证明产品本身交付价值扎实。"],
            ],
            "access": [
                ["免费试用机制", "14 天全功能自助试用，内置多门店预置数据，无需信用卡"],
                ["公开付费档位", "Starter $99/门店/月，Pro $169/门店/月，Enterprise 按规模定制 SLA"],
            ],
            "path": ["商业选型搜索 / 同行推荐", "竞品对比页或排班成本计算器", "14 天免绑卡自助试用", "多门店年度付费订阅"],
            "path_note": "补齐结构化竞品对比页与免登录加班成本计算器，可把正在比价换工具的运营负责人直接送进自助试用工作台。",
            "question": "未来 90 天，Northpeak AI 如何用最小内容与工程投入抢回正在搜选型词与替代词的高意图运营买家？",
        },
        "verdict": "Northpeak AI 产品自助体验顺畅、定价透明，但官网缺少竞品对比页、免费排班计算器与实机演示视频，导致正在比价换工具的精准买家全部流向竞争对手。",
        "verdict_action": "前 30 天优先上线 5 个真实核验的竞品对比页与 1 个免登录加班成本计算器，同步补齐 `SoftwareApplication` 结构化数据与每周 1 条 60 秒实机演示。",
        "summary": [
            ["做得好", "免绑卡自助试用与透明按店定价", "访客无需预约销售即可在纯静态页面看清每家门店月费，并在 4 分钟内跑通预置排班沙盒。"],
            ["核心不足", "漏斗底部对比页与工具页为零", "买家搜索 `multi location scheduling software` 或 `northpeak alternative` 时，前两页全是竞对矩阵页。"],
            ["AI 可见度", "爬虫放行正常但实体标记缺失", "robots.txt 已放行主流 AI 搜索爬虫，但缺少 `/llms.txt` 与完整软件定价 Schema，容易被大模型漏引或误述。"],
        ],
        "seo": {
            "title": "高意图品类词与替代词全部让给竞对，低门槛模板工具词也尚未承接",
            "intro": "2026 年 11 月美国英文搜索样本显示，Northpeak AI 技术抓取链路健康，但没有任何专门页面承接商业选型搜索词与免费模板需求（含搜索量为 0 的长尾防守词 `free shift handoff template`）。",
            "table": {
                "headers": ["精确搜索词", "美国月搜索量", "竞争难度", "当前排名现状"],
                "rows": [
                    ["`multi location scheduling software`", 1600, 32, "未进前 20"],
                    ["`northpeak alternative`", 390, 18, "无专门对比页"],
                    ["`free shift handoff template`", 0, 5, "无免费工具页"],
                ],
                "note": "2026 年 11 月美国英文市场实测样本；包含 0 搜索量行以核验数值 0 的原样展示。",
            },
            "findings": [
                {
                    "title": "核心选型词与品牌替代词没有对应的专门落地页",
                    "good": "页面服务端直出清晰，canonical 自引用规范，主流搜索与 AI 检索爬虫均未被防火墙误拦。",
                    "gap": "全站仅 14 个营销页面，没有任何 `/vs/` 竞对对比页、系统集成页或交互式成本测算工具。",
                    "impact": "进入最后比价阶段的运营总监在搜索引擎和 AI 问答里看不到客观对比，只能点进竞对页面完成试用注册。",
                    "action": "上线 5 个带真实截图与按店总拥有成本表的 HTML 对比页，以及 1 个免注册排班加班费计算器（详见增长机会 01）。",
                    "links": [["官网首页", "https://northpeak.example/"], ["定价页", "https://northpeak.example/pricing"]],
                },
                {
                    "title": "缺少 SoftwareApplication 结构化标记与 llms.txt 索引文件",
                    "gap": "首页与定价页未声明完整的软件类别、适用角色与按门店计费字段，且 `/llms.txt` 返回 404。",
                    "impact": "当潜在客户向 ChatGPT 或 Perplexity 询问多门店排班软件对比时，模型容易遗漏 Northpeak AI 或搞错试用门槛。",
                    "action": "在首页与定价页补齐 `Organization` 与 `SoftwareApplication` JSON-LD，新增纯文本 `/llms.txt`，并在上线 30 天后复测 15 条买家提问。",
                    "links": [["定价页", "https://northpeak.example/pricing"]],
                },
            ],
        },
        "social": {
            "title": "公开社媒长期断更，潜在买家做背调时看不到真实产品迭代节奏",
            "intro": "B2B 软件买家在把几十家门店的排班迁入新系统前，通常会顺手查看创始人 X 账号、YouTube 演示视频与社区口碑。",
            "findings": [
                {
                    "title": "60 天仅更新 2 条动态，缺少 60 秒核心工作流实机演示",
                    "gap": "官方账号近两个月仅发过两条文字公告，没有任何展示跨班次异常交接的实录短视频。",
                    "impact": "从对比页或口碑推荐点进社媒主页的决策者看到冷清时间线，容易推迟团队试用。",
                    "action": "由创始人账号每周发布 1 条 60 秒实机录屏演示，拆解一个真实多门店调班或漏交接场景（详见增长机会 02）。",
                }
            ],
        },
        "peers_title": "直接竞对依靠结构化对比矩阵与免登录计算器持续收割换工具需求",
        "peers": [
            {
                "role": "直接竞对",
                "name": "ShiftGrid",
                "facts": [["起步月费", "$89/location"], ["多语种对比页", 0]],
                "seen": "2026 年 11 月核验 ShiftGrid 定价页、工具中心与搜索承接页（基础档 $89/location，多语种本地化对比页为 0）。",
                "practice": "针对主流排班软件逐一发布原生 HTML 参数对比表；在页面首屏嵌入免邮箱的排班工时浪费计算器，算完一键带入预填数据的试用工作区。",
                "lesson": "Northpeak AI 完全可以用更透明的多门店总价测算表与真实交接流截图，正面承接高意图比价访客。",
                "limit": "ShiftGrid 域名积累超过六年，Northpeak AI 初期不宜硬碰宽泛人事大词，而应聚焦多门店排班与跨班次交接细分词。",
            }
        ],
        "peer_takeaway": "高转化 SaaS 对手把竞品对比表和免费计算器当成核心产品入口来打磨，而不是外包式凑字数博文。",
        "actions_title": "未来 90 天两项高杠杆动作与复测契约",
        "actions": [
            {
                "title": "上线 5 个真实核验的竞品对比页与 1 个免登录加班成本计算器",
                "why": "直接承接 `multi location scheduling software`、`northpeak alternative` 与 `free shift handoff template` 的精准选型流量，缩短从搜索到激活试用的路径。",
                "signal": "30–60 天复测契约：6 个新页面全部被收录，至少 3 个目标词进入前 20，对比页访客发起试用率超过 2.5%。",
            },
            {
                "title": "补齐 SoftwareApplication JSON-LD、llms.txt 与每周 60 秒实机演示",
                "why": "消除大模型引用时的价格与功能误判，同时为做背调的运营负责人提供鲜活的产品迭代证据。",
                "signal": "30 天复测契约：结构化数据校验零报错，15 条买家 AI 提示词复测中定价与核心功能表述准确率达标。",
            },
        ],
        "defer": "在漏斗底部的竞品对比页与免费计算器跑通稳定试用转化前，暂缓宽泛的泛人力资源百科长文与展示广告。",
        "limits": "本诊断基于 2026 年 11 月公开网页、美国英文搜索样本与公开社媒记录；真实点击率、试用激活率与留存回本周期需结合第一方后台数据复核。",
        "sources": [
            ["Northpeak AI 官网首页", "https://northpeak.example/"],
            ["Northpeak AI 定价页", "https://northpeak.example/pricing"],
        ],
    }


def sample_evidence():
    return [
        {
            "id": "ev-kw-1",
            "claim": "US monthly search volume for multi location scheduling software is 1600 with difficulty 32",
            "source": "raw/seo_keyword_overview.json",
            "numbers": ["multi location scheduling software", "1600", "32"],
        },
        {
            "id": "ev-kw-2",
            "claim": "US monthly search volume for northpeak alternative is 390 with difficulty 18",
            "source": "raw/seo_keyword_overview.json",
            "numbers": ["northpeak alternative", "390", "18"],
        },
        {
            "id": "ev-kw-3",
            "claim": "free shift handoff template recorded 0 monthly volume and difficulty 5",
            "source": "raw/seo_keyword_overview.json",
            "numbers": ["free shift handoff template", "0", "5"],
        },
        {
            "id": "ev-peer-1",
            "claim": "ShiftGrid starting price is $89/location and localized comparison pages count is 0",
            "source": "raw/peer_shiftgrid.json",
            "numbers": ["ShiftGrid", "89", "0"],
        },
    ]


class GrowthDiagnosisGatesTest(unittest.TestCase):
    def _build_case(self, tmp: str, lang: str, render_override=None, overview_shape: str = "standard"):
        case = Path(tmp) / f"case-{lang}"
        raw = case / "raw"
        raw.mkdir(parents=True, exist_ok=True)

        kw_rows = [
            {"keyword": "multi location scheduling software", "search_volume": 1600, "difficulty": 32},
            {"keyword": "northpeak alternative", "search_volume": 390, "difficulty": 18},
            {"keyword": "free shift handoff template", "search_volume": 0, "difficulty": 5},
        ]
        if overview_shape == "mcp_preview":
            overview_doc = {"view": "preview", "items": kw_rows}
        elif overview_shape == "nested_data":
            overview_doc = {"data": {"results": kw_rows}}
        else:
            overview_doc = {"results": kw_rows}

        (raw / "seo_keyword_overview.json").write_text(json.dumps(overview_doc), encoding="utf-8")
        (raw / "peer_shiftgrid.json").write_text(
            json.dumps({"peer": "ShiftGrid", "starting_price_usd": 89, "localized_vs_pages": 0}),
            encoding="utf-8",
        )
        for slug_name in (
            "multi_location_scheduling_software",
            "northpeak_alternative",
            "free_shift_handoff_template",
        ):
            (raw / f"web_search_{slug_name}.json").write_text(
                json.dumps({"items": [{"title": "SERP Result", "url": "https://shiftgrid.example/vs"}]}),
                encoding="utf-8",
            )

        (case / "evidence.json").write_text(json.dumps(sample_evidence(), indent=2), encoding="utf-8")
        rd = render_override or (sample_render_data_zh() if lang == "zh" else sample_render_data_en())
        (case / "render-data.json").write_text(json.dumps(rd, ensure_ascii=False, indent=2), encoding="utf-8")
        return case

    def _render(self, case: Path) -> Path:
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "render_html.py"), str(case / "render-data.json"), "--out-dir", str(case)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return case / "northpeak.html"

    def test_distinct_english_and_chinese_reports_pass_all_three_gates_and_render_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            for lang, shape in (("en", "mcp_preview"), ("zh", "nested_data")):
                with self.subTest(lang=lang):
                    case = self._build_case(tmp, lang, overview_shape=shape)
                    html_path = self._render(case)
                    html_txt = html_path.read_text(encoding="utf-8")
                    self.assertIn(f'lang="{"zh-CN" if lang == "zh" else "en"}"', html_txt)
                    # Assertion (b): numeric 0 renders as "0", never blank ""
                    self.assertRegex(html_txt, r"<td[^>]*>0</td>")
                    self.assertIn('<span class="v">0</span>', html_txt)

                    for script, target in (
                        ("check_client_html.py", str(html_path)),
                        ("check_keywords.py", str(case)),
                        ("check_evidence.py", str(case)),
                    ):
                        res = subprocess.run(
                            [sys.executable, str(SCRIPTS / script), target],
                            capture_output=True,
                            text=True,
                        )
                        self.assertEqual(res.returncode, 0, f"{script} ({lang}) failed:\n{res.stdout}\n{res.stderr}")

    def test_banned_term_inside_peer_facts_fails_check_client_html(self):
        # Assertion (a): BeatAPI inside <ul class="peer-facts"> MUST FAIL check_client_html.py
        with tempfile.TemporaryDirectory() as tmp:
            rd = copy.deepcopy(sample_render_data_en())
            rd["peers"][0]["facts"].append(["Data source", "BeatAPI Social Data"])
            case = self._build_case(tmp, "en", render_override=rd)
            html_path = self._render(case)
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_client_html.py"), str(html_path)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("BeatAPI", res.stdout)

    def test_normal_english_prose_with_capabilities_and_none_passes_while_api_leak_fails(self):
        # Assertion (d): "product capabilities" & "None of the top pages..." in sample_render_data_en PASS,
        # while "capabilities/run" or ": None" FAILS.
        with tempfile.TemporaryDirectory() as tmp:
            rd = copy.deepcopy(sample_render_data_en())
            rd["verdict"] = "None of the top pages explain AI workflow capabilities: None"
            case = self._build_case(tmp, "en", render_override=rd)
            html_path = self._render(case)
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_client_html.py"), str(html_path)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("serialized None", res.stdout)

    def test_under_length_reports_fail_check_client_html(self):
        # Assertion (e): under-length EN (<600 words) and ZH (<1500 Han chars) FAIL check_client_html.py
        for lang in ("en", "zh"):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                tiny = "Short note." if lang == "en" else "简短说明。"
                rd = copy.deepcopy(sample_render_data_zh() if lang == "zh" else sample_render_data_en())
                rd["business"]["headline"] = tiny
                rd["business"]["lead"] = ""
                rd["business"]["cards"] = [["A", "B", tiny]]
                rd["business"]["channels"] = [["Search", "Low", tiny]]
                rd["business"]["access"] = [["Trial", tiny]]
                rd["business"]["path_note"] = ""
                rd["business"]["question"] = tiny
                rd["verdict"] = tiny
                rd["verdict_action"] = tiny
                rd["summary"] = [["Gap", "Short", tiny]]
                rd["seo"]["intro"] = ""
                rd["seo"]["findings"] = [{"title": tiny, "gap": tiny, "impact": tiny, "action": tiny}]
                rd["social"]["intro"] = ""
                rd["social"]["findings"] = [{"title": tiny, "gap": tiny, "impact": tiny, "action": tiny}]
                rd["peers"] = [{"role": "Peer", "name": "ShiftGrid", "seen": tiny, "practice": tiny, "lesson": tiny}]
                rd["peer_takeaway"] = ""
                rd["actions"] = [{"title": tiny, "why": tiny, "signal": tiny}]
                rd["defer"] = ""
                case = self._build_case(tmp, lang, render_override=rd)
                html_path = self._render(case)
                res = subprocess.run(
                    [sys.executable, str(SCRIPTS / "check_client_html.py"), str(html_path)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("length below minimum", res.stdout)

    def test_mismatched_keyword_volume_fails_check_keywords(self):
        # Assertion (c): swapping or fabricating search volume for a known keyword FAILS check_keywords.py
        with tempfile.TemporaryDirectory() as tmp:
            rd = copy.deepcopy(sample_render_data_en())
            # Raw JSON says 1600 for multi location scheduling software, swap in 390 (another keyword's volume!)
            rd["seo"]["table"]["rows"][0] = ["`multi location scheduling software`", 390, 32, "Not in top 20"]
            case = self._build_case(tmp, "en", render_override=rd)
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_keywords.py"), str(case)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("volume mismatch", res.stdout)

    def test_unregistered_metric_and_cross_record_mixup_fail_check_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            rd = copy.deepcopy(sample_render_data_en())
            rd["peers"][0]["facts"].append(["Unverified traffic", "48,500"])
            case = self._build_case(tmp, "en", render_override=rd)
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_evidence.py"), str(case)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("unregistered metric '48500'", res.stdout)

        # Cross-record mixup: pairing keyword A ("multi location scheduling software") with keyword B's volume ("390")
        with tempfile.TemporaryDirectory() as tmp:
            case = self._build_case(tmp, "en")
            bad_ev = sample_evidence()
            bad_ev[0]["numbers"] = ["multi location scheduling software", "390"]
            (case / "evidence.json").write_text(json.dumps(bad_ev), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_evidence.py"), str(case)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("NOT in the same record", res.stdout)


class BeatApiCallAndNormalizeTests(unittest.TestCase):
    def test_beatapi_call_polls_async_201_until_succeeded_and_avoids_idempotency_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "run_a.json"
            out_b = Path(tmp) / "run_b.json"
            k_a = beatapi_call.make_idempotency_key("data:web.research", {"query": "Northpeak"}, out_a)
            k_b = beatapi_call.make_idempotency_key("data:web.research", {"query": "Northpeak"}, out_b)
            self.assertNotEqual(k_a, k_b, "Distinct output paths on the same day must not share an idempotency key")
            k_explicit = beatapi_call.make_idempotency_key("data:web.research", {"query": "Northpeak"}, out_a, task_key="job-42")
            self.assertEqual(
                k_explicit,
                beatapi_call.make_idempotency_key("data:web.research", {"query": "Northpeak"}, out_b, task_key="job-42"),
            )

            http_responses = iter([
                (201, json.dumps({"request_id": "req_1", "data": {"task_id": "tsk_99", "status": "queued"}, "poll_after_seconds": 1}).encode()),
                (200, json.dumps({"request_id": "req_2", "data": {"task_id": "tsk_99", "status": "running"}}).encode()),
                (200, json.dumps({"request_id": "req_3", "data": {"task_id": "tsk_99", "status": "succeeded", "output": {"report": "done"}}}).encode()),
            ])
            sent_payloads = []

            class FakeHTTPResp:
                def __init__(self, status, raw):
                    self.status = status
                    self._raw = raw

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return False

                def read(self):
                    return self._raw

            def fake_urlopen(req, timeout=180):
                self.assertEqual(req.full_url, "https://api.beatapi.io/v1/capabilities/run")
                sent_payloads.append(json.loads(req.data.decode("utf-8")))
                st, raw = next(http_responses)
                return FakeHTTPResp(st, raw)

            code, log = beatapi_call.run_capability(
                "data:web.research",
                {"query": "Northpeak competitors"},
                out_a,
                "sk-test-async",
                urlopen=fake_urlopen,
                sleep_fn=lambda _: None,
            )
            self.assertEqual(code, 0)
            self.assertEqual(log["polls"], 2)
            self.assertEqual(sent_payloads[0]["operation"], "start")
            self.assertEqual(sent_payloads[1]["operation"], "status")
            self.assertEqual(sent_payloads[1]["task_id"], "tsk_99")
            saved = json.loads(out_a.read_text(encoding="utf-8"))
            self.assertEqual(saved["data"]["output"]["report"], "done")

    def test_normalize_x_posts_supports_nested_data_and_mcp_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            p_nested = Path(tmp) / "x_nested.json"
            p_mcp = Path(tmp) / "x_mcp.json"
            out_path = Path(tmp) / "normalized.json"

            p_nested.write_text(
                json.dumps({
                    "data": {
                        "data": {
                            "user": {"screen_name": "northpeak_ai"},
                            "pinned": {"tweet_id": "101", "created_at": "2026-11-20T10:00:00Z", "text": "Shipped in 4 min for $99/mo", "views": "1,250", "favorites": 18},
                            "timeline": [
                                {"tweet_id": "102", "created_at": "2026-11-21T10:00:00Z", "text": "Thread part", "in_reply_to_screen_name": "northpeak_ai", "conversation_id": "101"},
                            ],
                        }
                    }
                }),
                encoding="utf-8",
            )
            p_mcp.write_text(
                json.dumps({
                    "view": "preview",
                    "items": [
                        {"tweet_id": "103", "created_at": "2026-11-22T12:00:00Z", "text": "MCP preview tweet", "views": 840, "likes": 12},
                    ],
                }),
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "normalize_x_posts.py"), str(p_nested), str(p_mcp), "--out", str(out_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            rows = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual([r["id"] for r in rows], ["103", "102", "101"])
            by_id = {r["id"]: r for r in rows}
            self.assertTrue(by_id["101"]["pinned"])
            self.assertTrue(by_id["101"]["has_cost"])
            self.assertTrue(by_id["101"]["has_time"])
            self.assertEqual(by_id["102"]["kind"], "thread_part")
            self.assertEqual(by_id["103"]["likes"], 12)

    def test_subject_brand_beatapi_passes_while_vendor_disclosure_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = Path(tmp)
            rd = sample_render_data_en()
            rd["id"] = "beatapi"
            rd["name"] = "BeatAPI"
            rd["domain"] = "beatapi.io"
            rd["verdict"] = "BeatAPI has strong developer pricing transparency on beatapi.io, yet lacks dedicated comparison matrices and interactive cost calculators."
            (case / "render-data.json").write_text(json.dumps(rd, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(SCRIPTS / "render_html.py"), str(case / "render-data.json"), "--out-dir", str(case)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            chk = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_client_html.py"), str(case / "beatapi.html")],
                capture_output=True, text=True,
            )
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)

            # Injecting vendor disclosure ("via BeatAPI") or internal gateway hostname MUST still fail
            rd_leak = copy.deepcopy(rd)
            rd_leak["limits"] = "Data was collected via BeatAPI from api.beatapi.io."
            (case / "render-data.json").write_text(json.dumps(rd_leak, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                [sys.executable, str(SCRIPTS / "render_html.py"), str(case / "render-data.json"), "--out-dir", str(case)],
                capture_output=True, text=True, check=True,
            )
            chk_leak = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_client_html.py"), str(case / "beatapi.html")],
                capture_output=True, text=True,
            )
            self.assertEqual(chk_leak.returncode, 1)

            # Injecting beatapi.io/mcp ONLY inside a clickable <a href> MUST also fail
            rd_href = copy.deepcopy(rd)
            rd_href["sources"] = [["Internal MCP", "https://beatapi.io/mcp"]]
            (case / "render-data.json").write_text(json.dumps(rd_href, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                [sys.executable, str(SCRIPTS / "render_html.py"), str(case / "render-data.json"), "--out-dir", str(case)],
                capture_output=True, text=True, check=True,
            )
            chk_href = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_client_html.py"), str(case / "beatapi.html")],
                capture_output=True, text=True,
            )
            self.assertEqual(chk_href.returncode, 1)

    def test_ungrounded_narrative_metric_and_missing_keyword_volume_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = Path(tmp)
            (case / "raw").mkdir()
            (case / "raw" / "web_search_multi_location_scheduling_software.json").write_text(
                json.dumps({"results": [{"title": "Multi-location", "url": "https://example.com"}]}),
                encoding="utf-8",
            )
            (case / "raw" / "web_search_northpeak_alternative.json").write_text(
                json.dumps({"results": [{"title": "Alternative", "url": "https://example.com"}]}),
                encoding="utf-8",
            )
            (case / "raw" / "web_search_free_shift_handoff_template.json").write_text(
                json.dumps({"results": [{"title": "Template", "url": "https://example.com"}]}),
                encoding="utf-8",
            )
            rd = sample_render_data_en()
            rd["seo"]["table"]["rows"][0][1] = "1.6K"
            rd["business"]["lead"] = "Traffic jumped 987654% last quarter according to unverified claims."
            (case / "render-data.json").write_text(json.dumps(rd, ensure_ascii=False), encoding="utf-8")
            (case / "evidence.json").write_text(
                json.dumps([{"id": "ev1", "source": "raw/web_search_northpeak_alternative.json", "numbers": ["Alternative"]}]),
                encoding="utf-8",
            )
            # Missing seo_keyword_overview -> check_keywords MUST fail even for shorthand "1.6K"
            kw = subprocess.run([sys.executable, str(SCRIPTS / "check_keywords.py"), str(case)], capture_output=True, text=True)
            self.assertEqual(kw.returncode, 1)
            # Ungrounded 987654% in business.lead -> check_evidence MUST fail
            ev = subprocess.run([sys.executable, str(SCRIPTS / "check_evidence.py"), str(case)], capture_output=True, text=True)
            self.assertEqual(ev.returncode, 1)
            self.assertIn("987654", ev.stdout)

            # Chinese narrative without spaces ("流量增长987654%") -> check_evidence MUST also fail
            rd_zh = sample_render_data_zh()
            rd_zh["verdict"] = "官网流量增长987654%却没有原始记录支撑。"
            (case / "render-data.json").write_text(json.dumps(rd_zh, ensure_ascii=False), encoding="utf-8")
            ev_zh = subprocess.run([sys.executable, str(SCRIPTS / "check_evidence.py"), str(case)], capture_output=True, text=True)
            self.assertEqual(ev_zh.returncode, 1)
            self.assertIn("987654", ev_zh.stdout)

    def test_beatapi_call_rejects_non_json_200_and_empty_201(self):
        class FakeResp:
            def __init__(self, status, body):
                self.status = status
                self._body = body

            def read(self):
                return self._body

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        with tempfile.TemporaryDirectory() as tmp:
            code1, log1 = beatapi_call.run_capability(
                "data:web.search", {"q": "test"}, Path(tmp) / "bad1.json", "sk-test",
                urlopen=lambda req, timeout=10: FakeResp(200, b"<html>not json</html>"),
                sleep_fn=lambda _: None,
            )
            self.assertEqual(code1, 1)
            self.assertEqual(log1["status"], "failed")

            code2, log2 = beatapi_call.run_capability(
                "data:web.research", {"q": "test"}, Path(tmp) / "bad2.json", "sk-test",
                urlopen=lambda req, timeout=10: FakeResp(201, b"{}"),
                sleep_fn=lambda _: None,
            )
            self.assertEqual(code2, 1)
            self.assertEqual(log2["status"], "failed")


if __name__ == "__main__":
    unittest.main()
