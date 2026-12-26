const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { JSDOM } = require('jsdom');

const read = name => readFileSync(join(__dirname, '../../web/forest-planner', name), 'utf8');
const html = read('index.html');
const script = ['summer-week.js', 'insights.js', 'map.js', 'app.js'].map(read).join('\n');

test('Atlas font subsets use the installed Manrope ranges, including the Turkish dotless i', () => {
  const atlasCss = read('style.css');
  const packageCss = readFileSync(require.resolve('@fontsource-variable/manrope/wght.css'), 'utf8');
  const fontRange = (css, file) => {
    const face = css.match(/@font-face\s*\{[^}]*\}/g).find(rule => rule.includes(file));
    return face.match(/unicode-range:\s*([^;]+);/)[1].replace(/\s/g, '');
  };
  const subsets = [
    ['manrope.woff2', 'manrope-latin-wght-normal.woff2'],
    ['manrope-ext.woff2', 'manrope-latin-ext-wght-normal.woff2'],
  ];
  for (const [route, file] of subsets) {
    assert.equal(fontRange(atlasCss, route), fontRange(packageCss, file), route);
  }
});

function openAtlas(t, presentation, source = script, url = 'http://localhost/') {
  const { window } = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, url });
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
  if (presentation) window.atlasPresentation = presentation;
  window.eval(source);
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
test('NOAA regional dates and values follow the selected day', async t => {
  const { id, deliver, requests } = openAtlas(t);
  await deliver(1, { regional_fwi: {
    state: 'available', run_utc: '2026-12-12T00:00:00Z', created_utc: '2026-12-13T04:30:00Z',
    days: { [today]: 0.0003, [tomorrow]: 4.25 },
  } });
  assert.equal(id('regional-fwi').hidden, false);
  assert.equal(id('regional-fwi-value').textContent, '<0,01');
  assert.equal(id('regional-fwi-date').dateTime, today);
  assert.match(id('regional-fwi-run').textContent, /12 Ara 2026 03:00/);
  assert.match(id('regional-fwi-created').textContent, /13 Ara 2026 07:30/);
  assert.equal(id('example-danger').hidden, true);
  id('next-day').click();
  assert.equal(id('regional-fwi-value').textContent, '4,25');
  assert.equal(id('regional-fwi-date').dateTime, tomorrow);
  assert.equal(requests.length, 2);
  id('next-day').click();
  assert.equal(id('regional-fwi-value').textContent, '—');
  id('place').click();
  id('province-list').querySelector('[value="izmir"]').click();
  assert.equal(id('regional-fwi-run').textContent, '');
  assert.equal(id('regional-fwi-value').textContent, '—');
  id('demo-mode').click();
  assert.equal(id('regional-fwi').hidden, true);
});

test('switching weather measures keeps the day and never makes a new request', async t => {
  const { id, deliver, requests } = openAtlas(t);
  assert.match(requests[0].url, /^\/api\/weather\?/);
  assert.match(requests[1].url, /^\/api\/context\?/);
  id('compare').querySelector('[data-field="temperature_max_c"]').click();
  await deliver(0, weather);
  assert.equal(id('days').children.length, 7);
  const reading = n => id('days').children[n].querySelector('.day-temp').textContent;
  assert.equal(reading(0), '12 °C*');
  assert.equal(reading(2), '—');
  id('compare').querySelector('[data-field="precipitation_mm"]').click();
  assert.equal(reading(0), '—');
  assert.equal(reading(1), '<0,1 mm');
  id('next-day').click();
  await deliver(1, {});
  assert.equal(id('weather-precipitation').textContent, '<0,1 mm');
  assert.equal(id('days').children[1].getAttribute('aria-pressed'), 'true');
  id('compare').querySelector('[data-field="wind_max_kmh"]').click();
  assert.equal(reading(1), '42 km/sa');
  assert.equal(requests.length, 2);
});

