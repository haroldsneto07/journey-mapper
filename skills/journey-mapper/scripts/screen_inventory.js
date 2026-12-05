// screen_inventory.js: what one open screen offers to the person, as a browser sees it (references/format.md,
// "Screens and scores"; the order of work is in references/screens.md).
//
// One expression, no dependency, read-only: it clicks nothing, types nothing and never reads what is typed in a
// field (only names: aria-label, the field's <label>, title, placeholder, visible text). Run it in the page with
// whatever browser the agent can drive (a browser tool's JavaScript action, Playwright `page.evaluate(source)`,
// the Chrome DevTools console) AFTER the screen finished loading, once per screen and per width.
//
// It returns a short summary and keeps the full result as a string in `window.__screen_inv`:
//   INV::{"path","title","w","h","scroll","first_view","items":[[type, name, count, region], ...]}
// A tool that cuts long results reads the string in pieces: `window.__screen_inv.length`, then
// `window.__screen_inv.slice(0, 900)`, `window.__screen_inv.slice(900, 1800)`, ... Save the joined text to a file
// and give it to `journey_map.py screens live --id <screen> --from <file>`.
//
// type is one of: button field date select menu tab switch checkbox file link dialog panel.
// region is `screen`, `menu` (a side bar) or `top` (a top bar): only `screen` counts for the screen.
// scroll = page height / window height. first_view = controls of the screen visible without scrolling.
(() => {
  const W = window.innerWidth, H = window.innerHeight;
  const shown = (e) => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && !e.closest('[aria-hidden="true"], [inert]');
  };
  const clean = (t) => String(t || '').replace(/\s+/g, ' ').trim().slice(0, 60);
  const name = (e) => {
    const by = (e.getAttribute('aria-labelledby') || '').split(/\s+/).map((id) => id && document.getElementById(id)).filter(Boolean)
      .map((x) => x.textContent).join(' ');
    const tag = e.tagName.toLowerCase(), type = (e.getAttribute('type') || '').toLowerCase();
    const field = tag === 'input' || tag === 'textarea' || tag === 'select';
    const lab = field && e.labels && e.labels[0] ? e.labels[0].textContent : '';
    // a field's value is what the person typed: never read it. A submit button's value is its caption.
    const own = field ? (tag === 'input' && ['submit', 'button', 'reset'].includes(type) ? e.value : '')
      : (e.innerText || '').trim().split('\n')[0];
    const img = !field && e.querySelector ? (e.querySelector('img[alt], svg[aria-label]') || null) : null;
    return clean(e.getAttribute('aria-label') || by || lab || e.getAttribute('title') || e.getAttribute('placeholder') || own
      || (img && (img.getAttribute('alt') || img.getAttribute('aria-label'))) || '');
  };
  const kind = (e) => {
    const t = e.tagName.toLowerCase(), role = (e.getAttribute('role') || '').toLowerCase(), pop = (e.getAttribute('aria-haspopup') || '').toLowerCase();
    if (role === 'switch') return 'switch';
    if (role === 'tab') return 'tab';
    if (role === 'combobox' || role === 'listbox' || t === 'select' || pop === 'listbox') return 'select';
    if (pop === 'menu' || pop === 'true') return 'menu';
    if (pop === 'dialog') return 'dialog';
    if (t === 'input') {
      const ty = (e.type || 'text').toLowerCase();
      if (ty === 'checkbox' || ty === 'radio') return 'checkbox';
      if (ty === 'file') return 'file';
      if (['date', 'datetime-local', 'time', 'month', 'week'].includes(ty)) return 'date';
      if (['submit', 'button', 'reset', 'image'].includes(ty)) return 'button';
      return 'field';
    }
    if (t === 'textarea' || e.isContentEditable || role === 'textbox' || role === 'searchbox') return 'field';
    if (role === 'checkbox' || role === 'radio') return 'checkbox';
    if (t === 'a' || role === 'link') return 'link';
    return 'button';
  };
  // The frame: a tall narrow block on the left is the side bar; a short wide block at the top is the top bar
  // (on a phone the menu often wraps there, so it may take up to a quarter of the window).
  let left = 0, top = 0;
  const frame = [];
  document.querySelectorAll('aside, nav, header, [role="navigation"], [role="banner"], [class*="sidebar" i], [class*="topbar" i]').forEach((b) => {
    if (!shown(b)) return;
    const r = b.getBoundingClientRect(), y = r.top + window.scrollY;
    if (r.left <= 8 && r.height >= H * 0.6 && r.width <= W * 0.4) { left = Math.max(left, r.right); frame.push([b, 'menu']); }
    else if (y <= 8 && r.width >= W * 0.6 && r.height <= Math.max(120, H * 0.25)) { top = Math.max(top, y + r.height); frame.push([b, 'top']); }
  });
  const region = (e) => {
    if (e.closest('dialog[open], [role="dialog"], [role="alertdialog"]')) return 'screen';
    const inside = frame.find((f) => f[0].contains(e));
    if (inside) return inside[1];
    const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2 + window.scrollY;
    if (left && x < left) return 'menu';
    if (top && y < top) return 'top';
    return 'screen';
  };
  const sel = 'button, a[href], input, textarea, select, summary, [role="button"], [role="link"], [role="combobox"], [role="listbox"], '
    + '[role="tab"], [role="switch"], [role="checkbox"], [role="radio"], [role="textbox"], [role="searchbox"], [contenteditable="true"]';
  const groups = new Map();
  let first = 0;
  document.querySelectorAll(sel).forEach((e) => {
    if ((e.type || '') === 'hidden' || !shown(e)) return;
    if (e.matches('[role="combobox"] input, [role="button"] button, a button, button a')) return;   // one control, not two
    const reg = region(e), k = kind(e) + '\u0001' + name(e) + '\u0001' + reg;
    groups.set(k, (groups.get(k) || 0) + 1);
    const r = e.getBoundingClientRect();
    if (reg === 'screen' && r.top < H && r.bottom > 0 && r.left < W && r.right > 0) first += 1;
  });
  const items = [...groups.entries()].map(([k, n]) => { const [t, r, g] = k.split('\u0001'); return [t, r, n, g]; });
  const doc = document.documentElement;
  const out = { path: location.pathname + location.hash, title: clean(document.title), w: W, h: H,
    scroll: Math.round(Math.max(doc.scrollHeight, document.body ? document.body.scrollHeight : 0) / H * 100) / 100,
    first_view: first, items };
  window.__screen_inv = 'INV::' + JSON.stringify(out);
  const count = (g) => items.filter((i) => i[3] === g).reduce((a, i) => a + i[2], 0);
  return 'screen_inventory: ' + count('screen') + ' controls on the screen, ' + (count('menu') + count('top')) + ' in the frame, ' + first
    + ' in the first view, scroll ' + out.scroll + '; full text in window.__screen_inv (' + window.__screen_inv.length + ' characters)';
})()
