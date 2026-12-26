const byId = (id) => document.getElementById(id);
const presentation = window.atlasPresentation;
const insights = window.atlasInsights;
const summer = window.atlasSummerWeek;
const places = presentation?.places ?? Object.fromEntries(
  [['mugla', 'Muğla'], ['antalya', 'Antalya'], ['izmir', 'İzmir'], ['mersin', 'Mersin']]
    .map(([key, name]) => [key, summer.points.find(point => point.name === name)])
);
const classes = {
  low: 'Düşük', moderate: 'Orta', high: 'Yüksek', very_high: 'Çok yüksek',
  extreme: 'Aşırı', very_extreme: 'Çok aşırı',
};
const daysCount = 7;
const refreshMs = 15 * 60 * 1000;
const dayFormat = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'full', timeZone: 'UTC' });
const weekday = new Intl.DateTimeFormat('tr-TR', { weekday: 'short', timeZone: 'UTC' });
const shortDate = new Intl.DateTimeFormat('tr-TR', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const pickerMonth = new Intl.DateTimeFormat('tr-TR', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const coordinate = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const metric = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 1 });
const fwiValue = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 2 });
const indexValue = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 4, maximumFractionDigits: 4 });
const monthlyDate = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeZone: 'UTC' });
const localRun = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Europe/Istanbul' });
if (window.matchMedia?.('(max-width: 650px)').matches) byId('calendar-chart').open = false;

function calendarDays() {
  if (mode === 'demo') return summer.days;
  const formatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit',
  });
  const parts = Object.fromEntries(formatter.formatToParts(new Date()).map(({type, value}) => [type, value]));
  const start = Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day));
  return Array.from({ length: daysCount }, (_, n) => new Date(start + n * 86400000).toISOString().slice(0, 10));
}

let mode = presentation ? 'demo' : 'source';
let dates = calendarDays();
let place = places.mugla ?? Object.values(places)[0];
let chosen = 0;
let plan;
const requests = new Map();
let atlasMap;
let monthlyPoints = [];
let lastRequestAt = 0;
let regionalRefresh;
let field = 'effis';
let effisEnabled = false;
const measures = {
  temperature_max_c: ['En yüksek sıcaklık', '°C'],
  humidity_min_pct: ['En düşük bağıl nem', '%'],
  wind_max_kmh: ['En yüksek saatlik rüzgâr', 'km/sa'],
  precipitation_mm: ['Toplam yağış', 'mm'],
  effis: ['EFFIS Yangın Hava Endeksi', ''],
};

function samePoint(point) {
  return point?.longitude === place.longitude && point?.latitude === place.latitude;
}

function fireReading(day, index) {
  if (mode === 'demo') return summer.points.find(samePoint)?.readings[index];
  const row = plan?.effis?.[day];
  if (row && Date.now() >= row.accessed && Date.now() - row.accessed < refreshMs) return row;
}
function formatMeasure(key, value) {
  if (!Number.isFinite(value)) return '—';
  if (key === 'effis') return value > 0 && value < .01 ? '<0,01' : fwiValue.format(value);
  const number = key === 'precipitation_mm' && value > 0 && value < 0.1 ? '<0,1' : metric.format(value);
  return key === 'humidity_min_pct' ? '%' + number : number + ' ' + measures[key][1];
}

function showWeather() {
  const weather = plan?.weather;
  const outside = plan?.coverage === 'outside_supported_area';
  const daily = outside ? undefined : weather?.days?.[dates[chosen]];
  const metadata = Boolean(daily && weather.run_utc && !presentation);
  byId('weather').hidden = mode === 'demo';
  byId('weather-refresh').hidden = Boolean(presentation);
  byId('weather-refresh').disabled = outside || Boolean(plan?.weatherLoading);
  byId('weather-source').hidden = !metadata;
  byId('weather-run').hidden = !metadata;
  byId('weather-run').textContent = metadata ? `Model başlangıcı ${localRun.format(new Date(weather.run_utc))}` : '';
  if (!daily) {
    for (const value of byId('weather-values').querySelectorAll('dd')) value.textContent = '—';
    byId('weather-status').textContent = outside ? 'Çalışma alanı dışında' :
      plan?.weatherLoading ? 'Hava tahmini alınıyor…' :
      weather?.state === 'available' ? 'Bu gün için hava tahmini yok' : 'Hava tahmini şu anda kullanılamıyor';
    return;
  }
  byId('weather-temp').textContent = `${metric.format(daily.temperature_min_c)} – ${metric.format(daily.temperature_max_c)} °C`;
  byId('weather-humidity').textContent = `%${metric.format(daily.humidity_min_pct)}`;
  byId('weather-wind').textContent = `${metric.format(daily.wind_max_kmh)} km/sa`;
  byId('weather-precipitation').textContent = formatMeasure('precipitation_mm', daily.precipitation_mm);
  byId('weather-status').textContent = daily.hours === 24 ? '24 saatlik tahmin' :
    `${daily.first_hour}–${daily.last_hour} · Kısmi gün`;
}