test('a missing map script cannot block independent data requests', async t => {
  const { id, deliver, requests } = openAtlas(t, undefined, read('summer-week.js') + '\n' + read('app.js'));
  assert.equal(requests.length, 2);
  assert.match(id('map-status').textContent, /Konum menüsünden/);
  assert.equal(id('expand-map').hidden, true);
  await deliver(0, { weather: { state: 'available', ...weather.weather } });
  await deliver(1, {});
  assert.equal(id('weather-values').hidden, false);
  assert.equal(id('weather-temp').textContent, '3 – 12 °C');
  assert.equal(id('weather-precipitation').textContent, '—');
  id('days').children[2].click();
  assert.match(id('weather-status').textContent, /hava tahmini yok/);
  id('place').click();
  const izmir = [...id('province-list').querySelectorAll('button')].find(button => button.textContent.includes('İzmir'));
  izmir.click();
  assert.match(id('location-name').textContent, /İzmir/);
  assert.match(requests[2].url, /latitude=38\.047003/);
});

test('live calendar never requests EFFIS until selected or takes classes from context', async t => {
  const { id, deliver, requests } = openAtlas(t);
  await deliver(1, { days: [{ requested_day: today, state: 'source_verified', danger_class: 'low' }] });
  await deliver(0, null);
  assert.ok(requests.every(request => !request.url.includes('/fire-weather')));
  assert.equal(id('effis-toggle').getAttribute('aria-pressed'), 'true');
  assert.equal(id('load-fwi').disabled, false);
  assert.match(id('live-danger-note').textContent, /yangın hava endeksi/);
  assert.equal(id('example-danger').hidden, true);
  assert.ok([...id('days').children].every(day => day.querySelector('.day-status').hidden));
  assert.doesNotMatch(id('days').children[0].getAttribute('aria-label'), /tehlike sınıfı/);
  assert.equal(id('weather-status').textContent, 'Hava tahmini şu anda kullanılamıyor');
  assert.equal(id('weather-temp').textContent, '—');
  assert.equal(id('weather-refresh').disabled, false);
});

const pointRow = (day, value, time = '2026-12-13T20:58:00Z') => ({
  requested_day: day, source: { provider: 'EFFIS/GWIS ECMWF', provider_day: day,
    time_basis: 'UTC', lookup: 'time_unverified', dated_fwi: value, retrieved_at_utc: time },
});
const effis = { location: { longitude: 28.320089, latitude: 37.112028 },
  days: [pointRow(today, 0), pointRow(tomorrow, 0.002, '2026-12-13T20:57:00Z')] };

test('opt-in EFFIS values follow UTC dates with local access times, no classes or NOAA fallback', async t => {
  const { id, requests, deliver } = openAtlas(t);
  await deliver(0, weather);
  id('load-fwi').click();
  assert.match(requests[2].url, /^\/api\/fire-weather\?/);
  await deliver(2, effis);
  const reading = i => id('days').children[i].querySelector('.day-temp').textContent;
  assert.equal(reading(0), '0');
  assert.equal(reading(1), '<0,01');
  assert.match(id('live-danger-note').textContent, /Yayın saati doğrulanamadığı/);
  assert.match(id('period-summary').textContent, /13 Ara 2026 \(UTC\).*23:58 TSİ/);
  assert.equal(id('effis-source').hidden, false);
  assert.equal(id('effis-ruler').hidden, false);
  assert.equal(id('trend').querySelectorAll('line').length, 1);
  assert.equal(id('trend').querySelectorAll('.trend-markers .no-value').length, 5);
  assert.ok([...id('days').children].every(day => !day.dataset.level));
  id('next-day').click();
  assert.match(id('period-summary').textContent, /14 Ara 2026 \(UTC\).*23:57 TSİ/);
  id('next-day').click();
  assert.equal(reading(2), '—');
  assert.match(id('period-summary').textContent, /verisi yok/);
  assert.equal(requests.length, 3);
  id('compare').querySelector('[data-field="temperature_max_c"]').click();
  assert.equal(reading(0), '12 °C*');
  assert.equal(id('effis-source').hidden, true);
});

