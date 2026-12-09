/* ============================================
   LOADORA — Application Logic v2.0
   Premium Dark Dashboard
   ============================================ */

const TURKISH_CITIES = ["Adana","Adıyaman","Afyonkarahisar","Ağrı","Aksaray","Amasya","Ankara","Antalya","Ardahan","Artvin","Aydın","Balıkesir","Bartın","Batman","Bayburt","Bilecik","Bingöl","Bitlis","Bolu","Burdur","Bursa","Çanakkale","Çankırı","Çorum","Denizli","Diyarbakır","Düzce","Edirne","Elazığ","Erzincan","Erzurum","Eskişehir","Gaziantep","Giresun","Gümüşhane","Hakkâri","Hatay","Iğdır","Isparta","İstanbul","İzmir","Kahramanmaraş","Karabük","Karaman","Kars","Kastamonu","Kayseri","Kırıkkale","Kırklareli","Kırşehir","Kilis","Kocaeli","Konya","Kütahya","Malatya","Manisa","Mardin","Mersin","Muğla","Muş","Nevşehir","Niğde","Ordu","Osmaniye","Rize","Sakarya","Samsun","Siirt","Sinop","Sivas","Şanlıurfa","Şırnak","Tekirdağ","Tokat","Trabzon","Tunceli","Uşak","Van","Yalova","Yozgat","Zonguldak"].sort((a,b) => a.localeCompare(b, 'tr'));

const DEMO_LOADS = [
  { id: 1, from: 'İstanbul', to: 'Ankara', type: 'Tekstil', weight: 18, date: '2026-12-10', deliveryDate: '2026-12-12', vehicle: 'Tır', price: 22000, status: 'active', source: 'manual', description: 'Parça tekstil yükü, ambalajlı.' },
  { id: 2, from: 'İzmir', to: 'Gaziantep', type: 'Gıda', weight: 22, date: '2026-12-09', deliveryDate: '2026-12-11', vehicle: 'Frigorifik', price: 35000, status: 'active', source: 'user', description: 'Soğuk zincir gıda, -18 derece.' },
  { id: 3, from: 'Bursa', to: 'Antalya', type: 'Mobilya', weight: 12, date: '2026-12-11', deliveryDate: '2026-12-14', vehicle: 'Tır', price: 18000, status: 'active', source: 'manual', description: 'Ev mobilyası, dikkatli taşıma.' },
  { id: 4, from: 'Konya', to: 'İstanbul', type: 'Gıda', weight: 25, date: '2026-12-08', deliveryDate: '2026-12-10', vehicle: 'Tır', price: 28000, status: 'active', source: 'partner', description: 'Un ve tahıl yükü.' },
  { id: 5, from: 'Ankara', to: 'İzmir', type: 'İnşaat', weight: 30, date: '2026-12-12', deliveryDate: '2026-12-15', vehicle: 'Lowbed', price: 42000, status: 'pending', source: 'manual', description: 'Demir çelik malzeme.' },
  { id: 6, from: 'Adana', to: 'Trabzon', type: 'Genel Kargo', weight: 15, date: '2026-12-13', deliveryDate: '2026-12-16', vehicle: 'Kamyon', price: 32000, status: 'active', source: 'user', description: 'Karışık genel kargo.' },
  { id: 7, from: 'Mersin', to: 'Konya', type: 'Kimyasal', weight: 20, date: '2026-12-09', deliveryDate: '2026-12-11', vehicle: 'Tanker', price: 26000, status: 'active', source: 'partner', description: 'Sıvı kimyasal, ADR belgeli.' },
  { id: 8, from: 'Samsun', to: 'Bursa', type: 'Gıda', weight: 18, date: '2026-12-14', deliveryDate: '2026-12-17', vehicle: 'Tır', price: 24000, status: 'active', source: 'manual', description: 'Fındık ve kuruyemiş.' },
  { id: 9, from: 'Gaziantep', to: 'İstanbul', type: 'Tekstil', weight: 14, date: '2026-12-10', deliveryDate: '2026-12-12', vehicle: 'Tır', price: 20000, status: 'completed', source: 'user', description: 'Halı ve kilim yükü.' },
  { id: 10, from: 'Denizli', to: 'Ankara', type: 'Tekstil', weight: 16, date: '2026-12-15', deliveryDate: '2026-12-18', vehicle: 'Kamyon', price: 17000, status: 'active', source: 'manual', description: 'Havlu ve nevresim.' },
  { id: 11, from: 'Kayseri', to: 'İzmir', type: 'Mobilya', weight: 20, date: '2026-12-11', deliveryDate: '2026-12-14', vehicle: 'Tır', price: 25000, status: 'active', source: 'partner', description: 'Ofis mobilyası, montaj dahil.' },
  { id: 12, from: 'Trabzon', to: 'Adana', type: 'Genel Kargo', weight: 10, date: '2026-12-16', deliveryDate: '2026-12-19', vehicle: 'Kamyonet', price: 14000, status: 'pending', source: 'user', description: 'Elektronik eşya, kırılgan.' },
  { id: 13, from: 'İstanbul', to: 'Mersin', type: 'Otomotiv', weight: 8, date: '2026-12-12', deliveryDate: '2026-12-14', vehicle: 'Lowbed', price: 30000, status: 'active', source: 'manual', description: 'Otomobil taşıma, 3 araç.' },
  { id: 14, from: 'Antalya', to: 'Samsun', type: 'Gıda', weight: 24, date: '2026-12-13', deliveryDate: '2026-12-16', vehicle: 'Frigorifik', price: 38000, status: 'active', source: 'partner', description: 'Meyve-sebze, soğuk zincir.' },
  { id: 15, from: 'Eskişehir', to: 'Hatay', type: 'İnşaat', weight: 28, date: '2026-12-14', deliveryDate: '2026-12-17', vehicle: 'Tır', price: 34000, status: 'active', source: 'manual', description: 'Seramik ve granit.' },
  { id: 16, from: 'Manisa', to: 'Erzurum', type: 'Genel Kargo', weight: 12, date: '2026-12-15', deliveryDate: '2026-12-19', vehicle: 'Kamyon', price: 28000, status: 'pending', source: 'user', description: 'Tarım makineleri yedek parça.' },
  { id: 17, from: 'Şanlıurfa', to: 'İstanbul', type: 'Gıda', weight: 22, date: '2026-12-09', deliveryDate: '2026-12-11', vehicle: 'Tır', price: 27000, status: 'active', source: 'partner', description: 'Buğday ve arpa.' },
  { id: 18, from: 'Kocaeli', to: 'Diyarbakır', type: 'Kimyasal', weight: 18, date: '2026-12-16', deliveryDate: '2026-12-19', vehicle: 'Tanker', price: 36000, status: 'active', source: 'manual', description: 'Boya ve solvent, ADR.' },
  { id: 19, from: 'Sakarya', to: 'Muğla', type: 'Otomotiv', weight: 6, date: '2026-12-11', deliveryDate: '2026-12-13', vehicle: 'Kamyon', price: 19000, status: 'completed', source: 'user', description: 'Motosiklet sevkiyatı.' },
  { id: 20, from: 'Zonguldak', to: 'Ankara', type: 'İnşaat', weight: 35, date: '2026-12-10', deliveryDate: '2026-12-13', vehicle: 'Tır', price: 21000, status: 'active', source: 'manual', description: 'Çimento yükü, dökme.' },
  { id: 21, from: 'İzmir', to: 'Van', type: 'Genel Kargo', weight: 16, date: '2026-12-17', deliveryDate: '2026-12-21', vehicle: 'Tır', price: 45000, status: 'active', source: 'partner', description: 'Karışık ticari mal.' },
  { id: 22, from: 'Malatya', to: 'İstanbul', type: 'Gıda', weight: 20, date: '2026-12-12', deliveryDate: '2026-12-14', vehicle: 'Tır', price: 26000, status: 'active', source: 'user', description: 'Kayısı konservesi.' },
  { id: 23, from: 'Tekirdağ', to: 'Sivas', type: 'Tekstil', weight: 14, date: '2026-12-18', deliveryDate: '2026-12-21', vehicle: 'Kamyon', price: 23000, status: 'pending', source: 'manual', description: 'Giyim kolisi, 120 paket.' },
  { id: 24, from: 'Aydın', to: 'Ordu', type: 'Gıda', weight: 19, date: '2026-12-13', deliveryDate: '2026-12-16', vehicle: 'Tır', price: 33000, status: 'active', source: 'partner', description: 'Zeytinyağı, varilli.' }
];

