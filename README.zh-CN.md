# BeatCMO

![BeatCMO — 证据驱动的多模态 AI CMO](assets/beatcmo-social-preview.png)

**面向 SaaS、AI 产品、开发者工具与全球出海网站的「证据驱动 + 多模态执行」AI CMO —— `/start-here` 总控台统领 29 个专业 CMO Skill（共 30 个 Skill 包）、9 大确定性增长目标，1 个 BeatAPI Key 跑通全栈增长闭环。**

[English](README.md) · [简体中文](README.zh-CN.md) · [第三方声明](THIRD_PARTY_NOTICES.md)

市面多数营销 Skill 只给 Agent 套用通用文案模板、任由模型臆造搜索量与竞对价格。**BeatCMO** 为 Agent 同时装上 **真实眼睛**（联网搜索、JS 渲染全文抓取、12 个实时 SEO 接口、20+ 全球与中文社媒平台）、**5 份共享战略底座 + 官网自动漂移检测（`brand_context.py --refresh`）**、**硬证据门禁**（`raw/` 留痕、`evidence.json` 溯源、三道自动化校验脚本）、**多模态手脚**（生图、视频、电商成片、配乐、广告合规预审、`model:jev-1.14` 模拟买家面板打分）以及 **人工确认的发布/花费/代码分支安全门禁** —— 全部只需 **1 个 `BEATAPI_API_KEY`**，且零 Key 亦可基线运行。

支持 **Claude Code、Codex、Cursor、Gemini CLI** 等主流 Agent Skills 宿主，采用 **MIT 开源协议**。

