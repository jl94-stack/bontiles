// node still.mjs out/ep001 "0,1.2,9" [w] -> preview stills
import fs from 'fs'; import { open } from './engine/browser.mjs';
const [dir, ts, w = 1080] = process.argv.slice(2); const { p, close } = await open({ ep: '/' + dir + '/episode.json', w, h: Math.round(w * 16 / 9) });
for (const t of ts.split(',')) { const a = Date.now(), d = await p.evaluate(t => window.renderFrame(t), +t); fs.writeFileSync(`${dir}/still_${t}.jpg`, Buffer.from(d, 'base64')); console.log(t, Date.now() - a, 'ms'); } await close();