const DEMO_SOURCES = [
  { id: 1, name: 'Manuel Ekleme', type: 'Kullanıcı', icon: 'fa-pen', color: 'blue', loads: 10, active: true, lastScan: '—' },
  { id: 2, name: 'Kullanıcı İlanları', type: 'Topluluk', icon: 'fa-users', color: 'green', loads: 7, active: true, lastScan: '5 dk önce' },
  { id: 3, name: 'İş Ortakları', type: 'B2B', icon: 'fa-handshake', color: 'purple', loads: 7, active: true, lastScan: '12 dk önce' },
  { id: 4, name: 'Açık API', type: 'Entegrasyon', icon: 'fa-plug', color: 'orange', loads: 0, active: false, lastScan: 'Yapılandırılmadı' }
];

const DEMO_NOTIFICATIONS = [
  { id: 1, type: 'success', title: 'Yeni ilan eklendi', desc: 'İstanbul → Ankara, Tekstil — 18 ton', time: '2 dakika önce', unread: true },
  { id: 2, type: 'info', title: 'Güzergâh güncellemesi', desc: 'İzmir → Gaziantep güzergâhında 3 yeni ilan', time: '15 dakika önce', unread: true },
  { id: 3, type: 'warning', title: 'Kaynak uyarısı', desc: 'Açık API kaynağı yapılandırılmadı', time: '1 saat önce', unread: true },
  { id: 4, type: 'success', title: 'İlan tamamlandı', desc: 'Gaziantep → İstanbul ilanı başarıyla teslim edildi', time: '3 saat önce', unread: false },
  { id: 5, type: 'info', title: 'Sistem güncellemesi', desc: 'LOADORA v2.0 premium dashboard aktif', time: '1 gün önce', unread: false }
];

const VIEW_NAMES = {
  dashboard: 'Genel Bakış',
  loads: 'Yük Merkezi',
  routes: 'Güzergâhlar',
  vehicles: 'Boş Araçlar',
  addload: 'İlan Ekle',
  sources: 'Veri Kaynakları',
  favorites: 'Favoriler',
  notifications: 'Bildirimler',
  messages: 'Mesajlar',
  admin: 'Yönetim Paneli',
  settings: 'Ayarlar'
};

const STORAGE_KEY = sharedWeb ? 'loadora.web.favorites.v1' : 'loadora.local.v1';
function readLocalState() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
    if (data && Array.isArray(data.loads) && Array.isArray(data.favorites)) return data;
  } catch (error) { console.warn('LOADORA storage read failed', error); }
  return { loads: [], favorites: [] };
}
const savedState = readLocalState();
function persistLocalState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({loads: sharedWeb ? [] : state.loads, favorites: [...state.favorites]}));
    return true;
  } catch (error) {
    showToast('Yerel kayıt başarısız. Depolama alanını kontrol edin.', 'error');
    return false;
  }
}
let state = {
  loads: sharedWeb ? [] : savedState.loads,
  favorites: new Set(savedState.favorites),
  notifications: [],
  currentView: 'dashboard',
  filters: { from: '', to: '', type: '', status: '' },
  tableSearch: '',
  account: null,
  editingLoadId: null,
  loadRevision: 0
};

