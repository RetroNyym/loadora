function initExternalSources() {
  const storageKey = 'loadora.facebook-links.v1';
  const search = document.getElementById('facebookSearch');
  const bookmark = document.getElementById('facebookBookmark');
  const feedback = document.getElementById('facebookFeedback');
  const list = document.getElementById('facebookBookmarks');
  const labelInput = document.getElementById('facebookLabel');
  const urlInput = document.getElementById('facebookUrl');
  let entries = [];
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || '[]');
    if (Array.isArray(saved)) {
      entries = saved.filter(entry => typeof entry?.label === 'string' &&
        typeof entry.url === 'string' && facebookGroupUrl(entry.url) === entry.url);
    }
  } catch {
    feedback.textContent = 'Kaydedilen bağlantılar okunamadı.';
  }

  function save(next) {
    try {
      localStorage.setItem(storageKey, JSON.stringify(next));
      entries = next;
      render();
      return true;
    } catch {
      feedback.textContent = 'Bağlantılar bu cihazda kaydedilemedi.';
      return false;
    }
  }

  function render() {
    list.replaceChildren();
    for (const entry of entries) {
      const row = document.createElement('div');
      row.className = 'notif-item';
      const link = document.createElement('a');
      link.className = 'btn btn-ghost';
      link.href = entry.url;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = entry.label;
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'btn btn-ghost';
      remove.textContent = 'Kaldır';
      remove.setAttribute('aria-label', `${entry.label} bağlantısını kaldır`);
      remove.addEventListener('click', () => {
        if (save(entries.filter(item => item.url !== entry.url))) {
          feedback.textContent = 'Bağlantı kaldırıldı.';
        }
      });
      row.append(link, remove);
      list.append(row);
    }
  }

  search.addEventListener('submit', event => {
    event.preventDefault();
    const query = document.getElementById('facebookQuery').value.trim();
    if (!query) {
      feedback.textContent = 'Aramak için bir kelime girin.';
      return;
    }
    const type = document.getElementById('facebookResultType').value === 'posts' ? 'posts' : 'groups';
    const url = new URL(`https://www.facebook.com/search/${type}/`);
    url.searchParams.set('q', query);
    window.open(url.href, '_blank', 'noopener,noreferrer');
  });

  bookmark.addEventListener('submit', event => {
    event.preventDefault();
    const label = labelInput.value.trim();
    const url = facebookGroupUrl(urlInput.value);
    if (!label || !url) {
      feedback.textContent = 'Bir ad ve doğrudan Facebook grup veya grup ilanı adresi girin.';
      return;
    }
    if (entries.some(entry => entry.url === url)) {
      feedback.textContent = 'Bu bağlantı zaten kayıtlı.';
      return;
    }
    if (save([...entries, { label, url }])) {
      bookmark.reset();
      feedback.textContent = 'Bağlantı bu çalışma alanına kaydedildi.';
    }
  });

  render();
}
