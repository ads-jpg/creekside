#!/usr/bin/env node
'use strict';

// Merges AdKit results (adkit_manage entity "results", breakdowns ["day"]) into data/.
//
//   node scripts/ingest-adkit.js --platform meta --account act_7299251770190072 \
//     --name "CS Mortgages" --tz America/Los_Angeles --updated 2026-12-17T18:00:00Z ads-90d.json
//
// The pull must be level "ads" (Meta) or "campaigns" (Google) with conversionEventKeys "all".
// Every day in the file's date range is replaced, since AdKit leaves out days with no spend.
const fs = require('node:fs');
const path = require('node:path');

const DATA_DIR = path.join(__dirname, '..', 'data');

// AdKit's normalized event key for each field. Custom pixel events arrive under their own
// name (for example "alpha" for offsite_conversion.fb_pixel_custom.alpha).
const EVENT_KEYS = { lpv: 'landing_page_view', leads: 'lead', alpha: 'alpha', beta: 'beta', charlie: 'charlie', delta: 'delta' };

function parseArgs(argv) {
  const args = { files: [] };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith('--')) args[argv[i].slice(2)] = argv[++i];
    else args.files.push(argv[i]);
  }
  return args;
}

const count = (row, key) => Number(row.conversionEvents && row.conversionEvents[key] && row.conversionEvents[key].count) || 0;

function normalize(row, platform, accountId, level) {
  const m = row.metrics || {};
  const parents = row.entity.parents || {};
  const campaign = level === 'campaigns' ? row.entity.name : (parents.campaign && parents.campaign.name) || '';
  const out = {
    accountId, date: row.breakdown.day,
    adId: String(row.entity.platformId),
    ad: level === 'ads' ? row.entity.name : null,
    adset: level === 'ads' ? (parents.adset && parents.adset.name) || null : null,
    campaign,
    spend: Math.round((Number(m.spend) || 0) * 100) / 100,
    impressions: Number(m.impressions) || 0,
    clicks: count(row, 'link_click') || Number(m.clicks) || 0,
  };
  for (const [field, key] of Object.entries(EVENT_KEYS)) out[field] = count(row, key);
  return out;
}

function ingest({ platform, accountId, name, tz, updated, files, level, dir = DATA_DIR }) {
  const file = path.join(dir, `${platform}-daily.json`);
  const existing = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : null;
  const data = existing || {
    source: platform === 'meta' ? 'AdKit (Meta Ads)' : 'AdKit (Google Ads)',
    accounts: {}, range: null, updatedAt: null, rows: [],
  };
  data.accounts[accountId] = { name: name || (data.accounts[accountId] && data.accounts[accountId].name) || accountId,
    timeZone: tz || (data.accounts[accountId] && data.accounts[accountId].timeZone) || null, currency: 'USD' };

  for (const f of files) {
    const res = JSON.parse(fs.readFileSync(f, 'utf8'));
    const lvl = level || res.report.level;
    const { from, to } = res.report.dateRange;
    if (!res.rows.every((r) => r.breakdown && r.breakdown.day)) throw new Error(`${f}: rows need breakdowns ["day"]`);
    data.rows = data.rows.filter((r) => !(r.accountId === accountId && r.date >= from && r.date <= to));
    for (const r of res.rows) data.rows.push(normalize(r, platform, accountId, lvl));
    data.range = {
      from: data.range ? [data.range.from, from].sort()[0] : from,
      to: data.range ? [data.range.to, to].sort().pop() : to,
    };
  }
  data.rows.sort((a, b) => a.date.localeCompare(b.date) || a.campaign.localeCompare(b.campaign) || String(a.ad).localeCompare(String(b.ad)));
  data.updatedAt = updated || new Date().toISOString();
  fs.writeFileSync(file, JSON.stringify(data, null, 1) + '\n');
  return data;
}

module.exports = { ingest, normalize, EVENT_KEYS };

if (require.main === module) {
  const a = parseArgs(process.argv.slice(2));
  if (!a.platform || !a.account || !a.files.length) {
    console.error('Usage: node scripts/ingest-adkit.js --platform meta|google --account <id> [--name <name>] [--tz <zone>] [--updated <ISO time>] <results.json>...');
    process.exit(1);
  }
  const d = ingest({ platform: a.platform, accountId: a.account, name: a.name, tz: a.tz, updated: a.updated, files: a.files });
  console.log(`${a.platform}: ${d.rows.length} rows, ${d.range.from} to ${d.range.to}, updated ${d.updatedAt}`);
}
