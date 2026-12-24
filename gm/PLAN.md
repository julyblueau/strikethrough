# Plan

## Goal
Revenue for Cameron. Revenue = visitors × share who click out to a retailer × share of those clicks on a paid affiliate link × commission. Today the last factor is ~0.

## Where things stand (25 Dec 2026)
- Affiliate links: only Amazon AU is set (tag strikethrough-22), but no live deal is at Amazon. The Good Guys, JB Hi-Fi, Kogan, Dyson, Myer, Sonos, Bing Lee, Big W etc. have empty templates. Net: live clicks earn nothing.
- Traffic (Cloudflare, read 25 Dec): real human traffic is very low. Web Analytics (on since 27 Nov, 'lite' mode, sampled in steps of ~10) shows roughly 300 page loads from 27 Nov to 24 Dec, about half of them one automated US burst on 7 Dec (browser 'Unknown'). Australian visitors: roughly 100 visits in 4 weeks, mostly over Black Friday weekend (27–30 Nov), only a handful a week in December. Referrers: mostly none (direct), ~20 from Google, ~10 from Facebook. Desktop 240 vs mobile 90 page loads. Zone analytics shows 250–700 'uniques' and 500–1,300 page views a day, but that counts bots and crawlers, so use Web Analytics for people.
- Assets: ~400 product price pages, 11 category pages, Black Friday 2026 report, daily price tracker, price-alert signup (sends once RESEND_API_KEY is set).
- Boxing Day banner/title/og image live from 25 Dec; revert from 7 Jan (see REFRESH.md).
- Media pitch (Boxing Day vs Black Friday) drafted; reminder set for 27 Dec 9am to finalise; Cameron sends it.

## Ranked backlog
1. Affiliate coverage: research each retailer's program (network, approval odds, commission, cookie length) and give Cameron a ready-to-submit list, most valuable first.
2. Measurement: ask Cameron for a way to see traffic (GA4 read access, a weekly export, or Cloudflare Web Analytics) so decisions can be tested.
3. Search traffic: price-history and "best time to buy <product>" pages titled for real searches; internal links from category pages; sitemap and structured data check.
4. Return visitors: make price alerts prominent; confirm the alert email sender is configured (flag if RESEND_API_KEY isn't set).
5. Report footer says Strikethrough "isn't paid by the retailers listed": needs rewording before affiliate links go live (legal/disclosure: Cameron decides).
6. After Boxing Day: "Boxing Day vs Black Friday" report page (the Jan research run will offer it on 4 Jan).

## Metrics to watch
Source: Cloudflare Web Analytics (account 41d81df980ff7cd82e4bf310368062ce, site tag 968f4249cc6d4180a99b0a26b9c0b34b, GraphQL rumPageloadEventsAdaptiveGroups) for people; zone e1d599830d162e213ac14223545339dc httpRequests1dGroups for raw requests. Exclude obvious automated bursts (browser Unknown/ChromeHeadless, US spikes).
Also worth adding later: outbound clicks (GA4 events or a click-count endpoint) and alert signups.

| Week (Mon) | Web Analytics visits (approx, AU) | Page loads (all) | Google referrals | Notes |
|---|---|---|---|---|
| 23 Nov–29 Nov | ~70 | ~140 | some | Black Friday weekend, site launched 27 Nov |
| 30 Nov–6 Dec | ~20 | ~40 | — | |
| 7 Dec–13 Dec | ~10 | ~150 | — | 130 automated US loads on 7 Dec |
| 14 Dec–20 Dec | ~10 | ~10 | — | |
| 21 Dec–24 Dec | ~10 | ~10 | — | Boxing Day copy shipped 25 Dec |