/* ============================================
   INIT
   ============================================ */
document.addEventListener('DOMContentLoaded', () => {
  setTopbarDate();
  initNavigation();
  initFilters();
  initForms();
  initModal();
  initSearch();
  initTableSearch();
  populateCitySelects();
  renderDashboard();
  renderLoadsTable();
  renderRoutes();
  renderSources();
  renderNotifications();
  updateCounts();
  if (sharedWeb) {
    initVehicles();
    initCommunication();
    initAdmin();
    initRouteAnalysis();
    initSharedWeb();
  }
});

function setTopbarDate() {
  const months = ['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'];
  const now = new Date();
  document.getElementById('topbarDate').textContent =
    `${now.getDate()} ${months[now.getMonth()]} ${now.getFullYear()}`;
}

/* ============================================
   NAVIGATION
   ============================================ */
function initNavigation() {
  document.querySelectorAll('[data-view]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const view = e.currentTarget.dataset.view;
      switchView(view);
    });
  });
}

function switchView(view) {
  state.currentView = view;

  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  const target = document.getElementById(`view-${view}`);
  if (target) target.classList.add('active');

  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const navBtn = document.querySelector(`.nav-item[data-view="${view}"]`);
  if (navBtn) navBtn.classList.add('active');

  document.getElementById('breadcrumbView').textContent = VIEW_NAMES[view] || view;

  if (view === 'favorites') renderFavorites();
  if (view === 'loads') renderLoadsTable();
  if (view === 'vehicles') refreshVehicles();
  if (sharedWeb && view === 'admin') refreshAdmin(true);
  if (sharedWeb && (view === 'messages' || view === 'notifications')) refreshCommunication(view);
}

/* ============================================
   POPULATE CITY SELECTS
   ============================================ */
function populateCitySelects() {
  const selects = ['filterFrom', 'filterTo', 'loadFrom', 'loadTo'];
  selects.forEach(id => {
    const sel = document.getElementById(id);
    if (!sel) return;
    const firstOpt = sel.querySelector('option');
    sel.innerHTML = '';
    if (firstOpt) sel.appendChild(firstOpt);
    TURKISH_CITIES.forEach(city => {
      const opt = document.createElement('option');
      opt.value = city;
      opt.textContent = city;
      sel.appendChild(opt);
    });
  });
}

/* ============================================
   DASHBOARD
   ============================================ */
function renderDashboard() {
  const activeLoads = state.loads.filter(l => l.status === 'active');
  const cities = new Set();
  state.loads.forEach(l => { cities.add(l.from); cities.add(l.to); });

  document.getElementById('statTotalLoads').textContent = state.loads.length;
  document.getElementById('statActiveRoutes').textContent = getRoutes().length;
  document.getElementById('statCities').textContent = cities.size;
  document.getElementById('statSources').textContent = DEMO_SOURCES.filter(s => s.active).length;

  const recent = [...state.loads].sort((a, b) => b.id - a.id).slice(0, 8);
  const tbody = document.getElementById('dashRecentLoads');
  tbody.innerHTML = recent.map(load => `
    <tr onclick="openLoadModal(${load.id})">
      <td><span class="table-id">#L${String(load.id).padStart(4, '0')}</span></td>
      <td>
        <span class="table-route">
          <span class="dot-from"></span>${escapeHtml(load.from)}
          <span class="arrow"><i class="fas fa-arrow-right"></i></span>
          <span class="dot-to"></span>${escapeHtml(load.to)}
        </span>
      </td>
      <td>${escapeHtml(load.type)}</td>
      <td>${escapeHtml(load.weight)} ton</td>
      <td>${formatDate(load.date)}</td>
      <td><span class="status-badge ${escapeHtml(load.status)}">${statusLabel(load.status)}</span></td>
      <td><span class="table-price">${load.price ? formatPrice(load.price) : '—'}</span></td>
      <td class="table-actions-cell">
        <button onclick="event.stopPropagation();toggleFavorite(${load.id})" title="Favori">
          <i class="fas fa-star"></i>
        </button>
      </td>
    </tr>
  `).join('');

  const routes = getRoutes().sort((a, b) => b.count - a.count).slice(0, 5);
  document.getElementById('dashPopularRoutes').innerHTML = routes.map(r => `
    <div class="route-item">
      <span class="route-name"><i class="fas fa-arrow-right"></i> ${escapeHtml(r.from)} → ${escapeHtml(r.to)}</span>
      <span class="route-count">${r.count} ilan</span>
    </div>
  `).join('');

  document.getElementById('dashSourceStatus').innerHTML = DEMO_SOURCES.map(s => `
    <div class="source-status-item">
      <div class="source-status-info">
        <div class="source-status-icon" style="background:var(--${s.color === 'blue' ? 'blue-bg' : s.color === 'green' ? 'green-bg' : s.color === 'purple' ? 'purple-bg' : 'orange-bg'});color:var(--${s.color === 'blue' ? 'blue' : s.color})">
          <i class="fas ${s.icon}"></i>
        </div>
        <div>
          <div class="source-status-name">${s.name}</div>
          <div class="source-status-desc">${s.loads} ilan · ${s.lastScan}</div>
        </div>
      </div>
      <span class="status-badge ${s.active ? 'active' : 'expired'}">${s.active ? 'Aktif' : 'Pasif'}</span>
    </div>
  `).join('');
}

/* ============================================
   LOADS TABLE
   ============================================ */
