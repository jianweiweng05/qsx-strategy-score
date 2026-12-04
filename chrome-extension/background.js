// The extension owns network access, including requests launched from TradingView.
importScripts('api-client.js');

function decodeFile(value, lang) {
  if (!value || typeof value.data !== 'string' || typeof value.name !== 'string') {
    throw new Error(QSXApi.copy(lang).blocked);
  }
  const maxEncodedBytes = Math.ceil(QSXApi.MAX_BYTES / 3) * 4;
  if (value.data.length > maxEncodedBytes) throw new Error(QSXApi.copy(lang).tooLarge);
  const binary = atob(value.data);
  if (binary.length > QSXApi.MAX_BYTES) throw new Error(QSXApi.copy(lang).tooLarge);
  const bytes = Uint8Array.from(binary, character => character.charCodeAt(0));
  return new Blob([bytes], { type: value.type || 'application/octet-stream' });
}

async function requestJSON(path, lang, form) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 25000);
  try {
    const response = await fetch(QSXApi.API_BASE + path, {
      method: form ? 'POST' : 'GET', body: form,
      signal: controller.signal, credentials: 'omit',
    });
    const payload = await response.json().catch(() => null);
    if (!payload) throw new Error(`${QSXApi.copy(lang).invalidResponse} (HTTP ${response.status})`);
    if (!response.ok) throw new Error(payload.detail || `${QSXApi.copy(lang).unavailable} (HTTP ${response.status})`);
    return payload;
  } finally {
    clearTimeout(timer);
  }
}

async function scoreRequest(message) {
  const lang = message.lang || 'en';
  const file = decodeFile(message.file, lang);
  const benchmark = message.benchmark ? decodeFile(message.benchmark, lang) : null;
  const preflightForm = new FormData();
  preflightForm.append('file', file, message.file.name);
  preflightForm.append('lang', lang);
  const preflight = await requestJSON('/api/score/preflight', lang, preflightForm);
  if (!preflight.ready) {
    const blocker = preflight.issues?.find(issue => issue.severity === 'blocker');
    throw new Error(blocker?.code === 'ambiguous_return_units' ? QSXApi.copy(lang).mixedUnits
      : blocker?.guidance || blocker?.message || QSXApi.copy(lang).blocked);
  }
  const scoreForm = new FormData();
  scoreForm.append('file', file, message.file.name);
  scoreForm.append('lang', lang);
  if (message.asset) scoreForm.append('asset_key', String(message.asset));
  if (benchmark) scoreForm.append('benchmark_file', benchmark, message.benchmark.name);
  const payload = await requestJSON('/api/score', lang, scoreForm);
  if (!payload.report || !payload.report.meta?.core_version) {
    throw new Error(QSXApi.copy(lang).invalidResponse);
  }
  return payload;
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type !== 'qsx-api' || sender.id !== chrome.runtime.id) return false;
  if (message.action !== 'assets' && message.action !== 'score') return false;
  const action = message.action === 'assets'
    ? requestJSON('/api/score/assets', message.lang)
    : scoreRequest(message);
  action.then(payload => sendResponse({ ok: true, payload }), error => sendResponse({
    ok: false, error: error.name === 'AbortError' || error instanceof TypeError
      ? QSXApi.copy(message.lang).unavailable : error.message,
  }));
  return true;
});