function showRegionalFwi() {
  const section = byId('regional-fwi');
  section.hidden = mode !== 'source';
  if (section.hidden) return;
  const day = dates[chosen];
  const regional = plan?.regionalFwi;
  const outside = plan?.coverage === 'outside_supported_area' || regional?.state === 'outside';
  const available = !outside && regional?.state === 'available';
  const value = available ? regional.days?.[day] : undefined;
  const visible = Number.isFinite(value) && value >= 0;
  const date = byId('regional-fwi-date');
  date.dateTime = day;
  date.textContent = monthlyDate.format(new Date(day + 'T00:00:00Z'));
  byId('regional-fwi-run').textContent = available ?
    'Model başlangıcı ' + localRun.format(new Date(regional.run_utc)) : '';
  byId('regional-fwi-created').textContent = available ?
    'Üretim ' + localRun.format(new Date(regional.created_utc)) : '';
  byId('regional-fwi-value').textContent = visible ? (value > 0 && value < .01 ? '<0,01' : fwiValue.format(value)) : '—';
  byId('regional-fwi-status').textContent = visible ? 'Bölgesel endeks · 0,5°' :
    outside ? 'Çalışma alanı dışında' :
    plan?.contextLoading || regional?.state === 'updating' ? 'Bölgesel FWI yükleniyor…' :
    'Bu gün için bölgesel FWI yok';
}

function showMonthlyPoints(example, entry) {
  const nav = byId('monthly-nav');
  const group = byId('monthly-points');
  nav.hidden = !monthlyPoints.length;
  byId('map-examples').hidden = nav.hidden;
  atlasMap?.showCell(example ? entry.geometry : undefined);
  if (nav.hidden) return;
  const buttons = monthlyPoints.map((point, i) => {
    const button = group.children[i] ?? document.createElement('button');
    button.type = 'button';
    button.textContent = point.name;
    button.setAttribute('aria-label', point.name + ' örnek alanına git');
    button.setAttribute('aria-pressed', String(example && point.active));
    button.onclick = () => {
      pick({ ...point, name: point.name + ' · Örnek alan' }, 'custom', 10);
    };
    return button;
  });
  if (group.children.length !== buttons.length) group.replaceChildren(...buttons);
}

function showMonthly() {
  const entry = plan?.monthly_context;
  const outside = plan?.coverage === 'outside_supported_area';
  const example = !outside && entry?.state === 'single_cell_experimental_example';
  showMonthlyPoints(example, entry);
  insights?.explain(example ? entry : null);
  byId('monthly-example').hidden = !example;
  byId('model-archive').hidden = Boolean(presentation) || mode !== 'source' ||
    example || Boolean(plan?.contextLoading) || monthlyPoints.length > 0;
  byId('monthly-image').hidden = !example;
  byId('monthly-generated').hidden = !example;
  byId('vegetation-message').textContent = example ? (entry.archived ? 'Arşiv tahmini · 5 km’lik alan · NDMI' : 'Deneysel tahmin · 5 km’lik alan · NDMI') :
    outside ? 'Çalışma alanı dışında' :
    plan?.contextLoading ? 'Bitki nemi yükleniyor…' : 'Bu konumda aylık tahmin yok';
  if (!example) {
    for (const id of ['monthly-observed', 'monthly-prediction']) byId(id).textContent = '—';
    for (const id of ['monthly-period', 'monthly-image', 'monthly-generated']) byId(id).textContent = '';
    return;
  }
  const stamp = (value) => monthlyDate.format(new Date(value));
  byId('monthly-observed').textContent = indexValue.format(entry.past_ndmi);
  byId('monthly-prediction').textContent = indexValue.format(entry.experimental_ndmi);
  const lastDay = Date.parse(entry.target_end_utc) - 1;
  byId('monthly-period').textContent = `${stamp(entry.target_start_utc)} – ${stamp(lastDay)} (UTC)`;
  const age = entry.archived ? '' : ` (${entry.reference_age_days} gün önce)`;
  byId('monthly-image').textContent = `Referans ${stamp(entry.reference_utc)}${age} · Son görüntü ${stamp(entry.last_image_utc)}`;
  byId('monthly-generated').textContent = `Hesaplama ${stamp(entry.generated_utc)}`;
}