function renderLoadsTable() {
  const filtered = getFilteredLoads();
  const tbody = document.getElementById('loadsTableBody');
  document.getElementById('loadTableCount').textContent = `${filtered.length} ilan gösteriliyor`;

  if (filtered.length === 0) {
    tbody.innerHTML = `<tr><td colspan="12" style="text-align:center;padding:40px;color:var(--text-muted)">İlan bulunamadı</td></tr>`;
    return;
  }

  tbody.innerHTML = filtered.map(load => {
    const isFav = state.favorites.has(load.id);
    return `
    <tr onclick="openLoadModal(${load.id})">
      <td><span class="table-id">#L${String(load.id).padStart(4, '0')}</span></td>
      <td><span class="status-badge ${escapeHtml(load.status)}">${statusLabel(load.status)}</span></td>
      <td><span class="table-route"><span class="dot-from"></span>${escapeHtml(load.from)}</span></td>
      <td><span class="table-route"><span class="dot-to"></span>${escapeHtml(load.to)}</span></td>
      <td>${formatDate(load.date)}</td>
      <td>${load.deliveryDate ? formatDate(load.deliveryDate) : '—'}</td>
      <td>${escapeHtml(load.type)}</td>
      <td>${escapeHtml(load.weight)} ton</td>
      <td>${escapeHtml(load.vehicle)}</td>
      <td><span class="table-price">${load.price ? formatPrice(load.price) : '—'}</span></td>
      <td>${sourceLabel(load.source)}</td>
      <td class="table-actions-cell">
        <button onclick="event.stopPropagation();toggleFavorite(${load.id})" title="Favori" class="${isFav ? 'favorited' : ''}">
          <i class="fas fa-star"></i>
        </button>
      </td>
    </tr>`;
  }).join('');
}

function getFilteredLoads() {
  let loads = state.loads.filter(l => {
    if (state.filters.from && l.from !== state.filters.from) return false;
    if (state.filters.to && l.to !== state.filters.to) return false;
    if (state.filters.type && l.type !== state.filters.type) return false;
    if (state.filters.status && l.status !== state.filters.status) return false;
    return true;
  });

  if (state.tableSearch) {
    const q = state.tableSearch.toLowerCase();
    loads = loads.filter(l =>
      l.from.toLowerCase().includes(q) ||
      l.to.toLowerCase().includes(q) ||
      l.type.toLowerCase().includes(q) ||
      l.vehicle.toLowerCase().includes(q) ||
      l.description.toLowerCase().includes(q) ||
      `#L${String(l.id).padStart(4, '0')}`.toLowerCase().includes(q)
    );
  }

  return loads;
}

/* ============================================
   FILTERS
   ============================================ */
function initFilters() {
  document.getElementById('applyFilters').addEventListener('click', () => {
    state.filters.from = document.getElementById('filterFrom').value;
    state.filters.to = document.getElementById('filterTo').value;
    state.filters.type = document.getElementById('filterType').value;
    state.filters.status = document.getElementById('filterStatus').value;
    renderLoadsTable();
    showToast('Filtreler uygulandı', 'info');
  });

  document.getElementById('clearFilters').addEventListener('click', () => {
    state.filters = { from: '', to: '', type: '', status: '' };
    document.getElementById('filterFrom').value = '';
    document.getElementById('filterTo').value = '';
    document.getElementById('filterType').value = '';
    document.getElementById('filterStatus').value = '';
    renderLoadsTable();
    showToast('Filtreler temizlendi', 'info');
  });
}

/* ============================================
   SEARCH
   ============================================ */
function initSearch() {
  const searchInput = document.getElementById('globalSearch');
  let debounce;
  searchInput.addEventListener('input', () => {
    clearTimeout(debounce);
    debounce = setTimeout(() => {
      const q = searchInput.value.toLowerCase().trim();
      if (!q) {
        state.tableSearch = '';
        if (state.currentView === 'loads') renderLoadsTable();
        return;
      }
      switchView('loads');
      state.tableSearch = q;
      renderLoadsTable();
    }, 250);
  });
}

function initTableSearch() {
  const input = document.getElementById('tableSearch');
  if (!input) return;
  let debounce;
  input.addEventListener('input', () => {
    clearTimeout(debounce);
    debounce = setTimeout(() => {
      state.tableSearch = input.value.toLowerCase().trim();
      renderLoadsTable();
    }, 200);
  });
}

/* ============================================
   ADD LOAD FORM
   ============================================ */
