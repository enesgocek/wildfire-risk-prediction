const byId = (id) => document.getElementById(id);
const places = {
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
const coordinate = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });

function calendarDays() {
  const formatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit',
  });
  const parts = Object.fromEntries(formatter.formatToParts(new Date()).map(({type, value}) => [type, value]));
  const today = Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day));
  return Array.from({ length: daysCount }, (_, n) => new Date(today + n * 86400000).toISOString().slice(0, 10));
}

let dates = calendarDays();
let place = places.mugla;
let chosen = 0;
let mode = 'source';
let plan;
let request;
let map;
let activePin;
const mapArea = [[34.3, 24.3], [41.4, 38.0]];

function showDate() {
  const stamp = new Date(dates[chosen] + 'T00:00:00Z');
  byId('date-label').textContent = dayFormat.format(stamp);
  const day = plan?.days?.find((row) => row.requested_day === dates[chosen]);
  const state = plan?.coverage === 'outside_supported_area' ? 'outside' : day?.state ?? plan?.state ?? 'unavailable';
  const label = { loading: 'Veri kontrol ediliyor', outside: 'Kapsam dışında', error: 'Bağlantı kurulamadı', unavailable: 'Veri yok' };
  const note = {
    loading: 'Seçtiğin nokta ve gün kontrol ediliyor.',
    outside: 'Bu nokta çalışma alanının dışında. Haritadan veya listeden başka bir konum seç.',
    error: 'Önizleme servisine erişilemedi. Konumu yeniden seçerek tekrar deneyebilirsin.',
    freshness_unknown: 'Kayıtlı kaynak verisinin güncelliği doğrulanamadı. Bu gün için tehlike sınıfı gösterilmiyor.',
    unavailable: 'Seçtiğin gün için kullanılabilir bir tahmin bulunmuyor.',
    verified: 'Sınıf, seçtiğin günün bölgesel hava koşullarını açıklar.',
    example: 'Bu sınıf, arayüzü göstermek için hazırlanmış örnek bir değerdir.',
  };
  byId('condition').dataset.level = day?.danger_class ?? 'unknown';
  byId('day-condition').textContent = day?.label ?? label[state];
  byId('day-message').textContent = note[state];
  byId('vegetation-message').textContent = plan?.monthly_context?.message ?? 'Bitki örtüsü değerlendirmesi hazır olduğunda burada gösterilecek.';
  byId('days').querySelectorAll('button').forEach((button, n) => {
    button.setAttribute('aria-pressed', String(n === chosen));
  });
}

function render() {
  const [first, last] = [dates[0], dates.at(-1)].map((day) => shortDate.format(new Date(day + 'T00:00:00Z')));
  byId('calendar-range').textContent = `${first} – ${last}`;
  byId('location-name').textContent = place.name;
  byId('coordinate').textContent = `${coordinate.format(place.latitude)}° K · ${coordinate.format(place.longitude)}° D`;
  byId('period-summary').textContent = mode === 'demo' ? 'Örnek kartlara dokunarak günler arasında geçiş yap.' :
    plan?.state === 'loading' ? 'Kaynak kayıtları kontrol ediliyor.' :
    plan?.coverage === 'outside_supported_area' ? 'Bu nokta desteklenen çalışma alanında yer almıyor.' :
    plan?.period_summary?.message ?? 'Günü seçerek veri durumunu gör.';
  const buttons = dates.map((day, n) => {
    const stamp = new Date(day + 'T00:00:00Z');
    const entry = plan?.days?.find((row) => row.requested_day === day);
    const status = entry?.danger_class ? classes[entry.danger_class] :
      entry?.state === 'freshness_unknown' ? 'Belirsiz' : plan?.state === 'loading' ? 'Bekleniyor' : 'Veri yok';
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'day-button';
    button.dataset.level = entry?.danger_class || 'unknown';
    button.setAttribute('aria-label', `${dayFormat.format(stamp)}, ${status}`);
    for (const [tag, value, cls] of [['span', weekday.format(stamp)], ['strong', stamp.getUTCDate()], ['span', status, 'day-status']]) {
      const element = document.createElement(tag);
      element.textContent = value;
      if (cls) element.className = cls;
      button.append(element);
    }
    button.addEventListener('click', () => { chosen = n; showDate(); });
    return button;
  });
  const focusedIndex = [...byId('days').children].indexOf(document.activeElement);
  byId('days').replaceChildren(...buttons);
  if (focusedIndex >= 0) buttons[focusedIndex]?.focus({ preventScroll: true });
  showDate();
}

