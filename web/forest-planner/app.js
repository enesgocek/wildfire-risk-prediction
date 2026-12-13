const byId = (id) => document.getElementById(id);
const presentation = window.atlasPresentation;
const places = presentation?.places ?? {
  mugla: { name: 'Muğla', latitude: 37.1, longitude: 28.3 },
  izmir: { name: 'İzmir', latitude: 38.35, longitude: 27.1 },
  antalya: { name: 'Antalya', latitude: 37.05, longitude: 30.6 },
  mersin: { name: 'Mersin', latitude: 36.9, longitude: 34.5 },
};
const classes = {
  low: 'Düşük', moderate: 'Orta', high: 'Yüksek', very_high: 'Çok yüksek',
  extreme: 'Aşırı', very_extreme: 'Çok aşırı',
};
const sample = ['moderate', 'high', 'very_high', 'extreme', 'very_extreme', 'low', null];
const daysCount = 7;
const dayFormat = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'full', timeZone: 'UTC' });
const weekday = new Intl.DateTimeFormat('tr-TR', { weekday: 'short', timeZone: 'UTC' });
const shortDate = new Intl.DateTimeFormat('tr-TR', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const pickerMonth = new Intl.DateTimeFormat('tr-TR', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const coordinate = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const metric = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 1 });
const indexValue = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 4, maximumFractionDigits: 4 });
const monthlyDate = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeZone: 'UTC' });
const localRun = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Europe/Istanbul' });

function calendarDays() {
  const formatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit',
  });
  const parts = Object.fromEntries(formatter.formatToParts(new Date()).map(({type, value}) => [type, value]));
  const start = presentation
    ? Date.parse(presentation.snapshotDate + 'T00:00:00Z')
    : Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day));
  return Array.from({ length: daysCount }, (_, n) => new Date(start + n * 86400000).toISOString().slice(0, 10));
}

let dates = calendarDays();
let place = places.mugla;
let chosen = 0;
let mode = presentation ? 'demo' : 'source';
let plan;
const requests = new Map();
let map;
let activePin;
let cellOutline;
let monthlyPoints = [];
let lastRequestAt = 0;
let field = 'temperature_max_c';
const measures = {
  temperature_max_c: ['En yüksek sıcaklık', '°C'],
  humidity_min_pct: ['En düşük bağıl nem', '%'],
  wind_max_kmh: ['En yüksek saatlik rüzgâr', 'km/sa'],
  precipitation_mm: ['Toplam yağış', 'mm'],
};
const lookupNotes = {
  catalog_unavailable: 'EFFIS takvimine ulaşılamadı. Biraz sonra yenilemeyi deneyebilirsin.',
  not_listed: 'Seçilen gün EFFIS kaynağında henüz desteklenmiyor.',
  busy: 'Kaynak sorgusu meşgul. Biraz sonra yenilemeyi deneyebilirsin.',
  source_unavailable: 'Bu konum için EFFIS kaydı alınamadı. Bu durum düşük tehlike anlamına gelmez.',
};
const mapArea = [[34.3, 24.3], [41.4, 38.0]];

function formatMeasure(key, value) {
  if (!Number.isFinite(value)) return '—';
  const number = key === 'precipitation_mm' && value > 0 && value < 0.1 ? '<0,1' : metric.format(value);
  return key === 'humidity_min_pct' ? '%' + number : number + ' ' + measures[key][1];
}

function displayBand(day) {
  const approvedState = mode === 'demo' ? 'example' : 'source_verified';
  return day?.state === approvedState && Object.hasOwn(classes, day.danger_class) ? day.danger_class : null;
}

function showWeather() {
  const weather = plan?.weather;
  const daily = weather?.days?.[dates[chosen]];
  byId('weather').hidden = (mode === 'demo' && !presentation) || plan?.coverage === 'outside_supported_area';
  byId('weather-refresh').disabled = Boolean(plan?.weatherLoading);
  byId('weather-values').hidden = !daily;
  byId('weather-source').hidden = !daily || Boolean(presentation);
  if (!daily) {
    byId('weather-status').textContent = plan?.weatherLoading ? 'Hava tahmini alınıyor.' :
      weather?.state === 'busy' ? 'Hava servisi meşgul. Biraz sonra yeniden deneyebilirsin.' :
      'Bu gün için saatlik hava tahmini alınamadı.';
    return;
  }
  byId('weather-temp').textContent = `${metric.format(daily.temperature_min_c)} – ${metric.format(daily.temperature_max_c)} °C`;
  byId('weather-humidity').textContent = `%${metric.format(daily.humidity_min_pct)}`;
  byId('weather-wind').textContent = `${metric.format(daily.wind_max_kmh)} km/sa`;
  byId('weather-precipitation').textContent = daily.precipitation_mm == null ?
    'Veri yok' : formatMeasure('precipitation_mm', daily.precipitation_mm);
  const hoursLabel = daily.hours === 24 ? '24 saat' : `${daily.first_hour}–${daily.last_hour} arası`;
  byId('weather-status').textContent = presentation ? '24 saat · Temsili hava değerleri' :
    `${hoursLabel} · Model başlangıcı ${localRun.format(new Date(weather.run_utc))}`;
}