function datedEffis(result) {
  const readings = {};
  if (!samePoint(result.location) ||
      !Array.isArray(result.days) || result.coverage === 'outside_supported_area') return readings;
  for (const day of dates) {
    const rows = result.days.filter(row => row?.requested_day === day);
    if (rows.length !== 1) continue;
    const row = rows[0];
    const source = row.source;
    if (source?.provider !== 'EFFIS/GWIS ECMWF' || source.provider_day !== day) continue;
    const accessed = Date.parse(source.retrieved_at_utc);
    if (!Number.isFinite(accessed) || accessed > Date.now() || Date.now() - accessed >= refreshMs) continue;
    const run = Date.parse(source.run_initialization_utc);
    const publication = Date.parse(source.publication_utc);
    if (row.state === 'source_verified' && source.provider_day_matches_requested_local_day_verified === true &&
        Array.isArray(row.unavailable_reasons) && row.unavailable_reasons.length === 0 &&
        Object.hasOwn(classes, row.danger_class) &&
        run <= publication && publication <= accessed) {
      readings[day] = { band: row.danger_class, accessed };
    } else if (source.time_basis === 'UTC' && source.lookup === 'time_unverified' &&
        Number.isFinite(source.dated_fwi) && source.dated_fwi >= 0) {
      readings[day] = { value: source.dated_fwi, accessed };
    }
  }
  return readings;
}

function showDate() {
  const stamp = new Date(dates[chosen] + 'T00:00:00Z');
  byId('date-label').textContent = dayFormat.format(stamp);
  byId('selected-date').textContent = chosen === 0 && mode === 'source'
    ? `Bugün, ${shortDate.format(stamp)}` : shortDate.format(stamp);
  renderDateOptions();
  byId('previous-day').disabled = chosen === 0;
  byId('next-day').disabled = chosen === dates.length - 1;
  const isDemo = mode === 'demo';
  const key = isDemo ? 'effis' : field;
  const values = dates.map((day, index) => {
    if (plan.coverage === 'outside_supported_area') return null;
    return key === 'effis' ? fireReading(day, index)?.value : plan.weather?.days?.[day]?.[key];
  });
  insights?.trend(values, chosen, measures[key][0], dates, value => formatMeasure(key, value), key === 'effis');
  byId('calendar-chart').hidden = !values.some(Number.isFinite);
  if (!isDemo && field === 'effis' && plan.coverage !== 'outside_supported_area') {
    const entry = fireReading(dates[chosen], chosen);
    const detail = entry ? `Erişim ${localRun.format(new Date(entry.accessed))} TSİ` :
      effisEnabled && !plan.effisLoading ? 'Bu gün için EFFIS verisi yok' : '';
    byId('period-summary').textContent = detail ? `${monthlyDate.format(stamp)} (UTC) · ${detail}` : '';
  }
  byId('day-detail').dataset.view = mode;
  const band = fireReading(dates[chosen], chosen)?.band;
  byId('example-danger').hidden = !band;
  if (band) {
    byId('condition').dataset.level = band;
    byId('day-condition').textContent = classes[band];
  }
  showWeather();
  showRegionalFwi();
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
  if (focus) current?.focus({ preventScroll: true });
  if (current && byId('days').scrollWidth > byId('days').clientWidth) {
    const strip = byId('days');
    strip.scrollLeft = current.offsetLeft - (strip.clientWidth - current.offsetWidth) / 2;
  }
}

