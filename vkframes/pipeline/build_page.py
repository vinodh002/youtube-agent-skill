"""Build ../VK-FRAMES.html: one page listing every batch in ../to-upload.

Each batch folder holds batch.json (written by make_batch.py) plus its files.
The page links to the files by relative path, so open it from the vkframes folder.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VK Frames · Upload board</title>
<style>
  :root {
    --bg: #0f1020; --panel: #181a30; --panel2: #20233d; --line: #2d3155;
    --text: #eef0ff; --muted: #9aa0c8; --yellow: #ffd60a; --red: #e63946; --green: #2ecc71;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--text);
         font: 15px/1.5 "Segoe UI", system-ui, sans-serif; }
  header { padding: 22px 28px 14px; border-bottom: 1px solid var(--line);
           display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; }
  h1 { margin: 0; font-size: 22px; letter-spacing: .5px; }
  h1 span { color: var(--yellow); }
  select, .btn { background: var(--panel2); color: var(--text); border: 1px solid var(--line);
                 border-radius: 8px; padding: 7px 12px; font: inherit; cursor: pointer; }
  .btn:hover, select:hover { border-color: var(--yellow); }
  .btn.primary { background: var(--red); border-color: var(--red); font-weight: 600; text-decoration: none; }
  .progress { color: var(--muted); }
  .progress b { color: var(--green); }
  main { padding: 20px 28px 60px; max-width: 1400px; margin: 0 auto; }
  details.help { background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
                 padding: 10px 16px; margin-bottom: 20px; }
  details.help summary { cursor: pointer; font-weight: 600; }
  details.help ol { margin: 8px 0 4px; color: var(--muted); }
  details.help li b { color: var(--text); }
  .day { background: var(--panel); border: 1px solid var(--line); border-radius: 14px;
         margin-bottom: 18px; display: grid; grid-template-columns: 340px 1fr; overflow: hidden; }
  .day.done { opacity: .55; }
  .media { background: #0a0b16; padding: 14px; display: flex; flex-direction: column; gap: 10px;
           align-items: center; justify-content: flex-start; }
  .media video { width: 100%; border-radius: 8px; background: #000; max-height: 520px; }
  .media img { width: 100%; border-radius: 8px; border: 1px solid var(--line); }
  .media .label { color: var(--muted); font-size: 12px; align-self: flex-start; }
  .media .row { display: flex; gap: 8px; width: 100%; }
  .media .row .btn { flex: 1; text-align: center; text-decoration: none; font-size: 13px; }
  .info { padding: 16px 20px; display: flex; flex-direction: column; gap: 12px; min-width: 0; }
  .top { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .num { background: var(--yellow); color: #111; font-weight: 800; border-radius: 8px; padding: 2px 10px; }
  .when { font-weight: 600; }
  .kind { font-size: 12px; border-radius: 20px; padding: 2px 10px; border: 1px solid var(--line); color: var(--muted); }
  .kind.Video { border-color: var(--red); color: #ff8a93; }
  .done-box { margin-left: auto; display: flex; gap: 6px; align-items: center; cursor: pointer; color: var(--muted); }
  .done-box input { width: 18px; height: 18px; accent-color: var(--green); }
  .field { background: var(--panel2); border: 1px solid var(--line); border-radius: 10px; }
  .field .head { display: flex; justify-content: space-between; align-items: center;
                 padding: 6px 10px 6px 12px; border-bottom: 1px solid var(--line); }
  .field .head span { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .8px; }
  .field .head .btn { padding: 3px 12px; font-size: 13px; }
  .field .head .btn.ok { border-color: var(--green); color: var(--green); }
  .field pre { margin: 0; padding: 10px 12px; white-space: pre-wrap; word-break: break-word;
               font: inherit; max-height: 220px; overflow: auto; }
  .field.title pre { font-size: 18px; font-weight: 700; }
  .empty { color: var(--muted); padding: 40px; text-align: center; }
  nav.tabs { display: flex; gap: 6px; padding: 0 28px; border-bottom: 1px solid var(--line); }
  nav.tabs button { background: none; border: none; color: var(--muted); font: inherit; font-weight: 600;
                    padding: 12px 14px; cursor: pointer; border-bottom: 3px solid transparent; }
  nav.tabs button.on { color: var(--text); border-bottom-color: var(--yellow); }
  .view { display: none; } .view.on { display: block; }
  .setinfo { color: var(--muted); margin: 0 0 14px; }
  .setinfo b { color: var(--yellow); }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }
  .ser { background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px; }
  .ser h2 { margin: 0 0 4px; font-size: 18px; }
  .ser p { margin: 0 0 10px; color: var(--muted); }
  .chip { display: inline-block; font-size: 12px; border-radius: 20px; padding: 2px 10px; margin: 0 6px 6px 0;
          border: 1px solid var(--line); color: var(--muted); }
  .chip.run { border-color: var(--green); color: var(--green); }
  .chip.new { border-color: var(--yellow); color: var(--yellow); }
  table { width: 100%; border-collapse: collapse; margin: 6px 0 10px; font-size: 14px; }
  th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; }
  .next { color: var(--muted); font-size: 14px; }
  .next b { color: var(--text); }
  .idea { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 12px 16px;
          display: flex; gap: 12px; align-items: center; }
  .idea .say { margin-left: auto; font-family: Consolas, monospace; font-size: 13px; color: var(--yellow); }
  .ideas { display: flex; flex-direction: column; gap: 8px; margin-bottom: 18px; }
  h3 { margin: 18px 0 8px; font-size: 15px; color: var(--muted); text-transform: uppercase; letter-spacing: .8px; }
  .used { columns: 2; color: var(--muted); font-size: 14px; }
  @media (max-width: 820px) { .day { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
  <h1>VK FRAMES <span>Upload board</span></h1>
  <select id="batch" aria-label="Choose a set"></select>
  <span class="progress" id="progress"></span>
  <a class="btn primary" href="https://studio.youtube.com" target="_blank" rel="noopener">Open YouTube Studio</a>
</header>
<nav class="tabs">
  <button data-v="sets" class="on">Upload sets</button>
  <button data-v="series">Series</button>
  <button data-v="ideas">Topic ideas</button>
</nav>
<main>
<div class="view on" id="v-sets">
  <p class="setinfo" id="setinfo"></p>
  <details class="help">
    <summary>How to upload one day (about 2 minutes)</summary>
    <ol>
      <li>In YouTube Studio click <b>Create → Upload videos</b> and pick the day's video (use <b>Download video</b> below).</li>
      <li>Copy the <b>Title</b> and <b>Description</b> into YouTube.</li>
      <li>Long video only: <b>Thumbnail → Upload file</b> and pick the downloaded thumbnail.</li>
      <li><b>Audience:</b> "No, it's not made for kids". <b>Show more → Altered content:</b> "No". Paste the <b>Tags</b>. <b>Category:</b> Gaming.</li>
      <li>Click Next three times, choose <b>Schedule</b>, set the date and time shown on the card, then click <b>Schedule</b>.</li>
      <li>Tick <b>Uploaded</b> on the card so you know it's done.</li>
    </ol>
  </details>
  <div id="days"></div>
</div>
<div class="view" id="v-series"><div class="grid" id="series"></div></div>
<div class="view" id="v-ideas">
  <h3>Suggested next sets</h3>
  <div class="ideas" id="ideas"></div>
  <h3>All topic ideas by series</h3>
  <div id="allideas"></div>
  <h3>Already covered (never repeated)</h3>
  <ul class="used" id="used"></ul>
</div>
</main>
<script>
const BATCHES = __DATA__;
const REG = __REG__;
const sel = document.getElementById('batch');
const daysEl = document.getElementById('days');
const fmt = d => new Date(d + 'T00:00:00').toLocaleDateString('en-GB', {weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'});

BATCHES.forEach((b, i) => {
  const o = document.createElement('option');
  o.value = i;
  o.textContent = `${b.series_name ? b.series_name + ' · Ep ' + b.episode + ' · ' + b.topic : b.name}  (${fmt(b.items[0].date)} → ${fmt(b.items[b.items.length - 1].date)})`;
  sel.appendChild(o);
});

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function field(label, text, cls) {
  const f = el('div', 'field ' + (cls || ''));
  const h = el('div', 'head');
  h.appendChild(el('span', '', label));
  const b = el('button', 'btn', 'Copy');
  b.onclick = async () => {
    try { await navigator.clipboard.writeText(text); }
    catch (e) { const t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }
    b.textContent = 'Copied ✓'; b.classList.add('ok');
    setTimeout(() => { b.textContent = 'Copy'; b.classList.remove('ok'); }, 1500);
  };
  h.appendChild(b);
  f.appendChild(h);
  f.appendChild(el('pre', '', text));
  return f;
}

function render() {
  const b = BATCHES[sel.value];
  daysEl.innerHTML = '';
  if (!b) { daysEl.appendChild(el('div', 'empty', 'No sets yet. Ask Claude to "generate".')); return; }
  const base = `to-upload/${b.name}/`;
  const ser = REG.series.find(x => x.id === b.series);
  const si = document.getElementById('setinfo');
  si.innerHTML = '';
  if (b.note) { const n = el('div', '', '⚠ ' + b.note); n.style.cssText = 'color:#ffb703;margin-bottom:6px;font-weight:600'; si.appendChild(n); }
  if (ser) {
    si.append('Series: ', el('b', '', ser.name), ` · Episode ${b.episode} · ${b.topic} · Voices: `,
              Object.values(ser.cast).map(v => v.replace(/^en-\w+-|Neural$/g, '')).join(' + '));
  }
  b.items.forEach(it => {
    const key = `vkf-done-${b.name}-${it.day}`;
    const card = el('section', 'day');
    if (localStorage.getItem(key)) card.classList.add('done');

    const m = el('div', 'media');
    const v = document.createElement('video');
    v.controls = true; v.preload = 'metadata'; v.src = base + it.video;
    m.appendChild(v);
    const row = el('div', 'row');
    const dv = el('a', 'btn', '⬇ Download video'); dv.href = base + it.video; dv.download = it.video;
    row.appendChild(dv);
    m.appendChild(row);
    if (it.thumbnail) {
      m.appendChild(el('div', 'label', 'Thumbnail'));
      const img = document.createElement('img'); img.src = base + it.thumbnail; img.alt = 'Thumbnail';
      m.appendChild(img);
      const r2 = el('div', 'row');
      const dt = el('a', 'btn', '⬇ Download thumbnail'); dt.href = base + it.thumbnail; dt.download = it.thumbnail;
      r2.appendChild(dt); m.appendChild(r2);
    }
    card.appendChild(m);

    const info = el('div', 'info');
    const top = el('div', 'top');
    top.appendChild(el('span', 'num', 'Day ' + it.day));
    top.appendChild(el('span', 'when', `${fmt(it.date)} · ${it.time}`));
    top.appendChild(el('span', 'kind ' + it.kind, it.kind === 'Video' ? 'Main video' : 'Short'));
    const lab = el('label', 'done-box');
    const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = !!localStorage.getItem(key);
    cb.onchange = () => { cb.checked ? localStorage.setItem(key, '1') : localStorage.removeItem(key); card.classList.toggle('done', cb.checked); progress(); };
    lab.appendChild(cb); lab.appendChild(document.createTextNode('Uploaded'));
    top.appendChild(lab);
    info.appendChild(top);
    info.appendChild(field('Title', it.title, 'title'));
    info.appendChild(field('Description', it.description));
    info.appendChild(field('Tags', it.tags));
    if (it.pin_comment) info.appendChild(field('Pin this comment after it goes live', it.pin_comment));
    card.appendChild(info);
    daysEl.appendChild(card);
  });
  progress();
}

function progress() {
  const b = BATCHES[sel.value];
  if (!b) return;
  const n = b.items.filter(it => localStorage.getItem(`vkf-done-${b.name}-${it.day}`)).length;
  document.getElementById('progress').innerHTML = `<b>${n}</b> of ${b.items.length} uploaded`;
}

sel.onchange = render;
render();

document.querySelectorAll('nav.tabs button').forEach(btn => btn.onclick = () => {
  document.querySelectorAll('nav.tabs button').forEach(x => x.classList.toggle('on', x === btn));
  document.querySelectorAll('.view').forEach(v => v.classList.toggle('on', v.id === 'v-' + btn.dataset.v));
});

const voiceName = v => v.replace(/^en-\w+-|Neural$/g, '');
const serEl = document.getElementById('series');
REG.series.forEach(x => {
  const c = el('div', 'ser');
  c.appendChild(el('h2', '', x.name));
  c.appendChild(el('p', '', x.pitch));
  const st = (x.status || '').startsWith('run') ? 'run' : (x.status === 'new' ? 'new' : '');
  c.appendChild(el('span', 'chip ' + st, x.status));
  c.appendChild(el('span', 'chip', 'Made by ' + x.made_by));
  if (Object.keys(x.cast).length) c.appendChild(el('span', 'chip', 'Voices: ' + Object.values(x.cast).map(voiceName).join(' + ')));
  if (x.episodes.length) {
    const t = el('table');
    t.innerHTML = '<tr><th>Ep</th><th>Topic</th><th>Dates</th><th>Status</th></tr>';
    x.episodes.forEach(e => {
      const r = t.insertRow();
      [e.n, e.topic, e.dates, e.how].forEach(v => r.insertCell().textContent = v);
    });
    c.appendChild(t);
  } else c.appendChild(el('p', '', 'No episodes yet.'));
  const nx = el('div', 'next');
  nx.append('Next up: ', el('b', '', x.next_topics[0] || '—'));
  if (x.next_topics.length > 1) nx.append(' · then ' + x.next_topics.slice(1, 4).join(', '));
  c.appendChild(nx);
  serEl.appendChild(c);
});

const ideasEl = document.getElementById('ideas');
REG.series.filter(x => x.made_by === 'Claude' && x.next_topics.length).forEach(x => {
  const n = x.episodes.length + 1;
  const d = el('div', 'idea');
  d.append(el('span', 'chip ' + ((x.status || '').startsWith('run') ? 'run' : 'new'), x.name + ' · Ep ' + n));
  d.append(el('b', '', x.next_topics[0]));
  d.append(el('span', 'say', `say: generate ${x.name} – ${x.next_topics[0]}`));
  ideasEl.appendChild(d);
});
const all = document.getElementById('allideas');
REG.series.forEach(x => {
  if (!x.next_topics.length) return;
  const p = el('p', 'next');
  p.append(el('b', '', x.name + ': '), x.next_topics.join(' · '));
  all.appendChild(p);
});
const used = document.getElementById('used');
REG.used_facts.forEach(f => used.appendChild(el('li', '', f)));
(REG.channel_history || []).slice(1).forEach(f => used.appendChild(el('li', '', 'On channel before: ' + f)));
</script>
</body>
</html>
"""


def main():
    batches = []
    for f in sorted((ROOT / "to-upload").glob("*/batch.json")):
        batches.append(json.loads(f.read_text(encoding="utf-8")))
    batches.sort(key=lambda b: b["items"][0]["date"], reverse=True)
    data = json.dumps(batches, ensure_ascii=False).replace("</", "<\\/")
    reg = json.loads((ROOT / "series.json").read_text(encoding="utf-8"))
    reg_js = json.dumps(reg, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "VK-FRAMES.html"
    out.write_text(PAGE.replace("__DATA__", data).replace("__REG__", reg_js), encoding="utf-8")
    print(f"page: {out} ({len(batches)} sets)")


if __name__ == "__main__":
    main()
