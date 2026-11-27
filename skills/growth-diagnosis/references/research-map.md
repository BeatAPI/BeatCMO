# Research Map: Question -> Capability -> Judgment

Execute research by **business question**, never by running every endpoint blindly.

## 1. Entity & Business Model
- **Question:** What does the company sell, who pays, what is its Central Entity, and are its pages/crawlers healthy?
- **Calls:** `data:web.read` on homepage, pricing, features, About, FAQ; `data:web.map` on domain/sitemap; direct HTTP check of `/robots.txt` and `/llms.txt`.
- **Missing-data rule:** If pricing is "Contact Sales", record "Sales-assisted / pricing not publicly listed"; never estimate ARPU.

## 2. Search & AI Visibility
- **Question:** Where does organic traffic come from, which pages carry it, what high-intent queries are missed, and are AI crawlers blocked?
- **Calls:** `data:seo.site_traffic` → `data:seo.domain_overview` → `data:seo.top_pages` + `data:seo.ranked_keywords` (10–30 rows) → `data:seo.keyword_overview` + `data:seo.keyword_difficulty` on 5–15 target queries → `data:web.search` on EVERY keyword included in the report (`raw/web_search_<slug>.json`).
- **Backlinks:** Call `data:seo.domain_rating` and `data:seo.backlink_summary` on the target domain plus 2–3 top-ranking SERP domains when authority is a gating factor.

## 3. Social, Founder & Third-Party Distribution
- **Question:** Does the official channel drive qualified visits, is the founder visible, and what do real buyers/creators say off-site?
- **Calls:** Confirm handles from homepage/footer → query official account timeline via BeatAPI Social Data (last 30–60 days, 20–40 posts) → query verified founder handle (if publicly linked) → run `data:web.search` and platform search (X, Reddit, YouTube) for brand name, product name, and domain mentions.
- **Missing-data rule:** If no third-party discussion appears in the sample, state "No verified mentions found in this sample" (never "nobody talks about it").

## 4. Competitor Selection (3 Roles)
- **Question:** Who wins the same buyer, who wins the target SERP, and whose playbook transfers cleanly?
- **Calls:** Use `data:web.search` SERP winners + `data:seo.competitors` (as internal lead list only) → pick 2–3 peers → read only the specific pricing, comparison, or distribution pages that prove the takeaway.