function showLandscape() {
  const profile = plan?.landscape;
  const outside = plan?.coverage === 'outside_supported_area';
  const available = !outside && profile?.state === 'mapped';
  byId('landscape').hidden = false;
  insights?.landscape(available ? profile : null);
  atlasMap?.showProfile(available ? profile : null, plan?.contextLoading);
  const atBoundary = profile?.state === 'multiple_support_cells';
  if (!available) {
    byId('landscape-area').textContent = outside ? 'Çalışma alanı dışında' :
      atBoundary ? 'Hücre sınırı · Yakındaki bir noktayı seç' :
      plan?.contextLoading ? 'Arazi bilgisi yükleniyor…' : 'Bu konumda arazi bilgisi yok';
    for (const value of byId('landscape-values').querySelectorAll('dd')) value.textContent = '—';
    return;
  }
  const area = profile.mapped_area_km2 < 0.1 ? '<0,1' : metric.format(profile.mapped_area_km2);
  byId('landscape-area').textContent = `${area} km² haritalandı · Örtü ${profile.landcover_year}`;
  const { forest_pct, shrub_pct, agriculture_pct, urban_pct } = profile.landcover;
  byId('landscape-forest').textContent = `%${metric.format(forest_pct + shrub_pct)}`;
  byId('landscape-agriculture').textContent = `%${metric.format(agriculture_pct)}`;
  byId('landscape-urban').textContent = `%${metric.format(urban_pct)}`;
  byId('landscape-elevation').textContent = profile.terrain ?
    `${metric.format(profile.terrain.elevation_m)} m` : '—';
  byId('landscape-slope').textContent = profile.terrain ?
    `${metric.format(profile.terrain.slope_deg)}°` : '—';
}

