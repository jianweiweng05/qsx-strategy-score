const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..', 'chrome-extension');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');

function extensionContext(fetch) {
  let listener;
  const context = vm.createContext({
    File, Blob, FormData, Uint8Array, AbortController, URL, URLSearchParams,
    atob, btoa, setTimeout, clearTimeout, fetch,
    chrome: { runtime: {
      id: 'test-extension',
      onMessage: { addListener: handler => { listener = handler; } },
      sendMessage: message => new Promise(resolve => listener(message, { id: 'test-extension' }, resolve)),
    } },
  });
  context.importScripts = name => vm.runInContext(read(name), context);
  vm.runInContext(read('api-client.js'), context);
  vm.runInContext(read('background.js'), context);
  return { api: context.QSXApi, listener: (...args) => listener(...args) };
}

function response(payload, status = 200) {
  return { ok: status === 200, status, json: async () => payload };
}

test('worker preflight and scoring receive identical binary files and the selected language', async () => {
  const calls = [];
  const payload = { report: { display: 79.6, meta: { core_version: '0.4.1' } } };
  const { api } = extensionContext(async (url, options) => {
    calls.push({ url, body: options.body });
    return response(url.endsWith('/preflight') ? { ready: true } : payload);
  });
  const bytes = Uint8Array.from([0, 255, 195, 169, 37, 13, 10]);
  const file = new File([bytes], '交易.xlsx', { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  const benchmark = new File(['date,close\n20240101,100\n'], 'prices.csv');
  const result = await api.scoreFile(file, benchmark, 'BTC', 'zh');
  assert.equal(result, payload);
  assert.deepEqual(calls.map(c => c.url), [
    'https://www.quantscopex.com/api/score/preflight', 'https://www.quantscopex.com/api/score',
  ]);
  for (const call of calls) {
    assert.equal(call.body.get('lang'), 'zh');
    assert.equal(call.body.get('file').name, '交易.xlsx');
    assert.deepEqual(new Uint8Array(await call.body.get('file').arrayBuffer()), bytes);
  }
  assert.equal(calls[1].body.get('asset_key'), 'BTC');
  assert.equal(await calls[1].body.get('benchmark_file').text(), await benchmark.text());
});

test('ambiguous return units stop at the shared preflight with a readable explanation', async () => {
  const calls = [];
  const { api } = extensionContext(async url => {
    calls.push(url);
    return response({ ready: false, issues: [{ code: 'ambiguous_return_units', severity: 'blocker' }] });
  });
  await assert.rejects(api.scoreFile(new File(['date,return\n20240101,1%\n20240102,0.01'], 'units.csv'), null, '', 'zh'), /收益单位混用/);
  assert.equal(calls.length, 1);
  assert.ok(calls[0].endsWith('/preflight'));
});

test('files above the public 8 MB limit never leave the client', async () => {
  let requests = 0;
  const { api } = extensionContext(async () => { requests++; return response({}); });
  const file = { size: 8 * 1024 * 1024 + 1, arrayBuffer() { assert.fail('oversized file was read'); } };
  await assert.rejects(api.scoreFile(file, null, '', 'en'), /exceeds 8 MB/);
  assert.equal(requests, 0);
});

test('HTML errors and unsupported scoring payloads produce an error instead of an empty result', async () => {
  const invalid = extensionContext(async () => ({ ok: false, status: 503, json: async () => { throw new SyntaxError(); } }));
  await assert.rejects(invalid.api.assets('en'), /unexpected response.*HTTP 503/);
  const missing = extensionContext(async url => response(url.endsWith('/preflight') ? { ready: true } : {}));
  await assert.rejects(missing.api.scoreFile(new File(['date,return'], 'account.csv'), null, '', 'en'), /unexpected response/);
});

test('messages cannot fetch arbitrary URLs or use another extension identity', () => {
  let requests = 0;
  const { listener } = extensionContext(async () => { requests++; return response({}); });
  assert.equal(listener({ type: 'qsx-api', action: 'fetch', url: 'https://example.com' }, { id: 'test-extension' }, () => {}), false);
  assert.equal(listener({ type: 'qsx-api', action: 'assets' }, { id: 'another-extension' }, () => {}), false);
  assert.equal(requests, 0);
});

test('next steps use engine guidance for every supported language', () => {
  const context = vm.createContext({ URL, URLSearchParams });
  vm.runInContext(read('smart-cta.js'), context);
  const getCTA = context.QSXSmartCTA.getSmartCTA;
  for (const lang of ['en', 'zh', 'ja', 'ko', 'es', 'pt-BR']) {
    const next = { route: 'collect_evidence', title: 'Localized engine title', body: 'Engine explanation',
      primary_action: { id: 'review_comparison_limits', label: 'Engine action' } };
    const cta = getCTA({ display: 79.6, meta: { random_p: null }, diagnostics: { core_metrics: { max_drawdown_pct: -64 } }, triage: { next_step: next } }, lang);
    assert.equal(cta.title, next.title);
    assert.equal(cta.body, next.body);
    assert.equal(cta.kind, 'evidence');
    assert.equal(cta.primaryUrl, null);
    assert.equal(cta.button, 'Engine action');
    const trade = getCTA({ display: null, meta: { descriptive_only: true }, triage: { next_step: next } }, lang);
    assert.equal(trade.primaryUrl, null);
    assert.ok(!trade.evidence.join(' ').includes('0.0/100'));
  }
  assert.equal(getCTA({ display: 99, meta: {} }).primaryUrl, null);
  const overlay = getCTA({ display: 88, meta: {}, triage: { next_step: {
    route: 'overlay', title: 'Check risk control', body: 'Engine evidence', primary_action: { id: 'test_overlay', label: 'Preview' },
  } } }, 'zh');
  assert.equal(new URL(overlay.primaryUrl).pathname, '/zh/tools');
  assert.equal(new URL(overlay.primaryUrl).hash, '#free-risk-check');
});
