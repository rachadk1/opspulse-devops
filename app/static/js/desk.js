const $ = selector => document.querySelector(selector);
const modal = $('dialog'), form = $('form');
const api = '/api/tickets';
let tickets = [], current = null, sequence = 0;
const options = {
  status: ['Open', 'In Progress', 'Resolved', 'Closed'],
  priority: ['Low', 'Medium', 'High', 'Critical']
};
for (const [key, values] of Object.entries(options)) {
  const filter = $('#' + key);
  filter.add(new Option(key === 'status' ? 'All statuses' : 'All priorities', ''));
  for (const value of values) {
    filter.add(new Option(value, value));
    form.elements[key].add(new Option(value, value));
  }
  filter.onchange = render;
}

function add(parent, tag, text, style = '') {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = style;
  parent.append(node);
  return node;
}

function render() {
  $('#stats').replaceChildren();
  const cards = [
    ['Total tickets', '#415775', tickets.length],
    ['Open', '#3683df', tickets.filter(t => t.status === 'Open').length],
    ['In progress', '#e3921a', tickets.filter(t => t.status === 'In Progress').length],
    ['Resolved', '#119878', tickets.filter(t => t.status === 'Resolved').length]
  ];
  for (const [label, color, number] of cards) {
    const card = add($('#stats'), 'div', label);
    card.style.setProperty('--dot', color);
    add(card, 'strong', number);
  }
  const body = $('tbody');
  body.replaceChildren();
  const query = $('#query').value.trim().toLowerCase();
  for (const t of tickets.slice().reverse()) {
    if (Object.keys(options).some(k => $('#'+k).value && $('#'+k).value !== t[k])) continue;
    if (!Object.values(t).join(' ').toLowerCase().includes(query)) continue;
    const row = body.insertRow();
    const first = row.insertCell();
    add(first, 'button', t.title).onclick = () => edit(t);
    add(first, 'small', t.reference + ' · ' + t.category);
    for (const value of [t.priority, t.status]) {
      add(row.insertCell(), 'span', value, value.replaceAll(' ', ''));
    }
    row.insertCell().textContent = t.assigned_to || 'Unassigned';
    row.insertCell().textContent = new Date(t.created_at).toLocaleString();
  }
  $('#result').textContent = !tickets.length ? 'No incidents yet. Select New ticket to create one.'
    : body.rows.length + ' of ' + tickets.length + ' tickets · Select a title to edit';
}

async function request(path, method = 'GET', data) {
  const response = await fetch(path, {
    method, cache: 'no-store',
    headers: data ? {'Content-Type':'application/json'} : {},
    body: JSON.stringify(data)
  });
  if (response.status === 204) return;
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || response.statusText);
  return result;
}

async function load() {
  const version = ++sequence;
  $('#error').textContent = '';
  const [list, health] = await Promise.allSettled([request(api), request('/health')]);
  if (version !== sequence) return;
  $('#health').textContent = health.value?.status === 'ok' ? '● API online' : 'API unavailable';
  if (list.status === 'rejected') {
    $('#error').textContent = 'Could not load tickets. Check Flask and refresh.';
    $('#result').textContent = 'Data unavailable';
    $('tbody').replaceChildren();
    $('#stats').replaceChildren();
    return;
  }
  tickets = list.value;
  render();
}

function edit(ticket) {
  current = ticket;
  form.reset();
  $('#warning').textContent = '';
  $('#heading').textContent = ticket?.reference || 'New ticket';
  $('#remove').hidden = !ticket;
  form.elements.priority.value = 'Medium';
  if (ticket) {
    for (const field of form.elements) {
      if (field.name) field.value = ticket[field.name];
    }
  }
  modal.showModal();
  form.elements.title.focus();
}

async function save(method) {
  const path = current ? api + '/' + current.id : api;
  const data = method === 'DELETE' ? undefined : Object.fromEntries(new FormData(form));
  const buttons = form.querySelectorAll('button');
  buttons.forEach(b => b.disabled = true);
  modal.oncancel = e => e.preventDefault();
  try {
    await request(path, method, data);
    modal.close();
    resetFilters();
    await load();
  } catch (error) {
    $('#warning').textContent = error.message;
  } finally {
    buttons.forEach(b => b.disabled = false);
    modal.oncancel = null;
  }
}

function resetFilters() {
  $('#query').value = $('#priority').value = $('#status').value = '';
  render();
}
$('#new').onclick = () => edit(null);
$('#cancel').onclick = () => modal.close();
$('#remove').onclick = () => {
  if (confirm('Delete ' + current.reference + '? This cannot be undone.')) save('DELETE');
};
form.onsubmit = event => {
  event.preventDefault();
  save(current ? 'PATCH' : 'POST');
};
$('#query').oninput = render;
$('#reset').onclick = resetFilters;
$('#refresh').onclick = load;
load();
