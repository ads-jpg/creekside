# Elaa Organic Skincare purchase report

A web page with the Meta Ads purchase report for Elaa Organic Skincare: spend, purchases, purchase value, ROAS, cost per purchase and average order value. It also has a daily chart, a before / during / after Black Friday – Cyber Monday table, a funnel from clicks to purchases, and tables by ad set and by ad.

The numbers come from AdKit (Meta ad account `act_423610127102885`, "Elaa Organic Skincare") and are saved in `data/`:

- `data/ads.json`: one row per ad for the whole date range.
- `data/daily.json`: one row per campaign per day.
- `data/notes.json`: the "Strategy notes and next steps" shown on the page. Edit the text here, no code change needed.

Both data files hold `from`, `to` and `updatedAt`; the page reads them for its dates. No dependencies. Needs Node 20 or later.

## Deploy on Railway

1. In Railway: **New → GitHub Repo** → `ads-jpg/creekside` (a new service, next to the Mark My Words one).
2. In the service's **Settings → Source**, set **Root Directory** to `elaa-report`.
3. In **Variables**, add `REPORT_PASSWORD` (recommended): the password for the page. Any username works.
4. In **Settings → Networking**, click **Generate Domain** to get the public URL.

Railway sets `PORT` itself. `railway.json` sets the start command and a `/healthz` health check, which also shows the saved date range.

## Updating the numbers

Pull new rows from AdKit for the Elaa Organic Skincare account (`entity: results`, `level: ads` for the whole range and `level: campaigns` with `breakdowns: ["day"]`), write them to the two data files in the same shape, update `to` and `updatedAt`, and push. Railway redeploys automatically. Then run:

```bash
npm test
```

The tests check that the ad rows and daily rows add up to the same totals; update the expected totals in `test/report.test.js` to the new AdKit totals.