async function refresh() {
  dates = calendarDays();
  request?.abort();
  if (mode === 'demo') {
    plan = { days: dates.map((day, index) => ({
      requested_day: day, danger_class: sample[index],
      state: sample[index] ? 'example' : 'unavailable', label: classes[sample[index]] || 'Veri yok',
    })) };
    render();
    return;
  }
  const current = new AbortController();
  request = current;
  plan = { state: 'loading' };
  render();
  const params = new URLSearchParams({
    longitude: place.longitude, latitude: place.latitude, start: dates[0], days: daysCount,
  });
  const timeout = setTimeout(() => current.abort(), 8000);
  try {
    const response = await fetch('/api/plan?' + params, { signal: current.signal, cache: 'no-store' });
    if (!response.ok) throw new Error('calendar');
    const result = await response.json();
    if (request !== current || mode !== 'source') return;
    plan = result;
  } catch {
    if (request !== current || mode !== 'source') return;
    plan = { state: 'error' };
  } finally {
    clearTimeout(timeout);
  }
  render();
}

function pick(next, key, recenter) {
  place = next;
  byId('place').querySelector('option[value="custom"]')?.remove();
  if (key === 'custom') byId('place').add(new Option('Haritadaki nokta', 'custom'));
  byId('place').value = key;
  if (activePin) {
    const latlng = [place.latitude, place.longitude];
    activePin.setLatLng(latlng);
    if (recenter) map.panInside(latlng, { padding: [65, 65], animate: false });
  }
  refresh();
}

function startMap() {
  const L = window.L;
  if (!L) { byId('reset-map').hidden = true; return; }
  map = L.map('map', {
    zoomSnap: 0.25, zoomDelta: 0.75, maxZoom: 9, scrollWheelZoom: false,
    attributionControl: false, zoomControl: false, maxBounds: mapArea,
    zoomAnimation: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    maxBoundsViscosity: 0.9,
  });
  const fit = () => {
    map.invalidateSize({ pan: false, animate: false });
    const bounds = window.matchMedia('(max-width: 700px)').matches ? [[35.8, 26.3], [39.2, 35.3]] : [[35.7, 25.7], [39.7, 36.0]];
    map.fitBounds(bounds, { animate: false });
  };
  L.imageOverlay('/atlas.webp', mapArea, { alt: '' }).on('load', () => byId('map').classList.add('map-ready')).addTo(map);
  L.control.zoom({ position: 'topright', zoomInTitle: 'Yakınlaştır', zoomOutTitle: 'Uzaklaştır' }).addTo(map);
  for (const [key, point] of Object.entries(places)) {
    const marker = L.circleMarker([point.latitude, point.longitude], {
      radius: 6, weight: 2, color: '#fff', fillColor: '#346650', fillOpacity: 1,
    }).addTo(map);
    const labelDirection = { mersin: 'left', antalya: 'top' }[key] ?? 'right';
    const labelOffset = { left: [-9, 0], top: [0, -23], right: [9, 0] }[labelDirection];
    marker.bindTooltip(point.name, {
      permanent: true, direction: labelDirection, className: 'atlas-label', offset: labelOffset,
    });
    marker.on('click', (event) => { L.DomEvent.stopPropagation(event); pick(point, key, false); });
  }
  L.marker([36.06, 29.98], {
    interactive: false, keyboard: false,
    icon: L.divIcon({ className: 'atlas-label sea-label', html: 'AKDENİZ', iconSize: [90, 16], iconAnchor: [45, 8] }),
  }).addTo(map);
  activePin = L.circleMarker([place.latitude, place.longitude], {
    radius: 10, color: '#ffffff', weight: 3, fillColor: '#214c3a', fillOpacity: 1, interactive: false,
  }).addTo(map);
  map.on('click', ({ latlng }) => pick({
    name: 'Haritadaki nokta', latitude: Number(latlng.lat.toFixed(6)), longitude: Number(latlng.lng.toFixed(6)),
  }, 'custom', false));
  byId('reset-map').addEventListener('click', fit);
  fit();
  // Responsive panels can change size after Leaflet has made its first layout measurement.
  if ('ResizeObserver' in window) {
    let pendingFrame;
    const observer = new ResizeObserver(() => {
      cancelAnimationFrame(pendingFrame);
      pendingFrame = requestAnimationFrame(fit);
    });
    observer.observe(byId('map'));
  }
}

byId('place').addEventListener('change', ({ target }) => {
  if (places[target.value]) pick(places[target.value], target.value, true);
});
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
refresh();