function showMonthlyPoints(example, entry) {
  const nav = byId('monthly-nav');
  const group = byId('monthly-points');
  nav.hidden = (mode !== 'source' && !presentation) || !monthlyPoints.length;
  byId('map-examples').hidden = nav.hidden;
  byId('monthly-jump').hidden = !example;
  if (cellOutline) {
    cellOutline.remove();
    cellOutline = undefined;
  }
  if (map && example && entry.geometry) {
    cellOutline = window.L.geoJSON(entry.geometry, {
      interactive: false, color: '#153f63', weight: 2, fillOpacity: 0.16,
    }).addTo(map).bringToBack();
  }
  updatePinSize();
  if (nav.hidden) return;
  const buttons = monthlyPoints.map((point, i) => {
    const button = group.children[i] ?? document.createElement('button');
    button.type = 'button';
    button.textContent = point.name;
    button.setAttribute('aria-label', point.name + ' örnek alanına git');
    button.setAttribute('aria-pressed', String(example && point.active));
    button.onclick = () => {
      pick({ ...point, name: point.name + ' · Örnek alan' }, 'custom', false);
      map?.setView([point.latitude, point.longitude], 10, { animate: false });
    };
    return button;
  });
  if (group.children.length !== buttons.length) group.replaceChildren(...buttons);
}

function showMonthly() {
  const entry = plan?.monthly_context;
  const example = (mode === 'source' || presentation) && entry?.state === 'single_cell_experimental_example';
  showMonthlyPoints(example, entry);
  byId('vegetation').hidden = (mode === 'demo' && !presentation) || plan?.coverage === 'outside_supported_area';
  byId('monthly-example').hidden = !example;
  byId('vegetation-message').textContent = entry?.state === 'not_admitted' && monthlyPoints.length ?
    'Bu noktada kayıtlı tahmin yok. Aşağıdaki örnek alanlardan birini seçebilirsin.' :
    entry?.message ?? (plan?.contextLoading ? 'Uydu kaydı kontrol ediliyor.' : 'Bu konum için aylık tahmin gösterilemiyor.');
  if (!example) {
    for (const id of ['monthly-observed', 'monthly-prediction', 'monthly-period', 'monthly-image']) byId(id).textContent = '';
    return;
  }
  const stamp = (value) => monthlyDate.format(new Date(value));
  byId('monthly-observed').textContent = indexValue.format(entry.past_ndmi);
  byId('monthly-prediction').textContent = indexValue.format(entry.experimental_ndmi);
  const lastDay = Date.parse(entry.target_end_utc) - 1;
  byId('monthly-period').textContent = `Tahmin dönemi ${stamp(entry.target_start_utc)} – ${stamp(lastDay)} (UTC). Hesaplama ${stamp(entry.generated_utc)}.`;
  const age = presentation ? '' : ` (${entry.reference_age_days} gün önce)`;
  byId('monthly-image').textContent = `Referans ${stamp(entry.reference_utc)}${age} · Son görüntü ${stamp(entry.last_image_utc)}`;
}

function showDate() {
  const stamp = new Date(dates[chosen] + 'T00:00:00Z');
  byId('date-label').textContent = dayFormat.format(stamp);
  byId('selected-date').textContent = chosen === 0 && !presentation
    ? `Bugün, ${shortDate.format(stamp)}` : shortDate.format(stamp);
  renderDateOptions();
  byId('previous-day').disabled = chosen === 0;
  byId('next-day').disabled = chosen === dates.length - 1;
  const day = plan?.days?.find((row) => row.requested_day === dates[chosen]);
  const state = plan?.coverage === 'outside_supported_area' ? 'outside' : day?.state ?? plan?.state ?? 'unavailable';
  const label = { loading: 'Veri kontrol ediliyor', outside: 'Kapsam dışında', error: 'Bağlantı kurulamadı',
    unavailable: mode === 'demo' ? 'Veri yok' : 'Sınıf yok', freshness_unknown: 'Güncellik doğrulanmadı' };
  const note = {
    loading: 'Seçtiğin nokta ve gün kontrol ediliyor.',
    outside: 'Bu nokta çalışma alanının dışında. Haritadan veya listeden başka bir konum seç.',
    error: 'EFFIS sorgusu tamamlanamadı. EFFIS’i yenile düğmesiyle tekrar deneyebilirsin.',
    freshness_unknown: 'EFFIS kaydı alındı. Tahminin üretim saati ve Türkiye’de hangi günü kapsadığı doğrulanamadı. Gri, düşük tehlike anlamına gelmez.',
    unavailable: mode === 'demo' ? 'Örnek senaryoda bu gün veri eksikliğini gösterir.' :
      'Bu konum ve gün için doğrulanmış EFFIS tehlike sınıfı yok.',
    source_verified: 'Sınıf, seçtiğin günün bölgesel hava koşullarını açıklar.',
    example: 'Bu sınıf, arayüzü göstermek için hazırlanmış örnek bir değerdir.',
  };
  const band = displayBand(day);
  byId('condition').dataset.level = band ?? 'unknown';
  byId('example-guide').hidden = mode !== 'demo' || Boolean(presentation);
  for (const item of byId('example-scale').children) {
    item.setAttribute('aria-current', String(item.dataset.level === (band ?? 'unknown')));
  }
  byId('condition-title').textContent = mode === 'demo' ? 'Yangın tehlikesi · Temsili' : 'Hava kaynaklı yangın tehlikesi';
  byId('day-condition').textContent = band ? classes[band] : label[state] ?? label.unavailable;
  byId('day-message').textContent = lookupNotes[day?.source?.lookup] ?? note[state] ?? note.unavailable;
  byId('effis-refresh').hidden = mode !== 'source' || state === 'outside';
  byId('effis-refresh').disabled = state === 'loading';
  byId('effis-map').hidden = mode !== 'source' || state === 'loading' || state === 'outside';
  const received = day?.source?.retrieved_at_utc;
  byId('effis-checked').hidden = mode !== 'source' || !received || state !== 'freshness_unknown';
  if (received) byId('effis-checked').textContent = `EFFIS kaydına erişim ${localRun.format(new Date(received))}`;
  showWeather();
  byId('days').querySelectorAll('button').forEach((button, n) => {
    const selected = n === chosen;
    button.setAttribute('aria-pressed', String(selected));
    button.tabIndex = selected ? 0 : -1;
  });
}