function initForms() {
  document.getElementById('addLoadForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const editingId = state.editingLoadId;
    const newLoad = {
      id: Math.max(0, ...state.loads.map(l => l.id)) + 1,
      from: document.getElementById('loadFrom').value,
      to: document.getElementById('loadTo').value,
      type: document.getElementById('loadType').value,
      weight: parseFloat(document.getElementById('loadWeight').value),
      date: document.getElementById('loadDate').value,
      deliveryDate: document.getElementById('loadDeliveryDate').value || null,
      vehicle: document.getElementById('loadVehicle').value,
      price: Number(document.getElementById('loadPrice').value || 0),
      status: 'active',
      source: document.getElementById('loadSource').value,
      fromDistrict: document.getElementById('loadFromDistrict').value || null,
      toDistrict: document.getElementById('loadToDistrict').value || null,
      isReturnLoad: document.getElementById('loadIsReturn').checked,
      description: document.getElementById('loadDescription').value
    };

    if (!newLoad.from || !newLoad.to || !newLoad.type || !Number.isFinite(newLoad.weight) || newLoad.weight <= 0 || !newLoad.date || (!Number.isFinite(newLoad.price) || newLoad.price < 0) || (newLoad.deliveryDate && newLoad.deliveryDate < newLoad.date)) {
      showToast('Lütfen zorunlu alanları doldurun', 'error');
      return;
    }

    if (sharedWeb) {
      if (!api.token) {
        document.getElementById('accountDialog').showModal();
        return;
      }
      const submit = e.submitter || e.target.querySelector('[type="submit"]');
      submit.disabled = true;
      try {
        const payload = {
          title: `${newLoad.from} – ${newLoad.to} · ${newLoad.type}`,
          description: newLoad.description,
          is_return_load: newLoad.isReturnLoad,
          from_city: newLoad.from,
          from_district: newLoad.fromDistrict,
          to_city: newLoad.to,
          to_district: newLoad.toDistrict,
          load_type: newLoad.type,
          weight: newLoad.weight,
          vehicle_type: newLoad.vehicle || null,
          price: newLoad.price || null,
          loading_date: `${newLoad.date}T00:00:00`,
          delivery_date: newLoad.deliveryDate ? `${newLoad.deliveryDate}T00:00:00` : null
        };
        if (editingId !== null) delete payload.title;
        if (editingId !== null && !listingGeography) {
          delete payload.from_district;
          delete payload.to_district;
        }
        const saved = editingId === null
          ? await api.createLoad(payload)
          : await api.updateLoad(editingId, payload);
        const updated = fromApiLoad(saved);
        state.loadRevision++;
        state.loads = editingId === null
          ? [updated, ...state.loads.filter(load => load.id !== updated.id)]
          : state.loads.map(load => load.id === updated.id ? updated : load);
      } catch (error) {
        if (error.status === 401) {
          clearWebSession();
          document.getElementById('accountDialog').showModal();
        }
        showToast(error.message, 'error');
        return;
      } finally {
        submit.disabled = false;
      }
    } else {
      state.loads.unshift(newLoad);
      if (!persistLocalState()) { state.loads.shift(); return; }
    }
    resetLoadForm();
    refreshLoadViews();
    showToast(editingId === null ? 'İlan başarıyla eklendi!' : 'İlan güncellendi.', 'success');
    switchView('loads');
  });

  document.getElementById('resetForm').addEventListener('click', resetLoadForm);
}

/* ============================================
   ROUTES
   ============================================ */
function getRoutes() {
  const map = {};
  state.loads.forEach(l => {
    const key = `${l.from}|${l.to}`;
    if (!map[key]) map[key] = { from: l.from, to: l.to, count: 0, totalWeight: 0 };
    map[key].count++;
    const weight = Number(l.weight);
    if (Number.isFinite(weight)) map[key].totalWeight += weight;
  });
  return Object.values(map);
}

function renderRoutes() {
  const routes = getRoutes().sort((a, b) => b.count - a.count);
  document.getElementById('routesGrid').innerHTML = routes.map(r => `
    <div class="route-card">
      <div class="route-card-header">
        <div class="route-card-cities">${escapeHtml(r.from)} <i class="fas fa-arrow-right"></i> ${escapeHtml(r.to)}</div>
        <span class="status-badge active">Aktif</span>
      </div>
      <div class="route-card-stats">
        <div class="route-stat">
          <span class="route-stat-value">${r.count}</span>
          <span class="route-stat-label">İlan Sayısı</span>
        </div>
        <div class="route-stat">
          <span class="route-stat-value">${new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 2 }).format(r.totalWeight)} t</span>
          <span class="route-stat-label">Toplam Ağırlık</span>
        </div>
      </div>
    </div>
  `).join('');
}

/* ============================================
   SOURCES
   ============================================ */
function renderSources() {
  document.getElementById('sourcesGrid').innerHTML = DEMO_SOURCES.map(s => `
    <div class="source-card">
      <div class="source-card-header">
        <div class="source-card-icon" style="background:var(--${s.color === 'blue' ? 'blue-bg' : s.color === 'green' ? 'green-bg' : s.color === 'purple' ? 'purple-bg' : 'orange-bg'});color:var(--${s.color === 'blue' ? 'blue' : s.color})">
          <i class="fas ${s.icon}"></i>
        </div>
        <div>
          <div class="source-card-title">${s.name}</div>
          <div class="source-card-type">${s.type}</div>
        </div>
      </div>
      <div class="source-card-stats">
        <div class="route-stat">
          <span class="route-stat-value">${s.loads}</span>
          <span class="route-stat-label">İlan</span>
        </div>
        <div class="route-stat">
          <span class="route-stat-value" style="font-size:13px">${s.active ? 'Aktif' : 'Pasif'}</span>
          <span class="route-stat-label">Durum</span>
        </div>
        <div class="route-stat">
          <span class="route-stat-value" style="font-size:11px">${s.lastScan}</span>
          <span class="route-stat-label">Son Tarama</span>
        </div>
      </div>
      <div class="source-card-actions">
        <button class="btn btn-sm btn-primary" onclick="showToast('${s.name} taranıyor...', 'info')"><i class="fas fa-sync"></i> Tara</button>
        <button class="btn btn-sm btn-ghost" onclick="showToast('Kaynak ayarları', 'info')"><i class="fas fa-cog"></i> Ayarlar</button>
      </div>
    </div>
  `).join('');
}

/* ============================================
   FAVORITES
   ============================================ */
function toggleFavorite(id) {
  const previous = new Set(state.favorites);
  if (state.favorites.has(id)) {
    state.favorites.delete(id);
    showToast('Favorilerden kaldırıldı', 'info');
  } else {
    state.favorites.add(id);
    showToast('Favorilere eklendi', 'success');
  }
  if (!persistLocalState()) { state.favorites = previous; return; }
  updateCounts();
  renderDashboard();
  renderLoadsTable();
  if (state.currentView === 'favorites') renderFavorites();
}

function renderFavorites() {
  const grid = document.getElementById('favoritesGrid');
  const favLoads = state.loads.filter(l => state.favorites.has(l.id));

  if (favLoads.length === 0) {
    grid.innerHTML = `<div class="empty-state"><i class="fas fa-star"></i><h3>Henüz favori ilan yok</h3><p>İlanları favorilere eklemek için yıldız simgesine tıklayın.</p></div>`;
    return;
  }

  grid.innerHTML = favLoads.map(l => renderLoadCard(l)).join('');
}

