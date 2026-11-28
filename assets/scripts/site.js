'use strict';

const key = 'study-engine.reading.v1';
const themeKey = 'study-engine.theme.v1';
const { page, root, article: articleId } = document.body.dataset;
const $ = (selector) => document.querySelector(selector);
const all = (selector) => Array.from(document.querySelectorAll(selector));
let memory = {};
let catalog = [];

function load() {
  try {
    memory = JSON.parse(localStorage.getItem(key) || '{}');
  } catch { /* An unavailable store still permits reading during this visit. */ }
  return memory;
}

function save(records) {
  memory = records;
  try {
    localStorage.setItem(key, JSON.stringify(records));
  } catch {
    const status = $('#article-status') || $('#backup-status');
    if (status) status.textContent = 'Browser storage is unavailable. Changes last for this visit.';
  }
}

function update(id, changes) {
  const records = load();
  records[id] = { ...records[id], ...changes, updated: Date.now() };
  save(records);
  return records[id];
}

function theme() {
  return document.documentElement.dataset.theme ||
    (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
}

function setTheme(value) {
  document.documentElement.dataset.theme = value;
  try { localStorage.setItem(themeKey, value); } catch { /* Use the in-memory preference. */ }
  $('.theme').ariaLabel = 'Use ' + (value === 'dark' ? 'light' : 'dark') + ' theme';
}

$('.theme').hidden = false;
$('.theme').ariaLabel = 'Use ' + (theme() === 'dark' ? 'light' : 'dark') + ' theme';
$('.theme').onclick = () => setTheme(theme() === 'dark' ? 'light' : 'dark');

function refreshStates() {
  const records = load();
  for (const row of all('.entry[data-id]')) {
    row.querySelector('.state').textContent = records[row.dataset.id]?.read ? 'Read' : 'Unread';
  }
}

function syncButtons() {
  const record = load()[articleId] || {};
  for (const [id, field, active, inactive] of [
    ['bookmark', 'saved', 'Bookmarked', 'Bookmark'],
    ['read', 'read', 'Mark as unread', 'Mark as read'],
  ]) {
    const button = $('#' + id);
    button.setAttribute('aria-pressed', String(Boolean(record[field])));
    button.querySelector('span').textContent = record[field] ? active : inactive;
    button.hidden = false;
    button.onclick = () => {
      update(articleId, { [field]: !load()[articleId]?.[field] });
      syncButtons();
    };
  }
}

function initArticle() {
  const previous = load()[articleId]?.position || 0;
  update(articleId, { opened: Date.now() });
  syncButtons();
  const link = $('#link');
  link.hidden = false;
  link.onclick = async () => {
    try {
      await navigator.clipboard.writeText(location.href.split('#')[0]);
      $('#article-status').textContent = 'Link copied.';
    } catch { $('#article-status').textContent = 'Copy the address from your browser’s address bar.'; }
  };
  const maxScroll = () => Math.max(0, document.documentElement.scrollHeight - innerHeight);
  if (previous > 0.02 && previous < 0.99 && !location.hash) {
    const resume = document.createElement('button');
    resume.className = 'button';
    resume.textContent = 'Resume reading';
    resume.onclick = () => { scrollTo(0, previous * maxScroll()); resume.remove(); };
    $('.tools').append(resume);
  }
  let pendingPosition;
  let timer;
  const storePosition = () => {
    clearTimeout(timer);
    timer = undefined;
    if (pendingPosition !== undefined) {
      update(articleId, { position: pendingPosition });
      pendingPosition = undefined;
    }
  };
  window.addEventListener('scroll', () => {
    const extent = maxScroll();
    if (!extent) return;
    pendingPosition = Math.max(0, Math.min(1, scrollY / extent));
    if (timer === undefined) timer = setTimeout(storePosition, 200);
  }, { passive: true });
  window.addEventListener('pagehide', storePosition);
  document.addEventListener('visibilitychange', () => { if (document.hidden) storePosition(); });
}

function initFilters() {
  const form = $('.filters');
  form.hidden = false;
  const filter = () => {
    const query = $('#query').value.trim().toLocaleLowerCase();
    for (const row of all('.month .entry')) {
      const { category, level, search } = row.dataset;
      row.hidden = (Boolean($('#category').value) && category !== $('#category').value) ||
        (Boolean($('#level').value) && level !== $('#level').value) ||
        !search.toLocaleLowerCase().includes(query);
    }
    for (const month of all('.month')) month.hidden = !month.querySelector('.entry:not([hidden])');
    $('#no-results').hidden = Boolean($('.entry:not([hidden])'));
  };
  form.oninput = filter;
  form.onchange = filter;
  form.onsubmit = (event) => { event.preventDefault(); filter(); };
  filter();
}

function renderLibrary() {
  const list = $('#library');
  const records = load();
  const isSaved = page === 'bookmarks';
  const items = catalog.filter((item) => {
    const record = records[item.id];
    return isSaved ? record?.saved : record?.opened || record?.read;
  });
  if (!isSaved) items.sort((a, b) => (records[b.id].opened || 0) - (records[a.id].opened || 0));
  list.replaceChildren();
  for (const item of items) {
    const row = document.createElement('div');
    row.className = 'entry';
    row.dataset.id = item.id;
    row.innerHTML = '<div><a class="entry-title"></a><div class="meta"></div></div><span class="state"></span>';
    const link = row.querySelector('a');
    link.href = root + item.url;
    link.textContent = item.title;
    row.querySelector('.meta').textContent = [item.date, item.category, item.difficulty, item.minutes + ' min'].join(' · ');
    if (isSaved) {
      const remove = document.createElement('button');
      remove.className = 'button';
      remove.textContent = 'Remove';
      remove.setAttribute('aria-label', 'Remove bookmark for ' + item.title);
      remove.onclick = () => { update(item.id, { saved: false }); renderLibrary(); };
      row.append(remove);
    }
    list.append(row);
  }
  if (!items.length) {
    const empty = document.createElement('p');
    empty.className = 'empty';
    empty.textContent = isSaved ? 'No bookmarks yet. ' : 'Your next article will appear here. ';
    const archive = document.createElement('a');
    archive.href = root + 'archive/';
    archive.textContent = 'Browse editions';
    empty.append(archive);
    list.append(empty);
  }
  refreshStates();
}

function validateBackup(data) {
  if (!data || data.format !== 'study-engine' || data.version !== 1 ||
      !['light', 'dark'].includes(data.theme) || !data.records ||
      typeof data.records !== 'object' || Array.isArray(data.records)) throw Error();
  for (const [id, record] of Object.entries(data.records)) {
    if (!/^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id) ||
        !record || typeof record !== 'object' || Array.isArray(record)) throw Error();
    for (const [field, value] of Object.entries(record)) {
      if (['saved', 'read'].includes(field) && typeof value === 'boolean') continue;
      if (['opened', 'updated'].includes(field) && Number.isSafeInteger(value) && value >= 0) continue;
      if (field === 'position' && Number.isFinite(value) && value >= 0 && value <= 1) continue;
      throw Error();
    }
  }
}

