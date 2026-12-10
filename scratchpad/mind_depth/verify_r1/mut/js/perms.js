// His permissions (A5): what Android and Termux give him, what each gives him, and the fix for each. Read from the
// house (GET /api/permissions, alive/perms.py). Built from elements and textContent only: no innerHTML anywhere.
// "I did this" is for the settings Termux can't read (battery, overlay, the child-process killer); the house still
// shows a freeze it saw, whatever was said.

const STATE_WORDS = { granted: 'granted', missing: 'missing', off: 'off' };
const el = (tag, props = {}, kids = []) => { const e = Object.assign(document.createElement(tag), props); for (const k of kids) if (k) e.append(k); return e; };

// one row: the name, a state chip, what it gives him, the fix (a command with a Copy button, or an Android path)
export function permRow(it, { onConfirm = null, copy = null } = {}) {
  const state = STATE_WORDS[it.state] || 'missing';
  const chip = el('span', { className: `perm-chip ${state}`, textContent: it.confirmed && state === 'granted' ? 'granted (you said)' : state });
  const head = el('div', { className: 'perm-head' }, [el('span', { className: 'perm-name', textContent: String(it.name || it.id) }), chip]);
  const kids = [head];
  if (it.gives) kids.push(el('p', { className: 'perm-gives', textContent: String(it.gives) }));
  if (it.detail) kids.push(el('p', { className: 'perm-detail', textContent: String(it.detail) }));
  if (it.fix && state !== 'granted') {
    if (it.fixKind === 'command') {
      const code = el('code', { textContent: String(it.fix) });
      const btn = el('button', { type: 'button', className: 'btn perm-copy', textContent: 'Copy' });
      btn.onclick = async () => {
        try { await (copy || ((t) => navigator.clipboard.writeText(t)))(String(it.fix)); btn.textContent = 'Copied'; }
        catch (e) { btn.textContent = 'Select it above'; }
        setTimeout(() => { btn.textContent = 'Copy'; }, 2000);
      };
      kids.push(el('div', { className: 'perm-fix' }, [code, btn]));
    } else kids.push(el('p', { className: 'perm-fix plain', textContent: String(it.fix) }));
  }
  if (it.confirm && !it.confirmed && onConfirm) {
    const b = el('button', { type: 'button', className: 'btn ghost', textContent: 'I did this' });
    b.onclick = () => onConfirm(it.id);
    kids.push(b);
  }
  const row = el('div', { className: `perm-row ${state}` }, kids);
  row.dataset.id = it.id;
  return row;
}

// the groups in the house's order
export function renderPerms(box, view, opts = {}) {
  box.replaceChildren();
  const items = view && Array.isArray(view.items) ? view.items : [];
  let group = null;
  for (const it of items) {
    if (it.group !== group) { group = it.group; box.append(el('h3', { className: 'perm-group', textContent: String(group || '') })); }
    box.append(permRow(it, opts));
  }
  return items.length;
}

// the sheet: open, read, "Check again", "I did this", "Restart his closed life"
export async function openPerms({ fetch: f = (u, o) => globalThis.fetch(u, o), doc = document } = {}) {
  const $ = (s) => doc.querySelector(s);
  const sheet = $('#perms'), list = $('#permsList'), note = $('#permsNote');
  if (!sheet || !list) return null;
  sheet.hidden = false;
  const get = async (path, body) => {
    const r = await f(path, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    let d = null; try { d = await r.json(); } catch (e) { /* not json */ }
    return { ok: r.ok, data: d };
  };
  const draw = (v) => {
    renderPerms(list, v, { onConfirm: async (id) => { const r = await get('/api/permissions/confirm', { id }); if (r.ok) load(); } });
    const runner = v && Array.isArray(v.items) ? v.items.find(i => i.id === 'runner') : null;
    $('#permsRestart').hidden = !(runner && runner.restart);
  };
  const load = async (force = false) => {
    note.textContent = force ? 'Checking…' : '';
    try {
      const r = force ? await get('/api/permissions/recheck', {}) : await get('/api/permissions');
      if (r.ok && r.data) { draw(r.data); note.textContent = ''; } else note.textContent = "The house didn't answer. Is serve.py running in Termux?";
      return r.data;
    } catch (e) { note.textContent = "The house didn't answer. Is serve.py running in Termux?"; return null; }
  };
  $('#permsCheck').onclick = () => load(true);
  $('#permsRestart').onclick = async () => { await get('/api/runner/restart', {}); load(); };
  $('#permsClose').onclick = () => { sheet.hidden = true; };
  sheet.onclick = (e) => { if (e.target === sheet) sheet.hidden = true; };
  return load();
}