function renderLoadCard(load) {
  const isFav = state.favorites.has(load.id);
  return `
    <div class="load-card" onclick="openLoadModal(${load.id})">
      <div class="load-card-header">
        <div class="load-card-route">
          <div class="load-card-city"><span class="city-dot from"></span> ${escapeHtml(load.from)}</div>
          <div class="load-card-arrow"><i class="fas fa-arrow-down"></i></div>
          <div class="load-card-city"><span class="city-dot to"></span> ${escapeHtml(load.to)}</div>
        </div>
        <div class="load-card-actions">
          <button class="load-card-btn ${isFav ? 'favorited' : ''}" onclick="event.stopPropagation();toggleFavorite(${load.id})" title="Favori">
            <i class="fas fa-star"></i>
          </button>
        </div>
      </div>
      <div class="load-card-meta">
        <span class="meta-tag"><i class="fas fa-box"></i> ${escapeHtml(load.type)}</span>
        <span class="meta-tag"><i class="fas fa-weight-hanging"></i> ${escapeHtml(load.weight)} ton</span>
        <span class="meta-tag"><i class="fas fa-truck"></i> ${escapeHtml(load.vehicle)}</span>
        <span class="meta-tag"><i class="fas fa-calendar"></i> ${formatDate(load.date)}</span>
      </div>
      <div class="load-card-footer">
        <div class="load-card-source">
          <span class="status-badge ${escapeHtml(load.status)}">${statusLabel(load.status)}</span>
          <span style="margin-left:8px">${sourceLabel(load.source)}</span>
        </div>
        <div class="load-card-price">${load.price ? formatPrice(load.price) : '—'}</div>
      </div>
    </div>`;
}

/* ============================================
   NOTIFICATIONS
   ============================================ */
function renderNotifications() {
  document.getElementById('notifList').innerHTML = state.notifications.map(n => `
    <div class="notif-item ${n.unread ? 'unread' : ''}">
      <div class="notif-icon ${n.type}">
        <i class="fas ${n.type === 'success' ? 'fa-check' : n.type === 'warning' ? 'fa-exclamation' : 'fa-info'}"></i>
      </div>
      <div class="notif-content">
        <div class="notif-title">${n.title}</div>
        <div class="notif-desc">${n.desc}</div>
      </div>
      <div class="notif-time">${n.time}</div>
    </div>
  `).join('');
}

/* ============================================
   MODAL
   ============================================ */
function initModal() {
  document.getElementById('modalClose').addEventListener('click', closeModal);
  document.getElementById('modalOverlay').addEventListener('click', (e) => {
    if (e.target === e.currentTarget) closeModal();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
  });
}

function openLoadModal(id) {
  const load = state.loads.find(l => l.id === id);
  if (!load) return;

  const isFav = state.favorites.has(load.id);

  document.getElementById('modalTitle').textContent = `İlan #L${String(load.id).padStart(4, '0')}`;
  document.getElementById('modalBody').innerHTML = `
    <div class="modal-route">
      <div class="modal-city">
        <div class="modal-city-label">Kalkış</div>
        <div class="modal-city-name">${escapeHtml([load.from, load.fromDistrict].filter(Boolean).join(" / "))}</div>
      </div>
      <div class="modal-route-arrow"><i class="fas fa-arrow-right"></i></div>
      <div class="modal-city">
        <div class="modal-city-label">Varış</div>
        <div class="modal-city-name">${escapeHtml([load.to, load.toDistrict].filter(Boolean).join(" / "))}</div>
      </div>
    </div>
    <div class="modal-detail-row"><span class="modal-detail-label">Yük Tipi</span><span class="modal-detail-value">${escapeHtml(load.type)}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Ağırlık</span><span class="modal-detail-value">${escapeHtml(load.weight)} ton</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Araç Tipi</span><span class="modal-detail-value">${escapeHtml(load.vehicle)}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Yükleme Tarihi</span><span class="modal-detail-value">${formatDate(load.date)}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Teslim Tarihi</span><span class="modal-detail-value">${load.deliveryDate ? formatDate(load.deliveryDate) : '—'}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Durum</span><span class="modal-detail-value"><span class="status-badge ${escapeHtml(load.status)}">${statusLabel(load.status)}</span></span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Fiyat</span><span class="modal-detail-value" style="color:var(--green)">${load.price ? formatPrice(load.price) : 'Belirtilmemiş'}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Kaynak</span><span class="modal-detail-value">${sourceLabel(load.source)}</span></div>
    <div class="modal-detail-row"><span class="modal-detail-label">Açıklama</span><span class="modal-detail-value">${escapeHtml(load.description || '—')}</span></div>
    <div style="display:flex;gap:8px;margin-top:20px">
      <button class="btn ${isFav ? 'btn-danger' : 'btn-primary'}" onclick="toggleFavorite(${load.id});openLoadModal(${load.id})">
        <i class="fas fa-star"></i> ${isFav ? 'Favoriden Kaldır' : 'Favorilere Ekle'}
      </button>
      ${canManageLoad(load) ? `
        <button class="btn btn-ghost" onclick="editLoad(${load.id})">Düzenle</button>
        <button class="btn btn-danger" onclick="removeLoad(${load.id}, this)">Sil</button>
      ` : ''}
      <button class="btn btn-ghost" onclick="closeModal()"><i class="fas fa-times"></i> Kapat</button>
    </div>
  `;

  document.getElementById('modalOverlay').classList.add('active');
  if (sharedWeb) {
    addLoadRecommendations(load.id);
    if (load.ownerId && load.ownerId !== state.account?.id) {
      const contact = document.createElement('button');
      contact.type = 'button';
      contact.className = 'btn btn-primary';
      contact.textContent = 'İlan sahibine mesaj gönder';
      contact.addEventListener('click', () => {
        closeModal();
        composeMessage(load.ownerId, load.id);
      });
      document.getElementById('modalBody').append(contact);
    }
  }
}

