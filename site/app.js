const $ = (s) => document.querySelector(s);
const PAGE = 60;
const STATUS = { ready: 'Ready to post', hold: 'On hold', scheduled: 'Being posted', posted: 'Posted', failed: 'Failed' };
const PLATFORM = { youtube: 'YouTube', instagram: 'Instagram' };
const LANG = new Intl.DisplayNames(['en'], { type: 'language' });
const NICE = new Intl.NumberFormat('en');
let data; let list = []; let shown = PAGE; let open = -1; let ticket = 0;
const state = { ch: '', q: '', status: '', lang: '', shape: '' };

/** el('p', {className:'x'}, 'text', node): text is always set as text, never as HTML. */
function el(tag, props = {}, ...kids) {
  const n = Object.assign(document.createElement(tag), props);
  n.append(...kids.filter((k) => k !== null && k !== undefined && k !== ''));
  return n;
}
const link = (href, text) => el('a', { href, target: '_blank', rel: 'noopener' }, text);
const time = (s) => (s ? `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}` : '');
const wide = (v) => v.w > v.h;
const name = (c) => data.channels[c]?.name ?? c;
/** One word for a card: posted wins, then whatever still needs doing. */
const main = (v) => ['posted', 'failed', 'scheduled', 'ready', 'hold'].find((s) => Object.values(v.status).includes(s)) ?? 'ready';

function match(v, skipChannel) {
  return (skipChannel || !state.ch || v.ch === state.ch)
    && (!state.status || Object.values(v.status).includes(state.status))
    && (!state.lang || v.lang === state.lang)
    && (!state.shape || (state.shape === 'wide') === wide(v))
    && state.q.toLowerCase().split(/\s+/).every((w) => `${v.title} ${v.id} ${name(v.ch)}`.toLowerCase().includes(w));
}

function card(v, i) {
  const s = main(v);
  const pic = v.poster ? el('img', { src: `${v.dir}/${v.poster}`, alt: '', loading: 'lazy' }) : el('span', {}, 'No picture');
  const b = el('button', { type: 'button' },
    el('span', { className: 'p' }, pic), el('span', { className: 't' }, v.title),
    el('span', { className: 'm' }, [state.ch ? '' : name(v.ch), v.lang ? LANG.of(v.lang) : '', time(v.s)].filter(Boolean).join(', ')),
    el('span', { className: `m ${s}` }, STATUS[s]));
  b.addEventListener('click', () => show(i));
  return el('li', {}, b);
}

function draw() {
  list = data.videos.filter((v) => match(v));
  $('#grid').replaceChildren(...list.slice(0, shown).map(card));
  $('#empty').hidden = list.length > 0;
  $('#more').hidden = list.length <= shown;
  $('#more').textContent = `Show more (${NICE.format(Math.max(0, list.length - shown))} left)`;
  const by = (s) => list.filter((v) => main(v) === s).length;
  $('#sum').textContent = `${NICE.format(list.length)} ${list.length === 1 ? 'video' : 'videos'}: ${NICE.format(by('posted'))} posted, ${by('scheduled') ? `${NICE.format(by('scheduled'))} being posted, ` : ''}${NICE.format(by('ready'))} ready, ${NICE.format(by('hold'))} on hold`;
  const pool = data.videos.filter((v) => match(v, true));
  const tab = (id, text, n) => {
    const b = el('button', { type: 'button' }, text, el('span', {}, NICE.format(n)));
    b.setAttribute('aria-pressed', String(state.ch === id));
    b.addEventListener('click', () => { state.ch = id; shown = PAGE; save(); draw(); $('#channels [aria-pressed=true]').focus(); });
    return b;
  };
  $('#channels').replaceChildren(tab('', 'All', pool.length),
    ...Object.entries(data.channels).map(([id, c]) => tab(id, c.name, pool.filter((v) => v.ch === id).length)));
  about();
}

function about() {
  const c = data.channels[state.ch];
  $('#about').hidden = !c;
  if (!c) return;
  const acc = Object.entries(c.accounts).map(([p, h]) => `${PLATFORM[p] ?? p}: ${h ?? 'no account yet'}`).join(', ');
  const friends = c.collaborators.filter((x) => Object.values(data.channels[x]?.accounts ?? {}).some(Boolean)).map(name);
  const first = el('p', {}, `${c.about ?? ''} `);
  if (c.website) first.append(link(c.website, 'Website'));
  $('#about').replaceChildren(first, el('p', {}, acc),
    friends.length ? el('p', {}, `Invite as collaborators: ${friends.join(', ')}`) : '');
}

const text = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error(r.status); return r; };

function copyBlock(head, body) {
  const b = el('button', { type: 'button' }, 'Copy');
  b.setAttribute('aria-label', `Copy ${head.toLowerCase()}`);
  b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(body); b.textContent = 'Copied'; } catch { b.textContent = 'Select it by hand'; }
    setTimeout(() => { b.textContent = 'Copy'; }, 2000);
  });
  return [el('div', { className: 'head' }, el('h3', {}, head), b), el('pre', {}, body)];
}

