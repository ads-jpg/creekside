'use strict';

// Builds the 7, 30 and 90 day funnel report for one reverse mortgage client from the
// AdKit rows saved in data/. Stages: alpha (qualified lead), beta (pricing qualified
// lead), charlie (application submitted), delta (funded).
const fs = require('node:fs');
const path = require('node:path');

const WINDOWS = [7, 30, 90];

const r2 = (v) => Math.round(v * 100) / 100;
const sum = (rows, k) => rows.reduce((t, r) => t + (Number(r[k]) || 0), 0);
const div = (a, b) => (b ? r2(a / b) : null);
const pct = (a, b) => (b ? r2((a / b) * 100) : null);
const readJson = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));

function addDays(date, n) {
  const d = new Date(date + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

function datesBetween(start, end) {
  const out = [];
  for (let d = start; d <= end; d = addDays(d, 1)) out.push(d);
  return out;
}

const startsWith = (value, prefix) =>
  String(value || '').trim().toLowerCase().startsWith(String(prefix).trim().toLowerCase());

function loadData(dir) {
  const config = readJson(path.join(dir, 'clients.json'));
  const platforms = {};
  for (const [platform, file] of [['meta', 'meta-daily.json'], ['google', 'google-daily.json']]) {
    const p = path.join(dir, file);
    if (fs.existsSync(p)) platforms[platform] = readJson(p);
  }
  return { dir, config, platforms };
}

function findClient(data, slug) {
  return data.config.clients.find((c) => c.slug === slug) || null;
}

// A client's page is reached by its link key (data/clients.json "key"), which carries a random
// code so one client cannot guess another's link. A client without a key uses its slug.
function findClientByKey(data, key) {
  return data.config.clients.find((c) => (c.key || c.slug) === key) || null;
}

// A Meta row belongs to the client when its campaign or ad name starts with one of the
// client's names (all the Meta ads run in one account). A Google row belongs to the
// client whose Google account number it came from.
// A stage can count another field for now (data/clients.json "source"): Alpha counts the Meta
// Lead event until the Alpha event is tracking on every campaign. The raw value is kept.
function withStageSources(data, row) {
  const out = { ...row };
  for (const s of data.config.stages) {
    if (s.source) { out[`${s.key}Raw`] = row[s.key]; out[s.key] = row[s.source]; }
  }
  return out;
}

function rowsFor(data, client) {
  const out = [];
  const meta = data.platforms.meta;
  if (meta && client.meta && client.meta.accountId) {
    for (const r of meta.rows) {
      if (r.accountId !== client.meta.accountId) continue;
      if (client.meta.match.some((m) => startsWith(r.campaign, m) || startsWith(r.ad, m))) out.push(withStageSources(data, { ...r, platform: 'meta' }));
    }
  }
  const google = data.platforms.google;
  if (google && client.google && client.google.accountId) {
    for (const r of google.rows) if (r.accountId === client.google.accountId) out.push(withStageSources(data, { ...r, platform: 'google' }));
  }
  return out;
}

function unassignedRows(data) {
  const meta = data.platforms.meta;
  if (!meta) return [];
  return meta.rows.filter((r) => !data.config.clients.some((c) => c.meta && c.meta.accountId === r.accountId
    && c.meta.match.some((m) => startsWith(r.campaign, m) || startsWith(r.ad, m))));
}

const FIELDS = ['spend', 'impressions', 'clicks', 'lpv', 'leads', 'alpha', 'beta', 'charlie', 'delta'];

function totals(rows) {
  const t = {};
  for (const k of FIELDS) t[k] = k === 'spend' ? r2(sum(rows, k)) : sum(rows, k);
  t.cpl = div(t.spend, t.leads);
  t.cpc = div(t.spend, t.clicks);
  t.ctr = pct(t.clicks, t.impressions);
  t.cost = {};
  for (const s of ['alpha', 'beta', 'charlie', 'delta']) t.cost[s] = div(t.spend, t[s]);
  return t;
}

function group(rows, keyFn, makeEntry) {
  const map = new Map();
  for (const r of rows) {
    const k = keyFn(r);
    if (!map.has(k)) map.set(k, { entry: makeEntry(r), rows: [] });
    map.get(k).rows.push(r);
  }
  return [...map.values()]
    .map(({ entry, rows: rs }) => ({ ...entry, ...totals(rs) }))
    .filter((e) => e.spend > 0 || e.alpha > 0)
    .sort((a, b) => b.spend - a.spend);
}

function buildReport(data, slug, days) {
  const client = findClient(data, slug);
  if (!client) throw new Error(`Unknown client: ${slug}`);
  if (!WINDOWS.includes(days)) throw new Error(`days must be one of ${WINDOWS.join(', ')}`);

  const rows = rowsFor(data, client);
  const used = [];
  if (data.platforms.meta && client.meta && client.meta.accountId) used.push('meta');
  if (data.platforms.google && client.google && client.google.accountId) used.push('google');
  if (!used.length) throw new Error(`No data source for ${slug}`);

  // Every platform must have data through the end date; comparison needs data before the start.
  const asOf = used.map((p) => data.platforms[p].range.to).sort()[0];
  const first = used.map((p) => data.platforms[p].range.from).sort().pop();

  const cur = { start: addDays(asOf, -(days - 1)), end: asOf };
  const prior = { start: addDays(cur.start, -days), end: addDays(cur.start, -1) };
  const inRange = (r, w) => r.date >= w.start && r.date <= w.end;
  const curRows = rows.filter((r) => inRange(r, cur));
  const priorRows = rows.filter((r) => inRange(r, prior));
  // Data for this client starts on its first row, which can be later than the account's first day.
  const clientFirst = rows.map((r) => r.date).sort()[0] || first;
  const dataStart = clientFirst > first ? clientFirst : first;
  const priorAvailable = prior.start >= dataStart;
  const coveredFrom = cur.start < dataStart ? dataStart : cur.start;

  const t = totals(curRows);
  const pt = priorAvailable ? totals(priorRows) : null;

  // A stage's tracking starts on the day it first records an event (or the date set in
  // data/clients.json under "stageStart"). Spend before that day cannot have produced the event,
  // so cost per stage only counts spend from that day on, and a prior period that begins
  // before it is not compared.
  const stages = data.config.stages.map((s, i) => {
    const allTime = sum(rows, s.key);
    const firstSeen = rows.filter((r) => r[s.key] > 0).map((r) => r.date).sort()[0] || null;
    // A stage that counts the Lead event has been recording since launch, so no start day is assumed.
    const start = (client.stageStart && client.stageStart[s.key]) || (s.source ? null : firstSeen);
    const since = start && start > dataStart && start > cur.start ? start : null;
    const spend = since ? r2(sum(curRows.filter((r) => r.date >= since), 'spend')) : t.spend;
    const comparable = Boolean(pt) && (!start || start <= prior.start);
    const prev = i === 0 ? null : data.config.stages[i - 1].key;
    return {
      ...s,
      count: t[s.key],
      cost: div(spend, t[s.key]),
      trackedSince: since,
      note: s.note || null,
      priorCount: comparable ? pt[s.key] : null,
      priorCost: comparable ? pt.cost[s.key] : null,
      comparable,
      rateFromPrevious: prev ? pct(t[s.key], t[prev]) : null,
      previousLabel: prev ? data.config.stages[i - 1].label : null,
      tracked: allTime > 0,
      firstSeen,
    };
  });

  // Days before the data starts are left out, so the charts do not show empty weeks.
  const byDay = datesBetween(coveredFrom, cur.end).map((date) => {
    const v = curRows.filter((r) => r.date === date);
    return {
      date, hasData: date >= dataStart,
      spend: r2(sum(v, 'spend')), leads: sum(v, 'leads'),
      alpha: sum(v, 'alpha'), beta: sum(v, 'beta'), charlie: sum(v, 'charlie'), delta: sum(v, 'delta'),
    };
  });

  const campaigns = group(curRows, (r) => `${r.platform}|${r.campaign}`, (r) => ({ platform: r.platform, campaign: r.campaign }));
  const ads = group(curRows.filter((r) => r.platform === 'meta'), (r) => r.adId, (r) => ({ ad: r.ad, adset: r.adset, campaign: r.campaign }));
  const platforms = used.map((p) => ({ platform: p, ...totals(curRows.filter((r) => r.platform === p)) }));

  const updatedAt = used.map((p) => data.platforms[p].updatedAt).sort().pop();
  return {
    client: { slug: client.slug, name: client.name },
    days, windows: WINDOWS,
    range: cur, prior, priorAvailable,
    coverage: { from: dataStart, to: asOf, shownFrom: coveredFrom, shownDays: datesBetween(coveredFrom, asOf).length, requestedDays: days },
    totals: t, priorTotals: pt,
    stages, byDay, campaigns, ads, platforms,
    sources: used,
    timeZone: used.map((p) => Object.values(data.platforms[p].accounts || {})[0]).find(Boolean)?.timeZone || null,
    updatedAt,
    notes: loadNotes(data.dir, slug),
  };
}

function loadNotes(dir, slug) {
  const p = path.join(dir, 'notes', `${slug}.json`);
  if (!fs.existsSync(p)) return { latest: null, archive: [] };
  const entries = (readJson(p).entries || []).slice().sort((a, b) => b.date.localeCompare(a.date));
  return { latest: entries[0] || null, archive: entries.slice(1) };
}

module.exports = { WINDOWS, loadData, findClient, findClientByKey, rowsFor, unassignedRows, buildReport, totals, addDays };
