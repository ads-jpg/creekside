'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { loadReport } = require('./lib/report');

const DATA_DIR = path.join(__dirname, 'data');
const port = Number(process.env.PORT) || 3000;
const password = process.env.REPORT_PASSWORD || '';

function authorized(req) {
  if (!password) return true;
  const header = req.headers.authorization || '';
  if (!header.startsWith('Basic ')) return false;
  const pass = Buffer.from(header.slice(6), 'base64').toString().split(':').slice(1).join(':');
  const a = Buffer.from(pass), b = Buffer.from(password);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

function send(res, status, body, type = 'application/json') {
  res.writeHead(status, { 'Content-Type': type, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
  res.end(type === 'application/json' ? JSON.stringify(body) : body);
}

const indexHtml = fs.readFileSync(path.join(__dirname, 'public', 'index.html'));

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');

  if (url.pathname === '/healthz') {
    try {
      const { range, updatedAt } = loadReport(DATA_DIR);
      return send(res, 200, { ok: true, range, updatedAt });
    } catch (err) {
      return send(res, 500, { ok: false, error: err.message });
    }
  }

  if (!authorized(req)) {
    res.writeHead(401, { 'WWW-Authenticate': 'Basic realm="Retirement Income Solutions report"' });
    return res.end('Password required');
  }

  try {
    if (url.pathname === '/' || url.pathname === '/index.html') return send(res, 200, indexHtml, 'text/html; charset=utf-8');
    // Read on every request, so new data files show after a redeploy without other changes.
    if (url.pathname === '/api/report') return send(res, 200, loadReport(DATA_DIR));
    send(res, 404, { error: 'Not found' });
  } catch (err) {
    console.error(err);
    send(res, 500, { error: err.message });
  }
});

server.listen(port, () => console.log(`Retirement Income Solutions report running on port ${port}`));
