import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { chromium } from 'playwright-core';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MT = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
export async function open(query) {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }); await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const exe = process.env.CHROME_PATH || ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(f => fs.existsSync(f));
  const gpu = process.env.GPU ? [] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  const b = await chromium.launch({ executablePath: exe, args: [...gpu, '--ignore-gpu-blocklist', '--no-proxy-server'] }), p = await b.newPage();
  p.on('console', m => { if (['error'].includes(m.type()) || process.env.V) console.error('[page]', m.text().slice(0, 600)); }); p.on('pageerror', e => console.error('[pageerror]', e.stack));
  await p.goto(`http://127.0.0.1:${srv.address().port}/engine/index.html?${new URLSearchParams(query)}`); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
  return { p, close: async () => { await b.close(); srv.close(); } };
}
