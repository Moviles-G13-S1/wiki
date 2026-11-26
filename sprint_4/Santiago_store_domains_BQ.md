# Santiago's Sprint 4 Business Question

**Question:** Which online stores (link domains) appear most in saved products?

This is a **Type 4** question: it turns data WhyNot already holds into information a third party would value. Knowing which stores users save products from, and how often those products end up purchased, is what a partner store or brand would ask about before an affiliate deal or a promotion. It was proposed in the team's Sprint 4 BQ list (#5) and needs no new client event: it reads the `productUrl` users already save. The Flutter [Stores view](Santiago_stores_view.md) uses the same rule, so the app and the admin dashboard attribute links to the same stores.

## Counting contract

- **Store of a product.** A product has no store field; its store is the **registrable domain** of its optional `productUrl`, lowercased. `https://www2.hm.com/es_co/...` and `hm.com/...` are both `hm.com`; `https://www.falabella.com.co/...` is `falabella.com.co`. A fixed list of two-level country suffixes (`com.co`, `co.uk`, `com.mx`, …) keeps three labels under those suffixes.
- **Unusable links.** An empty link counts as **no link**. A link that is not an `http(s)` web address, contains spaces, carries user information (`mailto:x@zara.com` parses that way), is an IP address or has no alphabetic top-level domain counts as an **unusable link**. Both are reported apart and never guessed into a store.
- **Store names.** The `stores` collection used by Nearby stores provides readable names: a domain that matches a seeded store's `websiteUrl` takes that store's brand ("Golden Goose - Andino" → **Golden Goose**). Other domains are shown as the raw domain.
- **Population.** Current documents in `products`. Deleted products are not in the collection, so they are not counted.
- **Per store.** Products whose link has that domain, distinct owners (`users`), products already marked purchased and their percentage, and the store's share of all linked products.
- **Totals.** `linkCoverage` = linked products ÷ all current products × 100, rounded to one decimal; zero products returns `null` ("No data"). The ranking is ordered by products, then users, then domain; the top `limit` stores are listed (default 10, clamped to 1–50) and the rest are summarized as `otherStores`.
- **Category leaders.** For each category, the store(s) with the most linked products; ties list every leading store.

## Implementation

| Layer | Change |
|---|---|
| Backend | [`functions/analytics/store_domains.py`](https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/store_domains.py) computes the metric from one read of `products`, `stores` and `categories`. It is registered as `store_domains` in the existing admin-only `get_admin_analytics` callable, which returns `{metric, generatedAt, data}` and requires the `admin: true` claim. |
| Admin Web | A new **Sprint 4 → Online stores** view ([`src/store-domains-view.js`](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/main/src/store-domains-view.js)) shows the top store, link coverage, a ranking with share bars, a detail table (domain, products, users, purchased, % purchased), category leaders, products without a usable store, and a "How this is calculated" section. All values are HTML-escaped. |
| Demo data | The store seed ([`scripts/seed-stores`](https://github.com/Moviles-G13-S1/whynot-back/tree/main/scripts/seed-stores)) grew from 16 to **74 stores**: 9 per category (11 in fashion), 39 distinct web domains and 5 stores without a website, in the same malls used by Nearby stores. Writes use `merge`, so existing stores are updated and nothing is deleted. More stores also give Nearby stores more variety in a demonstration. |

## Evidence

- [Backend PR #31](https://github.com/Moviles-G13-S1/whynot-back/pull/31) and [Admin Web PR #10](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/pull/10) are merged. The backend added 12 metric tests (normalization, unusable links, store names, ranking, limit and `otherStores`, category ties, defensive fields, a Firestore fake, endpoint registration and admin access) and passed **159** tests in total; Admin Web added 6 view tests (KPIs, ordering, ties, escaping, empty state, missing coverage).
- On November 25, 2026, `get_admin_analytics` was deployed to `whynot-f4ae6` and the 74 stores were seeded to production. Everything was tested against the production Firebase project, not emulators.
- **End-to-end trace.** Admin Web showed **111 products, 11 linked (9.9%), 9 stores**. A *Super-Star Sneakers* product from Golden Goose with the link `goldengoose.com/co/es/super-star-sneakers` was then saved from the Flutter iOS app. After Refresh, the dashboard showed **112 products, 12 linked (10.7%), 10 stores**, with **Golden Goose · goldengoose.com** in the ranking; its name came from the seeded Golden Goose store.
- **Admin Web screenshots** (production data, after the trace): [overview with top store and link coverage](evidence/stores_dashboard/01_online_stores_overview.png), [ranking and users/purchases per store](evidence/stores_dashboard/02_online_stores_ranking_detail.png), [category leaders and products without a store](evidence/stores_dashboard/03_online_stores_categories_unattributed.png).

## Interpretation and limits

- Only about **11%** of current products have a store link, so the ranking is thin (the leading store has two products). The result says which stores appear among *linked* products; it says nothing about the products saved without a link. Making the link more prominent when saving a product, or an optional `storeId`, would raise coverage; both touch the shared data contract and Kotlin.
- Short links are counted under the shortener's domain (for example `share.google`), not the final store.
- Purchases are self-reported by marking a product as purchased, not confirmed by the store.
- The domain rule knows a fixed list of country suffixes, not the full public suffix list.
- The analytics demo seed has empty `productUrl` for its products, which keeps coverage low in demo data.