test('EFFIS rejects stale, conflicting and wrong-date observations', async t => {
  const { id, deliver } = openAtlas(t);
  id('effis-toggle').click();
  await deliver(2, { ...effis, days: [pointRow(today, 8), pointRow(today, 9),
    pointRow(tomorrow, 1, '2026-12-13T20:44:00Z'),
    { ...pointRow(today, 10), requested_day: '2026-12-15' },
    pointRow('2026-12-16', -1), pointRow('2026-12-17', 0, '2026-12-13T21:05:00Z')] });
  assert.ok([...id('days').children].every(day => day.lastElementChild.textContent === '—'));
  assert.match(id('compare-caption').textContent, /Veri yok/);
});

test('complete EFFIS week has no missing-data warning and rotates at Istanbul midnight', async t => {
  const { id, requests, deliver, midnight } = openAtlas(t);
  id('effis-toggle').click();
  const days = Array.from({ length: 7 }, (_, index) => pointRow('2026-12-' + (13 + index), 8));
  await deliver(2, { ...effis, days });
  assert.equal(id('compare-caption').textContent, '');
  assert.equal(id('detail-link').hidden, false);
  id('effis-help').click();
  assert.ok(id('method').open);
  midnight();
  assert.match(requests[5].url, /fire-weather.*start=2026-12-14/);
  assert.equal(id('days').children[0].lastElementChild.textContent, '—');
});

test('a late province response or a demo change cannot leak EFFIS values', async t => {
  const { id, requests, deliver } = openAtlas(t);
  id('effis-toggle').click();
  id('place').click();
  id('province-list').querySelector('[value="izmir"]').click();
  assert.equal(requests[2].signal.aborted, true);
  await deliver(2, effis);
  await deliver(5, effis);
  assert.equal(id('days').children[0].lastElementChild.textContent, '—');
  id('demo-mode').click();
  assert.equal(id('effis-toggle').hidden, true);
  assert.equal(id('effis-source').hidden, true);
  id('source-mode').click();
  assert.equal(id('effis-toggle').getAttribute('aria-pressed'), 'true');
  assert.equal(requests.filter(r => r.url.startsWith('/api/fire-weather')).length, 2);
});

test('pickers close on Escape, restore focus and link the date with the weekly strip', t => {
  const { window, id, requests } = openAtlas(t);
  const press = key => window.document.activeElement.dispatchEvent(
    new window.KeyboardEvent('keydown', { key, bubbles: true, cancelable: true }),
  );
  id('place').click();
  assert.equal(window.document.activeElement, id('place-query'));
  press('ArrowDown');
  assert.equal(window.document.activeElement, id('province-list').firstElementChild);
  press('Escape');
  assert.equal(id('place-panel').hidden, true);
  assert.equal(window.document.activeElement, id('place'));
  id('jump-to-day').click();
  assert.equal(id('date-options').children.length, 7);
  press('ArrowRight');
  assert.equal(window.document.activeElement, id('date-options').children[1]);
  window.document.activeElement.click();
  assert.equal(id('date-panel').hidden, true);
  assert.equal(window.document.activeElement, id('jump-to-day'));
  assert.equal(id('days').children[1].getAttribute('aria-pressed'), 'true');
  assert.match(id('date-label').textContent, /14 Aralık/);
  assert.equal(requests.length, 2);
});

test('switching pickers and clicking outside dismiss the previous panel', t => {
  const { window, id } = openAtlas(t);
  id('place').click();
  id('jump-to-day').click();
  assert.equal(id('place').getAttribute('aria-expanded'), 'false');
  assert.equal(id('date-panel').hidden, false);
  id('map').dispatchEvent(new window.Event('pointerdown', { bubbles: true }));
  assert.equal(id('date-panel').hidden, true);
  assert.equal(id('jump-to-day').getAttribute('aria-expanded'), 'false');
});

