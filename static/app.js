const form = document.querySelector('#application');
const list = document.querySelector('#applications');
const message = document.querySelector('#message');
const tabs = document.querySelectorAll('[data-view]');
const stored = JSON.parse(localStorage.getItem('scopusApplications') || '[]');
const own = new Set(stored);
let view = 'subscriber';
let busy = false;

const statuses = {
  awaiting_signature: 'Ожидает подписания',
  awaiting_payment: 'Ожидает оплаты',
  ready_to_activate: 'Готова к активации',
  active: 'Услуга активна',
  signature_refused: 'Отказ от подписания',
  payment_declined: 'Оплата отклонена',
};

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

async function api(path, data) {
  const response = await fetch('/api/applications' + path, data === undefined ? {} : {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

function action(label, record, operation, body, className) {
  const button = element('button', label, className);
  button.addEventListener('click', () => run(async () => {
    await api('/' + record.id + '/' + operation, body);
    await refresh();
  }));
  return button;
}

function card(record, currentView) {
  const row = element('article');
  const heading = element('div', '', 'record-heading');
  heading.append(element('h3', record.name), element('span', statuses[record.status], 'status'));
  row.append(heading, element('p', record.address), element('p', 'Заявка ' + record.id.slice(0, 8)));
  row.append(element('p', record.contract.title + ' № ' + record.contract.id.slice(0, 8)));
  if (record.payment) {
    const total = new Intl.NumberFormat('ru', {style: 'currency', currency: record.payment.currency});
    row.append(element('p', 'Счёт № ' + record.payment.id.slice(0, 8) + ' · ' + total.format(record.payment.amount_minor / 100)));
  }
  const actions = element('div', '', 'actions');
  if (currentView === 'subscriber' && record.status === 'awaiting_signature') {
    actions.append(action('Подписать договор', record, 'signature', {decision: 'approve'}),
      action('Отказаться от подписания', record, 'signature', {decision: 'reject'}, 'reject'));
  }
  if (currentView === 'subscriber' && record.status === 'awaiting_payment') {
    actions.append(action('Подтвердить оплату', record, 'payment', {decision: 'approve'}),
      action('Отклонить оплату', record, 'payment', {decision: 'reject'}, 'reject'));
  }
  if (currentView === 'operator' && record.status === 'ready_to_activate') {
    actions.append(action('Активировать услугу', record, 'activate', {}));
  }
  if (actions.childElementCount) row.append(actions);
  return row;
}

async function refresh() {
  const records = await api('');
  const currentView = view;
  const visible = currentView === 'operator' ? records : records.filter(record => own.has(record.id));
  list.replaceChildren(...(visible.length ? visible.map(record => card(record, currentView)) : [element('p', 'Заявок пока нет.')]));
}

async function run(operation) {
  if (busy) return;
  busy = true;
  message.textContent = '';
  document.querySelector('main').setAttribute('aria-busy', 'true');
  const buttons = document.querySelectorAll('main button');
  buttons.forEach(button => { button.disabled = true; });
  try {
    await operation();
  } catch (error) {
    message.textContent = error.message || 'Не удалось выполнить запрос.';
  } finally {
    busy = false;
    buttons.forEach(button => { button.disabled = false; });
    document.querySelector('main').removeAttribute('aria-busy');
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  run(async () => {
    const record = await api('', Object.fromEntries(new FormData(form)));
    own.add(record.id);
    localStorage.setItem('scopusApplications', JSON.stringify([...own]));
    form.reset();
    await refresh();
  });
});

tabs.forEach(tab => tab.addEventListener('click', () => run(async () => {
  view = tab.dataset.view;
  tabs.forEach(button => button.setAttribute('aria-pressed', String(button === tab)));
  document.querySelector('#subscriber').hidden = view !== 'subscriber';
  document.querySelector('#queue-title').textContent = view === 'subscriber' ? 'Мои заявки' : 'Все заявки';
  list.replaceChildren();
  await refresh();
})));
document.querySelector('#refresh').addEventListener('click', () => run(refresh));
run(refresh);
