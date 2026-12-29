// Turns the new pictures into fingerprints and slots them in among the ones the scanner already has
const fs = require('fs'), m = require('../scan-worker.js');
const plan = JSON.parse(fs.readFileSync('work/plan.json')), Z = m.CW * m.CH * 3, fd = fs.openSync('work/refs.raw'), b = Buffer.alloc(Z);
const count = JSON.parse(fs.readFileSync('scan-cards.json')).reduce((n, s) => n + s[2].length, 0);
const old = ['scan-cards.bin', 'scan-art.bin'].map(f => fs.readFileSync(f)), size = old.map(o => o.length / count);
if (!size.every(Number.isInteger)) throw Error('The scanner files do not match each other');
const out = [[], []]; let next = 0;
for (const at of plan) {
  let pair;
  if (at >= 0) pair = old.map((o, i) => o.subarray(at * size[i], (at + 1) * size[i]));
  else { fs.readSync(fd, b, 0, Z, next++ * Z); pair = m.pack(Float32Array.from(b)); }
  pair.forEach((p, i) => out[i].push(p));
}
fs.writeFileSync('scan-cards.bin', Buffer.concat(out[0])); fs.writeFileSync('scan-art.bin', Buffer.concat(out[1]));
fs.renameSync('work/scan-cards.json', 'scan-cards.json');