function render() {
  const isDemo = mode === 'demo';
  const effis = !isDemo && field === 'effis';
  const gridToggle = byId('grid-toggle');
  gridToggle.hidden = !atlasMap;
  if (gridToggle.hidden && gridToggle.getAttribute('aria-pressed') === 'true') gridToggle.click();
  byId('share').hidden = !insights;
  byId('effis-toggle').hidden = isDemo;
  byId('effis-method').hidden = Boolean(presentation);
  byId('effis-source').hidden = !effis;
  byId('summer-source').hidden = !isDemo;
  byId('effis-help').hidden = !effis;
  byId('detail-link').hidden = isDemo;
  byId('days').classList.toggle('effis-days', effis || isDemo);
  const [first, last] = [dates[0], dates.at(-1)].map((day) => shortDate.format(new Date(day + 'T00:00:00Z')));
  byId('calendar-range').textContent = `${first} – ${last}${isDemo ? ' 2022' : ''} · ${place.name}`;
  byId('location-name').textContent = place.name;
  byId('place-name').textContent = place.name;
  byId('coordinate').textContent = `${coordinate.format(place.latitude)}° K · ${coordinate.format(place.longitude)}° D`;
  const mapStatus = byId('map-status');
  const outside = plan?.coverage === 'outside_supported_area';
  mapStatus.textContent = mode === 'source' && outside ? 'Bu nokta çalışma alanının dışında. Dört çalışma ilinden birinde kara noktası seç.' :
    !atlasMap ? 'Harita yüklenemedi. Konum menüsünden il seçebilirsin.' : '';
  mapStatus.hidden = !mapStatus.textContent;
  const showComparison = !isDemo;
  const dailyWeather = outside ? {} : plan?.weather?.days ?? {};
  const weatherDays = Object.keys(dailyWeather).length;
  byId('compare').hidden = !showComparison;
  const key = isDemo ? 'effis' : field;
  const [measure] = measures[key];
  const partial = Object.values(dailyWeather).some(row => row.hours < 24);
  const missing = dates.some(day => !Number.isFinite(
    effis ? fireReading(day)?.value : dailyWeather[day]?.[field]));
  const notes = [];
  if (!effis && partial && field !== 'precipitation_mm') notes.push('* Kısmi gün');
  if (missing && (effis ? effisEnabled && !plan.effisLoading : !plan.weatherLoading)) {
    notes.push('— Veri yok');
  }
  byId('compare-caption').textContent = notes.join(' · ');
  byId('period-summary').textContent = isDemo ?
    (summer.points.some(samePoint) ? 'Tarihsel yangın hava tehlikesi' : 'Yaz haftası için dört örnek alandan birini seç.') :
    outside ? 'Çalışma alanı dışında' :
    plan?.weatherLoading ? 'Hava tahmini alınıyor…' :
    weatherDays ? `${weatherDays} gün için hava tahmini` : 'Hava tahmini şu anda kullanılamıyor';
  byId('calendar-actions').hidden = !effis;
  if (effis) {
    const verified = dates.filter(day => fireReading(day)?.band).length;
    const numeric = dates.filter(day => Number.isFinite(fireReading(day)?.value)).length;
    const load = byId('load-fwi');
    load.disabled = outside || Boolean(plan.effisLoading);
    load.textContent = effisEnabled ? 'Tekrar kontrol et' : 'EFFIS verisini al';
    byId('live-danger-note').textContent = verified ? `${verified} günün tehlike sınıfı doğrulandı.` :
      plan.effisLoading ? 'Yangın hava endeksi kontrol ediliyor…' :
      outside ? 'Çalışma alanı dışında.' :
      numeric ? 'Endeks mevcut. Yayın saati doğrulanamadığı için sınıf gösterilmiyor.' :
      effisEnabled ? 'Bu hafta için EFFIS değeri alınamadı.' :
      'Seçili konumun yangın hava endeksini görüntüle.';
  }
  const strip = byId('days');
  dates.forEach((day, n) => {
    const stamp = new Date(day + 'T00:00:00Z');
    const weatherToday = dailyWeather[day];
    const fire = fireReading(day, n);
    const band = fire?.band;
    const status = band ? classes[band] : 'Veri yok';
    let button = strip.children[n];
    if (!button) {
      button = document.createElement('button');
      button.type = 'button';
      button.className = 'day-button';
      for (const [tag, className] of [
        ['span', 'day-weekday'], ['strong', 'day-number'], ['span', 'day-status'], ['span', 'day-temp'],
      ]) {
        const part = document.createElement(tag);
        part.className = className;
        button.append(part);
      }
      button.lastElementChild.setAttribute('aria-hidden', 'true');
      button.addEventListener('click', () => selectDay(n));
      strip.append(button);
    }
    if (band || isDemo) button.dataset.level = band ?? 'unknown';
    else delete button.dataset.level;
    const [dayName, dayNumber, dangerLabel, reading] = button.children;
    const relative = isDemo ? undefined : ['Bugün', 'Yarın'][n];
    dayName.textContent = relative ?? weekday.format(stamp);
    dayNumber.textContent = stamp.getUTCDate();
    dangerLabel.hidden = !isDemo && !band;
    dangerLabel.textContent = dangerLabel.hidden ? '' : status;
    reading.hidden = false;
    const value = key === 'effis' ? fire?.value : weatherToday?.[key];
    const valid = Number.isFinite(value);
    const limited = key !== 'effis' && valid && weatherToday.hours < 24 && key !== 'precipitation_mm';
    const formatted = formatMeasure(key, value);
    reading.textContent = formatted + (limited ? '*' : '');
    const info = valid ? formatted + (limited ? ', kısmi gün' : '') : 'veri yok';
    const dateLabel = dayFormat.format(stamp);
    const dayLabel = dangerLabel.hidden ? dateLabel : `${dateLabel}, tehlike sınıfı ${status}`;
    const weatherLabel = `, ${measure} ${info}`;
    button.setAttribute('aria-label', dayLabel + weatherLabel);
  });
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
    if (layer === 'fire-weather') {
      plan.effis = datedEffis(result);
      return;
    }
    if (result.coverage) plan.coverage = result.coverage;
    if (layer === 'weather') {
      plan.weather = result.weather;
    } else {
      plan.landscape = result.landscape;
      plan.monthly_context = result.monthly_context;
      plan.regionalFwi = result.regional_fwi;
      monthlyPoints = result.monthly_points ?? [];
    }
  } catch {
    // A failed request leaves its card in the unavailable state.
  } finally {
    clearTimeout(timeout);
    if (requests.get(layer) === current) {
      requests.delete(layer);
      if (layer === 'context' || layer === 'archive-context') {
        plan.contextLoading = false;
        const regionalState = plan.regionalFwi?.state;
        if (layer === 'context' && ['updating', 'unavailable'].includes(regionalState)) {
          clearTimeout(regionalRefresh);
          regionalRefresh = setTimeout(() => {
            if (!document.hidden && mode === 'source') loadLayer('context');
          }, regionalState === 'updating' ? 15000 : 5 * 60000);
        }
      }
      if (layer === 'weather') plan.weatherLoading = false;
      if (layer === 'fire-weather') plan.effisLoading = false;
      render();
    }
  }
}

