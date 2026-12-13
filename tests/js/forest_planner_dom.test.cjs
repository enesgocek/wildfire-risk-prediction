const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { JSDOM } = require('jsdom');

const read = name => readFileSync(join(__dirname, '../../web/forest-planner', name), 'utf8');
const html = read('index.html');
const script = read('app.js');

function openAtlas(t) {
  const { window } = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true });
  t.after(() => window.close());
  const requests = [];
  let clock = Date.parse('2026-12-13T20:59:00Z');
  window.Date = class extends Date {
    constructor(...args) { super(...(args.length ? args : [clock])); }
    static now() { return clock; }
  };
  // Deliberately deliver cancelled requests to test stale-response protection.
  window.fetch = (url, { signal }) => new Promise(resolve => {
    requests.push({ url, signal, resolve });
  });
  window.eval(script);
  const id = key => window.document.getElementById(key);
  const deliver = async (index, result) => {
    requests[index].resolve({ ok: !!result, json: async () => result });
    await new Promise(resolve => setImmediate(resolve));
  };
  const midnight = () => {
    clock += 60000;
    window.document.dispatchEvent(new window.Event('visibilitychange'));
  };
  return { window, id, deliver, requests, midnight };
}

const today = '2026-12-13';
const tomorrow = '2026-12-14';
const row = {
  temperature_min_c: 3, temperature_max_c: 12, wind_max_kmh: 42, humidity_min_pct: 35,
  hours: 24, precipitation_mm: 0.02,
};
const weather = {
  weather: {
    run_utc: '2026-12-13T06:00:00Z',
    days: {
      [today]: { ...row, hours: 15, first_hour: '09:00', last_hour: '23:00', precipitation_mm: null },
      [tomorrow]: row,
    },
  },
};
const fire = {
  days: [{
    requested_day: today, state: 'freshness_unknown', label: 'Güncellik doğrulanmadı',
    danger_class: null, source: { lookup: 'time_unverified', retrieved_at_utc: '2026-12-13T10:00:00Z' },
  }],
};

test('weather first, switching measures keeps the day and never makes a new request', async t => {
  const { id, deliver, requests } = openAtlas(t);
  assert.match(requests[0].url, /^\/api\/plan\?/);
  assert.match(requests[1].url, /^\/api\/fire-weather\?/);
  await deliver(0, weather);
  assert.equal(id('days').children.length, 7);
  const reading = n => id('days').children[n].querySelector('.day-temp').textContent;
  assert.equal(reading(0), '12 °C*');
  assert.equal(reading(2), '—');
  id('compare').querySelector('[data-field="precipitation_mm"]').click();
  assert.equal(reading(0), '—');
  assert.equal(reading(1), '<0,1 mm');
  id('next-day').click();
  await deliver(1, fire);
  assert.equal(id('weather-precipitation').textContent, '<0,1 mm');
  assert.equal(id('days').children[1].getAttribute('aria-pressed'), 'true');
  id('compare').querySelector('[data-field="wind_max_kmh"]').click();
  assert.equal(reading(1), '42 km/sa');
  assert.equal(requests.length, 2);
});

test('late weather failure preserves the grey fire response with its source time', async t => {
  const { id, deliver } = openAtlas(t);
  await deliver(1, fire);
  await deliver(0, null);
  assert.equal(id('effis-checked').hidden, false);
  assert.equal(id('condition').dataset.level, 'unknown');
  assert.equal(id('weather-values').hidden, true);
  assert.equal(id('weather-refresh').disabled, false);
  assert.match(id('day-message').textContent, /Gri/);
});

test('a stray class and label cannot override unverified source status', async t => {
  const { id, deliver } = openAtlas(t);
  await deliver(1, { days: [{ ...fire.days[0], danger_class: 'low', label: 'Düşük' }] });
  await deliver(0, null);
  assert.equal(id('days').children[0].dataset.level, 'unknown');
  assert.equal(id('condition').dataset.level, 'unknown');
  assert.equal(id('day-condition').textContent, 'Güncellik doğrulanmadı');
});

test('verified source bands use the correct labels in both views', async t => {
  const { id, deliver } = openAtlas(t);
  await deliver(1, { days: [{ requested_day: today, state: 'source_verified', danger_class: 'very_high' }] });
  await deliver(0, null);
  assert.equal(id('days').children[0].dataset.level, 'very_high');
  assert.equal(id('condition').dataset.level, 'very_high');
  assert.equal(id('day-condition').textContent, 'Çok yüksek');
});

test('late responses for another province never replace the new selection', async t => {
  const { window, id, requests, deliver } = openAtlas(t);
  id('place').value = 'izmir';
  id('place').dispatchEvent(new window.Event('change'));
  assert.ok(requests[0].signal.aborted && requests[1].signal.aborted);
  await deliver(2, weather);
  await deliver(3, null);
  await deliver(1, fire);
  await deliver(0, null);
  assert.equal(id('location-name').textContent, 'İzmir');
  assert.equal(id('weather-values').hidden, false);
  assert.equal(id('effis-checked').hidden, true);
  assert.equal(id('day-condition').textContent, 'Bağlantı kurulamadı');
});

test('demo isolates all six illustrative classes from live requests', async t => {
  const { id, requests, deliver } = openAtlas(t);
  id('demo-mode').click();
  await deliver(0, weather);
  await deliver(1, fire);
  assert.equal(requests.length, 2);
  assert.equal(id('weather').hidden, true);
  assert.equal(id('effis-map').hidden, true);
  assert.equal(new Set([...id('days').children].map(b => b.dataset.level)).size, 7);
  id('source-mode').click();
  assert.ok([...id('days').children].every(b => b.dataset.level === 'unknown'));
  await deliver(2, { coverage: 'outside_supported_area' });
  await deliver(3, { coverage: 'outside_supported_area', days: [] });
  assert.equal(id('weather').hidden, true);
  assert.equal(id('day-condition').textContent, 'Kapsam dışında');
});

test('at Istanbul midnight the selected future day becomes today', async t => {
  const { id, requests, midnight } = openAtlas(t);
  id('next-day').click();
  midnight();
  assert.match(requests[2].url, /start=2026-12-14/);
  assert.equal(id('days').children[0].getAttribute('aria-pressed'), 'true');
  assert.match(id('selected-date').textContent, /Bugün/);
});