获取 API Key：[beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=beatcmo) · 文档：[beatapi.io/docs](https://beatapi.io/docs?utm_source=github&utm_medium=referral&utm_campaign=beatcmo)

---

## 快速安装

```bash
npx skills add BeatAPI/BeatCMO
```

> **仅安装单个 Skill？** 建议一并安装 `start-here`（包含共享品牌记忆、路由与 `.env` 解析脚本），例如：`npx skills add BeatAPI/BeatCMO --skill start-here --skill growth-diagnosis`。

Claude Code 插件安装：

```text
/plugin marketplace add BeatAPI/BeatCMO
/plugin install beatcmo@BeatCMO
```

可选挂载 BeatAPI MCP（让所有 Skill 原生直连 BeatAPI）：

```bash
# Claude Code
claude mcp add --transport http beatapi https://beatapi.io/mcp \
  --header "Authorization: Bearer $BEATAPI_API_KEY"
```

（Cursor、Codex、Gemini CLI 的 MCP 配置片段见 [英文 README](README.md#install) 折叠块，或直接复制 [`.env.example`](.env.example) 为 `.env` 填入 `BEATAPI_API_KEY=sk-...`；多客户隔离可放在 `./brands/<slug>/.env`。）

两个推荐主入口：
- `/growth-diagnosis <官网 URL> --lang zh`（默认英文 `--lang en`）→ 输出证据可追溯、覆盖 AI 搜索就绪度与买家提问误读检查、通过三道脚本门禁与三角色审稿的独立 HTML 增长诊断报告，并支持同步 `./brand/` 与生成本地修复分支补丁
- `/start-here <官网 URL>` → 3 分钟建档 + 初始化 5 份共享战略文档 + 按 9 大目标路由 `SEE → BET → SHIP → LEARN` 闭环

### 真实产出示例（`/growth-diagnosis`）

直接拿我们自己的官网 `beatapi.io` 实盘跑出的高管版 HTML 增长诊断报告（全部数据来自 `raw/` 抓取留痕与 `evidence.json`，通过三道自动化门禁，实际扫出的站内索引与重定向问题已直接提 PR 修复上线）：

![BeatCMO 真实增长诊断 HTML 报告预览](assets/beatcmo-diagnosis-preview.png)

---

## BeatCMO 闭环架构（1 个总控台 + 29 个专业 CMO Skill）

- **总控台（1 个）**：`start-here`（3 分钟建档、5 份共享战略底座维护、`--refresh` 官网价格/定位漂移检测、9 大目标路由）
- **Stage 1 · SEE（看清生意与真实证据，4 个）**：`growth-diagnosis`（旗舰中英双语 HTML 增长诊断）、`site-audit`（技术 SEO、`hreflang` 与 AI 爬虫体检）、`competitive-intel`（竞对全拆解与广告库侦察）、`audience-research`（真实用户原话挖掘 `voc.md`）
- **Stage 2 · BET（锁定定位、定价与投前压测，4 个）**：`positioning-angles`、`brand-voice`、`pricing-strategy`（SaaS 价值指标、AI 算力毛利底线与涨价迁移）、`launch-stress-test`（三视角毒舌董事会 + `jev_buyer_panel.py` 模拟买家打分，明确标注模拟信号边界）
- **Stage 3 · SHIP（多渠道获客、PLG 转化与多模态制作，19 个）**：
  - 搜索、多语言出海与 AI 可见度（6 个）：`keyword-research`、`comparison-pages`（带语义化 HTML 表格与日期核验的 `X vs Y` 对比页）、`i18n-seo`、`seo-content`、`programmatic-seo`、`ai-search`（AI 引用率与错误信息纠偏）
  - 转化、SaaS PLG 与留存裂变（5 个）：`landing-page`、`direct-response-copy`、`plg-activation-and-paywall`（注册到 Aha 激活 + 状态保留付费墙 + PostHog/GA4 埋点契约）、`churn-and-referrals`（合规两步挽留、智能催款与双边裂变）、`lead-magnet`（工程即营销免费工具搜索验证 + 交互式获客应用构建）
  - 分发与多模态创意工坊（8 个）：`creative`（32 个 BeatAPI 图/视频/配乐/合规审核/电商工作流）、`launch-distribution`（Product Hunt、Show HN、Reddit、X 与精选目录发布手册）、`paid-ads`（全平台广告策略 + 安全 `PAUSED` Meta API 投放与 Pixel/CAPI 核验）、`social-content`、`content-atomizer`、`long-form-article`、`email-sequences`、`newsletter`
- **Stage 4 · LEARN（复盘与内容复利闭环，2 个）**：`content-decay-and-links`（区分排名下滑与 AI Overview 点击率压缩、解决关键词蚕食与内链导权）、`performance-review`（唯一写入 `./brand/learnings.md`，对齐 Stripe/GSC/PostHog 真实数据并闭合全部 9 大目标的 Retest Contract）

---

## 发布、广告花费与代码安全门禁（Safety Model）

1. **内容与邮件默认只落本地草稿**：所有文章、社媒帖子与邮件序列默认写入 `./campaigns/`（或仅创建未激活 ESP 草稿），未经人工确认绝不公开发布或群发。
2. **广告投放强制 `PAUSED` 且先建后停**：`skills/paid-ads/scripts/campaign.mjs` 强校验广告账户归属、游标翻页拉全量广告、**先创建并校验 `PAUSED` 新广告成功后再暂停旧广告**（仅显式传 `--delete-old` 才删除旧广告），绝不自动开启花费。
3. **网站代码改动仅存本地分支或补丁**：`llms.txt`、`robots.txt`、JSON-LD、`hreflang` 与对比页改动仅提交在本地分支（`fix/beatcmo-*`）或 `.patch` 补丁文件，绝不自动推送 `main` 或合并 PR。
4. **密钥隔离与网关锁定**：`beatapi_env.py` 按 `进程环境变量 > 活跃品牌 .env > 根目录 .env` 优先级解析密钥，BeatAPI 生产域名硬锁定为 `https://api.beatapi.io`，严禁打印密钥或跨客户目录写入。

完整能力矩阵与配置指南见 [README.md](README.md)、[TOOLS.md](TOOLS.md) 与 [SYSTEM-GUIDE.md](SYSTEM-GUIDE.md)。

---

## 开源协议与致谢

MIT License（详见 [LICENSE](LICENSE)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 [贡献指南](CONTRIBUTING.md)）。由 [BeatAPI](https://beatapi.io?utm_source=github&utm_medium=referral&utm_campaign=beatcmo) 构建，吸收并重构自以下 MIT 开源项目：
- [boringmarketer/boring-marketing-skills](https://github.com/boringmarketer/boring-marketing-skills)
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)
- [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill)
- [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin)（Toprank Contributors）
- [AgriciDaniel/claude-blog](https://github.com/AgriciDaniel/claude-blog)（AgriciDaniel）
- [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)（Single Grain）
