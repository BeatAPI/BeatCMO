# Structured data and the brand entity

Load this before recommending any markup, and when a finding touches structured data,
entity naming, or third-party authority links. Markup only helps
where the visible page already states the fact, and a product or company that describes itself
identically across its website, docs, and public profiles is far easier for search engines and AI answer engines to disambiguate and cite.

## Which markup is worth recommending

Recommend a type only when the visible page content supports it. Markup that claims something
the page doesn't show is worse than none.

| Type | Recommend when | Skip when |
|---|---|---|
| `Organization` | Always, once, on the homepage and `/about` page | Never skip; it anchors your canonical brand identity and `sameAs` graph |
| `SoftwareApplication` or `WebApplication` | Homepage, product pages, and `/pricing` for SaaS, AI apps, developer tools, and web utilities | Pure content/newsletter sites with no software application |
| `WebSite` | The homepage; declares the site name and canonical URL | Rarely matters on inner pages |
| `BreadcrumbList` | Inner pages with visible breadcrumb navigation (docs, blog, `/vs/`, `/integrations/`) | Pages with no visible breadcrumb trail |
| `Article` / `BlogPosting` + `Person` | Editorial guides, benchmarks, and changelog posts with a headline, date, and real author | Marketing landing pages with no author or date |
| `Product` with `Offer` / `AggregateOffer` | E-commerce/DTC product pages or software plans with visible prices and currency | Pages where pricing is hidden behind "Contact Sales" |
| `FAQPage` | Questions and answers are visibly rendered on that exact page | Hidden accordions stuffed only for crawlers. Classic FAQ rich results are largely gone, so its value is clean Q&A extraction for LLMs |
| `VideoObject`, `JobPosting`, `DefinedTerm` | Pages dedicated to a demo video, open role, or glossary term | Anything else |
| `HowTo` | Don't add it | Google removed `HowTo` rich results in 2023; leave valid legacy markup alone unless broken |
| Self-serving `AggregateRating` / `Review` | Don't add it to `Organization` | Search engines ignore self-published ratings about your own company, and hardcoded star counts look fabricated |

Prefer fixing broken JSON-LD before adding new blocks. A page with malformed JSON syntax gets zero structured-data credit.

## The `Organization` + `SoftwareApplication` graph

The homepage and `/pricing` markup name the company and software product consistently. Populate fields only from verified facts on the live site or confirmed by the team—never invent founding dates, ratings, or profile URLs.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://northpeak.example/#organization",
      "name": "Northpeak AI",
      "url": "https://northpeak.example/",
      "logo": "https://northpeak.example/logo.png",
      "sameAs": [
        "https://github.com/northpeak-example",
        "https://www.linkedin.com/company/northpeak-example",
        "https://x.com/northpeak_ai",
        "https://www.g2.com/products/northpeak-ai/reviews"
      ]
    },
    {
      "@type": "SoftwareApplication",
      "name": "Northpeak AI",
      "applicationCategory": "BusinessApplication",
      "operatingSystem": "Web",
      "url": "https://northpeak.example/",
      "publisher": { "@id": "https://northpeak.example/#organization" },
      "offers": {
        "@type": "AggregateOffer",
        "priceCurrency": "USD",
        "lowPrice": "0",
        "highPrice": "199"
      }
    }
  ]
}
```

## Entity consistency for Search & AI Engines

Search engines and LLM retrieval pipelines resolve which product a name refers to by cross-checking its site markup against third-party authority nodes.

- **One canonical brand & product name.** Keep exact spelling across `<title>` tags, `Organization.name`, `SoftwareApplication.name`, `/llms.txt`, footer copyright, GitHub org, LinkedIn, and G2/Capterra listings. Splitting between `"Northpeak"`, `"Northpeak.ai"`, and `"Northpeak Labs Inc."` without `alternateName` fragments entity resolution.
- **`sameAs` only to verified live profiles.** Link to real official profiles (GitHub, LinkedIn, X, YouTube, G2, Capterra, Product Hunt, Crunchbase, Wikipedia/Wikidata if notable). Never link to dead handles or unverified directories.
- **Pricing parity across HTML, JSON-LD, and `/llms.txt`.** When tier prices change on `/pricing`, update `AggregateOffer` / `Offer` JSON-LD and `/llms.txt` in the same commit so AI assistants stop quoting deprecated prices.
- **Name collisions.** When a SaaS or AI product shares its name with a common dictionary word or an unrelated company, pair `Organization` + `SoftwareApplication` JSON-LD with a crisp 1-sentence category definition in the homepage first paragraph and `/about` page. Auditing how ChatGPT, Perplexity, and Google AI Overviews resolve the entity belongs to `/ai-search` and `/growth-diagnosis`.
