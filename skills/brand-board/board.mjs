// Builds a brand board from its tokens and a layout, so every swatch, hex and colour on it comes from one file. No dependencies.
// node board.mjs build <folder>                         reads tokens.json and layout.html, writes board.html (open it, or shoot it with shot.mjs)
// node board.mjs canvas <folder> <urls.json> <out.dc.html>   the same board as a Design canvas artboard; urls.json maps each file name to its uploaded address
// node board.mjs png <art.svg|art.html> <W>x<H> <out.png>    artwork to PNG with a see-through background, for mockups.py
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const lum = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
export const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };

/** The palette's own light or dark for text on a colour, or plain black or white when neither reaches 4.5:1. */
export function inkOn(hex, colors) {
  const by = colors.map(c => c.hex).sort((a, b) => lum(a) - lum(b)), best = ratio(hex, by[0]) > ratio(hex, by.at(-1)) ? by[0] : by.at(-1);
  return ratio(hex, best) >= 4.5 ? best : ratio(hex, '#000000') > ratio(hex, '#ffffff') ? '#000000' : '#ffffff';
}

/** tokens + layout -> the board's css, markup and height. address(file) says where each picture lives. */
export function board(tokens, layout, address = f => f) {
  const { colors, display, body } = tokens;
  for (const c of colors) if (!/^#[0-9a-f]{6}$/i.test(c.hex)) throw Error(`${c.name}: "${c.hex}" isn't a six-digit hex`);
  const dark = colors.map(c => c.hex).sort((a, b) => lum(a) - lum(b))[0];
  const text = c => `<b>${c.name}</b><span>${c.hex.toUpperCase()}</span><span>${c.job}</span>`;
  const bars = colors.map(c => `<div class="bar" style="flex:${c.share ?? 1};background:var(--${c.token});color:${inkOn(c.hex, colors)}">${text(c)}</div>`).join('');
  const dots = `<div class="dots">${colors.map(c => `<div class="dot"><i style="background:var(--${c.token})"></i>${text(c)}</div>`).join('')}</div>`;
  const stray = [...layout.matchAll(/(?<!&)#[0-9a-f]{3,8}\b/gi)].map(m => m[0]).filter(h => !/^#(fff|ffffff)$/i.test(h));
  if (stray.length) throw Error(`layout.html has colours written by hand (${[...new Set(stray)].join(', ')}): add them to tokens.json and use var(--token)`);
  const unknown = [...layout.matchAll(/var\(--([\w-]+)\)/g)].map(m => m[1]).filter(t => !['display', 'body'].includes(t) && !colors.some(c => c.token === t));
  if (unknown.length) throw Error(`layout.html uses tokens that tokens.json doesn't have: ${[...new Set(unknown)].join(', ')}`);
  const height = [...layout.matchAll(/class="row[^"]*" style="height:(\d+)px/g)].reduce((s, m) => s + +m[1], 0);
  if (!height) throw Error('layout.html needs rows: <div class="row" style="height:590px">');
  const html = layout.replace('@bars', () => bars).replace('@dots', () => dots).replace(/src="@([^"]+)"/g, (_, f) => `src="${address(f)}"`);
  const css = `body{margin:0}
.bd{${colors.map(c => `--${c.token}:${c.hex}`).join(';')};--display:${display};--body:${body};width:1200px;height:${height}px;overflow:hidden;font-family:var(--body);color:${dark};font-size:16px}
.bd .row{display:flex;width:100%}.bd .t{position:relative;overflow:hidden;box-sizing:border-box}.bd .c{display:flex;align-items:center;justify-content:center}.bd p,.bd figure{margin:0}.bd img{display:block}
.bd .l{position:absolute;left:24px;top:20px;font-size:15px;font-weight:600}.bd .d{font-family:var(--display)}.bd .s{font-size:16px;line-height:1.4}.bd .idea{font-size:25px;line-height:1.35;font-weight:600;text-align:center}
.bd .cover{width:100%;height:100%;object-fit:cover}.bd .bar{display:flex;flex-direction:column;justify-content:flex-end;padding:22px 24px;gap:3px;font-size:15px;box-sizing:border-box}.bd .bar b{font-size:20px}
.bd .dots{display:flex;justify-content:space-between;width:100%;padding:66px 26px 0;box-sizing:border-box}.bd .dot{display:flex;flex-direction:column;gap:3px;font-size:13px;width:86px}.bd .dot i{width:76px;height:76px;border-radius:50%;margin-bottom:8px;box-shadow:inset 0 0 0 1.5px ${dark}22}.bd .dot b{font-size:15px}
.bd .poses{display:flex;justify-content:space-around;align-items:flex-end;padding:0 28px 30px}.bd figure{display:flex;flex-direction:column;align-items:center;gap:16px}.bd figcaption{font-size:16px;font-weight:600}
.bd .phone{width:236px;height:511px;object-fit:cover;object-position:top;border-radius:30px;border:7px solid ${dark}}.bd .icon{display:flex;align-items:center;justify-content:center}
.bd .sticker{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;font-family:var(--display);line-height:1;border:5px solid #fff;box-sizing:border-box;box-shadow:0 3px 10px ${dark}40}`;
  const link = `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?${tokens.fonts.replace(/&/g, '&amp;')}&amp;display=swap">`;
  return { css, link, height, main: `<div class="bd">\n${html}</div>` };
}

function png(src, size, out) {
  const browser = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'].find(p => p && existsSync(p));
  if (!browser) throw Error('No Chrome or Edge found. Set CHROME_PATH.');
  const [w, h] = size.split('x').map(Number), tmp = mkdtempSync(join(tmpdir(), 'art-')), page = src.endsWith('.svg') ? join(tmp, 'a.html') : resolve(src);
  try {
    if (src.endsWith('.svg')) writeFileSync(page, `<body style="margin:0"><img src="${pathToFileURL(resolve(src)).href}" style="display:block;width:${w}px;height:${h}px;object-fit:contain">`);
    execFileSync(browser, ['--headless', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', `--user-data-dir=${join(tmp, 'p')}`, `--window-size=${w},${h}`, '--default-background-color=00000000',
      '--virtual-time-budget=6000', `--screenshot=${resolve(out)}`, pathToFileURL(page).href], { stdio: 'ignore', timeout: 60000 });
  } finally { rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [cmd, a, b, c] = process.argv.slice(2);
  try {
    if (cmd === 'png' && c) png(a, b, c);
    else if ((cmd === 'build' && a) || (cmd === 'canvas' && c)) {
      const tokens = JSON.parse(readFileSync(join(a, 'tokens.json'), 'utf8')), layout = readFileSync(join(a, 'layout.html'), 'utf8'), urls = cmd === 'canvas' && JSON.parse(readFileSync(b, 'utf8'));
      const r = board(tokens, layout, f => { if (!existsSync(join(a, f))) throw Error(`${f} isn't in ${a}`); if (urls && !urls[f]) throw Error(`${b} has no address for ${f}`); return urls ? urls[f] : f; });
      if (!urls) writeFileSync(join(a, 'board.html'), `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=1200"><title>${tokens.name}</title>${r.link}<style>${r.css}</style></head><body><main>${r.main}</main></body></html>\n`);
      else writeFileSync(c, `<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>${tokens.name}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n${r.link}\n<style>\n${r.css}\n</style>\n</helmet>\n${r.main}\n</x-dc>\n<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1200,"height":${r.height}}}'>\nclass Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}\n</script>\n</body>\n</html>\n`);
      console.log(`${urls ? c : join(a, 'board.html')}: 1200 by ${r.height}`);
    } else { console.error('usage: node board.mjs build <folder> | canvas <folder> <urls.json> <out.dc.html> | png <art.svg|art.html> <W>x<H> <out.png>'); process.exit(1); }
  } catch (e) { console.error(e.message); process.exit(1); }
}
