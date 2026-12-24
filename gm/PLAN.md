# Plan

## Goal
Revenue for Cameron. Revenue = visitors × share who click out to a retailer × share of those clicks on a paid affiliate link × commission. Today the last factor is ~0.

## Where things stand (25 Dec 2026, GM run 1)
- Affiliate links: only Amazon AU is set (tag strikethrough-22), but no live deal is at Amazon. Live deals: The Good Guys 43, JB Hi-Fi 37, Dyson AU 15, Sonos 5, Kogan 4, Myer 1. Programs researched and a ranked, ready-to-submit list is in DECISIONS.md (The Good Guys first: Partnerize, 3%, 14-day cookie). Waiting on Cameron to apply.
- Price alerts: RESEND_API_KEY, NOTIFY_TO and EXPORT_KEY are set on the Worker, so alert emails can send.
- Traffic (Cloudflare, read 25 Dec): real human traffic is very low. Web Analytics (on since 27 Nov, 'lite' mode, sampled in steps of ~10) shows roughly 300 page loads from 27 Nov to 24 Dec, about half of them one automated US burst on 7 Dec (browser 'Unknown'). Australian visitors: roughly 100 visits in 4 weeks, mostly over Black Friday weekend (27–30 Nov), only a handful a week in December. Referrers: mostly none (direct), ~20 from Google, ~10 from Facebook. Desktop 240 vs mobile 90 page loads. Zone analytics shows 250–700 'uniques' and 500–1,300 page views a day, but that counts bots and crawlers, so use Web Analytics for people.
- Assets: ~375 product price pages, 11 category pages, Black Friday 2026 report, daily price tracker, price-alert signup (sends once RESEND_API_KEY is set).
- Boxing Day banner/title/og image live from 25 Dec; revert from 7 Jan (see REFRESH.md).
- Media pitch (Boxing Day vs Black Friday) drafted; reminder set for 27 Dec 9am to finalise; Cameron sends it.

## Ranked backlog
1. Affiliate coverage: list and application text ready (DECISIONS.md). Cameron applies; GM swaps footer wording the day a template appears in affiliates.json (once approved).
2. Search traffic: the only Google visit seen in December landed on a /price/ page. Improve price pages for real searches ("<product> price history", "<product> lowest price Australia"): titles, meta descriptions, internal links from category pages, structured data check. One change a day, measured against Web Analytics.
3. Return visitors: make price alerts more prominent on /price/ pages (sending is configured).
4. Outbound-click measurement: GA4 already receives retailer_click; ask Cameron for GA4 read access or a weekly export, or count clicks server-side (worker change: needs Cameron).
5. After Boxing Day: "Boxing Day vs Black Friday" report page (the Jan research run will offer it on 4 Jan); revert Boxing Day copy from 7 Jan.

## Metrics to watch
Source: Cloudflare Web Analytics (account 41d81df980ff7cd82e4bf310368062ce, site tag 968f4249cc6d4180a99b0a26b9c0b34b, GraphQL rumPageloadEventsAdaptiveGroups) for people; zone e1d599830d162e213ac14223545339dc httpRequests1dGroups for raw requests. Exclude obvious automated bursts (browser Unknown/ChromeHeadless, US spikes).
Also worth adding later: outbound clicks (GA4 events or a click-count endpoint) and alert signups.

| Week (Mon) | Web Analytics visits (approx, AU) | Page loads (all) | Google referrals | Notes |
|---|---|---|---|---|
| 23 Nov–29 Nov | ~70 | ~140 | some | Black Friday weekend, site launched 27 Nov |
| 30 Nov–6 Dec | ~20 | ~40 | — | |
| 7 Dec–13 Dec | ~10 | ~150 | — | 130 automated US loads on 7 Dec |
| 14 Dec–20 Dec | ~10 | ~10 | — | |
| 21 Dec–27 Dec | ~10 (to 25 Dec) | ~10 | ~10 | 24 Dec: one AU visit from Google to /price/samsung-100-m90h/. Boxing Day copy shipped 25 Dec |
