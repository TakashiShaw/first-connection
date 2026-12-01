// Frontend layer: collect choices, call Flask, and render plain-text results.
const form = document.querySelector('#search-form');
const button = document.querySelector('#search-button');
const results = document.querySelector('#results');
const notice = document.querySelector('#results-notice');
const error = document.querySelector('#form-error');
const empty = document.querySelector('#empty-state');
const count = document.querySelector('#result-count');
const panel = document.querySelector('.results-panel');
const state = document.querySelector('#connection-state');
let configured = false;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  // Search summaries are untrusted. Never render them through innerHTML.
  if (text !== undefined) node.textContent = text;
  return node;
}

function updateMode() {
  const demo = new FormData(form).get('mode') === 'demo';
  button.textContent = demo ? 'Explore fictional examples' : 'Find people';
  state.textContent = demo ? 'Sample mode · fictional people' : configured
    ? 'Live search configured · OpenAI' : 'Live search needs local API setup';
  document.querySelector('#search-help').textContent = demo
    ? 'Sample mode makes no API calls. The examples show how matching works.'
    : 'Live searches use your OpenAI API account. Verify the details before reaching out.';
}

function profileCard(profile, demo) {
  const card = element('article', 'profile-card');
  const heading = element('div', 'profile-heading');
  const name = profile.title.replace(/\s*[|·]\s*LinkedIn\s*$/i, '');
  heading.append(element('div', 'avatar', name.split(/\s+/).slice(0, 2).map(word => word[0]).join('').toUpperCase()));
  const identity = element('div', 'identity');
  identity.append(element('span', 'source-label', demo ? 'Fictional sample' : 'Public LinkedIn profile'));
  identity.append(element('h3', '', name));
  heading.append(identity);
  card.append(heading);
  const summary = element('div', 'search-summary');
  summary.append(element('span', 'summary-label', demo ? 'Example background' : 'Search summary · AI-assisted, unverified'));
  summary.append(element('p', '', profile.summary));
  card.append(summary);
  card.append(element('h4', '', 'Why this appeared'));
  const reasons = element('ul', 'match-reasons');
  for (const reason of profile.reasons) reasons.append(element('li', '', reason));
  card.append(reasons);
  const action = element('div', 'profile-action');
  action.append(element('p', '', 'First step: review their background and choose one question about their experience.'));
  if (!demo) {
    const link = element('a', 'source-link', 'Review source profile');
    // The backend accepts only canonical HTTPS LinkedIn profile URLs.
    link.href = profile.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    action.append(link);
  } else {
    action.append(element('span', 'sample-caption', 'Example only · no real profile'));
  }
  card.append(action);
  return card;
}

async function initialize() {
  try {
    const response = await fetch('/api/config');
    if (!response.ok) throw new Error('Could not load search options. Refresh to try again.');
    const config = await response.json();
    configured = config.live_ready;
    for (const [id, choices] of [['career', config.careers], ['location', config.locations]]) {
      const select = document.getElementById(id);
      select.replaceChildren(...choices.map(choice => new Option(choice.label, choice.value)));
      select.disabled = false;
    }
    if (!configured) form.querySelector('[value="demo"]').checked = true;
    button.disabled = false;
    updateMode();
  } catch (failure) {
    error.textContent = failure.message;
    error.hidden = false;
    state.textContent = 'Search setup could not be loaded';
  }
}

form.addEventListener('change', updateMode);
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form));
  error.hidden = true;
  button.disabled = true;
  button.textContent = payload.mode === 'demo' ? 'Loading examples…' : 'Finding public profiles…';
  panel.setAttribute('aria-busy', 'true');
  // Freeze filters so a delayed response cannot be mistaken for newer choices.
  const controls = form.querySelectorAll('input, select');
  controls.forEach(control => { control.disabled = true; });
  results.replaceChildren();
  empty.hidden = true;
  count.textContent = 'Searching';
  notice.textContent = payload.mode === 'demo' ? 'Loading fictional examples…' : 'Searching public results. This can take up to 45 seconds.';
  try {
    const response = await fetch('/api/discover', {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Search could not be completed. Please try again.');
    const demo = data.mode === 'demo';
    notice.textContent = data.notice;
    notice.classList.toggle('sample-notice', demo);
    count.textContent = `${data.profiles.length} ${demo ? 'sample' : 'possible'} connections`;
    if (data.profiles.length === 0) {
      results.append(element('div', 'no-results', 'No supported matches came back for this search. Try another career area or location.'));
    } else {
      for (const profile of data.profiles) results.append(profileCard(profile, demo));
    }
  } catch (failure) {
    error.textContent = failure.message;
    error.hidden = false;
    notice.textContent = 'Search could not be completed. Your filters are ready to try again.';
    notice.classList.remove('sample-notice');
    count.textContent = 'Try again';
    empty.hidden = false;
  } finally {
    panel.setAttribute('aria-busy', 'false');
    controls.forEach(control => { control.disabled = false; });
    button.disabled = false;
    updateMode();
  }
});

initialize();
