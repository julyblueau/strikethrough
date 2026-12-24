> **Year-round mode (from 1 Dec 2026).** The daily GitHub Action (`.github/workflows/prices.yml`) now reads retailer pages, applies the results to raw_deals.json (`scripts/apply_tracker.py`: ended deals removed, price changes applied, unchecked deals retired after 3 days), rebuilds and pushes. Manual refreshes are only needed when adding new deals (e.g. for Boxing Day). Sale dates for the countdown live in `build_calendar.py`: when a TBC sale is announced, set its dates and `fixed=True`. Black Friday 2026 is archived in `data/season-2026/` with its report at /report/black-friday-2026/ (`build_report.py`).

> **Boxing Day copy (added 25 Dec 2026, revert from 7 Jan 2027).** index.html has a Boxing Day banner ("Boxing Day vs Black Friday", count filled live from 'Cheaper before' deals; dismiss key st-bd-x), a Boxing Day <title>/meta description/og tags, and og:image og/boxing-day.jpg. After the sale, restore the generic title ("Australian Deals, Checked: Is That Discount Real? | Strikethrough"), description, og tags, og/home.jpg?v=4, and replace the banner.

# Twice-daily deal refresh (runbook)

Run from the Strikethrough working session (repo at /home/claude/strikethrough, push access already set up).
Stop after 1 December 2026 (Australia/Sydney).

1. `git pull --rebase origin main`.
2. Research changes with WebSearch/WebFetch: re-fetch the pages in raw_deals.json "sources" (newest first) and search for new live Black Friday deals at JB Hi-Fi, Harvey Norman, The Good Guys, Amazon AU, Kogan, Myer, David Jones, The Iconic, Big W, Kmart, Target, Bing Lee, Adairs, Officeworks, Chemist Warehouse. Retailer catalogues (catalogue.jbhifi.com.au) are primary sources. Prefer pages from the last 48 hours.
3. OzBargain: WebFetch https://www.ozbargain.com.au/deals (page 2: ?page=1). Update "community" entries `"<key>|<retailer>"` = {votes, url (real /node/NNNN), posted, checked} for deals we track; add new deals from 100+ vote posts that state both sale and was/RRP price (source "OZB"). Skip vouchers, cashback, subscriptions, energy/telco, overseas stores.
4. Edit raw_deals.json (indent=2): row = [key, product, brand, category, retailer, was, now, history, prior_price, note, source_key, url?, image?].
   - Price rose since last run → history "higher_before", prior_price = old price, note "Was $X on <date>".
   - Price fell to a stated record low → history "low" with the source's wording in the note.
   - Reuse keys across retailers; add sources with today's date; retailers block only with URLs actually seen.
   - Remove ended deals. Existing categories only. Neutral wording, never "fake/misleading/scam".
4b. Today's best 3: check data/featured.json. Its ids (product_key@Retailer) must still be live and 'Record low'/'Cheapest tracked'; swap in stronger, cross-checked deals across 3 different categories and retailers when better ones appear, and update "updated".
5. Never edit affiliates.json (holds the Amazon tag strikethrough-22). `python3 build.py && python3 build_calendar.py && python3 build_pages.py`. Don't hand-edit data/history.json.
6. Commit "Deal data refresh <YYYY-MM-DD HH:MM AEDT>" (with the session attribution lines) and push to origin main. The site is on Cloudflare Workers (no deploy limit); the push deploys strikethrough.com.au within a couple of minutes. Cameron approved pushing live on 27 Nov. If the push fails, retry once, then report it.
7. (Optional) Publish the same files to the preview artifact 01eeea10-df26-478c-a70e-f1a30ea58e4a. Skip if it waits on an approval.
8. Report to Cameron: deal and retailer counts, what was added (with OzBargain votes), notable price moves (record lows, prices that went up), sales that opened, and that the push to the live site succeeded.

**OzBargain feed:** after `git pull`, `data/ozb_feed.json` holds OzBargain's latest deals (node, title, votes, posted), fetched every 4 hours by the GitHub Action. Use it as the OzBargain source when the site can't be fetched directly: update `community` votes for tracked deals by node, and consider 100+ vote posts with a stated price for new rows (was-price still needs a real source).

**Price tracker:** `data/scraped_status.json` holds each tracked product's price as read from the retailer's own page that morning (daily GitHub Action, `scripts/track_prices.py`; URLs in `data/track.json`). build.py merges `data/scraped_history.json` into the price history automatically. During a refresh, compare `now` in raw_deals.json against scraped_status: where the retailer page now shows a different price, check it and update the row (a sale may have ended). Entries marked `"auto": true` in track.json were matched automatically; if one is the wrong product, replace it with `{"rejected": "<url>", "tried": "manual"}` or set the correct `"url"`.

**Step 2b: retailer sale pages (every refresh).** For each retailer in raw_deals.json, check its own sale page, not just publication roundups:
1. Open the URL in `data/sale_pages.json`. If a retailer has none, search "<retailer> Black Friday sale" / "<retailer> Cyber Monday sale", find the page on the retailer's own domain, and add it to the file.
2. Note any new headline offers (sitewide %, new categories, end times).
3. Sale/listing pages usually show sale prices only. Before adding a deal, open the product page to get the strikethrough was-price. Prioritise well-known products and those already tracked elsewhere (they get cross-retailer verdicts). Use the cheapest colour or variant and say which in the note.
4. Add at most ~10 new deals per retailer per refresh; skip novelty and kids' variants unless they're popular.
