// Saved-contact interface. This module calls only the local Flask API.
import {element} from './dom.js';

let contacts = [];
let statuses = [];
let mode = 'live';
let statusFilter = 'all';
let dueOnly = false;
const contactsView = document.querySelector('#contacts-view');
const discoveryView = document.querySelector('#discovery-view');
const list = document.querySelector('#contact-list');
const message = document.querySelector('#contacts-message');

async function request(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Your contacts could not be updated.');
  return data;
}

function hasUnsavedNotes() {
  return Boolean(document.querySelector('.tracking-form[data-dirty="true"]'));
}

function canChangeList() {
  if (!hasUnsavedNotes()) return true;
  message.textContent = 'Save your contact changes before changing or refreshing the list.';
  return false;
}

function dateLabel(value) {
  return value ? new Date(`${value}T12:00:00`).toLocaleDateString('en-US', {month:'short', day:'numeric', year:'numeric'}) : 'No date set';
}

function upsert(contact) {
  contacts = contacts.filter(item => item.id !== contact.id);
  contacts.push(contact);
  refreshSaveButtons();
  document.querySelector('#saved-count').textContent = contacts.filter(item => item.mode === 'live').length;
}

function refreshSaveButtons() {
  for (const button of document.querySelectorAll('.contact-save-button')) {
    const saved = contacts.some(item => item.url === button.dataset.url && item.mode === button.dataset.mode);
    if (saved) {
      button.disabled = true;
      button.textContent = button.dataset.mode === 'demo' ? 'Practice contact saved' : 'Saved';
      button.parentElement.querySelector('.view-contact-button').hidden = false;
    }
  }
}

function showView(view, selectedMode = null) {
  discoveryView.hidden = view !== 'discover';
  contactsView.hidden = view !== 'contacts';
  document.querySelector('#show-discover').setAttribute('aria-pressed', String(view === 'discover'));
  document.querySelector('#show-contacts').setAttribute('aria-pressed', String(view === 'contacts'));
  if (selectedMode && canChangeList()) {
    mode = selectedMode;
    document.querySelector('#contacts-mode').value = mode;
    statusFilter = 'all';
    document.querySelector('#contacts-status').value = 'all';
    dueOnly = false;
    document.querySelector('#contacts-due').checked = false;
    renderList();
  }
}

export function contactSaveButton(profile, demo) {
  const container = element('div', 'save-contact-actions');
  const button = element('button', 'secondary-button contact-save-button', demo ? 'Save practice contact' : 'Save contact');
  button.type = 'button';
  button.dataset.url = profile.url;
  button.dataset.mode = demo ? 'demo' : 'live';
  const view = element('button', 'text-button view-contact-button', demo ? 'View practice list' : 'View saved contacts');
  view.type = 'button';
  view.hidden = true;
  view.addEventListener('click', () => {
    showView('contacts', button.dataset.mode);
    document.querySelector('#contacts-title').focus();
  });
  const feedback = element('span', 'save-feedback');
  feedback.setAttribute('role', 'status');
  button.addEventListener('click', async () => {
    button.disabled = true;
    feedback.textContent = 'Saving…';
    try {
      const data = await request('/api/contacts', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({title:profile.title, url:profile.url, summary:profile.summary, reasons:profile.reasons, mode:button.dataset.mode}),
      });
      upsert(data.contact);
      renderList();
      feedback.textContent = data.created ? 'Contact saved.' : 'Already saved. Your notes and progress were preserved.';
    } catch (failure) {
      feedback.textContent = failure.message;
      button.disabled = false;
    }
  });
  const alreadySaved = contacts.some(item => item.url === profile.url && item.mode === button.dataset.mode);
  if (alreadySaved) {
    button.disabled = true;
    button.textContent = demo ? 'Practice contact saved' : 'Saved';
    view.hidden = false;
  }
  container.append(button, view, feedback);
  return container;
}

function field(label, input) {
  const wrapper = element('label', 'tracking-field');
  wrapper.append(element('span', '', label), input);
  return wrapper;
}

function trackingEditor(contact) {
  const details = element('details', 'tracking-details');
  details.append(element('summary', '', 'Notes, status, and dates'));
  const form = element('form', 'tracking-form');
  form.dataset.dirty = 'false';
  const grid = element('div', 'tracking-grid');
  const status = element('select');
  status.name = 'status';
  for (const choice of statuses) status.append(new Option(choice.label, choice.value));
  status.value = contact.status;
  const last = element('input');
  last.type = 'date'; last.name = 'last_contacted_on'; last.value = contact.last_contacted_on || '';
  const next = element('input');
  next.type = 'date'; next.name = 'next_step_on'; next.value = contact.next_step_on || '';
  grid.append(field('Outreach status', status), field('Last contacted', last), field('Next step / conversation date', next));
  const notes = element('textarea');
  notes.name = 'notes'; notes.rows = 4; notes.maxLength = 5000; notes.value = contact.notes;
  notes.placeholder = 'What interests you about them? What did you learn or agree to do?';
  const suggest = element('button', 'text-button', 'Use a two-week follow-up date');
  suggest.type = 'button';
  const updateSuggestion = () => { suggest.disabled = status.value !== 'contacted' || !last.value; };
  status.addEventListener('change', updateSuggestion);
  last.addEventListener('input', updateSuggestion);
  updateSuggestion();
  suggest.addEventListener('click', () => {
    const value = new Date(`${last.value}T12:00:00`);
    value.setDate(value.getDate() + 14);
    next.value = `${value.getFullYear()}-${String(value.getMonth()+1).padStart(2,'0')}-${String(value.getDate()).padStart(2,'0')}`;
    form.dataset.dirty = 'true';
  });
  const save = element('button', 'secondary-button', 'Save contact changes');
  save.type = 'submit';
  const feedback = element('p', 'tracking-feedback');
  feedback.setAttribute('role', 'status');
  const actions = element('div', 'tracking-actions');
  actions.append(save, suggest);
  form.append(grid, field('Your notes', notes), actions, feedback);
  for (const event of ['input', 'change']) form.addEventListener(event, () => { form.dataset.dirty = 'true'; });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const payload = Object.fromEntries(new FormData(form));
    save.disabled = true;
    feedback.textContent = 'Saving…';
    try {
      const data = await request(`/api/contacts/${contact.id}`, {method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
      form.dataset.dirty = 'false';
      upsert(data.contact);
      feedback.textContent = 'Contact changes saved.';
      renderList();
      message.textContent = 'Contact changes saved. Your next action is updated.';
    } catch (failure) {
      feedback.textContent = failure.message;
      save.disabled = false;
    }
  });
  details.append(form);
  return details;
}

