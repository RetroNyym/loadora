const communicationPageSize = 20;
const communicationLists = {
  messages: { list: 'messageList', status: 'messageStatus', more: 'messageMore', page: 1, version: 0 },
  notifications: { list: 'notifList', status: 'notificationStatus', more: 'notificationMore', page: 1, version: 0 }
};
let messageRecipient = null;

function initCommunication() {
  document.getElementById('messagesNav').style.display = '';
  document.getElementById('notifBtn').addEventListener('click', () => switchView('notifications'));
  for (const [view, info] of Object.entries(communicationLists)) {
    document.getElementById(info.more).addEventListener('click', () => fetchCommunication(view));
  }

  const dialog = document.getElementById('messageDialog');
  const form = document.getElementById('messageForm');
  const close = document.getElementById('messageClose');
  const submit = form.querySelector('[type="submit"]');
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('cancel', event => {
    if (submit.disabled) event.preventDefault();
  });
  dialog.addEventListener('close', () => {
    messageRecipient = null;
    form.reset();
    document.getElementById('messageFeedback').textContent = '';
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!messageRecipient || !api.token) return;
    submit.disabled = close.disabled = true;
    try {
      await api.sendMessage({ ...messageRecipient, content: form.elements.content.value.trim() });
      dialog.close();
      showToast('Mesaj gönderildi.', 'success');
      if (state.currentView === 'messages') refreshCommunication('messages');
    } catch (error) {
      document.getElementById('messageFeedback').textContent = error.message;
    } finally {
      submit.disabled = close.disabled = false;
    }
  });

  const markAll = document.getElementById('notificationMarkAll');
  markAll.addEventListener('click', async () => {
    markAll.disabled = true;
    try {
      await api.markAllNotificationsRead();
      refreshCommunication('notifications');
      await refreshUnreadCounts();
    } catch (error) {
      showToast(error.message, 'error');
    } finally {
      markAll.disabled = false;
    }
  });
  setInterval(() => {
    if (!document.hidden && state.account) refreshUnreadCounts();
  }, 30000);
}

function composeMessage(receiver_id, load_id) {
  if (!api.token) {
    document.getElementById('accountDialog').showModal();
    return;
  }
  messageRecipient = { receiver_id, load_id };
  document.getElementById('messageDialog').showModal();
}

function resetCommunication(view) {
  const info = communicationLists[view];
  info.version++;
  info.page = 1;
  document.getElementById(info.list).replaceChildren();
  document.getElementById(info.status).textContent = '';
  document.getElementById(info.more).style.display = 'none';
}

function refreshCommunicationAccount() {
  for (const view of Object.keys(communicationLists)) resetCommunication(view);
  document.getElementById('notificationMarkAll').style.display = state.account ? '' : 'none';
  if (communicationLists[state.currentView]) refreshCommunication(state.currentView);
  refreshUnreadCounts();
}

function refreshCommunication(view) {
  resetCommunication(view);
  if (state.account) fetchCommunication(view);
  else document.getElementById(communicationLists[view].status).textContent = 'Görüntülemek için giriş yapın.';
}

async function refreshUnreadCounts() {
  const account = state.account;
  if (!account) {
    document.getElementById('messageCount').textContent = '0';
    document.getElementById('notifCount').textContent = '0';
    return;
  }
  const results = await Promise.allSettled([api.getUnreadMessageCount(), api.getUnreadNotificationCount()]);
  if (state.account !== account) return;
  for (const [i, id] of ['messageCount', 'notifCount'].entries()) {
    if (results[i].status === 'fulfilled') {
      document.getElementById(id).textContent = results[i].value.unread_count;
    }
  }
}

async function fetchCommunication(view) {
  const info = communicationLists[view];
  const version = info.version;
  const list = document.getElementById(info.list);
  const status = document.getElementById(info.status);
  const more = document.getElementById(info.more);
  more.disabled = true;
  try {
    const params = { page: info.page, page_size: communicationPageSize };
    const items = await (view === 'messages' ? api.getMessages(params) : api.getNotifications(params));
    if (version !== info.version) return;
    status.textContent = !items.length && info.page === 1 ? 'Henüz kayıt yok.' : '';
    const known = new Set([...list.children].map(item => item.dataset.entryId));
    for (const item of items) {
      if (!known.has(String(item.id))) list.append(renderCommunicationItem(view, item));
    }
    info.page++;
    more.style.display = items.length === communicationPageSize ? '' : 'none';
  } catch (error) {
    if (version !== info.version) return;
    status.textContent = error.message;
    more.style.display = '';
  } finally {
    if (version === info.version) more.disabled = false;
  }
}

function renderCommunicationItem(view, item) {
  const message = view === 'messages';
  const received = message && item.receiver_id === state.account.id;
  const card = document.createElement('article');
  card.className = item.is_read || (message && !received) ? 'notif-item' : 'notif-item unread';
  card.dataset.entryId = String(item.id);
  const body = document.createElement('div');
  body.className = 'notif-content';
  const heading = document.createElement('strong');
  heading.textContent = message
    ? (received ? `Gönderen: ${item.sender_username}` : `Alıcı: ${item.receiver_username}`)
    : item.title;
  const content = document.createElement('p');
  content.textContent = item.content;
  content.style.overflowWrap = 'anywhere';
  content.style.whiteSpace = 'pre-wrap';
  const time = document.createElement('time');
  time.dateTime = item.created_at;
  time.textContent = new Date(item.created_at + (/(Z|[+-]\d\d:\d\d)$/.test(item.created_at) ? '' : 'Z'))
    .toLocaleString('tr-TR');
  body.append(heading, content, time);
  card.append(body);
  if (message) {
    const reply = communicationButton('Yanıtla', () => composeMessage(
      received ? item.sender_id : item.receiver_id, item.load_id
    ));
    card.append(reply);
  } else if (item.type === 'message') {
    card.append(communicationButton('Mesajlara git', () => switchView('messages')));
  }
  if (!item.is_read && (!message || received)) {
    const read = communicationButton('Okundu işaretle', async () => {
      read.disabled = true;
      try {
        if (message) await api.markMessageRead(item.id);
        else await api.markNotificationRead(item.id);
        card.classList.remove('unread');
        read.remove();
        await refreshUnreadCounts();
      } catch (error) {
        showToast(error.message, 'error');
        read.disabled = false;
      }
    });
    card.append(read);
  }
  return card;
}

function communicationButton(label, action) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn btn-ghost';
  button.textContent = label;
  button.addEventListener('click', action);
  return button;
}
