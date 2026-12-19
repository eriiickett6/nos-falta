// Enruta la app a archivos locales y a los datos de ejemplo
const fs = require('fs'), path = require('path');
const REPO = path.join(__dirname, '../..');
const SB = process.env.SUPABASE_JS || path.join(__dirname, 'supabase.js');
const mock = require('./mock.js');
const LOG = [];
async function setup(ctx) {
  await ctx.route('**/*', async (route) => {
    const req = route.request(); const u = new URL(req.url());
    const json = (b) => route.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' }, body: JSON.stringify(b) });
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
    if (u.hostname === 'cdn.jsdelivr.net' && u.pathname.includes('supabase-js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(SB) });
    if (u.hostname === 'nosfalta.vibesgoagency.com' && u.pathname.startsWith('/api/')) {
      const m = u.pathname.match(/\/rest\/v1\/rpc\/([a-z_0-9]+)/);
      if (m) { let a = {}; try { a = JSON.parse(req.postData() || '{}') } catch (e) {} const r = mock.rpc(m[1], a); LOG.push('rpc ' + m[1] + (r === null ? ' (null)' : '')); return json(r); }
      const t = u.pathname.match(/\/rest\/v1\/([a-z_]+)/);
      if (t) { LOG.push('tabla ' + t[1]); return json(t[1] === 'stores' ? mock.STORES : t[1] === 'categories' ? mock.CATS : []); }
      if (u.pathname.includes('/auth/')) { LOG.push('auth ' + u.pathname); return json({}); }
      LOG.push('?? ' + u.pathname); return json(null);
    }
    if (u.hostname === 'nosfalta.local') {
      if (u.pathname.startsWith('/mockimg/')) return route.fulfill({ contentType: 'image/svg+xml', body: mock.svg(Number(path.basename(u.pathname, '.svg'))) });
      let f = path.join(REPO, decodeURIComponent(u.pathname)); if (u.pathname === '/') f = path.join(REPO, 'index.html');
      if (fs.existsSync(f) && fs.statSync(f).isFile()) return route.fulfill({ path: f });
      return route.fulfill({ status: 404, body: '' });
    }
    if (u.hostname === 'www.google.com' && u.pathname.includes('favicons')) return route.fulfill({ status: 404, body: '' });
    LOG.push('fuera ' + u.hostname + u.pathname.slice(0, 40));
    return route.abort();
  });
}
module.exports = { setup, LOG };
