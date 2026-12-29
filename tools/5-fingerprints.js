// Turns the pictures into the fingerprints the scanner compares photos with
const fs = require('fs'), m = require('../scan-worker.js');
const Z = m.CW * m.CH * 3, fd = fs.openSync(process.argv[2] || 'work/refs.raw'), n = fs.fstatSync(fd).size / Z, b = Buffer.alloc(Z), whole = [], art = [];
for (let i = 0; i < n; i++) {
  fs.readSync(fd, b, 0, Z, i * Z);
  const [w, a] = m.pack(Float32Array.from(b)); whole.push(w); art.push(a);
}
fs.writeFileSync('scan-cards.bin', Buffer.concat(whole)); fs.writeFileSync('scan-art.bin', Buffer.concat(art));