function selectDay(index, focus = false) {
  chosen = Math.max(0, Math.min(index, dates.length - 1));
  showDate();
  const current = byId('days').children[chosen];
  if (focus) current?.focus();
  if (current && byId('days').scrollWidth > byId('days').clientWidth) {
    const strip = byId('days');
    strip.scrollLeft = current.offsetLeft - (strip.clientWidth - current.offsetWidth) / 2;
  }
}

function showLandscape() {
  const profile = plan?.landscape;
  const available = profile?.state === 'mapped';
  const atBoundary = profile?.state === 'multiple_support_cells';
  byId('landscape').hidden = (mode !== 'source' && !presentation) || !(available || atBoundary);
  byId('landscape-values').hidden = !available;
  byId('landscape-source').hidden = !available;
  if (!available) {
    byId('landscape-area').textContent = 'Nokta iki çalışma hücresinin sınırında. Arazi özeti için haritada yanındaki alanı seç.';
    return;
  }
  const area = profile.mapped_area_km2 < 0.1 ? '<0,1' : metric.format(profile.mapped_area_km2);
  byId('landscape-area').textContent = `5 km’lik hücrede haritalanan ${area} km² alan · Örtü yılı ${profile.landcover_year}`;
  const { forest_pct, shrub_pct, agriculture_pct, urban_pct } = profile.landcover;
  byId('landscape-forest').textContent = `%${metric.format(forest_pct + shrub_pct)}`;
  byId('landscape-agriculture').textContent = `%${metric.format(agriculture_pct)}`;
  byId('landscape-urban').textContent = `%${metric.format(urban_pct)}`;
  byId('landscape-elevation').textContent = profile.terrain ?
    `${metric.format(profile.terrain.elevation_m)} m` : 'Kapsam yetersiz';
  byId('landscape-slope').textContent = profile.terrain ?
    `${metric.format(profile.terrain.slope_deg)}°` : 'Kapsam yetersiz';
}

