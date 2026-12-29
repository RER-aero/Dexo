// Turns the pictures into the fingerprints the scanner compares photos with
const fs = require('fs'), m = require('../scan-worker.js');
const Z = m.CW * m.CH * 3, fd = fs.openSync('work/refs.raw'), n = fs.fstatSync(fd).size / Z;
const out = new Uint8Array(n * m.FINE / 2), f = new Float32Array(m.FINE), b = Buffer.alloc(Z);
for (let i = 0; i < n; i++) {
  fs.readSync(fd, b, 0, Z, i * Z);
  m.look(m.soften(Float32Array.from(b)), 1, 0, 0, 0); m.fingerprint(f);
  const size = [[0, 384], [384, 480], [480, 576]].map(([a, z]) => { let s = 0; for (let k = a; k < z; k++) s += f[k] * f[k]; return Math.sqrt(s / (z - a)); });
  const q = k => Math.max(0, Math.min(15, Math.round(f[k] / (size[k < 384 ? 0 : k < 480 ? 1 : 2] * .38) + 7.5)));
  for (let k = 0; k < m.FINE; k += 2) out[(i * m.FINE + k) / 2] = q(k) << 4 | q(k + 1);
}
fs.writeFileSync('scan-cards.bin', out);
