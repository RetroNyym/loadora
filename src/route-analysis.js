let routeMap;
let routeLayers;
let mappingLibrary;
let listingGeography;
let geographyRequest;

async function initRouteAnalysis() {
  const panel = document.getElementById('routeAnalysis');
  const form = document.getElementById('routeAnalysisForm');
  const feedback = document.getElementById('routeAnalysisFeedback');
  const submit = form.querySelector('[type="submit"]');
  panel.style.display = '';

  try {
    const geography = await loadGeography();
    listingGeography = geography;
    for (const [city, district] of [
      ['loadFrom', 'loadFromDistrict'], ['loadTo', 'loadToDistrict'],
      ['vehicleCity', 'vehicleDistrict'], ['vehicleFilterCity', 'vehicleFilterDistrict']
    ]) {
      const cityInput = document.getElementById(city);
      const districtInput = document.getElementById(district);
      districtInput.closest('[data-district-field]').hidden = false;
      setListingDistrict(city, district);
      cityInput.addEventListener('change', () => setListingDistrict(city, district));
    }
    for (const [provinceField, districtField] of [
      ['routeFromCity', 'routeFromDistrict'], ['routeToCity', 'routeToDistrict']
    ]) {
      const province = document.getElementById(provinceField);
      const district = document.getElementById(districtField);
      for (const city of TURKISH_CITIES) province.add(new Option(city, city));
      province.addEventListener('change', () => {
        district.replaceChildren(new Option('İl merkezi', ''));
        const districts = geography[province.value]?.districts || {};
        const names = Object.keys(districts).sort((a, b) => a.localeCompare(b, 'tr'));
        for (const name of names) district.add(new Option(name, name));
      });
    }
  } catch (error) {
    feedback.textContent = error.message;
    return;
  }

  submit.disabled = false;
  form.addEventListener('submit', async event => {
    event.preventDefault();
    submit.disabled = true;
    feedback.textContent = 'Güzergâh hesaplanıyor…';
    routeLayers?.clearLayers();
    try {
      const params = Object.fromEntries([...new FormData(form)].filter(([, value]) => value));
      const route = await api.analyzeRoute(params);
      const number = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 1 });
      const summary = [`Kuş uçuşu ${number.format(route.straight_line_km)} km`];
      if (route.driving) {
        summary.push(`Karayolu ${number.format(route.driving.distance_km)} km`);
        summary.push(`Yaklaşık ${number.format(route.driving.duration_minutes)} dk`);
      } else {
        summary.push('Karayolu tahmini kullanılamıyor.');
      }
      feedback.textContent = summary.join(' · ');
      try {
        await showRouteMap(route);
      } catch {
        feedback.textContent += ' Harita yüklenemedi.';
      }
    } catch (error) {
      feedback.textContent = error.message;
    } finally {
      submit.disabled = false;
    }
  });
}

function loadMappingLibrary() {
  if (!mappingLibrary) {
    mappingLibrary = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js';
      script.integrity = 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';
      script.crossOrigin = 'anonymous';
      script.onload = resolve;
      script.onerror = reject;
      document.head.append(script);
    }).catch(error => {
      mappingLibrary = null;
      throw error;
    });
  }
  return mappingLibrary;
}

async function showRouteMap(route) {
  await loadMappingLibrary();
  const mapElement = document.getElementById('routeMap');
  mapElement.style.display = '';
  if (!routeMap) {
    routeMap = L.map(mapElement, { preferCanvas: true });
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(routeMap);
    routeLayers = L.layerGroup().addTo(routeMap);
  }
  const points = route.driving?.points || [route.from, route.to];
  L.polyline(points, { color: '#f59e0b', weight: 5, dashArray: route.driving ? null : '8 8' })
    .addTo(routeLayers);
  for (const [point, label] of [[route.from, 'Kalkış'], [route.to, 'Varış']]) {
    L.circleMarker(point, { radius: 7, color: '#152437', fillColor: '#f59e0b', fillOpacity: 1 })
      .bindTooltip(label).addTo(routeLayers);
  }
  routeMap.invalidateSize();
  routeMap.fitBounds(L.latLngBounds([...points, route.from, route.to]), { padding: [24, 24], maxZoom: 12 });
}


function loadGeography() {
  return geographyRequest ??= fetch('/app/src/turkiye-geography.json').then(response => {
    if (!response.ok) throw new Error('İl ve ilçe verileri yüklenemedi.');
    return response.json();
  });
}

function setListingDistrict(cityId, districtId, selected = '') {
  if (!listingGeography) return;
  const city = document.getElementById(cityId).value;
  const district = document.getElementById(districtId);
  district.replaceChildren(new Option('İl geneli', ''));
  const names = Object.keys(listingGeography[city]?.districts || {});
  names.sort((a, b) => a.localeCompare(b, 'tr'));
  for (const name of names) district.add(new Option(name, name));
  district.value = selected || '';
}