function closeModal() {
  document.getElementById('modalOverlay').classList.remove('active');
}

/* ============================================
   HELPERS
   ============================================ */
function updateCounts() {
  document.getElementById('loadCount').textContent = state.loads.length;
  document.getElementById('favCount').textContent = state.favorites.size;
  if (!sharedWeb) document.getElementById('notifCount').textContent = state.notifications.filter(n => n.unread).length;
}

function formatDate(d) {
  if (!d) return '—';
  const parts = d.split('-');
  if (parts.length === 3) return `${parts[2]}.${parts[1]}.${parts[0]}`;
  return d;
}

function formatPrice(p) {
  return new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY', maximumFractionDigits: 0 }).format(p);
}

function statusLabel(s) {
  const map = { active: 'Aktif', pending: 'Beklemede', completed: 'Tamamlandı', expired: 'Süresi Dolmuş' };
  return Object.hasOwn(map, s) ? map[s] : escapeHtml(s);
}

function sourceLabel(s) {
  const map = { manual: 'Manuel', user: 'Kullanıcı', partner: 'İş Ortağı', api: 'API' };
  return Object.hasOwn(map, s) ? map[s] : escapeHtml(s);
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  const iconMap = { success: 'fa-check-circle', error: 'fa-exclamation-circle', info: 'fa-info-circle' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<i class="fas ${iconMap[type]}"></i><span class="toast-message">${escapeHtml(message)}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    toast.style.transition = '0.25s ease';
    setTimeout(() => toast.remove(), 250);
  }, 2500);
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}


function fromApiLoad(load) {
  return {
    id: Number(load.id),
    ownerId: Number(load.user_id),
    from: load.from_city,
    fromDistrict: load.from_district,
    to: load.to_city,
    toDistrict: load.to_district,
    type: load.load_type || '—',
    weight: load.weight ?? '—',
    date: load.loading_date.slice(0, 10),
    deliveryDate: load.delivery_date?.slice(0, 10),
    vehicle: load.vehicle_type || '—',
    price: load.price,
    status: load.status,
    source: load.source,
    description: load.description || '',
    isReturnLoad: load.is_return_load
  };
}

function updateAccountButton() {
  document.getElementById('accountButton').textContent = api.token ? 'Çıkış yap' : 'Giriş yap';
}

async function initSharedWeb() {
  const dialog = document.getElementById('accountDialog');
  const button = document.getElementById('accountButton');
  const form = document.getElementById('accountForm');
  const fields = document.getElementById('registrationFields');
  const submit = document.getElementById('accountSubmit');
  const mode = document.getElementById('accountMode');
  const feedback = document.getElementById('accountFeedback');
  const close = document.getElementById('accountClose');
  const companyField = document.getElementById('companyRegistrationName');
  const syncCompanyField = () => {
    const company = !fields.hidden && form.elements.role.value === 'company';
    companyField.style.display = company ? '' : 'none';
    form.elements.company_name.required = company;
    form.elements.company_name.disabled = !company;
  };
  form.elements.role.addEventListener('change', syncCompanyField);
  syncCompanyField();

  button.hidden = false;
  updateAccountButton();
  button.addEventListener('click', () => {
    if (api.token) {
      clearWebSession();
      if (state.editingLoadId !== null) resetLoadForm();
    } else {
      dialog.showModal();
    }
  });
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('cancel', event => {
    if (submit.disabled) event.preventDefault();
  });
  dialog.addEventListener('close', () => {
    form.reset();
    setRegistrationMode(false);
  });
  function setRegistrationMode(registering) {
    fields.hidden = !registering;
    form.elements.username.required = !fields.hidden;
    syncCompanyField();
    form.elements.password.autocomplete = fields.hidden ? 'current-password' : 'new-password';
    submit.textContent = fields.hidden ? 'Giriş yap' : 'Hesap oluştur';
    mode.textContent = fields.hidden ? 'Hesap oluştur' : 'Girişe dön';
    feedback.textContent = '';
  }
  mode.addEventListener('click', () => setRegistrationMode(fields.hidden));
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const { email, password, username, role, company_name } = Object.fromEntries(new FormData(form));
    submit.disabled = mode.disabled = close.disabled = true;
    feedback.textContent = '';
    try {
      if (!fields.hidden) {
        await api.register({ email, password, username, role, company_name });
        setRegistrationMode(false);
      }
      await api.login(email, password);
      await restoreWebAccount();
      if (!state.account) {
        clearWebSession();
        throw new Error('Oturum doğrulanamadı.');
      }
      updateAccountButton();
      dialog.close();
    } catch (error) {
      feedback.textContent = error.message;
    } finally {
      submit.disabled = mode.disabled = close.disabled = false;
    }
  });

  const loadMore = document.getElementById('loadMoreButton');
  const pageSize = 100;
  let nextPage = 1;
  const fetchPage = async () => {
    loadMore.disabled = true;
    const revision = state.loadRevision;
    try {
      const rows = await api.searchLoads({ page: nextPage, page_size: pageSize });
      if (revision !== state.loadRevision) {
        loadMore.hidden = false;
        return;
      }
      const loadsById = new Map(state.loads.map(load => [load.id, load]));
      for (const row of rows) loadsById.set(row.id, fromApiLoad(row));
      state.loads = [...loadsById.values()];
      nextPage++;
      loadMore.hidden = rows.length < pageSize;
      renderDashboard();
      renderLoadsTable();
      renderRoutes();
      renderFavorites();
      updateCounts();
    } catch (error) {
      loadMore.hidden = false;
      showToast(`İlanlar yüklenemedi. ${error.message}`, 'error');
    } finally {
      loadMore.disabled = false;
    }
  };
  loadMore.addEventListener('click', fetchPage);
  await Promise.all([fetchPage(), restoreWebAccount()]);
}


