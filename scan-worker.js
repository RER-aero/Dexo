// Recognises a card photo on the phone itself. Each known card is stored as a tiny fingerprint
// (a blurry 16x24 brightness grid and 8x12 colour grids); a photo is lined up and compared with all of them.
const CW = 310, CH = 433, W = 250, H = 349;      // photo size, and the card guide centred inside it
const SW = 48, SH = 72, FINE = 576, ROUGH = 144;
let ids = [], fine, rough, count = 0;

// Sample the photo through a pose: size s, tilt a, shift dx/dy (as a share of the card)
const samples = new Float32Array(SW * SH * 3);
function look(p, s, a, dx, dy) {
  const c = Math.cos(a) * s * W / SW, q = Math.sin(a) * s * W / SW, cy = Math.cos(a) * s * H / SH, qy = Math.sin(a) * s * H / SH;
  const ox = CW / 2 + dx * W, oy = CH / 2 + dy * H;
  let o = 0;
  for (let j = 0; j < SH; j++) for (let i = 0; i < SW; i++) {
    const u = i + .5 - SW / 2, v = j + .5 - SH / 2;
    let x = c * u - qy * v + ox - .5, y = q * u + cy * v + oy - .5;
    x = x < 0 ? 0 : x > CW - 1.001 ? CW - 1.001 : x; y = y < 0 ? 0 : y > CH - 1.001 ? CH - 1.001 : y;
    const x0 = x | 0, y0 = y | 0, fx = x - x0, fy = y - y0, k = (y0 * CW + x0) * 3;
    const w0 = (1 - fx) * (1 - fy), w1 = fx * (1 - fy), w2 = (1 - fx) * fy, w3 = fx * fy;
    for (let t = 0; t < 3; t++) samples[o++] = p[k + t] * w0 + p[k + 3 + t] * w1 + p[k + CW * 3 + t] * w2 + p[k + CW * 3 + 3 + t] * w3;
  }
}
const Lr = new Float32Array(384), sum = new Float32Array(17 * 25);
function unit(f, a, b, k) {
  let m = 0, n = 0; for (let i = a; i < b; i++) m += f[i]; m /= b - a;
  for (let i = a; i < b; i++) { f[i] -= m; n += f[i] * f[i]; }
  n = k / (Math.sqrt(n) + 1e-6); for (let i = a; i < b; i++) f[i] *= n;
}
function fingerprint(f) { // fills f[0..576)
  Lr.fill(0); f.fill(0, 0, FINE);
  let o = 0;
  for (let j = 0; j < SH; j++) for (let i = 0; i < SW; i++, o += 3) {
    const r = samples[o], g = samples[o + 1], b = samples[o + 2], s = r + g + b + 30;
    Lr[((j / 3 | 0) * 16) + (i / 3 | 0)] += .3 * r + .59 * g + .11 * b;
    const k = (j / 6 | 0) * 8 + (i / 6 | 0); f[384 + k] += (r - g) / s; f[480 + k] += (b - (r + g) / 2) / s;
  }
  // remove slow lighting changes: subtract the average of the surrounding 9x9 cells
  sum.fill(0);
  for (let j = 0; j < 24; j++) { let row = 0; for (let i = 0; i < 16; i++) { row += Lr[j * 16 + i]; sum[(j + 1) * 17 + i + 1] = sum[j * 17 + i + 1] + row; } }
  for (let j = 0; j < 24; j++) for (let i = 0; i < 16; i++) {
    const x0 = Math.max(0, i - 4), x1 = Math.min(16, i + 5), y0 = Math.max(0, j - 4), y1 = Math.min(24, j + 5);
    f[j * 16 + i] = Lr[j * 16 + i] - (sum[y1 * 17 + x1] - sum[y0 * 17 + x1] - sum[y1 * 17 + x0] + sum[y0 * 17 + x0]) / ((x1 - x0) * (y1 - y0));
  }
  unit(f, 0, 384, .762); unit(f, 384, 480, .458); unit(f, 480, 576, .458);
}
function shrink(f, fo, r, ro) { // 2x2 averages of a fine fingerprint give the rough one
  const part = (a, w, h, b) => { for (let j = 0; j < h; j += 2) for (let i = 0; i < w; i += 2) r[ro + b + (j / 2) * (w / 2) + i / 2] = f[fo + a + j * w + i] + f[fo + a + j * w + i + 1] + f[fo + a + j * w + w + i] + f[fo + a + j * w + w + i + 1]; };
  part(0, 16, 24, 0); part(384, 8, 12, 96); part(480, 8, 12, 120);
  let n = 0; for (let i = ro; i < ro + ROUGH; i++) n += r[i] * r[i];
  n = 1 / Math.sqrt(n); for (let i = ro; i < ro + ROUGH; i++) r[i] *= n;
}
function soften(p) { // light 3x3 blur, twice
  let a = p, b = new Float32Array(p.length);
  for (let t = 0; t < 2; t++) {
    const st = t ? CW * 3 : 3, n = p.length;
    for (let i = 0; i < n; i++) b[i] = (a[i] * 2 + a[i >= st ? i - st : i] + a[i < n - st ? i + st : i]) / 4;
    const c = a; a = b; b = t ? c : new Float32Array(n);
  }
  return a;
}
const START = [];
for (const s of [.89, .95, 1.01]) for (const a of [-.04, 0, .04]) for (const x of [-.05, 0, .05]) for (const y of [-.05, 0, .05]) START.push([s, a, x, y]);
const NUDGE = [[.03, 0, 0, 0], [0, .02, 0, 0], [0, 0, .025, 0], [0, 0, 0, .025]];

