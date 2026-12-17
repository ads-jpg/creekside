# Retirement Income Solutions weekly report

A web page with the weekly Meta Ads lead report: spend, leads, cost per lead, link clicks, landing page views, CPC and CPM, compared with the prior week, plus a "this week so far" block, results by day, and tables by campaign and by ad.

Data comes from AdKit (Meta ad account `act_1423698879754960`, "Retirement Income Solutions - 2") and is saved in `data/`:

- `data/ads.json`: one row per ad for the report week (`week.start` / `week.end`).
- `data/daily.json`: one row per campaign per day, covering the prior week, the report week and any days since.
- `data/notes.json`: the report notes shown on the page. Edit the text, no code change needed.

The other Meta account and all Google Ads campaigns had no spend, so they are not in the report. No dependencies. Needs Node 20 or later.

## Deploy on Railway

1. **New → GitHub Repo** → `ads-jpg/creekside`, then set **Root Directory** to `ris-report`.
2. Add `REPORT_PASSWORD` (recommended). Any username works.
3. **Settings → Networking → Generate Domain**.

## Updating weekly

Pull `results` from AdKit (`level: ads` for the week, `level: campaigns` with `breakdowns: ["day"]`), update the data files and `week`, `updatedAt`, push, and update the expected totals in `test/report.test.js`. Then run `npm test`.