function render() {
  byId('calendar-title').textContent = mode === 'demo' ? '7 günlük örnek takvim' : '7 günlük yangın tehlikesi';
  const [first, last] = [dates[0], dates.at(-1)].map((day) => shortDate.format(new Date(day + 'T00:00:00Z')));
  byId('calendar-range').textContent = `${first} – ${last}`;
  byId('location-name').textContent = place.name;
  byId('place-name').textContent = place.name;
  byId('coordinate').textContent = `${coordinate.format(place.latitude)}° K · ${coordinate.format(place.longitude)}° D`;
  const mapStatus = byId('map-status');
  const outside = plan?.coverage === 'outside_supported_area';
  mapStatus.hidden = mode !== 'source' || !outside;
  mapStatus.textContent = outside ? 'Bu nokta çalışma alanının dışında. Başka bir nokta veya il seç.' : '';
  const weatherDays = Object.keys(plan?.weather?.days ?? {}).length;
  byId('compare').hidden = (mode !== 'source' && !presentation) || !weatherDays;
  const [measure] = measures[field];
  const partial = Object.values(plan?.weather?.days ?? {}).some(row => row.hours < 24);
  byId('compare-caption').textContent = measure +
    (partial && field !== 'precipitation_mm' ? ' · * Kısmi gün' : '') +
    (dates.some(day => !Number.isFinite(plan?.weather?.days?.[day]?.[field])) ? ' · — Veri yok' : '');
  const records = plan?.days?.filter(row => row.state === 'freshness_unknown').length ?? 0;
  byId('period-summary').textContent = mode === 'demo' ? 'Altı tehlike sınıfı ve bir boş gün örneği.' :
    plan?.coverage === 'outside_supported_area' ? 'Bu nokta desteklenen çalışma alanında yer almıyor.' :
    plan?.state === 'loading' ? 'EFFIS takvimi kontrol ediliyor.' :
    plan?.state === 'error' ? 'Yangın tehlikesi kaynağına ulaşılamadı.' :
    records && !plan.period_summary?.verified_days ?
      `${records} günlük EFFIS kaydı alındı. Tehlike sınıfları henüz doğrulanmadı.` :
    weatherDays && !plan?.period_summary?.verified_days ?
      `${weatherDays} gün için hava tahmini hazır. EFFIS tehlike sınıfı belirsiz.` :
      plan?.period_summary?.message ?? 'Günü seçerek veri durumunu gör.';
  const buttons = dates.map((day, n) => {
    const stamp = new Date(day + 'T00:00:00Z');
    const entry = plan?.days?.find((row) => row.requested_day === day);
    const weatherToday = plan?.weather?.days?.[day];
    const band = displayBand(entry);
    const status = band ? classes[band] :
      entry?.state === 'freshness_unknown' ? 'Belirsiz' : plan?.state === 'loading' ? 'Sorgu…' :
        mode === 'source' && plan?.days?.length ? 'Sınıf yok' : 'Veri yok';
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'day-button';
    button.dataset.level = band ?? 'unknown';
    button.setAttribute('aria-label', `${mode === 'demo' ? 'Örnek, ' : ''}${dayFormat.format(stamp)}, ${status}`);
    const dayName = weekday.format(stamp);
    const relativeDayName = ['Bugün', 'Yarın'][n];
    for (const [tag, value, cls] of [
      ['span', presentation ? dayName : relativeDayName ?? dayName, 'day-weekday'],
      ['strong', stamp.getUTCDate(), 'day-number'], ['span', status, 'day-status'],
    ]) {
      const element = document.createElement(tag);
      element.textContent = value;
      element.className = cls;
      button.append(element);
    }
    if (weatherDays) {
      const reading = document.createElement('span');
      const value = weatherToday?.[field];
      const valid = Number.isFinite(value);
      const limited = valid && weatherToday.hours < 24 && field !== 'precipitation_mm';
      const formatted = formatMeasure(field, value);
      reading.className = 'day-temp';
      reading.textContent = formatted + (limited ? '*' : '');
      reading.setAttribute('aria-hidden', 'true');
      const info = valid ? formatted + (limited ? ', kısmi gün' : '') : 'veri yok';
      const prefix = presentation ? 'Temsili gün, ' : '';
      button.setAttribute('aria-label', `${prefix}${dayFormat.format(stamp)}, tehlike sınıfı ${status}, ${measure} ${info}`);
      button.append(reading);
    }
    button.addEventListener('click', () => selectDay(n));
    return button;
  });
  const focusedIndex = [...byId('days').children].indexOf(document.activeElement);
  byId('days').replaceChildren(...buttons);
  if (focusedIndex >= 0) buttons[focusedIndex]?.focus({ preventScroll: true });
  showDate();
  showLandscape();
  showMonthly();
}

async function loadLayer(layer) {
  const current = new AbortController();
  requests.set(layer, current);
  const params = new URLSearchParams({
    longitude: place.longitude, latitude: place.latitude, start: dates[0], days: daysCount,
  });
  const timeout = setTimeout(() => current.abort(), 18000);
  try {
    const response = await fetch('/api/' + layer + '?' + params, { signal: current.signal, cache: 'no-store' });
    if (!response.ok) throw new Error('calendar');
    const result = await response.json();
    if (requests.get(layer) !== current) return;
    if (result.coverage) plan.coverage = result.coverage;
    if (layer === 'fire-weather') {
      plan.state = 'received';
      plan.days = result.days;
      plan.period_summary = result.period_summary;
    } else if (layer === 'weather') {
      plan.weather = result.weather;
    } else {
      plan.landscape = result.landscape;
      plan.monthly_context = result.monthly_context;
      monthlyPoints = result.monthly_points ?? [];
    }
  } catch {
    if (requests.get(layer) !== current) return;
    if (layer === 'fire-weather') plan.state = 'error';
    if (layer === 'context') monthlyPoints = [];
  } finally {
    clearTimeout(timeout);
    if (requests.get(layer) === current) {
      requests.delete(layer);
      if (layer === 'context') plan.contextLoading = false;
      if (layer === 'weather') plan.weatherLoading = false;
      render();
    }
  }
}

function retryLayer(layer) {
  if (mode !== 'source' || requests.has(layer)) return;
  if (calendarDays()[0] !== dates[0]) {
    refresh();
    return;
  }
  if (layer === 'fire-weather') {
    plan.state = 'loading';
    plan.days = [];
    plan.period_summary = undefined;
  } else {
    plan.weatherLoading = true;
    plan.weather = undefined;
  }
  render();
  loadLayer(layer);
}

function showPresentationContext() {
  const matches = (point) => point.latitude === place.latitude && point.longitude === place.longitude;
  const record = presentation.cells.find(({ point }) => matches(point));
  plan.landscape = record?.landscape;
  plan.monthly_context = record?.monthly ?? { state: 'not_admitted' };
  monthlyPoints = presentation.cells.map(({ point }) => ({ ...point, active: matches(point) }));
  // Deliberately fixed values for demonstrating the comparison controls.
  const exampleWeather = [
    [10, 19, 58, 12, 2.4], [12, 22, 48, 18, 0], [14, 24, 36, 24, 0],
    [16, 26, 28, 31, 0], [17, 29, 22, 34, 0], [11, 17, 72, 10, 5.2],
    [10, 16, 67, 15, 1.1],
  ];
  plan.weather = { days: Object.fromEntries(dates.map((day, index) => {
    const [min, max, humidity, wind, rain] = exampleWeather[index];
    return [day, { temperature_min_c: min, temperature_max_c: max, humidity_min_pct: humidity,
      wind_max_kmh: wind, precipitation_mm: rain, hours: 24 }];
  })) };
}

