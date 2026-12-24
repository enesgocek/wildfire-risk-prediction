// Leaflet view. The planner owns selection, calendar and data requests.
function createAtlasMap({ places, initialPlace, presentation, placeDirectory, onSelect }) {
  const byId = id => document.getElementById(id);
  const L = window.L;
  if (!L) return undefined;

  const mapArea = [[34.3, 24.3], [41.4, 38.0]];
  const cityPins = new Map();
  let cellOutline;
  let cellGeometry;
  let activePin;

  const map = L.map('map', {
    zoomSnap: 0, zoomDelta: 1, maxZoom: presentation ? 10 : 17, scrollWheelZoom: true,
    attributionControl: false, zoomControl: false, maxBounds: mapArea,
    zoomAnimation: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    maxBoundsViscosity: 0.9,
  });

  function renderDistrictLabels(group, directory) {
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
      if (!context) marker.on('click', () => onSelect(point, 'custom', 12));
    }
  }

  function addMapLayers(sea) {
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
      byId('map-legend').classList.toggle('street-legend', detailed);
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
      renderDistrictLabels(labels, [...directory, ...neighbors]);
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
    }).catch(() => { byId('road-key').hidden = true; });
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

  map.createPane('roadLines').style.zIndex = 330;
  map.createPane('streetTiles').style.zIndex = 350;
  const gridPane = map.createPane('historyGrid');
  gridPane.style.zIndex = 365;
  gridPane.style.pointerEvents = 'none';
  map.createPane('provinceLines').style.zIndex = 375;
  const provinces = presentation ? Promise.resolve(presentation.provinces) :
    fetch('/atlas-provinces.json').then(response => {
      if (!response.ok) throw new Error('province boundaries');
      return response.json();
    });
  provinces.then(overlay => {
    const style = { pane: 'provinceLines', interactive: false, smoothFactor: .6 };
    L.geoJSON(overlay, {
      ...style, color: '#fff', weight: 5, opacity: .94, fill: false, className: 'province-halo',
    }).addTo(map);
    L.geoJSON(overlay, {
      ...style, color: '#085858', weight: 2.5, opacity: 1,
      fillColor: '#085858', fillOpacity: .08, className: 'province-outline',
    }).addTo(map);
    byId('province-key').hidden = false;
  }).catch(() => { byId('province-key').hidden = true; });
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
        className: 'city-pin city-' + key + (initialPlace === point ? ' selected' : ''), html: tag,
        iconSize: [88, 48], iconAnchor: [44, 48],
      }),
      title: point.name, alt: point.name, riseOnHover: true, bubblingMouseEvents: false,
    }).addTo(map);
    marker.on('click', () => onSelect(point, key, 10));
    cityPins.set(key, marker);
  }
  const sea = L.marker([35.7, 30.5], {
    interactive: false, keyboard: false,
    icon: L.divIcon({ className: 'atlas-label sea-label', html: 'AKDENİZ', iconSize: [90, 16], iconAnchor: [45, 8] }),
  });
  activePin = L.circleMarker([initialPlace.latitude, initialPlace.longitude], {
    radius: 7, color: '#ffffff', weight: 3, fillColor: '#03634e', fillOpacity: 1, interactive: false,
  }).addTo(map);
  map.on('click', ({ latlng }) => onSelect({
    name: 'Haritadaki nokta', latitude: Number(latlng.lat.toFixed(6)), longitude: Number(latlng.lng.toFixed(6)),
  }, 'custom'));
  byId('reset-map').addEventListener('click', fit);
  fit();
  addMapLayers(sea);
  const expand = byId('expand-map');
  function expandMap(enabled) {
    document.body.classList.toggle('map-expanded', enabled);
    expand.setAttribute('aria-pressed', String(enabled));
    expand.title = enabled ? 'Haritayı küçült' : 'Haritayı büyüt';
    expand.setAttribute('aria-label', expand.title);
    for (const sibling of document.querySelectorAll('.topbar, #planner > :not(.workspace), #day-detail, .footer, .skip')) {
      sibling.inert = enabled;
    }
    if (navigated) resizeMap();
    else fit();
  }
  expand.addEventListener('click', () => expandMap(!document.body.classList.contains('map-expanded')));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && document.body.classList.contains('map-expanded')) {
      expandMap(false);
      expand.focus({ preventScroll: true });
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

  const toggle = byId('grid-toggle');
  const preview = byId('grid-preview');
  let gridLayer, shapes, profile, loading, highlight;
  toggle.hidden = false;
  function paintProfile() {
    const enabled = toggle.getAttribute('aria-pressed') === 'true';
    preview.hidden = !enabled;
    highlight?.remove();
    if (!enabled) return;
    if (!shapes || loading) {
      preview.textContent = 'Nem profili yükleniyor…';
      return;
    }
    const shape = shapes[profile?.grid];
    if (!shape) {
      preview.textContent = '2.389 hücre · Çizgili alanda bir nokta seç';
      return;
    }
    highlight = L.geoJSON(shape, {
      interactive: false, color: '#135378', weight: 2.5, fillOpacity: .22,
    }).addTo(map).bringToBack();
    const text = value => value.toLocaleString('tr-TR', { maximumFractionDigits: 3 });
    const range = data => data ? text(data.min) + ' – ' + text(data.max) : 'veri yok';
    preview.replaceChildren();
    for (const item of ['NDMI · 2018–23', 'Yaz ' + range(profile.seasons.summer),
      'Kış ' + range(profile.seasons.winter)]) {
      const label = document.createElement('span');
      label.textContent = item;
      preview.append(label);
    }
  }
  toggle.addEventListener('click', async () => {
    const enable = toggle.getAttribute('aria-pressed') !== 'true';
    toggle.setAttribute('aria-pressed', String(enable));
    if (!enable) {
      gridLayer?.remove();
      paintProfile();
      return;
    }
    if (!gridLayer) {
      toggle.disabled = true;
      paintProfile();
      try {
        if (presentation) {
          shapes = Object.fromEntries(Object.entries(presentation.grid)
            .filter(([, [, row]]) => row.seasons).map(([key, [geometry]]) => [key, geometry]));
        } else {
          const response = await fetch('/grid.json');
          if (!response.ok) throw new Error('grid');
          shapes = await response.json();
        }
        const renderer = L.canvas({pane:'historyGrid'});
        gridLayer = L.geoJSON(Object.values(shapes), {
          renderer, pane:'historyGrid', interactive:false, color:'#27567d', weight:.9,
          opacity:.62, fillColor:'#5997bd', fillOpacity:.13, smoothFactor:.3,
        });
      } catch {
        toggle.setAttribute('aria-pressed', 'false');
        preview.textContent = 'Nem profili yüklenemedi. Tekrar deneyebilirsin.';
        return;
      } finally {
        toggle.disabled = false;
      }
    }
    if (toggle.hidden) {
      toggle.setAttribute('aria-pressed', 'false');
      paintProfile();
      return;
    }
    gridLayer.addTo(map);
    paintProfile();
  });
  return {
    showProfile(next, pending) {
      profile = next;
      loading = pending;
      paintProfile();
    },
    select(point, province, zoom) {
      for (const [city, marker] of cityPins) {
        marker.getElement()?.classList.toggle('selected', city === province);
        marker.setZIndexOffset(city === province ? 200 : 0);
      }
      const position = [point.latitude, point.longitude];
      activePin.setLatLng(position);
      if (zoom !== undefined) map.setView(position, zoom, { animate: false });
    },
    showCell(geometry) {
      if (geometry === cellGeometry) return;
      cellGeometry = geometry;
      cellOutline?.remove();
      cellOutline = geometry ? L.geoJSON(geometry, {
        interactive: false, color: '#153f63', weight: 2, fillOpacity: 0.16,
      }).addTo(map).bringToBack() : undefined;
      updatePinSize();
    },
  };
}