test('info panels open on mouse hover or button activation and close on Escape', t => {
  const { window, id } = openAtlas(t);
  const button = window.document.querySelector('[aria-controls="weather-info"]');
  const wrapper = button.closest('.info');
  const pointer = (type) => {
    const event = new window.Event(type);
    Object.defineProperty(event, 'pointerType', { value: 'mouse' });
    wrapper.dispatchEvent(event);
  };
  pointer('pointerenter');
  assert.equal(id('weather-info').hidden, false);
  pointer('pointerleave');
  assert.equal(id('weather-info').hidden, true);
  button.focus();
  button.click();
  pointer('pointerleave');
  assert.equal(button.getAttribute('aria-expanded'), 'true');
  button.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  assert.equal(id('weather-info').hidden, true);
  assert.equal(button.getAttribute('aria-expanded'), 'false');
  assert.equal(window.document.activeElement, button);
});

test('late responses for another province never replace the new selection', async t => {
  const { id, requests, deliver } = openAtlas(t);
  await deliver(0, weather);
  id('next-day').click();
  const selectedDay = id('days').children[1];
  id('place').click();
  id('province-list').querySelector('[value="izmir"]').click();
  assert.equal(requests[1].signal.aborted, true);
  assert.equal(id('weather').hidden, false);
  assert.equal(id('weather-temp').textContent, '—');
  assert.equal(id('compare').hidden, false);
  assert.equal(id('landscape').hidden, false);
  assert.equal(id('days').children[1], selectedDay);
  assert.equal(selectedDay.getAttribute('aria-pressed'), 'true');
  await deliver(2, weather);
  await deliver(3, null);
  await deliver(1, { coverage: 'outside_supported_area' });
  assert.equal(id('location-name').textContent, 'İzmir');
  assert.equal(id('weather-values').hidden, false);
  assert.equal(id('example-danger').hidden, true);
  assert.equal(id('weather-precipitation').textContent, '<0,1 mm');
});

test('historical June calendar reads the fixed four-site archive and clears on return to live', async t => {
  const { id, requests, deliver } = openAtlas(t);
  id('show-summer').click();
  await deliver(0, weather);
  await deliver(1, {});
  assert.equal(requests.length, 3);
  assert.match(requests[2].url, /^\/api\/archive-context.*start=2022-06-09/);
  assert.equal(id('weather').hidden, true);
  assert.equal(id('example-danger').hidden, false);
  assert.match(id('calendar-range').textContent, /2022/);
  assert.equal(id('days').children[0].dataset.level, 'high');
  assert.equal(id('days').children[0].lastElementChild.textContent, '34,18');
  id('days').children[2].click();
  assert.equal(id('day-condition').textContent, 'Çok yüksek');
  id('days').children[3].click();
  assert.equal(id('day-condition').textContent, 'Düşük');
  id('days').children[4].click();
  assert.equal(id('day-condition').textContent, 'Orta');
  id('source-mode').click();
  assert.ok([...id('days').children].every(b => b.dataset.level === undefined));
  await deliver(3, { coverage: 'outside_supported_area' });
  await deliver(4, { coverage: 'outside_supported_area' });
  assert.equal(id('weather').hidden, false);
  assert.equal(id('weather-temp').textContent, '—');
  assert.equal(id('weather-refresh').disabled, true);
  assert.equal(id('weather-status').textContent, 'Çalışma alanı dışında');
  assert.match(id('map-status').textContent, /çalışma alanının dışında/);
});