function retryWeather() {
  if (mode !== 'source' || requests.has('weather')) return;
  if (calendarDays()[0] !== dates[0]) {
    refresh();
    return;
  }
  plan.weatherLoading = true;
  plan.weather = undefined;
  render();
  loadLayer('weather');
}

function showPresentationContext() {
  const local = presentation.grid && insights?.lookup(presentation.grid, place);
  const matches = (point) => local ? (local.grid && local.grid === point.grid) :
    point.latitude === place.latitude && point.longitude === place.longitude;
  const record = presentation.cells.find(({ point }) => matches(point));
  plan.landscape = local ?? record?.landscape;
  if (local) plan.coverage = local.state === 'mapped' ? 'supported' : local.state;
  plan.monthly_context = record?.monthly ?? { state: 'not_admitted' };
  monthlyPoints = presentation.cells.map(({ point }) => ({ ...point, active: matches(point) }));
}

function refresh() {
  const previousDate = dates[chosen];
  dates = calendarDays();
  chosen = Math.max(0, dates.indexOf(previousDate));
  for (const request of requests.values()) request.abort();
  requests.clear();
  clearTimeout(regionalRefresh);
  if (mode === 'demo') monthlyPoints = [];
  if (mode === 'demo') {
    plan = { contextLoading: !presentation };
    if (presentation) showPresentationContext();
    else loadLayer('archive-context');
    render();
    return;
  }
  lastRequestAt = Date.now();
  plan = { weatherLoading: true, contextLoading: true, effisLoading: effisEnabled };
  render();
  for (const layer of ['weather', 'context']) loadLayer(layer);
  if (plan.effisLoading) loadLayer('fire-weather');
}

function pick(next, key, zoom) {
  place = next;
  byId('link-note').hidden = true;
  closePicker();
  for (const button of byId('province-list').children) {
    button.setAttribute('aria-pressed', String(button.value === key));
  }
  atlasMap?.select(next, key, zoom);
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
        pick(point, 'custom', 12);
      });
      item.append(button);
      matches.append(item);
    }
    if (focusResult) matches.querySelector('button')?.focus();
  } catch {
    if (revision === queryRevision) byId('place-status').textContent = 'Yer listesi yüklenemedi.';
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
    if (index === 0 && mode === 'source') button.setAttribute('aria-current', 'date');
    else button.removeAttribute('aria-current');
  });
}

