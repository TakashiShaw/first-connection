// Frontend layer: collect choices, call Flask, and render plain-text results.
import {element} from './dom.js';
import {contactSaveButton, initializeContacts} from './contacts.js';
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
let needsWorkspace = false;
let currentProfile = null;
const profileForm = document.querySelector('#profile-form');
const keywordInput = document.querySelector('#keywords');
const clearKeyword = document.querySelector('#clear-keyword');

function updateKeyword() {
  clearKeyword.hidden = !keywordInput.value.trim();
  for (const chip of document.querySelectorAll('.keyword-chip')) {
    chip.setAttribute('aria-pressed', String(chip.textContent === keywordInput.value));
  }
}

function renderProfile(data) {
  currentProfile = data.profile;
  document.querySelector('#profile-title').textContent = `${currentProfile.display_name}'s networking profile`;
  document.querySelector('#profile-storage-label').textContent = data.configured ? (data.storage_label || 'Saved on this computer') : 'Example profile · replace with your background';
  const educationPreview = currentProfile.education.split('Coursework:')[0].trim();
  const experiencePreview = currentProfile.experience.split('\n')[0].split('. ')[0];
  document.querySelector('#profile-preview').textContent = [educationPreview, experiencePreview].filter(Boolean).join(' · ');
  for (const field of ['display_name', 'school', 'education', 'experience', 'activities', 'projects', 'skills']) {
    profileForm.elements[field].value = currentProfile[field];
  }
  profileForm.elements.keywords.value = currentProfile.keywords.join(', ');
  const suggestions = document.querySelector('#keyword-suggestions');
  suggestions.replaceChildren();
  for (const keyword of currentProfile.keywords) {
    const chip = element('button', 'keyword-chip', keyword);
    chip.type = 'button';
    chip.setAttribute('aria-pressed', 'false');
    chip.addEventListener('click', () => { keywordInput.value = keyword; updateKeyword(); });
    suggestions.append(chip);
  }
  updateKeyword();
}

keywordInput.addEventListener('input', updateKeyword);
clearKeyword.addEventListener('click', () => { keywordInput.value = ''; updateKeyword(); keywordInput.focus(); });

profileForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const feedback = document.querySelector('#profile-feedback');
  const saveButton = profileForm.querySelector('button');
  const payload = Object.fromEntries(new FormData(profileForm));
  payload.keywords = payload.keywords.split(',').map(value => value.trim()).filter(Boolean);
  saveButton.disabled = true;
  button.disabled = true;
  feedback.textContent = 'Saving…';
  try {
    const response = await fetch('/api/profile', {method:'PUT', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Your background could not be saved.');
    renderProfile(data);
    feedback.textContent = 'Saved. Your next search will use this background.';
    notice.textContent = 'Your background was updated. Run a new search to refresh your matches.';
  } catch (failure) {
    feedback.textContent = failure.message;
  } finally {
    saveButton.disabled = false;
    button.disabled = false;
  }
});

function updateMode() {
  const demo = new FormData(form).get('mode') === 'demo';
  button.textContent = demo ? 'Explore fictional examples' : 'Find people';
  state.textContent = demo ? 'Sample mode · fictional people' : configured
    ? 'Live search configured · OpenAI' : needsWorkspace ? 'Open your workspace to use live discovery' : 'Live search needs local API setup';
  document.querySelector('#search-help').textContent = demo
    ? 'Sample mode makes no API calls. The examples show how matching works.'
    : needsWorkspace ? 'Sign in with your workspace password to use live discovery.' : 'Live searches use your OpenAI API account. Verify the details before reaching out.';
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
  card.append(contactSaveButton(profile, demo));
  return card;
}

async function initialize() {
  try {
    const [configResponse, profileResponse] = await Promise.all([fetch('/api/config'), fetch('/api/profile')]);
    if (!configResponse.ok) throw new Error('Could not load search options. Refresh to try again.');
    const profileData = await profileResponse.json();
    if (!profileResponse.ok) throw new Error(profileData.error || 'Could not load your professional profile.');
    const config = await configResponse.json();
    renderProfile(profileData);
    configured = config.live_ready;
    needsWorkspace = config.hosted && !config.workspace_owner;
    const careerChoices = document.querySelector('#career-choices');
    careerChoices.replaceChildren();
    for (const choice of config.careers) {
      const label = element('label', 'career-choice');
      const input = element('input');
      input.type = 'checkbox'; input.name = 'careers'; input.value = choice.value;
      input.checked = choice.value === 'finance';
      label.append(input, element('span', '', choice.label));
      careerChoices.append(label);
    }
    document.querySelector('#career-options').disabled = false;
    const location = document.querySelector('#location');
    location.replaceChildren(...config.locations.map(choice => new Option(choice.label, choice.value)));
    location.disabled = false;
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
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData);
  payload.careers = formData.getAll('careers');
  if (!payload.careers.length) {
    error.textContent = 'Choose at least one career area.';
    error.hidden = false;
    form.querySelector('[name="careers"]').focus();
    return;
  }
  payload.use_profile = form.elements.use_profile.checked;
  payload.cmu_only = form.elements.cmu_only.checked;
  error.hidden = true;
  button.disabled = true;
  button.textContent = payload.mode === 'demo' ? 'Loading examples…' : 'Finding public profiles…';
  panel.setAttribute('aria-busy', 'true');
  // Freeze filters so a delayed response cannot be mistaken for newer choices.
  const controls = form.querySelectorAll('input, select, button');
  controls.forEach(control => { control.disabled = true; });
  const profileSaveButton = profileForm.querySelector('button');
  profileSaveButton.disabled = true;
  results.replaceChildren();
  document.querySelector('#search-scope').hidden = true;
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
    const scope = document.querySelector('#search-scope');
    scope.textContent = `${demo ? 'Sample filters' : 'Searched'}: ${data.scope}`;
    scope.hidden = false;
    count.textContent = `${data.profiles.length} ${demo ? 'sample' : 'possible'} connection${data.profiles.length === 1 ? '' : 's'}`;
    if (data.profiles.length === 0) {
      const explanation = demo && payload.keywords
        ? 'The fictional examples do not include that focus. Try “student athlete” in sample mode, or use live discovery.'
        : demo ? `No fictional examples match these filters.${payload.cmu_only ? ' Turn off CMU education only to include examples with unconfirmed education.' : ''}`
        : data.empty_message;
      results.append(element('div', 'no-results', explanation));
    } else {
      for (const profile of data.profiles) results.append(profileCard(profile, demo));
    }
  } catch (failure) {
    error.textContent = failure.message;
    error.hidden = false;
    notice.textContent = 'Search could not be completed. Your filters are ready to try again.';
    notice.classList.remove('sample-notice');
    document.querySelector('#search-scope').hidden = true;
    count.textContent = 'Try again';
    empty.hidden = false;
  } finally {
    panel.setAttribute('aria-busy', 'false');
    controls.forEach(control => { control.disabled = false; });
    profileSaveButton.disabled = false;
    button.disabled = false;
    updateMode();
  }
});

initialize();
initializeContacts();
