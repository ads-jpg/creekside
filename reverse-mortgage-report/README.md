# Reverse mortgage reports

A live dashboard for each Creekside reverse mortgage client (Dan Bertsche, Steve Elmer). Each page has a **7 / 30 / 90 day** switch and shows the four funnel stages with the cost of each, compared with the period before:

| Stage | Meaning | AdKit event key |
|---|---|---|
| **Alpha** | Qualified leads | `alpha` |
| **Beta** | Pricing qualified leads | `beta` |
| **Charlie** | Application submitted | `charlie` |
| **Delta** | Funded | `delta` |

Below the stages: spend, form leads (the Meta `Lead` event), clicks, a funnel chart, daily spend and qualified-lead charts (with a table view), and tables by platform, campaign and ad. Report notes sit at the bottom, in the same sections as the other Creekside reports, with earlier notes under "Earlier notes".

No dependencies. Needs Node 20 or later.

## How the data is split between clients

All Meta ads run in one ad account, **CS Mortgages** (`act_7299251770190072`). A row belongs to a client when its **campaign or ad name starts with** one of the client's names in `data/clients.json`:

- Dan Bertsche: `Dan Bertsche`
- Steve Elmer: `Steve Elmer`, `Steve Tipping Point` (his ads are named "Steve Tipping Point ...")

Some ads are named only "Leads | Carousel"; they are matched through their campaign name. `npm run check` warns about any row that matches no client.

**Google Ads:** when a client also runs Google, put their Google account number in `data/clients.json` under `google.accountId`. Rows from that account are then added to the client's page, with a platform table. Google has not been connected to AdKit for these clients yet, so the Google part is tested only on made-up data. Check the first real pull with `npm run check`.

## Funnel stages that are not tracking yet

The pixel on the CS Mortgages account (`2900768650281132`) records only `Lead`, `PageView` and `alpha`. **Beta, Charlie and Delta have no events yet**, so those cards say "Not tracking yet". They fill in on their own once events named `beta`, `charlie` and `delta` reach Meta (for example through the Conversions API from the CRM) and the data is pulled again. If the events get different names, change `EVENT_KEYS` in `scripts/ingest-adkit.js`.

**Cost per stage only counts spend from the day the stage began recording.** Alpha's first event was Dec 6 for Dan and Dec 8 for Steve, so a 90 day cost per qualified lead divides only the spend since then, and the period before is not compared. If a stage began recording earlier than its first event, set the real date in `data/clients.json`, for example `"stageStart": { "alpha": "2026-12-02" }` on the client.

## Deploy on Railway

1. **New Project → Deploy from GitHub repo** → `ads-jpg/creekside`.
2. In **Settings → Source**, set **Root Directory** to `reverse-mortgage-report`.
3. In **Variables**, add:
   - `REPORT_PASSWORD`: the admin password. It opens every client page and the client list at `/`.
   - `REPORT_PASSWORD_DAN_BERTSCHE`, `REPORT_PASSWORD_STEVE_ELMER` (one per client, optional): a password that opens only that client's page, so you can send each client their own link and password. Any username works.
4. **Settings → Networking → Generate Domain**.

Client pages are at `/c/dan-bertsche` and `/c/steve-elmer`. Opening a page with no password set is allowed, so set the variables before sharing links. `/healthz` is open and shows the date range of the saved data.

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
