'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { loadData, buildReport, unassignedRows, addDays } = require('../lib/report');
const { ingest } = require('../scripts/ingest-adkit');

const real = loadData(path.join(__dirname, '..', 'data'));

// ---- Saved AdKit data (CS Mortgages, Meta, pulled Dec 19 2026) ----

test('every saved Meta row belongs to a client, and the clients add up to AdKit', () => {
  assert.equal(unassignedRows(real).length, 0);
  const total = ['dan-bertsche', 'steve-elmer'].reduce((t, s) => t + buildReport(real, s, 90).totals.spend, 0);
  assert.equal(Math.round(total * 100) / 100, 8803.79);
});

test('7 day totals match AdKit', () => {
  const dan = buildReport(real, 'dan-bertsche', 7);
  assert.deepEqual(dan.range, { start: '2026-12-11', end: '2026-12-17' });
  assert.equal(dan.totals.spend, 973.56);
  assert.equal(dan.totals.alpha, 14); // Alpha counts the Lead event for now
  assert.equal(dan.stages[0].priorCount, 11);
  assert.equal(dan.priorTotals.spend, 1117.6);
  const steve = buildReport(real, 'steve-elmer', 7);
  assert.equal(steve.totals.spend, 1113.31);
  assert.equal(steve.totals.alpha, 13);
  assert.equal(steve.stages[0].priorCount, 14);
});

test('30 and 90 day totals match AdKit, and 90 days stops where the data starts', () => {
  assert.equal(buildReport(real, 'dan-bertsche', 30).totals.spend, 4286.42);
  const d90 = buildReport(real, 'dan-bertsche', 90);
  assert.equal(d90.totals.spend, 6128.61);
  assert.equal(d90.totals.alpha, 82);
  assert.equal(d90.coverage.shownFrom, '2026-10-27');
  assert.equal(d90.byDay[0].date, '2026-10-27');
  assert.equal(buildReport(real, 'steve-elmer', 90).totals.spend, 2675.18);
});

test('Alpha counts the Meta Lead event for now, and the raw Alpha event is kept', () => {
  const dan = buildReport(real, 'dan-bertsche', 90);
  assert.equal(dan.stages[0].count, 82);
  assert.equal(dan.stages[0].cost, 74.74); // all spend, because Lead has recorded since launch
  assert.equal(dan.stages[0].trackedSince, null);
  assert.equal(dan.stages[0].note, 'Counting the Meta Lead event for now');
  const raw = real.platforms.meta.rows.filter((r) => r.campaign.startsWith('Dan Bertsche')).reduce((t, r) => t + r.alpha, 0);
  assert.equal(raw, 21); // the custom Alpha event, not used until it is tracking everywhere
});

test('Beta, Charlie and Delta are not tracking yet', () => {
  for (const s of buildReport(real, 'dan-bertsche', 30).stages.slice(1)) {
    assert.equal(s.tracked, false);
    assert.equal(s.count, 0);
  }
});

test('the day rows add up to the totals', () => {
  for (const n of [7, 30, 90]) {
    const r = buildReport(real, 'steve-elmer', n);
    const spend = Math.round(r.byDay.reduce((t, d) => t + d.spend, 0) * 100) / 100;
    assert.equal(spend, r.totals.spend);
    const adSpend = Math.round(r.ads.reduce((t, a) => t + a.spend, 0) * 100) / 100;
    assert.equal(adSpend, r.totals.spend);
  }
});

test('notes load for each client', () => {
  assert.ok(buildReport(real, 'dan-bertsche', 7).notes.latest.sections.length >= 3);
  assert.ok(buildReport(real, 'steve-elmer', 7).notes.latest.sections.length >= 3);
});

test('bad input is rejected', () => {
  assert.throws(() => buildReport(real, 'dan-bertsche', 14), /days must be/);
  assert.throws(() => buildReport(real, 'nobody', 7), /Unknown client/);
});

// ---- Logic on made-up data ----

function fixture({ google = false } = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'rm-'));
  fs.mkdirSync(path.join(dir, 'notes'));
  const clients = [
    { slug: 'a', name: 'Ann Lee', meta: { accountId: 'act_1', match: ['Ann Lee'] }, google: { accountId: google ? '123-456-7890' : null } },
    { slug: 'b', name: 'Bo Kim', meta: { accountId: 'act_1', match: ['Bo Kim'] }, google: { accountId: null }, stageStart: { alpha: '2026-01-01' } },
  ];
  const stages = [
    { key: 'alpha', code: 'Alpha', label: 'Qualified leads' }, { key: 'beta', code: 'Beta', label: 'Pricing qualified leads' },
    { key: 'charlie', code: 'Charlie', label: 'Application submitted' }, { key: 'delta', code: 'Delta', label: 'Funded' },
  ];
  fs.writeFileSync(path.join(dir, 'clients.json'), JSON.stringify({ stages, clients }));
  const row = (date, campaign, extra) => ({ accountId: 'act_1', date, adId: campaign, ad: campaign, adset: 'x', campaign, spend: 10, impressions: 100, clicks: 5, lpv: 3, leads: 1, alpha: 0, beta: 0, charlie: 0, delta: 0, ...extra });
  const rows = [];
  for (let i = 0; i < 20; i++) {
    const date = addDays('2026-03-01', i);
    rows.push(row(date, 'Ann Lee | Leads', { alpha: i >= 5 ? 1 : 0, beta: i >= 10 ? 1 : 0 }));
    rows.push(row(date, 'Bo Kim | Leads', { alpha: 1 }));
  }
  fs.writeFileSync(path.join(dir, 'meta-daily.json'), JSON.stringify({ accounts: { act_1: { timeZone: 'America/Chicago' } }, range: { from: '2026-03-01', to: '2026-03-20' }, updatedAt: '2026-03-21T00:00:00Z', rows }));
  if (google) {
    const g = [];
    for (let i = 0; i < 20; i++) g.push({ accountId: '123-456-7890', date: addDays('2026-03-01', i), adId: 'g1', ad: null, adset: null, campaign: 'Search | Reverse', spend: 20, impressions: 50, clicks: 4, lpv: 0, leads: 2, alpha: 1, beta: 0, charlie: 0, delta: 0 });
    fs.writeFileSync(path.join(dir, 'google-daily.json'), JSON.stringify({ accounts: { '123-456-7890': { timeZone: 'America/Chicago' } }, range: { from: '2026-03-01', to: '2026-03-20' }, updatedAt: '2026-03-21T00:00:00Z', rows: g }));
  }
  return loadData(dir);
}

