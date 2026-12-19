'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { loadData, findClientByKey } = require('../lib/report');

const data = loadData(path.join(__dirname, '..', 'data'));
const keys = data.config.clients.map((c) => c.key);
let nextPort = 3300 + Math.floor(Math.random() * 500);

async function withServer(env, fn) {
  const port = nextPort++;
  const child = spawn(process.execPath, ['server.js'], { cwd: path.join(__dirname, '..'), env: { ...process.env, PORT: String(port), REPORT_PASSWORD: '', ...env }, stdio: 'ignore' });
  const base = `http://127.0.0.1:${port}`;
  try {
    for (let i = 0; i < 50; i++) {
      try { if ((await fetch(base + '/healthz')).ok) break; } catch { await new Promise((r) => setTimeout(r, 100)); }
    }
    await fn(base);
  } finally { child.kill(); }
}
const basic = (pw) => ({ headers: { Authorization: 'Basic ' + Buffer.from('x:' + pw).toString('base64') } });

test('each client has a private link key with a random code', () => {
  assert.equal(new Set(keys).size, keys.length);
  for (const k of keys) assert.match(k, /^[a-z-]+-[a-z0-9]{6}$/);
  assert.equal(findClientByKey(data, keys[0]).slug, 'dan-bertsche');
  assert.equal(findClientByKey(data, 'dan-bertsche'), null); // the name alone does not open it
});

test('with no passwords: pages open by link key only, and the client list is hidden', async () => {
  await withServer({}, async (base) => {
    for (const k of keys) {
      const page = await fetch(`${base}/c/${k}`);
      assert.equal(page.status, 200);
      assert.equal(page.headers.get('x-robots-tag'), 'noindex, nofollow');
      assert.equal((await fetch(`${base}/api/report?client=${k}&days=30`)).status, 200);
    }
    assert.equal((await fetch(`${base}/c/dan-bertsche`)).status, 404);
    assert.equal((await fetch(`${base}/api/report?client=dan-bertsche&days=7`)).status, 404);
    assert.equal((await fetch(`${base}/`)).status, 404);
    assert.equal((await fetch(`${base}/api/clients`)).status, 404);
    assert.equal((await fetch(`${base}/api/report?client=${keys[0]}&days=14`)).status, 400);
    const health = await (await fetch(`${base}/healthz`)).json();
    assert.equal(health.ok, true);
    assert.ok(!JSON.stringify(health).includes('Bertsche'));
  });
});

test('with passwords set: the admin password opens everything, a client password only its own page', async () => {
  await withServer({ REPORT_PASSWORD: 'admin-pw', REPORT_PASSWORD_DAN_BERTSCHE: 'dan-pw' }, async (base) => {
    assert.equal((await fetch(`${base}/c/${keys[0]}`)).status, 401);
    assert.equal((await fetch(`${base}/c/${keys[0]}`, basic('dan-pw'))).status, 200);
    assert.equal((await fetch(`${base}/c/${keys[1]}`, basic('dan-pw'))).status, 401);
    assert.equal((await fetch(`${base}/c/${keys[1]}`, basic('admin-pw'))).status, 200);
    assert.equal((await fetch(`${base}/`)).status, 401);
    assert.equal((await fetch(`${base}/`, basic('dan-pw'))).status, 401);
    assert.equal((await fetch(`${base}/`, basic('admin-pw'))).status, 200);
    const list = await (await fetch(`${base}/api/clients`, basic('admin-pw'))).json();
    assert.deepEqual(list.clients.map((c) => c.key), keys);
  });
});
