'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('node:path');
const { loadReport } = require('../lib/report');

const r = loadReport(path.join(__dirname, '..', 'data'));

test('week totals match AdKit', () => {
  assert.equal(r.totals.spend, 343.52);
  assert.equal(r.totals.clicks, 46);
  assert.equal(r.totals.lpv, 16);
  assert.equal(r.totals.leads, 0);
  assert.equal(r.priorTotals.spend, 350.2);
  assert.equal(r.priorTotals.leads, 1);
});

test('ad rows add up to the daily rows for the week', () => {
  const adSpend = Math.round(r.ads.reduce((t, a) => t + a.spend, 0) * 100) / 100;
  assert.equal(adSpend, r.totals.spend);
  assert.equal(r.byDay.length, 7);
});

test('week-to-date through Dec 17 matches AdKit', () => {
  assert.equal(r.toDate.end, '2026-12-17');
  assert.equal(r.toDate.totals.spend, 243.95);
  assert.equal(r.toDate.totals.clicks, 32);
  assert.equal(r.toDate.totals.leads, 2);
});

test('last two weeks combine to the AdKit totals', () => {
  assert.equal(r.weeks.combined.spend, 937.67);
  assert.equal(r.weeks.combined.leads, 3);
  assert.equal(r.weeks.combined.start, '2026-11-30');
  assert.equal(r.weeks.combined.end, '2026-12-17');
});