test('empty live model card opens archived examples without requesting an external forecast', async t => {
  const { id, requests, deliver } = openAtlas(t);
  await deliver(1, { monthly_points: [] });
  assert.equal(id('monthly-example').hidden, true);
  assert.equal(id('model-archive').hidden, false);
  id('model-archive').click();
  assert.match(requests[2].url, /^\/api\/archive-context\?/);
  assert.equal(id('model-archive').hidden, true);
  assert.equal(id('days').children[0].dataset.level, 'high');
});

test('live colors require the verified EFFIS point and source time evidence', async t => {
  const { id, deliver } = openAtlas(t);
  const verified = (day, band) => ({
    ...pointRow(day, 30), state: 'source_verified', danger_class: band, unavailable_reasons: [],
    source: {
      ...pointRow(day, 30).source,
      provider_day_matches_requested_local_day_verified: true,
      run_initialization_utc: '2026-12-13T00:00:00Z',
      publication_utc: '2026-12-13T06:00:00Z',
    },
  });
  const unverified = verified(tomorrow, 'low');
  delete unverified.source.publication_utc;
  assert.equal(id('example-danger').hidden, true);
  id('effis-toggle').click();
  await deliver(2, { ...effis, days: [verified(today, 'high'), unverified] });
  assert.equal(id('days').children[0].dataset.level, 'high');
  assert.equal(id('day-condition').textContent, 'Yüksek');
  assert.equal(id('days').children[1].dataset.level, undefined);
  id('next-day').click();
  assert.equal(id('example-danger').hidden, true);
});

test('at Istanbul midnight the selected future day becomes today', async t => {
  const { id, requests, midnight } = openAtlas(t);
  id('next-day').click();
  midnight();
  assert.match(requests[2].url, /start=2026-12-14/);
  assert.equal(id('days').children[0].getAttribute('aria-pressed'), 'true');
  assert.match(id('selected-date').textContent, /Bugün/);
});

test('monthly picks move every query to the support cell and clear stale numbers', async t => {
  const { id, requests, deliver } = openAtlas(t);
  const point = { name: 'İzmir', longitude: 27.283672, latitude: 38.047003, active: false };
  const outside = { monthly_points: [point], monthly_context: { state: 'not_admitted' } };
  await deliver(1, outside);
  assert.equal(id('monthly-prediction').textContent, '—');
  assert.equal(id('map-examples').hidden, false);
  id('monthly-points').children[0].click();
  for (const req of requests.slice(2, 4)) {
    assert.match(req.url, /longitude=27.283672&latitude=38.047003/);
  }
  await deliver(3, {
    monthly_points: [{ ...point, active: true }],
    monthly_context: {
      state: 'single_cell_experimental_example', past_ndmi: 0.25, experimental_ndmi: 0.23654,
      reference_utc: '2026-12-01T00:00:00Z', target_start_utc: '2026-12-02T00:00:00Z',
      generated_utc: '2026-12-10T11:12:00Z', last_image_utc: '2026-11-07T08:00:00Z',
      target_end_utc: '2027-01-01T00:00:00Z', reference_age_days: 12,
    },
  });
  assert.equal(id('monthly-prediction').textContent, '0,2365');
  assert.match(id('weather-status').textContent, /alınıyor/);
  await deliver(2, null);
  assert.equal(id('monthly-prediction').textContent, '0,2365');
  assert.match(id('monthly-period').textContent, /31 Ara 2026/);
  assert.equal(id('monthly-points').children[0].getAttribute('aria-pressed'), 'true');
  id('next-day').click();
  assert.equal(id('monthly-prediction').textContent, '0,2365');
  id('demo-mode').click();
  assert.equal(id('monthly-nav').hidden, true);
  assert.equal(id('map-examples').hidden, true);
  assert.equal(id('monthly-prediction').textContent, '—');
  id('source-mode').click();
  await deliver(6, outside);
  assert.equal(id('monthly-prediction').textContent, '—');
});

