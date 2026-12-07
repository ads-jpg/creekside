'use strict';

const test = require('node:test');
const assert = require('node:assert');
const path = require('node:path');
const { loadReport, buildReport } = require('../lib/report');

const report = loadReport(path.join(__dirname, '..', 'data'));

test('totals match what AdKit reported for Nov 20 – Dec 6', () => {
  const t = report.totals;
  assert.strictEqual(t.spend, 1008.49);
  assert.strictEqual(t.purchases, 19);
  assert.strictEqual(t.revenue, 4128.83);
  assert.strictEqual(t.roas, 4.09);
  assert.strictEqual(t.cpa, 53.08);
  assert.strictEqual(t.aov, 217.31);
});

test('ad rows and daily rows add up to the same totals', () => {
  const sum = (rows, k) => Math.round(rows.reduce((a, r) => a + r[k], 0) * 100) / 100;
  assert.strictEqual(sum(report.byDay, 'spend'), report.totals.spend);
  assert.strictEqual(sum(report.byDay, 'purchases'), report.totals.purchases);
  assert.strictEqual(sum(report.byDay, 'revenue'), report.totals.revenue);
});

test('phases split purchases into before, BFCM and after', () => {
  const byName = Object.fromEntries(report.phases.map((p) => [p.phase, p]));
  assert.strictEqual(byName.Before.purchases, 0);
  assert.strictEqual(byName.BFCM.purchases, 18);
  assert.strictEqual(byName.After.purchases, 1);
  assert.strictEqual(byName.Before.spend + byName.BFCM.spend + byName.After.spend, report.totals.spend);
});

test('ads with no spend are left out and the rest are sorted by purchases', () => {
  assert.ok(report.ads.every((a) => a.spend > 0));
  assert.strictEqual(report.ads[0].ad_id, '120255846840180166');
  assert.strictEqual(report.ads[0].purchases, 11);
});

test('no spend gives no ratios instead of dividing by zero', () => {
  const r = buildReport({ ads: [], days: [] });
  assert.strictEqual(r.totals.roas, null);
  assert.strictEqual(r.totals.cpa, null);
});