async function show(i) {
  open = i;
  const v = list[i]; const mine = ++ticket;
  document.querySelector('.view').classList.toggle('wide', wide(v));
  const player = $('.player');
  player.querySelector('video')?.pause();
  if (v.url) {
    const m = el('video', { src: v.url, controls: true, playsInline: true, preload: 'metadata' });
    if (v.poster) m.poster = `${v.dir}/${v.poster}`;
    m.addEventListener('error', () => player.replaceChildren(el('p', {}, 'This video did not load here. ', link(v.url, 'Download it'), ' to watch it.')));
    player.replaceChildren(m);
  } else player.replaceChildren(el('p', {}, 'The video file is not uploaded yet.'));
  $('#v-title').textContent = v.title;
  $('#v-meta').textContent = [name(v.ch), v.lang ? LANG.of(v.lang) : '', time(v.s), `${v.w} × ${v.h}`, `${v.mb} MB`].filter(Boolean).join(', ');
  $('#v-status').replaceChildren();
  $('#v-body').replaceChildren(el('p', {}, 'Loading the caption…'));
  $('#prev').disabled = i === 0; $('#next').disabled = i === list.length - 1;
  if (!$('#view').open) $('#view').showModal();
  history.replaceState(null, '', `#${v.id}`);
  let rec; let script = '';
  try {
    rec = await (await text(`${v.dir}/video.json`)).json();
    if (v.script) script = (await (await text(`${v.dir}/${v.script}`)).text()).replace(/^# .*\n+/, '').trim();
  } catch { if (mine === ticket) $('#v-body').replaceChildren(el('p', {}, 'The caption did not load. Close this and open it again.')); return; }
  if (mine !== ticket) return;
  $('#v-status').replaceChildren(...Object.entries(rec.platforms).map(([p, s]) => el('span', { className: s.status },
    `${PLATFORM[p] ?? p}: ${STATUS[s.status]}${s.error ? `. ${s.error}` : ''} `)));
  const body = [];
  for (const [p, c] of Object.entries(rec.captions)) {
    if (c.title) body.push(...copyBlock(`${PLATFORM[p] ?? p} title`, c.title), ...copyBlock(`${PLATFORM[p] ?? p} description`, c.description));
    else body.push(...copyBlock(`${PLATFORM[p] ?? p} caption`, c.text));
  }
  if (script) body.push(...copyBlock('Script', script));
  const ul = el('ul', { className: 'links' });
  for (const [p, u] of Object.entries(v.links)) ul.append(el('li', {}, link(u, `Watch on ${PLATFORM[p] ?? p}`)));
  if (v.url) ul.append(el('li', {}, link(v.url, 'Download video')));
  if (v.subs) ul.append(el('li', {}, link(`${v.dir}/${v.subs}`, 'Subtitles')));
  ul.append(el('li', {}, link(`https://github.com/${data.library}/tree/main/${v.dir}`, 'Record on GitHub')));
  $('#v-body').replaceChildren(...body, ul);
}

function save() {
  const p = new URLSearchParams(Object.entries(state).filter(([, x]) => x));
  history.replaceState(null, '', p.size ? `?${p}` : location.pathname);
}

async function start() {
  try { data = await (await text('data.json')).json(); } catch {
    $('#sum').textContent = 'The video list did not load. Reload the page to try again.'; return;
  }
  data.videos.sort((a, b) => a.ch.localeCompare(b.ch) || a.id.localeCompare(b.id));
  for (const l of [...new Set(data.videos.map((v) => v.lang).filter(Boolean))].sort()) $('#lang').append(new Option(LANG.of(l), l));
  for (const [k, x] of new URLSearchParams(location.search)) if (k in state) state[k] = x;
  for (const k of ['q', 'status', 'lang', 'shape']) {
    $(`#${k}`).value = state[k];
    $(`#${k}`).addEventListener('input', (e) => { state[k] = e.target.value; shown = PAGE; save(); draw(); });
  }
  $('#filters').addEventListener('submit', (e) => e.preventDefault());
  $('#filters').addEventListener('reset', () => { Object.assign(state, { q: '', status: '', lang: '', shape: '' }); shown = PAGE; save(); draw(); });
  $('#more').addEventListener('click', () => { const n = shown; shown += PAGE; draw(); $('#grid').children[n]?.querySelector('button').focus(); });
  $('#close').addEventListener('click', () => $('#view').close());
  $('#prev').addEventListener('click', () => open > 0 && show(open - 1));
  $('#next').addEventListener('click', () => open < list.length - 1 && show(open + 1));
  $('#view').addEventListener('click', (e) => { if (e.target === $('#view')) $('#view').close(); });
  $('#view').addEventListener('close', () => { ticket++; $('.player').replaceChildren(); save(); $('#grid').children[open]?.querySelector('button').focus(); });
  $('#foot').append(`Updated ${new Date(data.updated).toLocaleString()}. Records: `, link(`https://github.com/${data.library}`, data.library),
    '. Video files: ', link(`https://github.com/${data.store}`, data.store), '.');
  const want = decodeURIComponent(location.hash.slice(1));
  draw();
  const i = list.findIndex((v) => v.id === want);
  if (want && i >= 0) show(i);
}
start();