test('retrying weather keeps the local layers in view', async t => {
  const { id, requests, deliver } = openAtlas(t);
  await deliver(1, {
    landscape: {
      state: 'mapped', mapped_area_km2: 25, landcover_year: 2017,
      landcover: { forest_pct: 50, shrub_pct: 20, agriculture_pct: 10, urban_pct: 0 },
    },
  });
  assert.equal(id('landscape').hidden, false);
  await deliver(0, weather);
  assert.equal(id('weather-refresh').disabled, false);
  id('weather-refresh').click();
  assert.equal(requests.length, 3);
  assert.match(requests[2].url, /^\/api\/weather\?/);
  assert.equal(requests[1].signal.aborted, false);
  await deliver(2, weather);
  assert.equal(id('weather-values').hidden, false);
  assert.equal(id('landscape').hidden, false);
  assert.equal(id('landscape-forest').textContent, '%70');
});

test('offline presentation offers the historical calendar, dated local records and local search', async t => {
  const point = { name: 'İzmir', longitude: 27.283672, latitude: 38.047003 };
  const mugla = { name: 'Muğla', longitude: 28.320089, latitude: 37.112028 };
  const { id, window, requests, midnight } = openAtlas(t, {
    snapshotDate: '2026-12-13',
    places: { izmir: point, mugla },
    cells: [{
      point,
      monthly: {
        state: 'single_cell_experimental_example', past_ndmi: 0.25, experimental_ndmi: 0.23654,
        reference_utc: '2026-12-01T00:00:00Z', target_start_utc: '2026-12-02T00:00:00Z',
        generated_utc: '2026-12-10T11:12:00Z', last_image_utc: '2026-11-07T08:00:00Z',
        target_end_utc: '2027-01-01T00:00:00Z',
      },
    }],
    directory: [{ ...point, name: 'Çeşme', ascii_name: 'Cesme', province: 'İzmir' }],
  });
  assert.match(id('demo-note').textContent, /Çevrimdışı.*yaz haftası/);
  assert.match(id('demo-note').textContent, /9–15 Haziran 2022/);
  assert.equal(id('selected-date').textContent, '9 Haz');
  assert.equal(id('date-options').querySelector('[aria-current="date"]'), null);
  midnight();
  assert.match(id('date-label').textContent, /9 Haziran/);
  assert.doesNotMatch(id('days').textContent, /Bugün|Yarın/);
  assert.equal(id('map-examples').hidden, false);
  assert.equal(id('weather').hidden, true);
  assert.equal(id('days').children[0].dataset.level, 'high');
  assert.equal(id('weather-source').hidden, true);
  assert.equal(id('monthly-prediction').textContent, '—');
  id('monthly-points').children[0].click();
  assert.equal(id('monthly-prediction').textContent, '0,2365');
  assert.match(id('monthly-image').textContent, /Referans 1 Ara 2026/);
  id('place').click();
  id('place-query').value = 'Cesme';
  id('place-query').dispatchEvent(new window.Event('input'));
  await new Promise(resolve => setImmediate(resolve));
  assert.match(id('place-matches').textContent, /Çeşme/);
  id('place-matches').querySelector('button').click();
  assert.equal(id('place-name').textContent, 'Çeşme');
  id('place').click();
  id('province-list').querySelector('[value="mugla"]').click();
  assert.equal(id('monthly-prediction').textContent, '—');
  assert.equal(requests.length, 0);
});

test('weekly series leaves gaps, switches units and marks the selected date', async t => {
  const { id, deliver } = openAtlas(t);
  id('compare').querySelector('[data-field="temperature_max_c"]').click();
  const days = { [today]:row, '2026-12-15':row, '2026-12-16':row };
  await deliver(0, {weather:{days}});
  assert.equal(id('trend').querySelectorAll('line').length, 1);
  assert.doesNotMatch(id('trend').innerHTML, /NaN/);
  id('compare').querySelector('[data-field="wind_max_kmh"]').click();
  id('days').children[2].click();
  assert.match(id('trend').textContent, /km\/sa/);
  assert.equal(id('trend').querySelector('.trend-axis .current').textContent, '15');
  assert.equal(id('effis-ruler').hidden, true);
});

