'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { loadData, buildReport, findClient, WINDOWS } = require('./lib/report');

const DATA_DIR = path.join(__dirname, 'data');
const port = Number(process.env.PORT) || 3000;
const adminPassword = process.env.REPORT_PASSWORD || '';

// Each client can have its own password: REPORT_PASSWORD_DAN_BERTSCHE, REPORT_PASSWORD_STEVE_ELMER, ...
// The admin password (REPORT_PASSWORD) opens every client page and the client list.
const clientPassword = (slug) => process.env['REPORT_PASSWORD_' + slug.toUpperCase().replace(/[^A-Z0-9]/g, '_')] || '';

function matches(header, password) {
  if (!password) return false;
  if (!header.startsWith('Basic ')) return false;
  const pass = Buffer.from(header.slice(6), 'base64').toString().split(':').slice(1).join(':');
  const a = Buffer.from(pass), b = Buffer.from(password);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

function anyClientPassword(data) {
  return data.config.clients.some((c) => clientPassword(c.slug));
}

// A client page is open only when neither the admin password nor that client's password is set.
function canViewClient(req, data, slug) {
  const header = req.headers.authorization || '';
  const cp = clientPassword(slug);
  if (!adminPassword && !cp) return true;
  return matches(header, adminPassword) || matches(header, cp);
}

// The client list is open only when no password at all is set.
function canViewIndex(req, data) {
  if (!adminPassword) return !anyClientPassword(data);
  return matches(req.headers.authorization || '', adminPassword);
}

function send(res, status, body, type = 'application/json') {
  res.writeHead(status, { 'Content-Type': type, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
  res.end(type === 'application/json' ? JSON.stringify(body) : body);
}

function deny(res, realm) {
  res.writeHead(401, { 'WWW-Authenticate': `Basic realm="${realm}"`, 'Content-Type': 'text/plain' });
  res.end('Password required');
}

const dashboardHtml = fs.readFileSync(path.join(__dirname, 'public', 'index.html'));
const listHtml = fs.readFileSync(path.join(__dirname, 'public', 'clients.html'));

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  try {
    // Data files are read on every request, so a redeploy with new files is all an update needs.
    const data = loadData(DATA_DIR);

    if (url.pathname === '/healthz') {
      const ranges = Object.fromEntries(Object.entries(data.platforms).map(([p, d]) => [p, { range: d.range, updatedAt: d.updatedAt }]));
      return send(res, 200, { ok: true, clients: data.config.clients.length, sources: ranges });
    }

    if (url.pathname === '/') {
      if (!canViewIndex(req, data)) return deny(res, 'Reverse mortgage reports');
      return send(res, 200, listHtml, 'text/html; charset=utf-8');
    }

    if (url.pathname === '/api/clients') {
      if (!canViewIndex(req, data)) return deny(res, 'Reverse mortgage reports');
      return send(res, 200, { clients: data.config.clients.map((c) => ({ slug: c.slug, name: c.name })) });
    }

    const page = url.pathname.match(/^\/c\/([a-z0-9-]+)\/?$/);
    if (page) {
      const client = findClient(data, page[1]);
      if (!client) return send(res, 404, 'Not found', 'text/plain');
      if (!canViewClient(req, data, client.slug)) return deny(res, `${client.name} report`);
      return send(res, 200, dashboardHtml, 'text/html; charset=utf-8');
    }

    if (url.pathname === '/api/report') {
      const slug = url.searchParams.get('client') || '';
      const client = findClient(data, slug);
      if (!client) return send(res, 404, { error: 'Unknown client' });
      if (!canViewClient(req, data, client.slug)) return deny(res, `${client.name} report`);
      const days = Number(url.searchParams.get('days') || 7);
      if (!WINDOWS.includes(days)) return send(res, 400, { error: `days must be one of ${WINDOWS.join(', ')}` });
      return send(res, 200, buildReport(data, client.slug, days));
    }

    send(res, 404, { error: 'Not found' });
  } catch (err) {
    console.error(err);
    send(res, 500, { error: err.message });
  }
});

server.listen(port, () => console.log(`Reverse mortgage reports running on port ${port}`));