function clearWebSession() {
  api.clearToken();
  state.account = null;
  updateAccountButton();
  refreshMyVehicles();
  refreshCommunicationAccount();
  refreshAdminAccess();
}

async function restoreWebAccount() {
  const token = api.token;
  if (!token) return;
  try {
    const account = await api.getMe();
    if (api.token === token) {
      state.account = account;
      refreshCommunicationAccount();
      refreshAdminAccess();
      if (state.currentView === 'vehicles') refreshMyVehicles();
    }
  } catch (error) {
    if (api.token === token && (error.status === 401 || error.status === 403)) clearWebSession();
  }
}

function canManageLoad(load) {
  return Boolean(sharedWeb && load && state.account &&
    (load.ownerId === state.account.id || state.account.role === 'admin'));
}

function resetLoadForm() {
  state.editingLoadId = null;
  const form = document.getElementById('addLoadForm');
  form.querySelectorAll('[data-edit-option]').forEach(option => option.remove());
  form.reset();
  setListingDistrict('loadFrom', 'loadFromDistrict');
  setListingDistrict('loadTo', 'loadToDistrict');
  document.getElementById('loadFormTitle').textContent = 'Yeni İlan Ekle';
  document.getElementById('resetForm').textContent = 'Temizle';
}

function refreshLoadViews() {
  renderDashboard();
  renderLoadsTable();
  renderRoutes();
  renderFavorites();
  updateCounts();
}

function editLoad(id) {
  const load = state.loads.find(item => item.id === id);
  if (!canManageLoad(load)) return;
  resetLoadForm();
  state.editingLoadId = id;
  const values = {
    loadFrom: load.from,
    loadTo: load.to,
    loadType: load.type,
    loadWeight: load.weight,
    loadDate: load.date,
    loadDeliveryDate: load.deliveryDate,
    loadVehicle: load.vehicle,
    loadPrice: load.price,
    loadDescription: load.description
  };
  for (const [field, value] of Object.entries(values)) {
    const input = document.getElementById(field);
    const inputValue = value === '—' ? '' : String(value ?? '');
    input.value = inputValue;
    if (inputValue && input.tagName === 'SELECT' && input.value !== inputValue) {
      const option = new Option(inputValue, inputValue);
      option.dataset.editOption = '';
      input.add(option);
      input.value = inputValue;
    }
  }
  setListingDistrict('loadFrom', 'loadFromDistrict', load.fromDistrict);
  setListingDistrict('loadTo', 'loadToDistrict', load.toDistrict);
  document.getElementById('loadIsReturn').checked = Boolean(load.isReturnLoad);
  document.getElementById('loadFormTitle').textContent = 'İlanı Düzenle';
  document.getElementById('resetForm').textContent = 'Düzenlemeyi İptal Et';
  closeModal();
  switchView('addload');
}

async function removeLoad(id, button) {
  const load = state.loads.find(item => item.id === id);
  if (!canManageLoad(load) || !window.confirm('Bu ilan silinsin mi?')) return;
  button.disabled = true;
  try {
    await api.deleteLoad(id);
    state.loadRevision++;
    state.loads = state.loads.filter(item => item.id !== id);
    state.favorites.delete(id);
    persistLocalState();
    if (state.editingLoadId === id) resetLoadForm();
    closeModal();
    refreshLoadViews();
    showToast('İlan silindi.', 'success');
  } catch (error) {
    if (error.status === 401) {
      clearWebSession();
      closeModal();
      document.getElementById('accountDialog').showModal();
    }
    showToast(error.message, 'error');
  } finally {
    button.disabled = false;
  }
}


function addLoadRecommendations(id) {
  const panel = document.createElement('section');
  const button = document.createElement('button');
  button.className = 'btn btn-ghost';
  button.type = 'button';
  button.textContent = 'Uygun araçları ve dönüş yüklerini göster';
  const results = document.createElement('div');
  results.setAttribute('aria-live', 'polite');
  panel.append(button, results);
  document.getElementById('modalBody').append(panel);
  button.addEventListener('click', async () => {
    button.disabled = true;
    results.textContent = 'Öneriler yükleniyor…';
    try {
      const { vehicles, return_loads: returnLoads } = await api.getLoadRecommendations(id);
      results.replaceChildren();
      appendRecommendations(results, 'Uygun araçlar', vehicles.map(vehicle =>
        `${vehicle.vehicle_type} · ${vehicle.current_city} · ${vehicle.capacity_ton} ton`));
      appendRecommendations(results, 'Dönüş yükleri', returnLoads.map(load => {
        const item = document.createElement('button');
        item.className = 'btn btn-ghost';
        item.type = 'button';
        item.textContent = `${load.title} · ${formatDate(load.loading_date.slice(0, 10))}`;
        item.addEventListener('click', () => {
          if (!state.loads.some(existing => existing.id === load.id)) state.loads.push(fromApiLoad(load));
          openLoadModal(load.id);
        });
        return item;
      }));
      button.remove();
    } catch (error) {
      results.textContent = error.message;
      button.disabled = false;
    }
  });
}

function appendRecommendations(container, title, items) {
  const heading = document.createElement('h3');
  heading.textContent = title;
  const list = document.createElement('ul');
  for (const value of items.length ? items : ['Öneri bulunamadı.']) {
    const item = document.createElement('li');
    item.append(value);
    list.append(item);
  }
  container.append(heading, list);
}
