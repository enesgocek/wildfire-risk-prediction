// All quantitative layers use the published records, without combining their units.
window.atlasInsights = (() => {
  const id = key => document.getElementById(key);
  const number = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 4, minimumFractionDigits: 4 });
  const short = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 2 });
  const fmt = value => number.format(value);
  const signed = value => (value < 0 ? '−' : '+') + fmt(Math.abs(value));
  const names = {
    temperature_mean_c: 'Ortalama sıcaklık', temperature_min_c: 'En düşük sıcaklık',
    temperature_max_c: 'En yüksek sıcaklık', dewpoint_mean_c: 'Çiy noktası',
    wind_speed_mean_ms: 'Ortalama rüzgâr', wind_speed_max_ms: 'En yüksek rüzgâr',
    soil_water_layer_1_mean: 'Toprak suyu · 0–7 cm', rain_24h_nonnegative_mm: 'Son günün yağışı',
    rain_72h_nonnegative_mm: '3 günlük yağış', rain_168h_nonnegative_mm: '7 günlük yağış',
    rain_336h_nonnegative_mm: '14 günlük yağış', forest_fraction: 'Orman payı',
    shrub_fraction: 'Çalılık payı', herbaceous_fraction: 'Otsu örtü payı',
    agriculture_fraction: 'Tarım alanı payı', urban_fraction: 'Yerleşim payı',
    water_fraction: 'Su yüzeyi payı', natural_vegetation_fraction: 'Doğal örtü payı',
    elevation_mean_m: 'Ortalama yükselti', elevation_std_m: 'Yükselti değişkenliği',
    slope_mean_deg: 'Eğim', northness_mean: 'Kuzeye bakı', eastness_mean: 'Doğuya bakı',
    vegetation_30d_ndmi: '30 günlük nem indeksi', vegetation_60d_ndmi: '60 günlük nem indeksi',
    vegetation_30d_ndvi: '30 günlük yeşillik', vegetation_60d_ndvi: '60 günlük yeşillik',
    known_endpoint_lead_days: 'Tahmin süresi',
  };
  function element(tag, style, text) {
    const node = document.createElement(tag);
    node.className = style;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function segment(holder, style, start, end = start) {
    const node = element('span', style);
    node.style.left = start + '%';
    if (end !== start) node.style.width = (end - start) + '%';
    node.setAttribute('aria-hidden', 'true');
    holder.append(node);
  }
  function scale(values) {
    const min = Math.min(...values);
    const span = Math.max(...values) - min;
    return value => span ? 100 * (value - min) / span : 50;
  }

  function explain(entry) {
    const change = id('change');
    change.hidden = !entry;
    change.textContent = entry ? 'Önceki döneme göre ' +
      signed(entry.experimental_ndmi - entry.past_ndmi) + ' NDMI' : '';
    const data = entry?.explanation;
    id('explanation').hidden = !data;
    if (!data) return;
    const { top, bias, rest, range, years, count } = data;
    const { past_ndmi: past, experimental_ndmi: forecast } = entry;
    const month = new Date(entry.reference_utc).toLocaleString('tr-TR', { month: 'long', timeZone: 'UTC' });
    id('range-title').textContent = month + ' ayı ile karşılaştırma';
    const holder = id('range-chart');
    holder.replaceChildren();
    const limited = years.length < 2 || count < 4 || range[0] === range[4];
    id('range-note').textContent = '2018–2021 · ' + count + ' gözlem özeti · ' + years.length + ' yıl temsil ediliyor.';
    if (limited) {
      id('range-summary').textContent = 'Karşılaştırma için yeterli farklı gözlem yok.';
      if (range.length) holder.append(element('span', 'fine', 'Kayıt aralığı ' + fmt(range[0]) + ' – ' + fmt(range[4])));
    } else {
      const [min, low, middle, high, max] = range;
      const pos = scale([...range, past, forecast]);
      const relative = forecast > middle ? 'üzerinde' : 'altında';
      id('range-summary').textContent = Math.abs(forecast - middle) < .00005 ?
        'Tahmin geçmiş ortancaya çok yakın.' :
        'Tahmin, geçmiş ortancanın ' + fmt(Math.abs(forecast - middle)) + ' puan ' + relative + '.';
      const ruler = element('div', 'distribution');
      segment(ruler, 'limits', pos(min), pos(max));
      segment(ruler, 'middle-half', pos(low), pos(high));
      segment(ruler, 'median', pos(middle));
      segment(ruler, 'past-marker', pos(past));
      segment(ruler, 'forecast-marker', pos(forecast));
      const labels = element('div', 'range-labels');
      ['En az', 'P25', 'Ortanca', 'P75', 'En çok'].forEach((label, i) => {
        const item = element('span', '', label);
        item.append(element('strong', '', fmt(range[i])));
        labels.append(item);
      });
      const key = element('div', 'chart-key');
      key.append(element('span', 'past-key', 'Önceki 30 gün'), element('span', 'forecast-key', 'Tahmin'),
        element('span', 'half-key', 'Orta %50'));
      holder.append(ruler, key, labels);
    }
    const largest = Math.max(...top.map(([, value]) => Math.abs(value)), 1e-9);
    id('shap-bars').replaceChildren(...top.map(([key, value]) => {
      const row = element('div', 'factor');
      const track = element('div', 'factor-track');
      const offset = 50 * value / largest;
      segment(track, value < 0 ? 'negative' : 'positive', 50 + Math.min(0, offset), 50 + Math.max(0, offset));
      row.append(element('span', '', names[key]), track, element('strong', '', signed(value)));
      return row;
    }));
    id('shap-rest').textContent = 'En güçlü dört girdiye ek olarak kalan 24 girdinin toplamı ' +
      signed(rest) + ', modelin başlangıç değeri ' + signed(bias) + ' NDMI. Değerler yuvarlanmıştır.';
  }

  function landscape(profile) {
    const road = profile?.roads;
    const show = Number.isFinite(road) && Number.isFinite(profile.edge);
    id('human').hidden = !show;
    const metric = x => (x > 0 && x < .01 ? '<0,01' : short.format(x));
    id('roads').textContent = show ? metric(road) + ' km/km²' : '';
    id('edge').textContent = show ? metric(profile.edge) + ' km' : '';
    id('history').hidden = !profile?.grid;
    const holder = id('season-bars');
    holder.replaceChildren();
    const summary = id('history-summary');
    if (!profile?.seasons) {
      summary.textContent = 'Bu hücrede geçmiş nem profili yok.';
      return;
    }
    const { summer, winter } = profile.seasons;
    summary.textContent = summer || winter ? 'Gözlenen en düşük ve en yüksek NDMI' :
      'Bu hücrenin kayıtları yaz ve kış aylarını kapsamıyor.';
    const pos = scale([summer, winter].filter(Boolean).flatMap(row => [row.min, row.max]));
    for (const [title, data] of [['Yaz', summer], ['Kış', winter]]) {
      const row = element('div', 'season');
      row.append(element('strong', '', title));
      if (data) {
        const track = element('div', 'season-track');
        segment(track, 'limits', pos(data.min), pos(data.max));
        row.append(track, element('span', '', fmt(data.min) + ' – ' + fmt(data.max)));
        row.title = data.size + ' gözlem özeti';
      } else row.append(element('span', '', 'Veri yok'));
      holder.append(row);
    }
  }

  function trend(values, chosen, label, dates, format, effis) {
    const root = id('trend');
    root.replaceChildren();
    const numbers = values.filter(Number.isFinite);
    root.hidden = !numbers.length;
    id('effis-ruler').hidden = !effis;
    if (root.hidden) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 700 58');
    svg.setAttribute('preserveAspectRatio', 'none');
    svg.setAttribute('aria-hidden', 'true');
    const draw = (tag, attrs) => {
      const node = document.createElementNS(svg.namespaceURI, tag);
      for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
      svg.append(node);
    };
    const pos = scale(numbers);
    const y = v => 48 - pos(v) * .38;
    const x = i => 50 + 100 * i;
    values.forEach((v, i) => {
      if (Number.isFinite(v) && Number.isFinite(values[i - 1])) {
        draw('line', {x1:x(i - 1), y1:y(values[i - 1]), x2:x(i), y2:y(v)});
      }
    });
    const markers = element('div','trend-markers');
    values.forEach((value, i) => {
      const marker = element('span', i === chosen ? 'current' : '');
      if (Number.isFinite(value)) {
        marker.style.top = (100 * y(value) / 58) + '%';
        marker.title = label + ' · ' + format(value);
      } else marker.className = 'no-value';
      markers.append(marker);
    });
    markers.setAttribute('aria-hidden', 'true');
    root.append(svg, markers);
    const caption = element('div', 'trend-caption');
    caption.append(element('strong', '', label), element('span', '', format(Math.min(...numbers)) +
      ' – ' + format(Math.max(...numbers))));
    root.append(caption);
    const axis = element('div', 'trend-axis');
    axis.setAttribute('aria-hidden', 'true');
    dates.forEach((date, i) => axis.append(element('span', i === chosen ? 'current' : '', date.slice(-2))));
    root.append(axis);
  }

  // Resolve clipped polygons locally in the offline and Pages versions.
  function lookup(grid, point) {
    const x = point.longitude, y = point.latitude;
    function ring(points) {
      let inside = false;
      for (let i = 1; i < points.length; i++) {
        const [a,b] = points[i-1], [c,d] = points[i];
        if (x >= Math.min(a,c) && x <= Math.max(a,c) && y >= Math.min(b,d) && y <= Math.max(b,d) &&
          Math.abs((x-a)*(d-b)-(y-b)*(c-a)) < 1e-14) return 2;
        if ((b > y) !== (d > y) && x < (c-a)*(y-b)/(d-b)+a) inside = !inside;
      }
      return inside ? 1 : 0;
    }
    let result;
    for (const [geometry, profile] of Object.values(grid)) {
      const polygons = geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates;
      if (polygons.some(([shell, ...holes]) => ring(shell) && !holes.some(h => ring(h) === 1))) {
        if (result) return { state: 'multiple_support_cells' };
        result = profile;
      }
    }
    return result ?? { state: 'outside_supported_area' };
  }

  function parseLink(hash, dates) {
    const params = new URLSearchParams(hash.slice(1));
    if (!['lat', 'lon', 'day'].every(key => params.getAll(key).length === 1) ||
        !['lat', 'lon'].every(key => /^\d{1,2}(\.\d{1,8})?$/.test(params.get(key)))) return;
    const latitude = Number(params.get('lat')), longitude = Number(params.get('lon'));
    if (latitude < 34.3 || latitude > 41.4 || longitude < 24.3 || longitude > 38) return;
    return { point: { latitude, longitude, name:'Paylaşılan konum' }, index: dates.indexOf(params.get('day')) };
  }
  function sharing(selection) {
    const button = id('share');
    const qr = id('qr');
    const address = id('share-url');
    button.hidden = false;
    const published = 'https://enesgocek.github.io/wildfire-risk-prediction/';
    function drawCode(value) {
      qr.replaceChildren();
      if (!window.qrcode) return;
      const code = window.qrcode(0, 'M');
      code.addData(value);
      code.make();
      qr.innerHTML = code.createSvgTag({ scalable: true });
    }
    button.onclick = async () => {
      const { latitude, longitude, day } = selection();
      const hash = '#lat=' + latitude.toFixed(6) + '&lon=' + longitude.toFixed(6) + '&day=' + day;
      const local = ['127.0.0.1','localhost','[::1]'].includes(location.hostname);
      const file = location.protocol === 'file:';
      const base = file ? '' : location.origin + location.pathname;
      address.value = base + hash;
      id('sharing-location').textContent = id('location-name').textContent + ' · ' + id('date-label').textContent;
      id('copy-result').textContent = '';
      const info = id('share-info');
      const offline = local || file;
      info.textContent = local ? 'QR kodu koordinat ve gün içerir. Aşağıdaki bağlantı sadece bu bilgisayarda çalışır.' :
        file ? 'QR kodu koordinat ve gün içerir. Konum kodunu aynı sunumun adresine ekleyebilirsin.' :
        'QR kodu bu konumu ve günü Atlas’ta açar.';
      drawCode(offline ? 'Orman Atlasi | ' + latitude.toFixed(6) + ', ' + longitude.toFixed(6) +
        ' | ' + day : address.value);
      id('sharing').showModal();
      if (!local || !window.isSecureContext) return;
      // Never send the point to a QR service or advertise an unverified public site.
      try {
        const response = await fetch(published + 'atlas-v2.json', {
          credentials:'omit', referrerPolicy:'no-referrer', redirect:'error', cache:'no-store',
          signal: AbortSignal.timeout(3500),
        });
        if (!response.ok) return;
        const { first, last } = await response.json();
        if (!id('sharing').open || address.value !== base + hash || !(first <= day && day <= last)) return;
        drawCode(published + hash);
        info.textContent = 'QR kodu örnek takvimli sunumu açar. Aşağıdaki bağlantı bu bilgisayardaki Atlas içindir.';
      } catch {
        // Local coordinate sharing works without a network connection.
      }
    };
    id('copy-url').onclick = async () => {
      try {
        await navigator.clipboard.writeText(address.value);
        id('copy-result').textContent = 'Kopyalandı';
      } catch {
        address.select();
        id('copy-result').textContent = 'Seçili metni kopyalayabilirsin.';
      }
    };
  }
  return { explain, landscape, trend, lookup, parseLink, sharing };
})();
