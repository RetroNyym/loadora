const adminPageSize = 20;
let adminPage = 1;
let adminRevision = 0;

function initAdmin() {
  const section = document.getElementById('adminSection');
  section.addEventListener('change', () => refreshAdmin(true));
  document.getElementById('adminPrevious').addEventListener('click', () => {
    adminPage--;
    refreshAdmin();
  });
  document.getElementById('adminNext').addEventListener('click', () => {
    adminPage++;
    refreshAdmin();
  });
}

function refreshAdminAccess() {
  const allowed = state.account?.role === 'admin';
  document.getElementById('adminNav').style.display = allowed ? '' : 'none';
  if (!allowed) {
    adminRevision++;
    document.getElementById('adminStats').replaceChildren();
    document.getElementById('adminRecords').replaceChildren();
    document.getElementById('adminFeedback').textContent = '';
    if (state.currentView === 'admin') switchView('dashboard');
  }
}

async function refreshAdmin(reset = false) {
  if (state.account?.role !== 'admin') return;
  if (reset) adminPage = 1;

  const revision = ++adminRevision;
  const section = document.getElementById('adminSection').value;
  const statsList = document.getElementById('adminStats');
  const records = document.getElementById('adminRecords');
  const feedback = document.getElementById('adminFeedback');
  const previous = document.getElementById('adminPrevious');
  const next = document.getElementById('adminNext');
  previous.disabled = next.disabled = true;
  records.replaceChildren();
  feedback.textContent = 'Kayıtlar yükleniyor…';

  const params = { page: adminPage, page_size: adminPageSize };
  const requests = {
    users: () => api.listUsers(params),
    loads: () => api.listLoads(params),
    companies: () => api.listCompanies(params)
  };

  try {
    const [stats, rows] = await Promise.all([api.getAdminStats(), requests[section]()]);
    if (revision !== adminRevision) return;
    if (!rows.length && adminPage > 1) {
      adminPage--;
      return refreshAdmin();
    }
    renderAdminStats(stats, statsList);
    records.append(...rows.map(item => renderAdminRecord(section, item)));
    feedback.textContent = rows.length ? `Sayfa ${adminPage}` : 'Kayıt bulunamadı.';
    previous.disabled = adminPage === 1;
    next.disabled = rows.length < adminPageSize;
  } catch (error) {
    if (revision !== adminRevision) return;
    feedback.textContent = error.message;
    previous.disabled = adminPage === 1;
    if (error.status === 401 || error.status === 403) {
      clearWebSession();
      showToast(error.message, 'error');
    }
  }
}

function renderAdminStats(stats, list) {
  const labels = {
    total_users: 'Kullanıcı',
    total_loads: 'Yük ilanı',
    active_loads: 'Aktif yük ilanı',
    total_vehicles: 'Araç',
    total_companies: 'Firma',
    total_bids: 'Teklif'
  };
  list.replaceChildren();
  const formatter = new Intl.NumberFormat('tr-TR');
  for (const [key, label] of Object.entries(labels)) {
    const metric = document.createElement('div');
    const title = document.createElement('dt');
    title.textContent = label;
    const value = document.createElement('dd');
    value.textContent = formatter.format(stats[key]);
    metric.append(title, value);
    list.append(metric);
  }
}

function renderAdminRecord(section, item) {
  const card = document.createElement('article');
  card.className = 'notif-item';
  const body = document.createElement('div');
  body.className = 'notif-content';
  const title = document.createElement('strong');
  const detail = document.createElement('p');
  body.append(title, detail);
  card.append(body);
  if (section === 'users') {
    title.textContent = item.username;
    const roles = { user: 'Bireysel', company: 'Firma', admin: 'Yönetici' };
    detail.textContent = `${roles[item.role] || item.role} · ${item.is_active ? 'Aktif' : 'Devre dışı'}`;
    if (item.role !== 'admin') {
      card.append(adminAction(item.is_active ? 'Devre dışı bırak' : 'Etkinleştir',
        () => api.toggleUserActive(item.id), item.is_active ? 'Bu hesap devre dışı bırakılsın mı?' : null));
    }
  } else if (section === 'loads') {
    title.textContent = item.title;
    detail.textContent = `#${item.id} · ${item.from_city} → ${item.to_city} · ${statusLabel(item.status)}`;
    card.append(adminAction('İlanı sil', async () => {
      await api.adminDeleteLoad(item.id);
      state.loads = state.loads.filter(load => load.id !== item.id);
      state.loadRevision++;
      refreshLoadViews();
    }, 'Bu ilan kalıcı olarak silinsin mi?'));
  } else {
    title.textContent = item.name;
    detail.textContent = [item.city, item.is_verified ? 'Doğrulandı' : 'Doğrulama bekliyor',
      item.is_sponsored ? 'Sponsorlu' : 'Standart'].filter(Boolean).join(' · ');
    card.append(
      adminAction(item.is_verified ? 'Doğrulamayı kaldır' : 'Doğrulandı olarak işaretle',
        () => api.setCompanyVerification(item.id, !item.is_verified)),
      adminAction(item.is_sponsored ? 'Sponsorluğu kaldır' : 'Sponsorlu olarak işaretle',
        () => api.toggleCompanySponsor(item.id))
    );
  }
  return card;
}

function adminAction(label, action, confirmation) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn btn-ghost';
  button.textContent = label;
  button.addEventListener('click', async () => {
    if (state.account?.role !== 'admin' || (confirmation && !window.confirm(confirmation))) return;
    const buttons = button.parentElement.querySelectorAll('button');
    buttons.forEach(actionButton => { actionButton.disabled = true; });
    try {
      await action();
      if (state.currentView === 'admin') await refreshAdmin();
      showToast('Değişiklik kaydedildi.', 'success');
    } catch (error) {
      showToast(error.message, 'error');
    } finally {
      buttons.forEach(actionButton => { actionButton.disabled = false; });
    }
  });
  return button;
}
