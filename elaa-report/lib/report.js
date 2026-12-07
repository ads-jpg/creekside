'use strict';

// Builds the Elaa purchase report from the saved AdKit rows in data/.

const fs = require('node:fs');
const path = require('node:path');

const r2 = (v) => Math.round(v * 100) / 100;
const sum = (rows, k) => rows.reduce((t, r) => t + Number(r[k] || 0), 0);

// ROAS, cost per purchase and order value from summed spend, purchases and value.
function ratios(spend, purchases, revenue) {
  return {
    roas: spend ? r2(revenue / spend) : null,
    cpa: purchases ? r2(spend / purchases) : null,
    aov: purchases ? r2(revenue / purchases) : null,
  };
}

function totals(ads) {
  const spend = sum(ads, 'spend'), purchases = sum(ads, 'purchases'), revenue = sum(ads, 'revenue');
  return {
    spend: r2(spend), purchases, revenue: r2(revenue), ...ratios(spend, purchases, revenue),
    impressions: sum(ads, 'impressions'), clicks: sum(ads, 'clicks'),
    lpv: sum(ads, 'lpv'), atc: sum(ads, 'atc'), checkouts: sum(ads, 'checkouts'),
  };
}

function byDay(days) {
  const map = new Map();
  for (const d of days) {
    const o = map.get(d.date) || { date: d.date, spend: 0, purchases: 0, revenue: 0 };
    o.spend += d.spend; o.purchases += d.purchases; o.revenue += d.revenue;
    map.set(d.date, o);
  }
  return [...map.values()]
    .sort((a, b) => a.date.localeCompare(b.date))
    .map((o) => ({ date: o.date, spend: r2(o.spend), purchases: o.purchases, revenue: r2(o.revenue), roas: ratios(o.spend, o.purchases, o.revenue).roas }));
}

// Before, during and after Black Friday – Cyber Monday (Nov 27 – Dec 1).
const PHASES = [
  { phase: 'Before', dates: 'Nov 20 – 26', test: (d) => d < '2026-11-27' },
  { phase: 'BFCM', dates: 'Nov 27 – Dec 1', test: (d) => d >= '2026-11-27' && d <= '2026-12-01' },
  { phase: 'After', dates: 'Dec 2 onward', test: (d) => d > '2026-12-01' },
];

function phases(days) {
  return PHASES.map((p) => {
    const v = days.filter((d) => p.test(d.date));
    const spend = sum(v, 'spend'), purchases = sum(v, 'purchases'), revenue = sum(v, 'revenue');
    const { roas, cpa } = ratios(spend, purchases, revenue);
    return { phase: p.phase, dates: p.dates, spend: r2(spend), purchases, revenue: r2(revenue), roas, cpa };
  });
}

const byPurchasesThenSpend = (a, b) => b.purchases - a.purchases || b.spend - a.spend;

function adsets(ads) {
  const map = new Map();
  for (const a of ads) {
    const key = a.campaign + ' / ' + a.adset;
    const o = map.get(key) || { key, campaign: a.campaign, adset: a.adset, spend: 0, purchases: 0, revenue: 0 };
    o.spend += a.spend; o.purchases += a.purchases; o.revenue += a.revenue;
    map.set(key, o);
  }
  return [...map.values()]
    .filter((o) => o.spend > 0)
    .map((o) => {
      const { roas, cpa } = ratios(o.spend, o.purchases, o.revenue);
      return { ...o, spend: r2(o.spend), revenue: r2(o.revenue), roas, cpa };
    })
    .sort(byPurchasesThenSpend);
}

function adRows(ads) {
  return ads
    .filter((a) => a.spend > 0)
    .map((a) => {
      const { roas, cpa } = ratios(a.spend, a.purchases, a.revenue);
      return { ...a, ctr: a.impressions ? r2((a.clicks / a.impressions) * 100) : null, roas, cpa };
    })
    .sort(byPurchasesThenSpend);
}

function buildReport({ ads, days }) {
  return { totals: totals(ads), byDay: byDay(days), phases: phases(days), adsets: adsets(ads), ads: adRows(ads) };
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

// Reads data/ads.json, data/daily.json and data/notes.json and builds the page's report.
function loadReport(dataDir) {
  const adsFile = readJson(path.join(dataDir, 'ads.json'));
  const dailyFile = readJson(path.join(dataDir, 'daily.json'));
  const notesPath = path.join(dataDir, 'notes.json');
  const notes = fs.existsSync(notesPath) ? readJson(notesPath) : null;
  return {
    ...buildReport({ ads: adsFile.ads, days: dailyFile.days }),
    range: { from: adsFile.from, to: adsFile.to },
    account: adsFile.account,
    accountId: adsFile.accountId,
    timeZone: adsFile.timeZone,
    source: adsFile.source,
    updatedAt: adsFile.updatedAt,
    notes,
  };
}

module.exports = { buildReport, loadReport, totals, byDay, phases, adsets, adRows };
