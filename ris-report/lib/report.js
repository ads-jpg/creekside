'use strict';

// Builds the weekly lead report from the saved AdKit rows in data/.
const fs = require('node:fs');
const path = require('node:path');

const r2 = (v) => Math.round(v * 100) / 100;
const sum = (rows, k) => rows.reduce((t, r) => t + Number(r[k] || 0), 0);
const div = (a, b) => (b ? r2(a / b) : null);

function addDays(date, n) {
  const d = new Date(date + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

function totals(rows) {
  const spend = sum(rows, 'spend'), clicks = sum(rows, 'clicks'), leads = sum(rows, 'leads');
  const impressions = sum(rows, 'impressions'), lpv = sum(rows, 'lpv');
  return {
    spend: r2(spend), impressions, clicks, lpv, leads,
    cpl: div(spend, leads), cpc: div(spend, clicks), cpm: impressions ? r2((spend / impressions) * 1000) : null,
    ctr: impressions ? r2((clicks / impressions) * 100) : null, lpvRate: clicks ? r2((lpv / clicks) * 100) : null,
  };
}

function byDay(days, start) {
  const out = [];
  for (let i = 0; i < 7; i++) {
    const date = addDays(start, i);
    const v = days.filter((d) => d.date === date);
    out.push({ date, spend: r2(sum(v, 'spend')), clicks: sum(v, 'clicks'), lpv: sum(v, 'lpv'), leads: sum(v, 'leads') });
  }
  return out;
}

function rank(rows) {
  return rows.filter((r) => r.spend > 0).map((r) => ({
    ...r, ctr: r.impressions ? r2((r.clicks / r.impressions) * 100) : null,
    cpc: div(r.spend, r.clicks), cpl: div(r.spend, r.leads),
  })).sort((a, b) => b.leads - a.leads || b.spend - a.spend);
}

function campaigns(days) {
  const map = new Map();
  for (const d of days) {
    const o = map.get(d.campaign) || { campaign: d.campaign, spend: 0, impressions: 0, clicks: 0, lpv: 0, leads: 0 };
    for (const k of ['spend', 'impressions', 'clicks', 'lpv', 'leads']) o[k] += d[k];
    map.set(d.campaign, o);
  }
  return rank([...map.values()].map((o) => ({ ...o, spend: r2(o.spend) })));
}

function buildReport({ ads, days, week }) {
  const prior = { start: addDays(week.start, -7), end: addDays(week.start, -1) };
  const inRange = (r, w) => r.date >= w.start && r.date <= w.end;
  const cur = days.filter((d) => inRange(d, week)), prev = days.filter((d) => inRange(d, prior));
  return {
    week, prior,
    totals: totals(cur), priorTotals: totals(prev),
    weeks: (() => {
      const last = days.map((d) => d.date).sort().pop();
      const rows = [[prior.start, prior.end, 'Prior week'], [week.start, week.end, 'Report week']];
      if (last > week.end) rows.push([addDays(week.end, 1), last, 'This week so far']);
      const mk = ([a, b, label]) => ({ label, start: a, end: b, ...totals(days.filter((d) => d.date >= a && d.date <= b)) });
      return { rows: rows.map(mk), combined: mk([prior.start, last > week.end ? last : week.end, 'Combined']) };
    })(),
    byDay: byDay(days, week.start),
    toDate: (() => {
      const start = addDays(week.end, 1), last = days.map((d) => d.date).sort().pop();
      if (!last || last < start) return null;
      const v = days.filter((d) => d.date >= start);
      return { start, end: last, totals: totals(v), byDay: byDay(days, start).filter((d) => d.date <= last) };
    })(),
    campaigns: campaigns(cur),
    ads: rank(ads),
  };
}

const readJson = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));

function loadReport(dataDir) {
  const adsFile = readJson(path.join(dataDir, 'ads.json'));
  const dailyFile = readJson(path.join(dataDir, 'daily.json'));
  const notesPath = path.join(dataDir, 'notes.json');
  return {
    ...buildReport({ ads: adsFile.ads, days: dailyFile.days, week: adsFile.week }),
    range: adsFile.week, account: adsFile.account, accountId: adsFile.accountId,
    timeZone: adsFile.timeZone, source: adsFile.source, updatedAt: adsFile.updatedAt,
    notes: fs.existsSync(notesPath) ? readJson(notesPath) : null,
  };
}

module.exports = { buildReport, loadReport, totals };
