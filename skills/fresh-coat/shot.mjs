// Full-page screenshots of a local HTML page at phone, tablet and desktop width, using the
// Chrome or Edge already installed. No dependencies (Node 22 or later, for its built-in WebSocket).
// usage: node shot.mjs <page.html> [outDir] [widths, default 390,768,1280]
// Writes <outDir>/<width>-<n>.png, each covering up to 4 screens, top to bottom.
// A width written as WxH (1200x630, for a link preview) shoots only the first screen at that exact size.
// At each full width it also runs axe-core's WCAG A and AA checks and prints every failure found.
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [page, out = 'shots', widthArg = '390,768,1280'] = process.argv.slice(2);
if (!page || !existsSync(page)) { console.error('usage: node shot.mjs <page.html> [outDir] [widths]'); process.exit(1); }

const browser = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge',
].find(p => p && existsSync(p));
if (!browser) { console.error('No Chrome or Edge found. Set CHROME_PATH.'); process.exit(1); }

const HEIGHT = { 390: 844, 768: 1024 }, PER_IMAGE = 4;
const axePath = join(dirname(fileURLToPath(import.meta.url)), 'axe.min.js'), axe = existsSync(axePath) ? readFileSync(axePath, 'utf8') : null;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const within = (ms, p) => Promise.race([p, sleep(ms).then(() => { throw new Error('timeout'); })]);
mkdirSync(out, { recursive: true });

// Chrome's one-shot --screenshot mode hangs on some pages, so drive it over the DevTools protocol instead.
const profile = mkdtempSync(join(tmpdir(), 'shot-'));
const chrome = spawn(browser, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars',
  '--allow-file-access-from-files', '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });
const quit = () => {
  if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(chrome.pid), '/T', '/F'], { stdio: 'ignore' }); else chrome.kill('SIGKILL');
  try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}
};

let port;
for (let i = 0; i < 150 && !port; i++) { await sleep(100); try { port = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch {} }
if (!port) { quit(); console.error('Chrome did not start.'); process.exit(1); }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = fail; });
let id = 0; const pending = new Map(), waiters = [];
ws.onmessage = ({ data }) => {
  const m = JSON.parse(data);
  if (m.id && pending.has(m.id)) { const { ok, fail } = pending.get(m.id); pending.delete(m.id); m.error ? fail(new Error(m.error.message)) : ok(m.result); }
  else for (const w of waiters.filter(w => w.method === m.method)) { waiters.splice(waiters.indexOf(w), 1); w.ok(); }
};
const send = (method, params = {}) => within(30e3, new Promise((ok, fail) => { pending.set(++id, { ok, fail }); ws.send(JSON.stringify({ id, method, params })); }));
const once = method => new Promise(ok => waiters.push({ method, ok }));
await send('Page.enable');

const url = pathToFileURL(resolve(page)).href;
for (const size of widthArg.split(',')) {
  const [w, fixed] = size.toLowerCase().split('x').map(Number), h = fixed || HEIGHT[w] || 800;
  try {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 600 });
    const loaded = once('Page.loadEventFired');
    await send('Page.navigate', { url });
    await within(15e3, loaded).catch(() => {}); // a page still loading something after 15s is shot as it stands
    // Scroll through once so scroll-triggered reveals run, then come back to the top.
    const { result } = await send('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression: `(async () => {
      const wait = ms => new Promise(r => setTimeout(r, ms)), el = document.documentElement;
      el.style.scrollBehavior = 'auto';
      for (let y = 0; y < el.scrollHeight; y += ${Math.round(h / 2)}) { scrollTo(0, y); await wait(150); }
      scrollTo(0, 0); await Promise.race([document.fonts.ready, wait(3000)]); await wait(800);
      return el.scrollHeight; })()` });
    const full = fixed ? h : Math.max(h, result.value || h), screens = Math.ceil(full / h);
    for (let from = 0, n = 1; from < screens; from += PER_IMAGE, n++) {
      const y = from * h, height = Math.min(PER_IMAGE * h, full - y), file = join(out, `${w}-${n}.png`);
      try {
        const { data } = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: !fixed, clip: { x: 0, y, width: w, height, scale: 1 } });
        writeFileSync(file, Buffer.from(data, 'base64')); console.log(file);
      } catch { console.error(`Chrome didn't capture ${w}-${n}.png within 30 seconds; skipped.`); }
    }
    if (axe && !fixed) {
      await send('Runtime.evaluate', { expression: axe });
      const { result: r } = await send('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression: `axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'], resultTypes: ['violations'] })
        .then(r => r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.map(n => ({ at: n.target.join(' '), why: [...n.any, ...n.all, ...n.none][0]?.message || n.failureSummary })) })))` });
      const found = r.value || [];
      if (!found.length) console.log(`No WCAG failures at ${w}px.`);
      else {
        console.log(`WCAG failures at ${w}px (axe). Fix every one:`);
        for (const v of found) {
          console.log(`  ${v.id} (${v.impact}): ${v.help}`);
          for (const n of v.nodes.slice(0, 5)) console.log(`    ${n.at}: ${n.why}`);
          if (v.nodes.length > 5) console.log(`    and ${v.nodes.length - 5} more`);
        }
      }
    }
  } catch (e) { console.error(`Couldn't load the page at ${w}px wide (${e.message}); skipped that width.`); }
}
ws.close(); quit();
process.exit(0);
