import { spawn } from 'node:child_process';
import fs from 'node:fs';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9333;
const BASE = 'http://127.0.0.1:8000';
const outDir = '../screenshots/_check';
fs.mkdirSync(outDir, { recursive: true });

const chrome = { kill() {} };

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getWs() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await r.json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('no chrome');
}

const ws = new WebSocket(await getWs());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) {
    const { res, rej } = pending.get(msg.id);
    pending.delete(msg.id);
    msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result);
  }
};
const send = (method, params = {}) => new Promise((res, rej) => {
  const i = ++id;
  pending.set(i, { res, rej });
  ws.send(JSON.stringify({ id: i, method, params }));
});

await send('Page.enable');

const pages = [
  ['formats', '/formats/'],
  ['online-work', '/online-work/'],
  ['individual-work', '/individual-work/'],
  ['seminars', '/seminars/'],
  ['field-specialist', '/field-specialist/'],
];
const widths = [1440, 768, 375];

for (const [name, path] of pages) {
  for (const w of widths) {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: w < 500 });
    await send('Page.navigate', { url: BASE + path });
    await sleep(1400);
    await send('Runtime.evaluate', { expression: `document.querySelectorAll('[data-reveal]').forEach(e => e.classList.add('is-visible'));` });
    await sleep(400);
    const metrics = await send('Page.getLayoutMetrics');
    const cs = metrics.cssContentSize;
    const shot = await send('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: true,
      clip: { x: 0, y: 0, width: cs.width, height: cs.height, scale: 1 },
    });
    fs.writeFileSync(`${outDir}/${name}-${w}.png`, Buffer.from(shot.data, 'base64'));
    const secPads = await send('Runtime.evaluate', {
      expression: `JSON.stringify([...document.querySelectorAll('.section')].map(s => {const c = getComputedStyle(s); return c.paddingTop + '/' + c.paddingBottom;}))`,
      returnByValue: true,
    });
    console.log(name, w, Math.round(cs.height), secPads.result.value);
  }
}
ws.close();
chrome.kill();
process.exit(0);