function refresh() {
  const previousDate = dates[chosen];
  dates = calendarDays();
  chosen = Math.max(0, dates.indexOf(previousDate));
  for (const request of requests.values()) request.abort();
  requests.clear();
  if (mode === 'demo') {
    plan = { days: dates.map((day, index) => ({
      requested_day: day, danger_class: sample[index],
      state: sample[index] ? 'example' : 'unavailable',
    })) };
    if (presentation) showPresentationContext();
    render();
    return;
  }
  lastRequestAt = Date.now();
  plan = { state: 'loading', weatherLoading: true, contextLoading: true };
  render();
  for (const layer of ['weather', 'fire-weather', 'context']) loadLayer(layer);
}

function pick(next, key, recenter) {
  place = next;
  closePicker();
  for (const button of byId('province-list').children) {
    button.setAttribute('aria-pressed', String(button.value === key));
  }
  for (const [city, marker] of cityPins) {
    marker.getElement()?.classList.toggle('selected', city === key);
    marker.setZIndexOffset(city === key ? 200 : 0);
  }
  if (activePin) {
    const latlng = [place.latitude, place.longitude];
    activePin.setLatLng(latlng);
    if (recenter) map.setView(latlng, key === 'custom' ? 12 : 10, { animate: false });
  }
  refresh();
}

const search = byId('place-query');
const searchPanel = byId('place-results');
const matches = byId('place-matches');
const normalizePlace = (value) => value.trim().toLocaleLowerCase('tr-TR')
  .normalize('NFD').replace(/\p{M}/gu, '').replace(/ı/g, 'i');
let placeList;
let queryRevision = 0;

function closePlaceSearch() {
  queryRevision++;
  searchPanel.hidden = true;
  byId('province-list').hidden = false;
  matches.replaceChildren();
}

function placeDirectory() {
  placeList ??= (presentation ? Promise.resolve(presentation.directory) : fetch('/places.json').then(async (response) => {
    if (!response.ok) throw new Error('places');
    return (await response.json()).places;
  })).then(rows => rows.map((point) => ({
    ...point, normalized: normalizePlace(point.name), ascii: normalizePlace(point.ascii_name),
  }))).catch(() => { placeList = undefined; return null; });
  return placeList;
}

async function findPlaces(focusResult = false) {
  const revision = ++queryRevision;
  const query = normalizePlace(search.value);
  if (query.length < 2) {
    closePlaceSearch();
    return;
  }
  searchPanel.hidden = false;
  byId('province-list').hidden = true;
  matches.replaceChildren();
  byId('place-status').textContent = 'Yerler aranıyor…';
  try {
    const list = await placeDirectory();
    if (revision !== queryRevision) return;
    if (!list) throw new Error('places');
    const score = (point) => Math.min(...[point.normalized, point.ascii].map((name) =>
      name === query ? 0 : name.startsWith(query) ? 1 : name.includes(query) ? 2 : 3));
    const results = list.map((point) => [score(point), point]).filter(([rank]) => rank < 3)
      .sort(([a], [b]) => a - b).slice(0, 6);
    byId('place-status').textContent = results.length ? `${results.length} yer gösteriliyor.` : 'Eşleşen yer bulunamadı.';
    for (const [, point] of results) {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = `${point.name} · ${point.province}`;
      button.addEventListener('click', () => {
        search.value = '';
        closePicker(true);
        pick(point, 'custom', true);
      });
      item.append(button);
      matches.append(item);
    }
    if (focusResult) matches.querySelector('button')?.focus();
  } catch {
    if (revision === queryRevision) byId('place-status').textContent = 'Yer listesi yüklenemedi.';
  }
}

const cityPins = new Map();

function districtLabels(L, group, directory) {
  group.clearLayers();
  const zoom = map.getZoom();
  const size = map.getSize();
  const occupied = [];
  for (const marker of cityPins.values()) {
    const { x, y } = map.latLngToContainerPoint(marker.getLatLng());
    occupied.push(L.bounds([x - 48, y - 52], [x + 48, y + 10]));
  }
  const gap = zoom < 6.5 ? 17 : zoom < 7.5 ? 8 : 3;
  for (const point of directory) {
    const context = point.kind === 'context';
    if (point.kind === 'PPLA' || (zoom < 7.5 && point.priority > 1)) continue;
    const position = [point.latitude, point.longitude];
    const { x, y } = map.latLngToContainerPoint(position);
    const width = Math.max(48, point.name.length * 8 + 8);
    const half = width / 2;
    if (x < half || x > size.x - half || y < 86 || y > size.y - 72) continue;
    if (size.x > 622 && x > size.x - 70 - half && y < 255) continue;
    const bounds = L.bounds([x - half - gap, y - 30 - gap], [x + half + gap, y + 4 + gap]);
    if (occupied.some(box => box.intersects(bounds))) continue;
    occupied.push(bounds);
    const name = document.createElement('span');
    name.textContent = point.name;
    const marker = L.marker(position, {
      icon: L.divIcon({
        className: context ? 'district-pin context-pin' : 'district-pin',
        html: name, iconSize: [width, 36], iconAnchor: [half, 28],
      }),
      title: context ? point.name : point.name + ' · ' + point.province,
      interactive: !context, keyboard: !context, bubblingMouseEvents: false,
    }).addTo(group);
    if (!context) marker.on('click', () => pick(point, 'custom', true));
  }
}

