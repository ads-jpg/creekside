#!/usr/bin/env node
'use strict';

// Prints each client's totals for the 7, 30 and 90 day views, to compare with AdKit after an update.
const path = require('node:path');
const { loadData, buildReport, unassignedRows, WINDOWS } = require('../lib/report');

const data = loadData(path.join(__dirname, '..', 'data'));
for (const [p, d] of Object.entries(data.platforms)) {
  console.log(`${p}: ${d.rows.length} rows, ${d.range.from} to ${d.range.to}, updated ${d.updatedAt}`);
}

const orphan = unassignedRows(data);
if (orphan.length) {
  const names = [...new Set(orphan.map((r) => r.campaign))];
  console.log(`\nWARNING: ${orphan.length} Meta rows match no client (add a name to data/clients.json):\n  ${names.join('\n  ')}`);
}

for (const c of data.config.clients) {
  console.log(`\n${c.name}`);
  for (const n of WINDOWS) {
    const r = buildReport(data, c.slug, n);
    const t = r.totals;
    const stages = r.stages.map((s) => `${s.code} ${s.count}${s.tracked ? '' : ' (not tracking)'}`).join(', ');
    console.log(`  ${String(n).padStart(2)}d ${r.range.start} to ${r.range.end}: spend $${t.spend.toFixed(2)}, form leads ${t.leads}, ${stages}${r.priorAvailable ? '' : ' [no prior period]'}`);
  }
}