async function initLibrary() {
  try {
    const response = await fetch(root + 'index.json');
    if (!response.ok) throw Error();
    catalog = await response.json();
  } catch {
    $('#library').textContent = 'The edition index could not load. Reload to try again.';
    return;
  }
  renderLibrary();
  $('.backup').hidden = false;
  $('#export').onclick = () => {
    const data = { format: 'study-engine', version: 1, theme: theme(), records: load() };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'study-engine-reading.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  };
  $('#import').onchange = async (event) => {
    const file = event.target.files[0];
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      validateBackup(data);
      const records = { ...load() };
      for (const [id, incoming] of Object.entries(data.records)) {
        const local = records[id] || {};
        const newer = (incoming.updated || 0) >= (local.updated || 0);
        records[id] = newer ? { ...local, ...incoming } : { ...incoming, ...local };
        records[id].opened = Math.max(incoming.opened || 0, local.opened || 0);
      }
      save(records);
      setTheme(data.theme);
      renderLibrary();
      $('#backup-status').textContent = 'Reading data imported.';
    } catch { $('#backup-status').textContent = 'Invalid Study Engine backup. Choose a version 1 export.'; }
    event.target.value = '';
  };
}

function initLab() {
  const buttons = all('#parity-lab button');
  let flipped = 6;
  buttons.forEach((button, index) => {
    button.disabled = false;
    button.onclick = () => {
      flipped = flipped === index + 1 ? 0 : index + 1;
      let syndrome = 0;
      buttons.forEach((cell, i) => {
        const changed = flipped === i + 1;
        const value = Number(cell.dataset.sent) ^ Number(changed);
        cell.setAttribute('aria-pressed', String(changed));
        cell.querySelector('b').textContent = value;
        if (value) syndrome ^= i + 1;
      });
      const failures = [1, 2, 4].filter((mask) => mask & syndrome);
      const prefix = failures.length === 1 ? 'Check ' : 'Checks ';
      const verb = failures.length === 1 ? ' fails' : ' fail';
      $('#parity-lab output').textContent = syndrome ?
        prefix + failures.join(' + ') + verb + ' → position ' + syndrome : 'All checks pass → no error';
    };
  });
}

if (page === 'article') initArticle();
if (page === 'archive') initFilters();
if (page === 'history' || page === 'bookmarks') initLibrary();
if ($('#parity-lab')) initLab();
refreshStates();
window.addEventListener('pageshow', () => {
  if (page === 'article') syncButtons();
  if ($('#library') && catalog.length) renderLibrary();
  refreshStates();
});
window.addEventListener('storage', (event) => {
  if (event.key === themeKey && ['dark', 'light'].includes(event.newValue)) setTheme(event.newValue);
  if (event.key !== key) return;
  if (page === 'article') syncButtons();
  if ($('#library') && catalog.length) renderLibrary();
  refreshStates();
});