function contactCard(contact) {
  const card = element('article', 'saved-contact-card');
  const heading = element('div', 'saved-contact-heading');
  const identity = element('div');
  identity.append(element('span', 'source-label', contact.mode === 'demo' ? 'Fictional practice contact' : 'Saved public profile'));
  identity.append(element('h3', '', contact.title));
  heading.append(identity, element('span', 'outreach-status', contact.status_label));
  card.append(heading);
  const step = contact.next_step;
  const guidance = element('div', `next-action timing-${step.timing}`);
  guidance.append(element('span', 'summary-label', 'Your next step'), element('h4', '', step.title), element('p', '', step.body));
  const timing = {overdue:'Overdue', today:'Due today', upcoming:'Upcoming', unscheduled:'No date set', paused:'Paused'}[step.timing];
  guidance.append(element('span', 'next-date', `${timing}${step.date ? ` · ${step.date_is_suggested ? 'suggested ' : ''}${dateLabel(step.date)}` : ''}`));
  card.append(guidance);
  if (contact.notes) card.append(element('p', 'saved-notes', contact.notes));
  const source = element('details', 'saved-source');
  source.append(element('summary', '', 'Review saved search context'));
  source.append(element('p', '', contact.summary));
  const reasons = element('ul', 'match-reasons');
  for (const reason of contact.reasons) reasons.append(element('li', '', reason));
  source.append(reasons);
  if (contact.mode === 'live') {
    const link = element('a', 'source-link', 'Review source profile');
    link.href = contact.url; link.target = '_blank'; link.rel = 'noopener noreferrer';
    source.append(link);
  }
  card.append(source, trackingEditor(contact));
  return card;
}

function renderList() {
  if (!canChangeList()) return;
  const all = contacts.filter(contact => contact.mode === mode);
  const needsAttention = contact => ['today','overdue'].includes(contact.next_step.timing);
  document.querySelector('#contact-total').textContent = all.length;
  document.querySelector('#contact-due-count').textContent = all.filter(needsAttention).length;
  document.querySelector('#contact-scheduled-count').textContent = all.filter(contact => contact.status === 'scheduled').length;
  document.querySelector('#practice-notice').hidden = mode !== 'demo';
  const priority = {overdue:0,today:1,unscheduled:2,upcoming:3,paused:4};
  const visible = all.filter(contact => (statusFilter === 'all' || contact.status === statusFilter) && (!dueOnly || needsAttention(contact)));
  visible.sort((a,b) => priority[a.next_step.timing]-priority[b.next_step.timing] || (a.next_step.date || '').localeCompare(b.next_step.date || '') || a.title.localeCompare(b.title));
  list.replaceChildren(...visible.map(contactCard));
  if (!visible.length) list.append(element('div', 'no-results', all.length ? 'No contacts match these filters.' : mode === 'demo' ? 'Save a fictional result from sample discovery to practice the workflow.' : 'Save someone from live discovery to start your contact list.'));
}

async function loadContacts() {
  if (!canChangeList()) return;
  message.textContent = 'Loading saved contacts…';
  try {
    const data = await request('/api/contacts');
    contacts = data.contacts; statuses = data.statuses;
    const filter = document.querySelector('#contacts-status');
    filter.replaceChildren(new Option('All statuses','all'), ...statuses.map(choice => new Option(choice.label,choice.value)));
    filter.value = statusFilter;
    document.querySelector('#saved-count').textContent = contacts.filter(contact => contact.mode === 'live').length;
    refreshSaveButtons();
    message.textContent = `${data.storage_label || 'Saved on this computer'}. No messages are sent automatically.`;
    renderList();
  } catch (failure) {
    message.textContent = failure.message;
  }
}

export function initializeContacts() {
  document.querySelector('#show-discover').addEventListener('click', () => showView('discover'));
  document.querySelector('#show-contacts').addEventListener('click', () => { showView('contacts'); loadContacts(); });
  document.querySelector('#refresh-contacts').addEventListener('click', loadContacts);
  document.querySelector('#contacts-mode').addEventListener('change', event => {
    if (!canChangeList()) { event.target.value = mode; return; }
    mode = event.target.value; renderList();
  });
  document.querySelector('#contacts-status').addEventListener('change', event => {
    if (!canChangeList()) { event.target.value = statusFilter; return; }
    statusFilter = event.target.value; renderList();
  });
  document.querySelector('#contacts-due').addEventListener('change', event => {
    if (!canChangeList()) { event.target.checked = dueOnly; return; }
    dueOnly = event.target.checked; renderList();
  });
  window.addEventListener('beforeunload', event => {
    if (hasUnsavedNotes()) { event.preventDefault(); event.returnValue = ''; }
  });
  loadContacts();
}