function addMapDetail(L, sea) {
  const local = L.layerGroup([sea, ...cityPins.values()]).addTo(map);
  const labels = L.layerGroup().addTo(local);
  let directory = [];
  let neighbors = [];
  let streets;
  let automatic = true;
  const status = byId('layer-status');
  const roadLayers = [];
  const streetZoom = 9;
  const localLimit = 10;

  function switchLayer(detailed) {
    byId('local-credit').hidden = detailed;
    byId('street-credit').hidden = !detailed;
    byId('map-legend').hidden = detailed;
    byId('regional-map').setAttribute('aria-pressed', String(!detailed));
    byId('street-map').setAttribute('aria-pressed', String(detailed));
    if (detailed) {
      local.remove();
      streets.addTo(map);
    } else {
      streets?.remove();
      local.addTo(map);
    }
  }

  function update() {
    const zoom = map.getZoom();
    if (streets && automatic) switchLayer(zoom >= streetZoom);
    if (!map.hasLayer(local)) return;
    for (const { edge, line, weight } of roadLayers) {
      const width = weight * Math.max(.65, Math.min(2, 2 ** ((zoom - 7) / 3)));
      edge.setStyle({ weight: width + 1.3 });
      line.setStyle({ weight: width });
    }
    districtLabels(L, labels, [...directory, ...neighbors]);
  }

  if (!presentation) {
    streets = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      pane: 'streetTiles', bounds: mapArea, noWrap: true, updateWhenIdle: true,
      maxZoom: 17, keepBuffer: 1,
    });
    byId('map-switch').hidden = false;
    streets.on('tileerror', () => {
      if (!map.hasLayer(streets)) return;
      automatic = false;
      switchLayer(false);
      map.setMaxZoom(localLimit);
      status.hidden = false;
      status.textContent = 'Sokak haritası yüklenemedi. Atlas açık. Sokak düğmesiyle yeniden deneyebilirsin.';
      update();
    });
    byId('regional-map').addEventListener('click', () => {
      automatic = false;
      status.hidden = true;
      switchLayer(false);
      map.setMaxZoom(localLimit);
      update();
    });
    byId('street-map').addEventListener('click', () => {
      automatic = true;
      status.hidden = true;
      map.setMaxZoom(17);
      if (map.getZoom() < streetZoom) map.setView(activePin.getLatLng(), 10, { animate: false });
      update();
    });
    byId('reset-map').addEventListener('click', () => {
      automatic = true;
      map.setMaxZoom(17);
      status.hidden = true;
      update();
    });
  } else {
    byId('street-help').hidden = true;
  }
  const roads = presentation ? Promise.resolve(presentation.roads) : fetch('/atlas-roads.json').then(response => {
    if (!response.ok) throw new Error('roads');
    return response.json();
  });
  roads.then(groups => {
    neighbors = groups.cities ?? [];
    for (const [type, weight, color] of [
      ['Road', .85, '#fffdf1'], ['Secondary Highway', 1.25, '#fff9da'], ['Major Highway', 1.9, '#ffce7d'],
    ]) {
      const paths = groups[type];
      const style = { interactive: false, opacity: .92, pane: 'roadLines' };
      const edge = L.polyline(paths, { ...style, color: '#927952', opacity: .52 }).addTo(local);
      const line = L.polyline(paths, { ...style, color }).addTo(local);
      roadLayers.push({ edge, line, weight });
    }
    update();
  }).catch(() => { byId('map-legend').lastElementChild.hidden = true; });
  placeDirectory().then(points => {
    directory = points ?? [];
    update();
  });
  map.on('moveend', update);
  update();
}

function updatePinSize() {
  if (activePin) activePin.setRadius(cellOutline && map.getZoom() >= 8.75 ? 4 : 7);
}