test('SHAP and monthly band use the issued cell only, including sparse history', t => {
  const { id, window } = openAtlas(t);
  const { explanations } = JSON.parse(read('data/insights.json'));
  const cells = JSON.parse(read('data/monthly.json'));
  for (const [key, explanation] of Object.entries(explanations)) {
    const [point, data] = cells[key];
    window.atlasInsights.explain({...data, explanation});
    assert.equal(id('shap-bars').children.length, 4);
    assert.doesNotMatch(id('shap-bars').innerHTML, /undefined|NaN/);
    assert.equal(!!id('range-chart').querySelector('.median'), point.name !== 'Mersin');
    if (point.name === 'Mersin') assert.match(id('range-summary').textContent, /yeterli/);
  }
  window.atlasInsights.explain(null);
  assert.equal(id('explanation').hidden, true);
});

test('offline grid respects holes, islands and shared boundaries', t => {
  const { window } = openAtlas(t);
  const box = (x,y,w) => [[x,y],[x+w,y],[x+w,y+w],[x,y+w],[x,y]];
  const grid = {
    a:[{type:'Polygon',coordinates:[box(0,0,5),box(1,1,2)]},{grid:'a'}],
    b:[{type:'MultiPolygon',coordinates:[[box(5,0,3)],[box(10,10,2)]]},{grid:'b'}],
  };
  const lookup = (x,y) => window.atlasInsights.lookup(grid,{longitude:x,latitude:y});
  assert.equal(lookup(4,2).grid, 'a');
  assert.equal(lookup(2,2).state, 'outside_supported_area');
  assert.equal(lookup(5,2).state, 'multiple_support_cells');
  assert.equal(lookup(11,11).grid, 'b');
});

test('share fragments restore day, generate SVG locally and ignore invalid coordinates', t => {
  const base = 'https://example.org/atlas/';
  const url = base + '#lat=38.047003&lon=27.283672&day=' + tomorrow;
  const { window, id, requests } = openAtlas(t, null, script, url);
  assert.equal(id('selected-date').textContent, '14 Ara');
  assert.ok(requests.every(r => r.url.includes('latitude=38.047003')));
  window.qrcode = require('qrcode-generator');
  id('sharing').showModal = () => {};
  id('share').click();
  assert.equal(id('share-url').value, url);
  assert.ok(id('qr').querySelector('svg path'));
  assert.equal(requests.length, 2);
  assert.equal(window.atlasInsights.parseLink('#lat=37&lat=38&lon=27&day=' + today, [today]), undefined);
  assert.equal(window.atlasInsights.parseLink('#lat=NaN&lon=27&day=' + today, [today]), undefined);
  assert.equal(window.atlasInsights.parseLink('#lat=37&lon=27&day=' + tomorrow, [today]).index, -1);
});

test('local QR checks only the public calendar and keeps a local fallback', async t => {
  const { window, id, deliver, requests } = openAtlas(t);
  window.qrcode = require('qrcode-generator');
  Object.defineProperty(window, 'isSecureContext', { value:true });
  id('sharing').showModal = () => { id('sharing').open = true; };
  id('share').click();
  const initial = id('qr').innerHTML;
  assert.ok(initial.includes('<svg'));
  assert.equal(requests[2].url, 'https://enesgocek.github.io/wildfire-risk-prediction/atlas-v2.json');
  await deliver(2, {first:today, last:tomorrow});
  assert.notEqual(id('qr').innerHTML, initial);
  assert.match(id('share-info').textContent, /örnek takvimli/);
  assert.match(id('share-url').value, /^http:\/\/localhost\/#lat=/);
  id('share').click();
  await deliver(3, null);
  assert.equal(id('qr').innerHTML, initial);
});
