# Reverse mortgage reports

A live dashboard for each Creekside reverse mortgage client (Dan Bertsche, Steve Elmer), each at its own private link (see Client links and passwords). Each page has a **7 / 30 / 90 day** switch and shows the four funnel stages with the cost of each, compared with the period before:

| Stage | Meaning | AdKit event key |
|---|---|---|
| **Alpha** | Qualified leads | `alpha` |
| **Beta** | Pricing qualified leads | `beta` |
| **Charlie** | Application submitted | `charlie` |
| **Delta** | Funded | `delta` |

Below the stages: spend, impressions, clicks, a funnel chart, daily spend and qualified-lead charts (with a table view), and tables by platform, campaign and ad. Report notes sit at the bottom, in the same sections as the other Creekside reports, with earlier notes under "Earlier notes".

No dependencies. Needs Node 20 or later.

## How the data is split between clients

All Meta ads run in one ad account, **CS Mortgages** (`act_7299251770190072`). A row belongs to a client when its **campaign or ad name starts with** one of the client's names in `data/clients.json`:

- Dan Bertsche: `Dan Bertsche`
- Steve Elmer: `Steve Elmer`, `Steve Tipping Point` (his ads are named "Steve Tipping Point ...")

Some ads are named only "Leads | Carousel"; they are matched through their campaign name. `npm run check` warns about any row that matches no client.

**Google Ads:** when a client also runs Google, put their Google account number in `data/clients.json` under `google.accountId`. Rows from that account are then added to the client's page, with a platform table. Google has not been connected to AdKit for these clients yet, so the Google part is tested only on made-up data. Check the first real pull with `npm run check`.

## Alpha counts the Lead event for now

Qualified leads (Alpha) currently count the Meta **Lead** event (`"source": "leads"` on the Alpha stage in `data/clients.json`), because the custom `alpha` event only started recording on Dec 6 for Dan and Dec 8 for Steve and is not yet on every campaign. The Alpha cards say "Counting the Meta Lead event for now". The raw `alpha` event is still saved with every row. On Dec 6 to 17 it nearly matches Lead for Dan (21 against 22) but not for Steve (17 against 22 since Dec 8). When the two line up, remove the `"source"` and `"note"` lines from the Alpha stage and the page switches to the Alpha event. Set `"stageStart": { "alpha": "YYYY-MM-DD" }` on a client if cost per stage should only count spend from the day the event began.

## Funnel stages that are not tracking yet

The pixel on the CS Mortgages account (`2900768650281132`) records only `Lead`, `PageView` and `alpha`. **Beta, Charlie and Delta have no events yet**, so those cards say "Not tracking yet". They fill in on their own once events named `beta`, `charlie` and `delta` reach Meta (for example through the Conversions API from the CRM) and the data is pulled again. If the events get different names, change `EVENT_KEYS` in `scripts/ingest-adkit.js`.

For a stage that has its own events (Beta, Charlie, Delta, or Alpha once switched), the cost per stage only counts spend from the day the stage first recorded an event, and a prior period that starts before that day is not compared.

## Deploy on Railway

1. **New Project → Deploy from GitHub repo** → `ads-jpg/creekside`.
2. In **Settings → Source**, set **Root Directory** to `reverse-mortgage-report` (and the branch, until the code is merged to `main`).
3. **Settings → Networking → Generate Domain.** No variables are needed.

`railway.json` sets the start command and the `/healthz` health check. Railway sets `PORT` itself.

## Client links and passwords

Like the other Creekside reports, the pages need no password. To keep one client from guessing another's page, each link carries a random code (`key` in `data/clients.json`):

- Dan Bertsche: `/c/dan-bertsche-8cn23k`
- Steve Elmer: `/c/steve-elmer-admf3q`

The name alone (`/c/dan-bertsche`) does not open a page, the client list at `/` is not shown, and every page is marked `noindex` so search engines skip it. To retire a link, change the `key` and redeploy. Notes files and password variables still use the client's `slug`.

Passwords are optional:

- `REPORT_PASSWORD`: the admin password. It opens every page and the client list at `/`. **If it is set, client pages ask for a password too**, so a client needs their own, below.
- `REPORT_PASSWORD_DAN_BERTSCHE`, `REPORT_PASSWORD_STEVE_ELMER`: opens only that client's page. Any username works.

`/healthz` is always open. It shows the date range of the saved data and no client names.

## Updating the data

The pages read the files in `data/` on every request, so an update is: pull from AdKit, save the files, push, and Railway redeploys.

1. Pull the account's results from AdKit (project **Creekside Mortgages**, Meta account `act_7299251770190072`), at the **ads** level with a day breakdown. The calls are:

   ```
   adkit_manage  platform: meta  entity: results  action: list
   params: { level: "ads", period: "90d", breakdowns: ["day"], conversionEventKeys: "all",
             fields: ["spend","impressions","clicks","conversionEvents"], limit: 1000, confirm: true }
   ```

   Use `"all"` for `conversionEventKeys`: AdKit does not accept `alpha`, `beta`, `charlie` or `delta` by name. The result is large, so it is saved to a file. Use that file in the next step. For Google, pull `level: "campaigns"` the same way.

2. Merge it into `data/`:

   ```bash
   node scripts/ingest-adkit.js --platform meta --account act_7299251770190072 \
     --name "CS Mortgages" --tz America/Los_Angeles --updated 2026-12-19T05:22:08Z results.json
   # Google: --platform google --account 123-456-7890 results-google.json
   ```

   Every day in the file's date range is replaced, since AdKit leaves out days with no spend.

3. Check it and compare with AdKit:

   ```bash
   npm run check
   npm test
   ```

4. Add the week's notes to `data/notes/<client>.json` (a new entry with today's date; older entries move to the archive), then push.

Days are counted in the ad account's time zone (America/Los_Angeles). The 7, 30 and 90 day views end on the last day in the data.

## Run locally

```bash
PORT=3000 node server.js
```