function startMap() {
  const L = window.L;
  if (!L) {
    byId('reset-map').hidden = true;
    byId('expand-map').hidden = true;
    byId('map-legend').hidden = true;
    return;
  }
  map = L.map('map', {
    zoomSnap: 0, zoomDelta: 1, maxZoom: presentation ? 10 : 17, scrollWheelZoom: false,
    attributionControl: false, zoomControl: false, maxBounds: mapArea,
    zoomAnimation: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    maxBoundsViscosity: 0.9,
  });
  map.createPane('roadLines').style.zIndex = 330;
  map.createPane('streetTiles').style.zIndex = 350;
  let navigated = false;
  const resizeMap = () => {
    map.invalidateSize({ pan: false, animate: false });
    // Leaflet clamps getBoundsZoom to the previous minimum even after a resize.
    map.setMinZoom(0);
    map.setMinZoom(map.getBoundsZoom(L.latLngBounds(mapArea), true));
  };
  const fit = () => {
    resizeMap();
    if (map.getSize().y > map.getSize().x) {
      map.setView(activePin.getLatLng(), map.getMinZoom(), { animate: false });
    } else {
      map.fitBounds([[35.7, 25.7], [39.7, 36.0]], { animate: false });
    }
    navigated = false;
  };
  L.imageOverlay(presentation?.mapImage ?? '/atlas.webp', mapArea, { alt: '', pane: 'tilePane' }).on('load', () => byId('map').classList.add('map-ready')).addTo(map);
  L.control.zoom({ position: 'topright', zoomInTitle: 'Yakınlaştır', zoomOutTitle: 'Uzaklaştır' }).addTo(map);
  for (const [key, point] of Object.entries(places)) {
    const tag = document.createElement('span');
    tag.textContent = point.name;
    const marker = L.marker([point.latitude, point.longitude], {
      icon: L.divIcon({
        className: 'city-pin city-' + key + (place === point ? ' selected' : ''), html: tag,
        iconSize: [88, 48], iconAnchor: [44, 48],
      }),
      title: point.name, alt: point.name, riseOnHover: true, bubblingMouseEvents: false,
    }).addTo(map);
    marker.on('click', () => pick(point, key, true));
    cityPins.set(key, marker);
  }
  const sea = L.marker([35.7, 30.5], {
    interactive: false, keyboard: false,
    icon: L.divIcon({ className: 'atlas-label sea-label', html: 'AKDENİZ', iconSize: [90, 16], iconAnchor: [45, 8] }),
  });
  activePin = L.circleMarker([place.latitude, place.longitude], {
    radius: 7, color: '#ffffff', weight: 3, fillColor: '#03634e', fillOpacity: 1, interactive: false,
  }).addTo(map);
  map.on('click', ({ latlng }) => pick({
    name: 'Haritadaki nokta', latitude: Number(latlng.lat.toFixed(6)), longitude: Number(latlng.lng.toFixed(6)),
  }, 'custom', false));
  byId('reset-map').addEventListener('click', fit);
  fit();
  addMapDetail(L, sea);
  const expand = byId('expand-map');
  function expandMap(enabled) {
    document.body.classList.toggle('map-expanded', enabled);
    expand.setAttribute('aria-pressed', String(enabled));
    expand.title = enabled ? 'Haritayı küçült' : 'Haritayı büyüt';
    expand.setAttribute('aria-label', expand.title);
    for (const sibling of document.querySelectorAll('.topbar, #planner > :not(.workspace), #day-detail, .footer, .skip')) {
      sibling.inert = enabled;
    }
    if (enabled) map.scrollWheelZoom.enable();
    else map.scrollWheelZoom.disable();
    if (navigated) resizeMap();
    else fit();
  }
  expand.addEventListener('click', () => expandMap(!document.body.classList.contains('map-expanded')));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && document.body.classList.contains('map-expanded')) {
      expandMap(false);
      expand.focus();
    }
  });
  map.on('zoomstart dragstart', () => { navigated = true; });
  map.on('zoomend', updatePinSize);
  // Responsive panels can change size after Leaflet has made its first layout measurement.
  if ('ResizeObserver' in window) {
    let pendingFrame;
    const observer = new ResizeObserver(() => {
      cancelAnimationFrame(pendingFrame);
      pendingFrame = requestAnimationFrame(() => {
        if (navigated) resizeMap();
        else fit();
      });
    });
    observer.observe(byId('map'));
  }
}

let openTrigger = null;

function closePicker(restoreFocus = false) {
  if (!openTrigger) return;
  const trigger = openTrigger;
  openTrigger = null;
  byId(trigger.getAttribute('aria-controls')).hidden = true;
  trigger.setAttribute('aria-expanded', 'false');
  if (trigger.id === 'place') {
    search.value = '';
    closePlaceSearch();
  }
  if (restoreFocus) trigger.focus({ preventScroll: true });
}

function showPicker(trigger) {
  closePicker();
  openTrigger = trigger;
  const panel = byId(trigger.getAttribute('aria-controls'));
  panel.hidden = false;
  trigger.setAttribute('aria-expanded', 'true');
  const target = trigger.id === 'place' ? search : byId('date-options').children[chosen];
  target.focus({ preventScroll: true });
}

function renderDateOptions() {
  const first = new Date(dates[0]);
  const last = new Date(dates.at(-1));
  const crossesMonth = first.getUTCMonth() !== last.getUTCMonth();
  byId('picker-period').textContent = crossesMonth
    ? monthlyDate.formatRange(first, last)
    : pickerMonth.format(first);
  const options = byId('date-options');
  dates.forEach((day, index) => {
    let button = options.children[index];
    const stamp = new Date(day);
    if (!button) {
      button = document.createElement('button');
      button.type = 'button';
      button.append(document.createElement('span'), document.createElement('strong'));
      button.addEventListener('click', () => {
        selectDay(index);
        closePicker(true);
      });
      options.append(button);
    }
    button.firstChild.textContent = weekday.format(stamp);
    button.lastChild.textContent = stamp.getUTCDate();
    button.title = dayFormat.format(stamp);
    button.setAttribute('aria-label', dayFormat.format(stamp));
    button.setAttribute('aria-pressed', String(chosen === index));
    button.tabIndex = chosen === index ? 0 : -1;
    if (index === 0 && !presentation) button.setAttribute('aria-current', 'date');
  });
}