for (const [key, point] of Object.entries(places)) {
  const button = document.createElement('button');
  button.type = 'button';
  button.value = key;
  button.setAttribute('aria-pressed', String(place === point));
  button.append(byId('place').querySelector('svg').cloneNode(true), point.name);
  button.addEventListener('click', () => {
    closePicker(true);
    if (place !== point) pick(point, key, 10);
    else atlasMap?.select(point, key, 10);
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
byId('weather-refresh').addEventListener('click', retryWeather);
function chooseMeasure(key) {
  field = key;
  byId('compare').querySelectorAll('button').forEach(button =>
    button.setAttribute('aria-pressed', String(button.dataset.field === key)));
}
function requestEffis() {
  if (!plan.effisLoading && plan.coverage !== 'outside_supported_area') {
    effisEnabled = true;
    if (calendarDays()[0] !== dates[0]) {
      refresh();
      return;
    }
    plan.effisLoading = true;
    plan.effis = undefined;
    loadLayer('fire-weather');
  }
}
byId('compare').addEventListener('click', (event) => {
  const next = event.target.closest('button[data-field]');
  if (!next || next.hidden) return;
  chooseMeasure(next.dataset.field);
  if (field === 'effis' && !effisEnabled) requestEffis();
  else if (calendarDays()[0] !== dates[0]) return refresh();
  render();
});
byId('load-fwi').onclick = () => { requestEffis(); render(); };
function refreshIfDue() {
  if (document.hidden) return;
  if (calendarDays()[0] !== dates[0] ||
      (mode === 'source' && Date.now() - lastRequestAt >= refreshMs)) return refresh();
  if (field === 'effis' && Object.values(plan.effis ?? {}).some(
    item => Date.now() - item.accessed >= refreshMs || item.accessed > Date.now()
  )) {
    requestEffis();
    render();
  }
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

let openInfo;
let infoPinned = false;
function setInfo(button, pinned = false) {
  if (openInfo && openInfo !== button) {
    openInfo.setAttribute('aria-expanded', 'false');
    byId(openInfo.getAttribute('aria-controls')).hidden = true;
  }
  openInfo = button;
  infoPinned = pinned;
  if (button) {
    button.setAttribute('aria-expanded', 'true');
    byId(button.getAttribute('aria-controls')).hidden = false;
  }
}
for (const button of document.querySelectorAll('.info-button')) {
  const wrapper = button.closest('.info');
  wrapper.addEventListener('pointerenter', event => {
    if (event.pointerType === 'mouse' && !infoPinned) setInfo(button);
  });
  wrapper.addEventListener('pointerleave', () => {
    if (openInfo === button && !infoPinned && !wrapper.contains(document.activeElement)) setInfo();
  });
  button.addEventListener('click', () => {
    if (openInfo === button && infoPinned) setInfo();
    else setInfo(button, true);
  });
}
for (const type of ['pointerdown', 'focusin']) {
  document.addEventListener(type, event => {
    if (openInfo && !openInfo.closest('.info').contains(event.target)) setInfo();
  });
}
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && openInfo) {
    const button = openInfo;
    setInfo();
    if (button.closest('.info').contains(document.activeElement)) button.focus({ preventScroll: true });
  }
});
document.querySelector('.help-link').addEventListener('click', () => { byId('method').open = true; });
byId('effis-help').addEventListener('click', () => { byId('method').open = true; });
for (const id of ['local-credit', 'map-examples']) {
  byId(id).addEventListener('click', () => {
    if (document.body.classList.contains('map-expanded')) byId('expand-map').click();
    if (id === 'local-credit') byId('method').open = true;
  });
}
function setMode(next) {
  mode = next;
  if (mode === 'demo') {
    effisEnabled = false;
  }
  chooseMeasure('effis');
  setInfo();
  byId('source-mode').setAttribute('aria-pressed', String(mode === 'source'));
  byId('demo-mode').setAttribute('aria-pressed', String(mode === 'demo'));
  byId('demo-note').hidden = mode !== 'demo';
}
byId('source-mode').onclick = () => { setMode('source'); refresh(); };
byId('demo-mode').onclick = () => { setMode('demo'); refresh(); };
for (const id of ['show-summer', 'model-archive']) {
  byId(id).onclick = () => {
    setMode('demo');
    const supported = summer.points.some(samePoint);
    if (supported) refresh();
    else pick(places.mugla, 'mugla', 10);
    byId('days').children[chosen]?.focus({ preventScroll: true });
  };
}
try {
  if (typeof createAtlasMap === 'function') {
    atlasMap = createAtlasMap({ places, initialPlace: place, presentation, placeDirectory, onSelect: pick });
  }
} catch (error) {
  console.warn('Atlas haritası yüklenemedi.', error);
}
if (!atlasMap) {
  for (const id of ['reset-map', 'expand-map', 'map-legend', 'map-switch']) byId(id).hidden = true;
}
function applyLink() {
  const historical = insights?.parseLink(location.hash, summer.days);
  if (historical && historical.index >= 0 && !presentation) {
    setMode('demo');
    dates = calendarDays();
  }
  const link = insights?.parseLink(location.hash, dates);
  if (!link) return false;
  chosen = Math.max(0, link.index);
  const known = Object.entries(places).find(([, p]) => p.longitude === link.point.longitude &&
    p.latitude === link.point.latitude);
  pick(known?.[1] ?? link.point, known?.[0] ?? 'custom', 10);
  selectDay(chosen);
  byId('link-note').hidden = link.index >= 0;
  return true;
}
insights?.sharing(() => ({ ...place, day: dates[chosen] }));
window.addEventListener('hashchange', applyLink);
if (presentation) {
  document.querySelector('.mode').hidden = true;
  document.querySelector('.brand').href = '#planner';
  byId('demo-note').hidden = false;
  const title = location.protocol === 'https:' ? 'Atlas sunumu' : 'Çevrimdışı sunum';
  byId('demo-note').textContent = `${title} · 9–15 Haziran 2022 yaz haftası`;
}
if (!applyLink()) refresh();
