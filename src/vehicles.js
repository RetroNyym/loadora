const vehiclePageSize = 20;
const vehicleStates = {
  available: 'Müsait',
  busy: 'Meşgul',
  maintenance: 'Bakımda',
  inactive: 'Yayında değil'
};
const vehicleLists = {
  public: { results: 'vehicleResults', more: 'vehicleMore', page: 1, revision: 0 },
  mine: { results: 'myVehicleResults', more: 'myVehicleMore', page: 1, revision: 0 }
};

function initVehicles() {
  const nav = document.getElementById('vehiclesNav');
  nav.hidden = false;
  for (const id of ['vehicleFilterCity', 'vehicleCity']) {
    const select = document.getElementById(id);
    for (const city of TURKISH_CITIES) select.add(new Option(city, city));
  }
  const vehicleType = document.getElementById('vehicleType');
  for (const option of document.getElementById('loadVehicle').options) vehicleType.add(option.cloneNode(true));

  document.getElementById('vehicleSearch').addEventListener('submit', event => {
    event.preventDefault();
    refreshVehicles();
  });
  document.getElementById('vehicleForm').addEventListener('submit', publishVehicle);
  for (const [kind, list] of Object.entries(vehicleLists)) {
    document.getElementById(list.more).addEventListener('click', () => fetchVehiclePage(kind));
  }
}

function resetVehicleList(kind) {
  const list = vehicleLists[kind];
  list.revision++;
  list.page = 1;
  document.getElementById(list.results).replaceChildren();
  document.getElementById(list.more).hidden = true;
}

function refreshVehicles() {
  resetVehicleList('public');
  fetchVehiclePage('public');
  refreshMyVehicles();
}

function refreshMyVehicles() {
  const section = document.getElementById('myVehicles');
  section.hidden = !state.account;
  resetVehicleList('mine');
  if (state.account && state.currentView === 'vehicles') fetchVehiclePage('mine');
}

async function fetchVehiclePage(kind) {
  const list = vehicleLists[kind];
  const revision = list.revision;
  const mine = kind === 'mine';
  const results = document.getElementById(list.results);
  const more = document.getElementById(list.more);
  const feedback = document.getElementById('vehicleFeedback');
  more.disabled = true;
  try {
    const params = { page: list.page, page_size: vehiclePageSize };
    if (!mine) {
      for (const [key, value] of new FormData(document.getElementById('vehicleSearch'))) {
        if (value) params[key] = value;
      }
    }
    const vehicles = mine ? await api.getMyVehicles(params) : await api.searchVehicles(params);
    if (revision !== list.revision) return;
    if (!mine) feedback.textContent = list.page === 1 && !vehicles.length ? 'Uygun araç bulunamadı.' : '';
    for (const vehicle of vehicles) {
      const id = String(vehicle.id);
      if ([...results.children].some(card => card.dataset.vehicleId === id)) continue;
      results.append(renderVehicle(vehicle, mine));
    }
    list.page++;
    more.hidden = vehicles.length < vehiclePageSize;
  } catch (error) {
    if (revision !== list.revision) return;
    if (mine) showToast(error.message, 'error');
    else feedback.textContent = error.message;
    more.hidden = false;
  } finally {
    if (revision === list.revision) more.disabled = false;
  }
}

function renderVehicle(vehicle, mine) {
  const card = document.createElement('article');
  card.className = 'load-card';
  card.dataset.vehicleId = String(vehicle.id);
  const title = document.createElement('h3');
  title.textContent = mine ? `${vehicle.plate} · ${vehicle.vehicle_type}` : vehicle.vehicle_type;
  const route = document.createElement('p');
  route.textContent = `${[vehicle.current_city, vehicle.current_district].filter(Boolean).join(' / ') || 'İl belirtilmemiş'} · ${vehicle.capacity_ton == null ? 'Kapasite belirtilmemiş' : `${vehicle.capacity_ton} ton`}`;
  const features = document.createElement('p');
  features.textContent = [
    vehicleStates[vehicle.status],
    vehicle.is_available_for_return && 'Dönüş yüküne uygun',
    vehicle.has_refrigeration && 'Soğutmalı',
    vehicle.has_adr && 'ADR belgeli'
  ].filter(Boolean).join(' · ');
  card.append(title, route, features);
  if (mine) {
    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'btn btn-ghost';
    const available = vehicle.status === 'available';
    toggle.textContent = available ? 'Yayından kaldır' : 'Müsait olarak yayınla';
    toggle.addEventListener('click', async () => {
      toggle.disabled = true;
      try {
        await api.updateVehicle(vehicle.id, { status: available ? 'inactive' : 'available' });
        refreshVehicles();
      } catch (error) {
        showToast(error.message, 'error');
        toggle.disabled = false;
      }
    });
    card.append(toggle);
  }
  return card;
}

async function publishVehicle(event) {
  event.preventDefault();
  if (!api.token) {
    document.getElementById('accountDialog').showModal();
    return;
  }
  const form = event.currentTarget;
  const submit = form.querySelector('[type="submit"]');
  const data = new FormData(form);
  submit.disabled = true;
  try {
    await api.createVehicle({
      plate: data.get('plate').trim().toLocaleUpperCase('tr'),
      vehicle_type: data.get('vehicle_type'),
      current_city: data.get('current_city'),
      current_district: data.get('current_district') || null,
      capacity_ton: Number(data.get('capacity_ton')),
      is_available_for_return: data.has('is_available_for_return'),
      has_refrigeration: data.has('has_refrigeration'),
      has_adr: data.has('has_adr')
    });
    form.reset();
    setListingDistrict('vehicleCity', 'vehicleDistrict');
    refreshVehicles();
    showToast('Araç ilanı yayınlandı.', 'success');
  } catch (error) {
    if (error.status === 401) {
      clearWebSession();
      document.getElementById('accountDialog').showModal();
    }
    showToast(error.message, 'error');
  } finally {
    submit.disabled = false;
  }
}