for (const item of document.querySelectorAll('#method .legend span')) {
  byId('example-scale').append(item.cloneNode(true));
}
for (const [key, point] of Object.entries(places)) {
  const button = document.createElement('button');
  button.type = 'button';
  button.value = key;
  button.setAttribute('aria-pressed', String(place === point));
  button.append(byId('place').querySelector('svg').cloneNode(true), point.name);
  button.addEventListener('click', () => {
    closePicker(true);
    if (place !== point) pick(point, key, true);
    else map?.setView([point.latitude, point.longitude], 10, { animate: false });
  });
  byId('province-list').append(button);
}

for (const trigger of document.querySelectorAll('.picker-trigger')) {
  trigger.addEventListener('click', () => {
    if (openTrigger === trigger) closePicker(true);
    else showPicker(trigger);
  });
  trigger.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowDown') return;
    event.preventDefault();
    showPicker(trigger);
  });
}
for (const button of document.querySelectorAll('.dismiss')) {
  button.addEventListener('click', () => closePicker(true));
}
document.addEventListener('keydown', (event) => {
  if (!openTrigger) return;
  if (event.key === 'Escape') {
    event.preventDefault();
    closePicker(true);
    return;
  }
  const isDate = openTrigger.id === 'jump-to-day';
  const group = isDate ? byId('date-options') : searchPanel.hidden ? byId('province-list') : matches;
  const options = Array.from(group.querySelectorAll('button'));
  const current = options.indexOf(document.activeElement);
  if (current < 0 && event.target !== search) return;
  const next = isDate ? {
    ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: options.length - 1,
  }[event.key] : { ArrowUp: current - 1, ArrowDown: current + 1 }[event.key];
  if (next === undefined) return;
  event.preventDefault();
  if (!isDate && next < 0) search.focus();
  else options[Math.max(0, Math.min(options.length - 1, next))]?.focus();
});
for (const type of ['pointerdown', 'focusin']) {
  document.addEventListener(type, (event) => {
    if (openTrigger && !openTrigger.closest('.picker').contains(event.target)) closePicker();
  });
}
search.addEventListener('input', () => findPlaces());
byId('place-search').addEventListener('submit', (event) => {
  event.preventDefault();
  findPlaces(true);
});
byId('weather-refresh').addEventListener('click', () => retryLayer('weather'));
byId('effis-refresh').addEventListener('click', () => retryLayer('fire-weather'));
byId('compare').addEventListener('click', (event) => {
  const next = event.target.closest('button[data-field]');
  if (!next) return;
  field = next.dataset.field;
  byId('compare').querySelectorAll('button').forEach(button =>
    button.setAttribute('aria-pressed', String(button === next)));
  render();
});
function refreshIfDue() {
  if (!document.hidden && (calendarDays()[0] !== dates[0] ||
      (mode === 'source' && Date.now() - lastRequestAt >= 15 * 60 * 1000))) refresh();
}
if (!presentation) {
  setInterval(refreshIfDue, 60000);
  document.addEventListener('visibilitychange', refreshIfDue);
}
for (const [id, direction] of [['previous-day', -1], ['next-day', 1]]) {
  byId(id).addEventListener('click', () => {
    selectDay(chosen + direction);
    if (byId(id).disabled) selectDay(chosen, true);
  });
}
byId('days').addEventListener('keydown', (event) => {
  const requested = { ArrowLeft: chosen - 1, ArrowRight: chosen + 1, Home: 0, End: dates.length - 1 }[event.key];
  if (requested === undefined) return;
  event.preventDefault();
  selectDay(requested, true);
});
document.querySelector('.help-link').addEventListener('click', () => { byId('method').open = true; });
for (const id of ['local-credit', 'map-examples']) {
  byId(id).addEventListener('click', () => {
    if (document.body.classList.contains('map-expanded')) byId('expand-map').click();
    if (id === 'local-credit') byId('method').open = true;
  });
}
for (const [buttonId, chosenMode] of [['source-mode', 'source'], ['demo-mode', 'demo']]) {
  byId(buttonId).addEventListener('click', () => {
    mode = chosenMode;
    byId('source-mode').setAttribute('aria-pressed', String(mode === 'source'));
    byId('demo-mode').setAttribute('aria-pressed', String(mode === 'demo'));
    byId('demo-note').hidden = mode !== 'demo';
    refresh();
  });
}
startMap();
if (presentation) {
  document.querySelector('.mode').hidden = true;
  document.querySelector('.brand').href = '#planner';
  byId('demo-note').hidden = false;
  const prepared = monthlyDate.format(new Date(presentation.snapshotDate + 'T00:00:00Z'));
  byId('demo-note').textContent = `Çevrimdışı sunum · ${prepared} tarihli örnek takvim. Hava ve yangın tehlikesi değerleri temsilidir. Dört örnek alanda tarihli bitki nemi kayıtları gösterilir.`;
  byId('weather-title').textContent = 'Temsili hava koşulları';
  byId('weather-refresh').hidden = true;
  document.querySelector('#monthly-nav p').textContent =
    'Her düğme haritayı 5 km’lik örnek alana götürür ve o alana ait tarihli bitki nemi kaydını açar.';
}
refresh();