function find(p, from, to) {
  p = soften(p);
  const n = to - from, f = new Float32Array(FINE), q = new Float32Array(ROUGH), best = new Float32Array(n).fill(-1), pose = new Uint8Array(n), peak = [];
  START.forEach((c, t) => {
    look(p, ...c); fingerprint(f); shrink(f, 0, q, 0);
    let top = -1;
    for (let i = 0, k = from * ROUGH; i < n; i++, k += ROUGH) {
      let d = 0; for (let j = 0; j < ROUGH; j += 4) d += q[j] * rough[k + j] + q[j + 1] * rough[k + j + 1] + q[j + 2] * rough[k + j + 2] + q[j + 3] * rough[k + j + 3];
      if (d > best[i]) { best[i] = d; pose[i] = t; } if (d > top) top = d;
    }
    peak.push(top);
  });
  const lead = [...best.keys()].sort((a, b) => best[b] - best[a]).slice(0, 40), val = new Float32Array(lead.length).fill(-1);
  const ps = new Set([...peak.keys()].sort((a, b) => peak[b] - peak[a]).slice(0, 4)); lead.slice(0, 6).forEach(i => ps.add(pose[i]));
  let poses = [...ps].map(t => START[t]);
  for (const step of [1, .5]) {
    const tries = [];
    for (const c of poses) { tries.push([c, 0]); for (const d of NUDGE) for (const g of [-step, step]) tries.push([c.map((v, i) => v + g * d[i]), 0]); }
    for (const t of tries) {
      look(p, ...t[0]); fingerprint(f);
      lead.forEach((i, m) => { let d = 0; for (let j = 0, k = (from + i) * FINE; j < FINE; j++, k++) d += f[j] * fine[k]; if (d > val[m]) val[m] = d; if (d > t[1]) t[1] = d; });
    }
    poses = tries.sort((a, b) => b[1] - a[1]).slice(0, 4).map(t => t[0]);
  }
  return [...lead.keys()].sort((a, b) => val[b] - val[a]).slice(0, 6).map(m => [from + lead[m], +val[m].toFixed(3)]);
}
// Fingerprints are stored as two 4-bit steps per byte
function unpack(b) {
  count = b.length / (FINE / 2); fine = new Float32Array(count * FINE); rough = new Float32Array(count * ROUGH);
  for (let c = 0; c < count; c++) {
    const o = c * FINE;
    for (let i = 0; i < FINE; i += 2) { const x = b[(o + i) / 2]; fine[o + i] = (x >> 4) - 7.5; fine[o + i + 1] = (x & 15) - 7.5; }
    const f = fine.subarray(o, o + FINE); unit(f, 0, 384, .762); unit(f, 384, 480, .458); unit(f, 480, 576, .458);
    shrink(fine, o, rough, c * ROUGH);
  }
}
const rgb = d => { const p = new Float32Array(CW * CH * 3); for (let i = 0, o = 0; i < d.length; i += 4) { p[o++] = d[i]; p[o++] = d[i + 1]; p[o++] = d[i + 2]; } return p; };

if (typeof self !== 'undefined' && self.postMessage) {
  let ready;
  onmessage = async e => {
    const m = e.data;
    try {
      ready ??= (async () => {
        const [a, b] = await Promise.all([fetch('scan-cards.json'), fetch('scan-cards.bin')]);
        if (!a.ok || !b.ok) throw Error('missing');
        ids = await a.json(); unpack(new Uint8Array(await b.arrayBuffer()));   // ids: [setId, first, cardNumbers]
      })();
      await ready;
      if (m.type === 'load') return postMessage({type: 'ready', sets: ids.map(s => s[0])});
      const s = ids.find(x => x[0] === m.set), from = s ? s[1] : 0, to = s ? s[1] + s[2].length : count;
      const best = (a, b) => m.views.map(d => find(rgb(new Uint8ClampedArray(d)), a, b)).sort((x, y) => y[0][1] - x[0][1])[0]
        .map(([i, v]) => { const g = ids.findLast(x => x[1] <= i); return [g[0], g[2][i - g[1]], v]; });
      // with a set chosen, also look everywhere, to notice a card that slipped in from another set
      postMessage({type: 'found', id: m.id, hits: best(from, to), any: s && best(0, count)});
    } catch (err) { ready = undefined; postMessage({type: 'error', id: m.id}); }
  };
} else if (typeof module !== 'undefined') module.exports = {CW, CH, W, H, FINE, look, fingerprint, soften, find, unpack, all: () => count};
