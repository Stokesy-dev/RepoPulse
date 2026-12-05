const repository = document.querySelector('#repository');
const label = document.querySelector('#label');
const stale = document.querySelector('#stale');
const unanswered = document.querySelector('#unanswered');
const status = document.querySelector('#status');
const issues = document.querySelector('#issues');
const retry = document.querySelector('#retry');
let controller;
let reposLoaded = false;

async function read(path, signal) {
  const response = await fetch(path, { signal });
  if (!response.ok) throw new Error('Unable to load issue data.');
  return response.json();
}

function make(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function show(rows) {
  status.textContent = !rows.length ? 'No issues match these filters.' : `${rows.length} matching issue${rows.length === 1 ? '' : 's'}`;
  issues.replaceChildren(...rows.map(row => {
    const item = make('li', '');
    const metadata = [row.state, `${row.comments_count} comments`, ...row.labels].join(' · ');
    item.append(make('h2', `#${row.number} ${row.title}`), make('p', metadata));
    return item;
  }));
}

async function load(resetLabels = false) {
  controller?.abort();
  controller = new AbortController();
  const { signal } = controller;
  retry.hidden = true;
  status.textContent = 'Loading issues…';
  try {
    if (!reposLoaded) {
      const [mode, repos] = await Promise.all([read('/dashboard-mode', signal), read('/repos', signal)]);
      document.querySelector('#mode').hidden = !mode.sample;
      repository.replaceChildren(...repos.map(repo => new Option(`${repo.owner}/${repo.name}`, repo.id)));
      reposLoaded = true;
    }
    if (!repository.value) {
      status.textContent = 'No repository snapshots yet. Register and sync one through the API.';
      return;
    }
    const path = `/repos/${repository.value}/issues`;
    if (resetLabels) {
      const available = await read(path, signal);
      const labels = [...new Set(available.flatMap(row => row.labels))].sort();
      label.replaceChildren(new Option('All labels', ''), ...labels.map(item => new Option(item, item)));
    }
    const filters = new URLSearchParams();
    if (label.value) filters.set('label', label.value);
    if (stale.value) filters.set('stale_days', stale.value);
    if (unanswered.checked) filters.set('unanswered', 'true');
    show(await read(`${path}?${filters}`, signal));
  } catch (error) {
    if (signal.aborted) return;
    issues.replaceChildren();
    status.textContent = 'Couldn’t load the issue snapshot.';
    retry.hidden = false;
  }
}

document.querySelector('form').addEventListener('submit', event => { event.preventDefault(); load(); });
repository.addEventListener('change', () => load(true));
retry.addEventListener('click', () => load(!reposLoaded));
load(true);