test('rows are matched to clients by campaign name prefix', () => {
  const d = fixture();
  assert.equal(buildReport(d, 'a', 7).totals.spend, 70);
  assert.equal(buildReport(d, 'b', 7).totals.spend, 70);
});

test('a prior period is compared only when it is fully covered', () => {
  const d = fixture();
  assert.equal(buildReport(d, 'a', 7).priorAvailable, true);
  assert.equal(buildReport(d, 'a', 30).priorAvailable, false);
  assert.equal(buildReport(d, 'a', 30).priorTotals, null);
});

test('a stage that began mid-period is not compared and is priced from its first day', () => {
  const d = fixture();
  const a = buildReport(d, 'a', 7); // Mar 14-20, prior Mar 7-13; Ann's alpha began Mar 6
  assert.equal(a.stages[0].comparable, true);
  const beta = a.stages[1]; // began Mar 11, after the prior period started
  assert.equal(beta.comparable, false);
  assert.equal(beta.count, 7);
  assert.equal(beta.cost, 10); // 70 spend / 7
  const thirty = buildReport(d, 'a', 30);
  assert.equal(thirty.stages[0].trackedSince, '2026-03-06');
  assert.equal(thirty.stages[0].cost, 10); // 15 days x $10 / 15 alphas
});

test('a stage can count another field, without assuming a start day', () => {
  const d = fixture();
  d.config.stages[0].source = 'leads';
  const r = buildReport(d, 'a', 30);
  assert.equal(r.stages[0].count, 20); // 1 lead a day for 20 days
  assert.equal(r.stages[0].trackedSince, null);
  assert.equal(r.stages[0].cost, 10);
});

test('stageStart in clients.json overrides the first event day', () => {
  const d = fixture();
  const b = buildReport(d, 'b', 30);
  assert.equal(b.stages[0].trackedSince, null); // starts before the data
});

test('Google rows are matched by account number and shown as a second platform', () => {
  const d = fixture({ google: true });
  const r = buildReport(d, 'a', 7);
  assert.equal(r.sources.join(), 'meta,google');
  assert.equal(r.totals.spend, 70 + 140);
  assert.equal(r.platforms.find((p) => p.platform === 'google').spend, 140);
  assert.equal(buildReport(d, 'b', 7).totals.spend, 70); // Bo has no Google account
});

// ---- Ingest ----

test('ingest turns AdKit rows into daily rows and replaces the days it covers', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'rm-ingest-'));
  const file = path.join(dir, 'in.json');
  const ev = (key, count) => ({ platformKey: key, count });
  const adkit = (spend, alpha) => ({
    report: { level: 'ads', dateRange: { from: '2026-03-01', to: '2026-03-02' } },
    rows: [{
      entity: { type: 'ad', platformId: '9', name: 'Ann Lee | Ad', parents: { campaign: { name: 'Ann Lee | Leads' }, adset: { name: 'Set' } } },
      breakdown: { day: '2026-03-01' }, metrics: { spend, impressions: 10, clicks: 2 },
      conversionEvents: { lead: ev('lead', 3), alpha: ev('conversions:offsite_conversion.fb_pixel_custom.alpha', alpha), landing_page_view: ev('landing_page_view', 1), link_click: ev('link_click', 2) },
    }],
  });
  fs.writeFileSync(file, JSON.stringify(adkit(5.5, 1)));
  let d = ingest({ platform: 'meta', accountId: 'act_1', name: 'CS Mortgages', tz: 'America/Los_Angeles', updated: '2026-03-03T00:00:00Z', files: [file], dir });
  assert.equal(d.rows.length, 1);
  assert.deepEqual([d.rows[0].spend, d.rows[0].alpha, d.rows[0].leads, d.rows[0].lpv, d.rows[0].clicks, d.rows[0].beta], [5.5, 1, 3, 1, 2, 0]);
  fs.writeFileSync(file, JSON.stringify(adkit(7, 2)));
  d = ingest({ platform: 'meta', accountId: 'act_1', files: [file], dir });
  assert.equal(d.rows.length, 1); // replaced, not duplicated
  assert.equal(d.rows[0].spend, 7);
  assert.deepEqual(d.range, { from: '2026-03-01', to: '2026-03-02' });
});
