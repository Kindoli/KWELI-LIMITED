# KWELI SEO and Analytics

## 1. Addresses

| Page | Pattern | Example |
|---|---|---|
| Property | `/property/{slug}` | `/property/25-decimals-kira-000123` |
| Category | `/land`, `/homes`, `/homes/luxury` | |
| Place | `/locations/{slug}` | `/locations/kira-town` |
| Seller | `/sellers/{slug}` | |
| Guides | `/guides/{slug}`, after launch | `/guides/mailo-freehold-leasehold` |

A slug is fixed at first publication, even if the title changes, and ends with the reference number so it is always unique.

## 2. Titles and descriptions

| Page | Title | Description |
|---|---|---|
| Home | Land and Homes in Uganda, KWELI | Discover land and homes in Uganda. See what was checked, by whom and when |
| Property | {title}, {price}, KWELI | {size or rooms} in {place}. {tenure}. {current checks}. Reference {ref} |
| Place | Land and Homes for Sale in {place}, KWELI | {count} listings in {place}. Compare prices, tenure and checks |
| Land | Land for Sale in Uganda, KWELI | Plots and acreage with documents reviewed and dates shown |

Titles aim for 60 characters, descriptions for 155. Never put "verified" in a title, because a cached search result outlives a badge.

## 3. What search engines may index

| Page | Rule |
|---|---|
| Published and under-offer properties, places with 3 or more listings, categories, sellers, information pages | Index |
| Search results with filters | `noindex, follow`. Canonical points to the category or place |
| Places with fewer than 3 listings | `noindex` until they have content |
| Sold | Indexed for 30 days, then "not available" with `noindex` and a link to search |
| Withdrawn, expired, rejected | "Not available" with `noindex`. The API answers 410 |
| Account, seller, partner, admin | `noindex` and disallowed |
| Staging | Blocked by login |

**Canonical:** every indexable page names its own clean address, without tracking parameters.

**robots.txt**

```text
User-agent: *
Disallow: /account
Disallow: /seller/
Disallow: /partner
Disallow: /admin
Disallow: /api/
Sitemap: https://{domain}/sitemap.xml
```

`/seller/` keeps its closing slash so that public `/sellers/` pages stay visible.

**Sitemap:** generated from published properties, qualifying places and fixed pages, with true change dates. Made on each request, so it is always current. One file holds 50,000 addresses. Split it before then.

## 4. Structured data

| Page | Type |
|---|---|
| Home | `Organization`, `WebSite` |
| Property | `RealEstateListing` with an `Offer` (price, currency, availability) and `datePosted` |
| Any nested page | `BreadcrumbList` |
| FAQ | `FAQPage` |

Structured data repeats only what the page shows. Do not add ratings, or describe a badge as a certification. Search engines decide whether to use it.

## 5. Social sharing

Planned for Phase 10, before the testing phase, which adds no features.

Open Graph image: 1200 × 630, generated from the cover photograph with price, place and wordmark on a green band. No badge appears, because shared images cannot expire. WhatsApp previews matter most, so keep the file under 300 KB.

## 6. Place pages

Each has a short introduction written by someone who knows the area, current listings, land and homes switch, and nearby places. Start with the 13 popular places in the seed data and add only places with real content. Empty, automated pages harm trust and ranking.

## 7. Speed

Targets at the 75th percentile on mobile: LCP 2.5 s, INP 200 ms, CLS 0.1. Main measures: AVIF or WebP at three sizes, priority for the first image only, fixed image frames, self-hosted fonts, map on request, and little browser JavaScript on public pages.

## 8. Analytics

**Two separate sources**

| Source | Covers | Consent |
|---|---|---|
| KWELI database | Listing views, enquiries, viewings, sales, money | Operational. Views use a daily-changing code. Confirm treatment with the lawyer [L3] |
| Website analytics tool | Visits, sources, campaigns | Only after opt-in (SEO-3) |

Any analytics tool that respects consent will do. Google Analytics 4 is free and widely understood, while Plausible is simpler and paid. Decide in Phase 12.

**Events:** `search`, `view_property`, `open_badge`, `start_enquiry`, `send_enquiry`, `whatsapp_click`, `save_property`, `start_registration`, `complete_registration`, `start_listing`, `submit_listing`. Never send names, emails, phone numbers or message text.

## 9. Management dashboard

| Figure | Definition |
|---|---|
| Total properties | All listings except drafts |
| Active listings | `published` or `under_offer` |
| Verified listings | Active and holding current KWELI Verified. The other three are shown beside it |
| Sellers | Seller profiles, split by current check |
| Buyer registrations | New users with the buyer role in the period |
| Enquiries | Excluding spam |
| Viewing requests | Rows created in the period |
| Completed transactions | `completed_on` in the period |
| Commission revenue | Confirmed commission payments. *Due* is shown separately |
| Featured-listing revenue | Confirmed featured payments |
| Enquiry to viewing | Enquiries with a viewing ÷ enquiries |
| Viewing to sale | Completed transactions ÷ enquiries with a viewing |
| View to enquiry | Enquiries ÷ daily unique visitors to listings |

Rates follow the group of enquiries created in the period and show the counts beside them. Below 30 cases, show counts only. Currencies are never added together.

## 10. Power BI later

Connect to the `reporting` schema with a login limited to it. The views carry no names or contacts. Refresh daily in import mode, so reports do not load the live database. Because production has no public database access, refreshing needs a gateway or scheduled CSV exports. Start with CSV exports, which cost nothing.

## 11. First 90 days

1. Verify the domain in Google Search Console and submit the sitemap.
2. Publish five guides: tenure types, buying from abroad, what a registry search shows, costs of buying, questions for a seller. A lawyer reviews each.
3. Create a Google Business Profile once a real address exists.
4. Review search queries monthly and write for real questions.
