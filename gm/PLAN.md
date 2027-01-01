# Plan

## Goal
Revenue for Cameron. Revenue = visitors × share who click out to a retailer × share of those clicks on a paid affiliate link × commission. Today the last factor is ~0.

## Where things stand (2 Jan 2027, GM run 9)
- 2 Jan: every /price/ page (368) now has an inline price-drop alert form (live: below today's lowest; ended: below the Black Friday 2026 low), using the existing /api/subscribe watch form. Before this, search visitors had no signup path; alerts lived only in the homepage deal view. GA4 event price_watch (page_type: price). Alerts on ended pages fire only if a later research run brings the product back into deals.json below the Black Friday low. The alert email still says "not paid by retailers" (decision open 30 Dec), now on more emails.
- Traffic 28 Dec–2 Jan: 7 visits (5 AU), all direct to /price/ pages on iPhone Safari.
- 1 Jan: live price pages now carry a "Now vs Black Friday 2026" section + FAQ (45 of 69 live products had Black Friday prices that their live pages had dropped). Black Friday store links include tagged Amazon AU search links, so 8 live pages (AirPods Pro 3, Galaxy S26, LG 48" B6, Dyson V16/Spot+Scrub/Supersonic Nural, Nespresso Vertuo Pop, Sony WH-CH530) can now earn: the first live pages with a paid link. Pages with an Amazon tag: 183 → 191. Mobile price tables no longer overflow.
- The 31 Dec 00:00 UTC price tracker failure came from the GM's /sales-calendar/ change (new folder not staged by the tracker); the research run fixed the workflow the same morning. Lesson: when adding a new top-level page folder, check the tracker workflow's git add list.
- 31 Dec: new /sales-calendar/ page (strikethrough.com.au/sales-calendar/): crawlable 2027 sale dates (EOFY, Click Frenzy, Prime Day, Singles Day, Black Friday 26 Nov 2027) with FAQ data, live Boxing Day deal count and Black Friday 2026 results; linked from the homepage and in the sitemap. Aims at January 'sales calendar 2027' / 'when is Black Friday 2027' searches. No human visits seen 29–30 Dec.
- 30 Dec: new /price/ hub (strikethrough.com.au/price/): all 379 price histories on one crawlable page by category, lowest tracked price each, linked from the homepage and in the sitemap; aims at "price history Australia" searches. Found the alert emails still say "not paid by retailers": decision opened (worker change).
- Traffic is near zero after Christmas: 28 Dec 1 AU visit (Sonos Ace price page, direct), 29 Dec none.
- 29 Dec: sitemap lastmod is now each page's real content date (88 live pages dated by last price check; 305 ended pages 28 Dec; fixed pages their own dates), instead of the build date on all 398. New read-only IndexNow workflow pings Bing/Yandex with changed pages after each price tracker run (Bing feeds ChatGPT search and Copilot; we already get chatgpt.com referrals). No sign-up needed: a key file proves ownership. Google still needs Search Console (decision open).
- Price tracker's 28 Dec scheduled run hadn't started by 23:20 UTC (GitHub schedule delay); data still current from the Boxing Day research run.
- 28 Dec: internal links fixed. 234 of 376 /price/ pages (ended Black Friday ones, where Google landings arrive) had no internal links. Live category pages now list their ended products; each ended page links to 8 more in its category. 0 orphan pages now. Search Console status unknown: decision opened.
- 27 Dec: 296 ended-deal price pages retitled for searches: title '<product> Price Australia: Lowest Tracked $X' (shorter fallbacks), H1 '<product> price history', description/FAQ lead with the lowest tracked price. Judge from Google landings over the next 2–4 weeks.
- Affiliate applications and the Pro decision are still waiting on Cameron (affiliates.json unchanged since 20 Dec).
- 26 Dec: ended Black Friday price pages (298 of 373) now link to retailers; 181 pages carry tagged Amazon AU links, the only paid program so far. All price pages send a GA4 retailer_click event (page_type: price).
- Search: Google landings since 19 Dec were mostly on ended-deal /price/ pages (Philips 4000 air fryer, Moto Edge 70 Fusion, Nutribullet, Tineco S7, Samsung 100" M90H).
- Affiliate links: only Amazon AU is set (tag strikethrough-22), but no live deal is at Amazon. Live deals: The Good Guys 43, JB Hi-Fi 37, Dyson AU 15, Sonos 5, Kogan 4, Myer 1. Programs researched and a ranked, ready-to-submit list is in DECISIONS.md (The Good Guys first: Partnerize, 3%, 14-day cookie). Waiting on Cameron to apply.
- Price alerts: RESEND_API_KEY, NOTIFY_TO and EXPORT_KEY are set on the Worker, so alert emails can send.
- Traffic (Cloudflare, read 25 Dec): real human traffic is very low. Web Analytics (on since 27 Nov, 'lite' mode, sampled in steps of ~10) shows roughly 300 page loads from 27 Nov to 24 Dec, about half of them one automated US burst on 7 Dec (browser 'Unknown'). Australian visitors: roughly 100 visits in 4 weeks, mostly over Black Friday weekend (27–30 Nov), only a handful a week in December. Referrers: mostly none (direct), ~20 from Google, ~10 from Facebook. Desktop 240 vs mobile 90 page loads. Zone analytics shows 250–700 'uniques' and 500–1,300 page views a day, but that counts bots and crawlers, so use Web Analytics for people.
- Assets: ~375 product price pages, 11 category pages, Black Friday 2026 report, daily price tracker, price-alert signup (sends once RESEND_API_KEY is set).
- Boxing Day banner/title/og image live from 25 Dec; revert from 7 Jan (see REFRESH.md).
- Media pitch (Boxing Day vs Black Friday) drafted; reminder set for 27 Dec 9am to finalise; Cameron sends it.

## Ranked backlog
Monetisation (main focus)
0. Beyond affiliates: Strikethrough Pro (competitor discount tracking + was-price check for retailers/brands) proposed as the main bet; waiting on Cameron (DECISIONS.md). If approved: sample audit from our data, Pro page draft, 20-target outreach list.
1. Affiliate coverage: list and application text ready (DECISIONS.md). Cameron applies; Amazon AU links live on 181 ended-deal pages since 26 Dec.
2. Outbound-click measurement: GA4 retailer_click fires from homepage and price pages; ask Cameron for GA4 read access or a weekly export.
2b. More paid links within the rules: Amazon AU is the only live program; any page that shows Amazon as a tracked store should link it tagged (done for ended pages 26 Dec, live pages 1 Jan). Never add Amazon where we have no Amazon price.
3. Return visitors: alert forms on all /price/ pages done 2 Jan. Next: ask Cameron to read watch signups from the export weekly; suggest the research routines re-check watched ended products (Cameron's call). Alert email footer wording: decision open 30 Dec.

Traffic (standing second priority, Cameron 26 Dec)
4. SEO: Search Console (decision open 28 Dec, needs Cameron). Sitemap dates + IndexNow done 29 Dec: check Bing referrals and chatgpt.com/copilot referrals weekly. Next: live price pages' titles with 'price' wording; "best time to buy <category>" pages once the 4 Jan Boxing Day report gives a second season of data.
5. PR: finalise the Boxing Day vs Black Friday media pitch (reminder 27 Dec) and build an outlet/journalist list for Cameron to send to; the 4 Jan research run offers the "Boxing Day vs Black Friday" report page, which is the hook.
6. Housekeeping: revert Boxing Day copy from 7 Jan (REFRESH.md). After 6 Jan the calendar's Boxing Day row shows 'Ended': add Boxing Day 2027 (26 Dec 2027) and any announced Click Frenzy dates to build_calendar.py.
7. Calendar data gaps: the calendar has no Australia Day or Amazon Prime Big Deal Days (Oct) rows; add once dates are sourced.

Done: price-page alert forms (2 Jan); /sales-calendar/ (31 Dec); /price/ hub (30 Dec); footer affiliate wording sitewide (26 Dec); real sitemap dates + IndexNow (29 Dec); ended-page retitle for price searches (27 Dec, 296 pages); internal links to every ended price page (28 Dec). Measure Google landings to /price/ pages week by week.
Next traffic idea: live price pages' titles ('<name>: $X at <store>') could get the same 'price' wording once the ended-page test shows a result.

## Media contacts (sourced 27 Dec 2026, published addresses only unless marked)
- TechRadar AU: Nico Arboleda, staff writer, Boxing Day live blog: nico.arboleda@futurenet.com (author page). In the pitch draft.
- Tom's Guide AU: Lucy Scotting, AU sales coverage: lucy.scotting@futurenet.com (author page). In the pitch draft.
- Finder: Taylor Blackburn, Head of PR AU: aupr@finder.com (finder.com.au/media). In the pitch draft.
- CHOICE media team (Katelyn Cameron, Erin Barton): media@choice.com.au (choice.com.au/about-us/media). In the pitch draft.
- SMH/The Age: Elias Visontay, consumer affairs reporter. No published address. Their 3 Dec Black Friday story used data from Snipe, a rival price tracker.
- ABC: Michael Atkin (consumer affairs), Jessica Irvine (money). No published address. ABC uses lastname.firstname@abc.net.au (UNVERIFIED pattern). Tips form: abc.net.au/news/contact/tips.
- news.com.au: Hannah Paine (Checkout editor, role uncertain): hannah.paine1@news.com.au (Muck Rack). Sarah Sharples (finance editor): no published address.
- Gizmodo AU / Lifehacker AU: closed July 2024.

## Metrics to watch
Source: Cloudflare Web Analytics (account 41d81df980ff7cd82e4bf310368062ce, site tag 968f4249cc6d4180a99b0a26b9c0b34b, GraphQL rumPageloadEventsAdaptiveGroups) for people; zone e1d599830d162e213ac14223545339dc httpRequests1dGroups for raw requests. Exclude obvious automated bursts (browser Unknown/ChromeHeadless, US spikes).
Also worth adding later: outbound clicks (GA4 events or a click-count endpoint) and alert signups.

| Week (Mon) | Web Analytics visits (approx, AU) | Page loads (all) | Google referrals | Notes |
|---|---|---|---|---|
| 23 Nov–29 Nov | ~70 | ~140 | some | Black Friday weekend, site launched 27 Nov |
| 30 Nov–6 Dec | ~20 | ~40 | — | |
| 7 Dec–13 Dec | ~10 | ~150 | — | 130 automated US loads on 7 Dec |
| 14 Dec–20 Dec | ~10 | ~10 | — | |
| 21 Dec–27 Dec | 31 (all, unsampled read 28 Dec) | 36 | 7 (5 AU) | Google landings all on ended-deal /price/ pages (Philips air fryer ×2, Moto Edge ×2, Samsung M90H, Nutribullet, Tineco). Also 1 chatgpt.com, 1 LinkedIn. Boxing Day copy 25 Dec; retailer links on ended pages 26 Dec; ended pages retitled 27 Dec |
| 28 Dec–3 Jan | 7 so far (5 AU) to 2 Jan | 8 (1 headless bot) | 0 | Read 2 Jan: 1 Jan AirPods Pro 3 (AU + IN), UE Boom 4, Sennheiser Momentum 4, all iPhone, direct. 2 Jan: alert forms on price pages. Read 1 Jan: 28 Dec Sonos Ace; 31 Dec Garmin vivoactive 5 (AU, direct) and 1 US homepage. Zone requests steady ~1,000–1,800/day (bots). 1 Jan: Now vs Black Friday section on live pages. /sales-calendar/ 31 Dec. 28 Dec: 1 AU visit, /price/sonos-ace/, direct. Sitemap dates + IndexNow 29 Dec; /price/ hub 30 Dec |
