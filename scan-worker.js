// Recognises a card photo on the phone itself. Each known card is stored as a tiny fingerprint
// (a blurry 16x24 brightness grid and 8x12 colour grids); a photo is lined up and compared with all of them.
const CW = 310, CH = 433, W = 250, H = 349;      // photo size, and the card guide centred inside it

// Two fingerprints per card. FULL covers the whole card. ART covers only the picture window, because under a
// phone light the rest of a reverse holo can go nearly black while its picture stays normal.
const spec = (x, y, w, h, sw, sh, lw, lh) => ({x, y, w, h, sw, sh, lw, lh, cw: lw / 2, ch: lh / 2, l: lw * lh, c: lw * lh / 4,
  fine: lw * lh * 1.5, rough: lw * lh * .375, px: new Float32Array(sw * sh * 3), L: new Float32Array(lw * lh), sum: new Float32Array((lw + 1) * (lh + 1))});
const FULL = spec(0, 0, W, H, 48, 72, 16, 24), ART = spec(25, 42, 200, 106, 48, 24, 16, 8);
// Places to compare brightness: the picture, then three spots that are foil on a reverse holo
const SPOTS = [[25, 42, 200, 106], [20, 165, 210, 20], [20, 250, 210, 33], [60, 12, 110, 12]], EXTRA = SPOTS.length;
let ids = [], count = 0, lights;

const at = (p, x, y, o, to) => {
  x = x < 0 ? 0 : x > CW - 1.001 ? CW - 1.001 : x; y = y < 0 ? 0 : y > CH - 1.001 ? CH - 1.001 : y;
  const x0 = x | 0, y0 = y | 0, fx = x - x0, fy = y - y0, k = (y0 * CW + x0) * 3;
  const w0 = (1 - fx) * (1 - fy), w1 = fx * (1 - fy), w2 = (1 - fx) * fy, w3 = fx * fy;
  for (let t = 0; t < 3; t++) to[o + t] = p[k + t] * w0 + p[k + 3 + t] * w1 + p[k + CW * 3 + t] * w2 + p[k + CW * 3 + 3 + t] * w3;
};
// Sample part of the card from the photo through a pose: size s, tilt a, shift dx/dy (as a share of the card)
function look(p, [s, a, dx, dy], S, to = S.px) {
  const c = Math.cos(a) * s, q = Math.sin(a) * s, ox = CW / 2 + dx * W - .5, oy = CH / 2 + dy * H - .5;
  let o = 0;
  for (let j = 0; j < S.sh; j++) for (let i = 0; i < S.sw; i++, o += 3) {
    const u = S.x + (i + .5) * S.w / S.sw - W / 2, v = S.y + (j + .5) * S.h / S.sh - H / 2;
    at(p, c * u - q * v + ox, q * u + c * v + oy, o, to);
  }
}
function unit(f, a, b, k) {
  let m = 0, n = 0; for (let i = a; i < b; i++) m += f[i]; m /= b - a;
  for (let i = a; i < b; i++) { f[i] -= m; n += f[i] * f[i]; }
  n = k / (Math.sqrt(n) + 1e-6); for (let i = a; i < b; i++) f[i] *= n;
}
const even = (f, S, o = 0) => { unit(f, o, o + S.l, .762); unit(f, o + S.l, o + S.l + S.c, .458); unit(f, o + S.l + S.c, o + S.fine, .458); };
function fingerprint(f, S) {
  const {L, sum, lw, lh, px} = S, kx = S.sw / lw, ky = S.sh / lh; L.fill(0); f.fill(0, 0, S.fine);
  let o = 0;
  for (let j = 0; j < S.sh; j++) for (let i = 0; i < S.sw; i++, o += 3) {
    const r = px[o], g = px[o + 1], b = px[o + 2], s = r + g + b + 30;
    L[((j / ky | 0) * lw) + (i / kx | 0)] += .3 * r + .59 * g + .11 * b;
    const k = (j / ky / 2 | 0) * S.cw + (i / kx / 2 | 0); f[S.l + k] += (r - g) / s; f[S.l + S.c + k] += (b - (r + g) / 2) / s;
  }
  // remove slow lighting changes: subtract the average of the surrounding 9x9 cells
  const n = lw + 1; sum.fill(0);
  for (let j = 0; j < lh; j++) { let row = 0; for (let i = 0; i < lw; i++) { row += L[j * lw + i]; sum[(j + 1) * n + i + 1] = sum[j * n + i + 1] + row; } }
  for (let j = 0; j < lh; j++) for (let i = 0; i < lw; i++) {
    const x0 = Math.max(0, i - 4), x1 = Math.min(lw, i + 5), y0 = Math.max(0, j - 4), y1 = Math.min(lh, j + 5);
    f[j * lw + i] = L[j * lw + i] - (sum[y1 * n + x1] - sum[y0 * n + x1] - sum[y1 * n + x0] + sum[y0 * n + x0]) / ((x1 - x0) * (y1 - y0));
  }
  even(f, S);
}
function shrink(f, fo, r, ro, S) { // 2x2 averages of a fine fingerprint give the rough one
  const part = (a, w, h, b) => { for (let j = 0; j < h; j += 2) for (let i = 0; i < w; i += 2) r[ro + b + (j / 2) * (w / 2) + i / 2] = f[fo + a + j * w + i] + f[fo + a + j * w + i + 1] + f[fo + a + j * w + w + i] + f[fo + a + j * w + w + i + 1]; };
  part(0, S.lw, S.lh, 0); part(S.l, S.cw, S.ch, S.l / 4); part(S.l + S.c, S.cw, S.ch, S.l / 4 + S.c / 4);
  let n = 0; for (let i = ro; i < ro + S.rough; i++) n += r[i] * r[i];
  n = 1 / Math.sqrt(n); for (let i = ro; i < ro + S.rough; i++) r[i] *= n;
}
function soften(p) { // light 3x3 blur
  let a = p;
  for (const st of [3, CW * 3]) { const b = new Float32Array(p.length), n = p.length; for (let i = 0; i < n; i++) b[i] = (a[i] * 2 + a[i >= st ? i - st : i] + a[i < n - st ? i + st : i]) / 4; a = b; }
  return a;
}
const START = [];
for (const s of [.89, .95, 1.01]) for (const a of [-.04, 0, .04]) for (const x of [-.05, 0, .05]) for (const y of [-.05, 0, .05]) START.push([s, a, x, y]);
const KEEP = 2000;
const NUDGE = [[.03, 0, 0, 0], [0, .02, 0, 0], [0, 0, .025, 0], [0, 0, 0, .025]];

function find(p, from, to, S = FULL) { // p already softened; best six as [card, score, pose]
  const n = to - from, f = new Float32Array(S.fine), q = new Float32Array(S.rough), best = new Float32Array(n).fill(-1), pose = new Uint8Array(n), peak = [], R = S.rough, rough = S.allRough, fine = S.allFine;
  // every card is tried upright; only the most promising ones are tried tilted too
  let some = null;
  const attempt = t => {
    const c = START[t];
    look(p, c, S); fingerprint(f, S); shrink(f, 0, q, 0, S);
    let top = -1;
    for (let g = 0, m = some ? some.length : n; g < m; g++) {
      const i = some ? some[g] : g, k = (from + i) * R;
      let d = 0; for (let j = 0; j < R; j += 4) d += q[j] * rough[k + j] + q[j + 1] * rough[k + j + 1] + q[j + 2] * rough[k + j + 2] + q[j + 3] * rough[k + j + 3];
      if (d > best[i]) { best[i] = d; pose[i] = t; } if (d > top) top = d;
    }
    peak[t] = top;
  };
  START.forEach((c, t) => { if (!c[1]) attempt(t); });
  if (n > KEEP) { const cut = best.slice().sort()[n - KEEP]; some = []; for (let i = 0; i < n; i++) if (best[i] >= cut) some.push(i); }
  START.forEach((c, t) => { if (c[1]) attempt(t); });
  const lead = [...best.keys()].sort((a, b) => best[b] - best[a]).slice(0, 40), val = new Float32Array(lead.length).fill(-1), how = [];
  const ps = new Set([...peak.keys()].sort((a, b) => peak[b] - peak[a]).slice(0, 4)); lead.slice(0, 6).forEach(i => ps.add(pose[i]));
  let poses = [...ps].map(t => START[t]);
  for (const step of [1, .5]) {
    const tries = [];
    for (const c of poses) { tries.push([c, 0]); for (const d of NUDGE) for (const g of [-step, step]) tries.push([c.map((v, i) => v + g * d[i]), 0]); }
    for (const t of tries) {
      look(p, t[0], S); fingerprint(f, S);
      lead.forEach((i, m) => { let d = 0; for (let j = 0, k = (from + i) * S.fine; j < S.fine; j++, k++) d += f[j] * fine[k]; if (d > val[m]) { val[m] = d; how[m] = t[0]; } if (d > t[1]) t[1] = d; });
    }
    poses = tries.sort((a, b) => b[1] - a[1]).slice(0, 4).map(t => t[0]);
  }
  return [...lead.keys()].sort((a, b) => val[b] - val[a]).slice(0, 6).map(m => [from + lead[m], +val[m].toFixed(3), how[m]]);
}
const patch = new Float32Array(20 * 6 * 3);
const bright = (p, pose) => SPOTS.map(([x, y, w, h]) => { look(p, pose, {x, y, w, h, sw: 20, sh: 6}, patch); let t = 0; for (let i = 0; i < 360; i += 3) t += .3 * patch[i] + .59 * patch[i + 1] + .11 * patch[i + 2]; return t / 120; });
// How bright each foil spot is next to the picture, compared with the normal card: about 1 on a plain card, well below on a lit reverse holo
function foil(p, card, pose) {
  const now = bright(p, pose), ref = lights.subarray(card * EXTRA, card * EXTRA + EXTRA);
  return [1, 2, 3].map(i => +((now[i] / (now[0] + 1)) / ((ref[i] + 1) / (ref[0] + 1))).toFixed(2));
}
// Foil glitters, so the parts of a card that are foil stop looking like the printed card while the rest still does.
// Gives how well the text half and the picture each match (1 is perfect), and how dark the foil spots are.
const block = (from, w, y0, y1) => { const r = []; for (let j = y0; j < y1; j++) for (let i = 0; i < w; i++) r.push(from + j * w + i); return r; };
const TEXT = [block(0, 16, 11, 24), [...block(FULL.l, 8, 6, 12), ...block(FULL.l + FULL.c, 8, 6, 12)]];
const PICTURE = [block(0, 16, 0, 8), block(ART.l, 8, 0, 8)];
function alike(p, card, pose, S, parts) {
  const f = new Float32Array(S.fine), o = card * S.fine; look(p, pose, S); fingerprint(f, S);
  return parts.reduce((t, cells) => { let a = 0, b = 0, c = 0; for (const i of cells) { const x = f[i], y = S.allFine[o + i]; a += x * y; b += x * x; c += y * y; } return t + a / Math.sqrt(b * c + 1e-9) / parts.length; }, 0);
}
function surface(p, card) {
  const a = find(p, card, card + 1)[0], b = find(p, card, card + 1, ART)[0], pose = a[1] >= b[1] ? a[2] : b[2];
  return {text: alike(p, card, pose, FULL, TEXT), picture: alike(p, card, pose, ART, PICTURE), foil: foil(p, card, pose)};
}
// Several frames of one card -> 'n' plain, 'r' reverse holo, 'h' holo, '' can't tell. Plain needs every frame to agree
function finish(frames) {
  const mean = k => frames.reduce((t, f) => t + f[k], 0) / frames.length, t = mean('text'), a = mean('picture');
  const dark = frames.some(f => { const [x, y] = [...f.foil].sort((x, y) => x - y); return x < .62 && y < .72; });
  if (a >= .8 && (dark || t < .64 && a - t > .2)) return 'r';
  if (!dark && t >= .8 && a >= .88 && frames.every(f => f.text >= .76 && f.picture >= .85)) return 'n';
  return t >= .72 && a < .8 && t - a > .08 ? 'h' : '';
}
const clear = h => h[0][1] >= .6 && (!h[1] || h[0][1] - h[1][1] >= .015);
// The whole card decides when it matches well; otherwise the picture alone does
function match(p, from, to) {
  const a = find(p, from, to);
  if (a[0][1] >= .72) return {hits: a, foil: foil(p, a[0][0], a[0][2])};
  const b = find(p, from, to, ART);
  if (b[0][1] >= .78 && b[0][1] - .18 > a[0][1]) return {hits: b.map(x => [x[0], +(x[1] - .18).toFixed(3), x[2]]), foil: foil(p, b[0][0], b[0][2])};
  return {hits: a, foil: a[0][1] >= .6 ? foil(p, a[0][0], a[0][2]) : null};
}
// Fingerprints are stored as two 4-bit steps per byte; the picture file also holds four brightness bytes per card
function unpack(whole, art) {
  count = whole.length / (FULL.fine / 2); lights = new Uint8Array(count * EXTRA);
  for (const [S, b, extra] of [[FULL, whole, 0], [ART, art, EXTRA]]) {
    const size = S.fine / 2 + extra, F = S.allFine = new Float32Array(count * S.fine); S.allRough = new Float32Array(count * S.rough);
    for (let c = 0; c < count; c++) {
      const o = c * S.fine;
      for (let i = 0; i < S.fine; i += 2) { const x = b[c * size + i / 2]; F[o + i] = (x >> 4) - 7.5; F[o + i + 1] = (x & 15) - 7.5; }
      even(F, S, o); shrink(F, o, S.allRough, c * S.rough, S);
      for (let i = 0; i < extra; i++) lights[c * EXTRA + i] = b[c * size + S.fine / 2 + i];
    }
  }
}
function pack(p) { // turns a reference picture into its stored bytes: [whole card, picture]
  p = soften(p); const flat = [1, 0, 0, 0];
  return [FULL, ART].map(S => {
    const f = new Float32Array(S.fine), out = new Uint8Array(S.fine / 2 + (S === ART ? EXTRA : 0)); look(p, flat, S); fingerprint(f, S);
    const cut = [0, S.l, S.l + S.c, S.fine], size = [0, 1, 2].map(t => { let s = 0; for (let k = cut[t]; k < cut[t + 1]; k++) s += f[k] * f[k]; return Math.sqrt(s / (cut[t + 1] - cut[t])) * .38 + 1e-9; });
    const q = k => Math.max(0, Math.min(15, Math.round(f[k] / size[k < cut[1] ? 0 : k < cut[2] ? 1 : 2] + 7.5)));
    for (let k = 0; k < S.fine; k += 2) out[k / 2] = q(k) << 4 | q(k + 1);
    if (S === ART) bright(p, flat).forEach((v, i) => out[S.fine / 2 + i] = Math.round(v));
    return out;
  });
}
const rgb = d => { const p = new Float32Array(CW * CH * 3); for (let i = 0, o = 0; i < d.length; i += 4) { p[o++] = d[i]; p[o++] = d[i + 1]; p[o++] = d[i + 2]; } return p; };

if (typeof self !== 'undefined' && self.postMessage) {
  let ready, lang = '';   // '-ja', '-ko' or '-zh' for cards in other languages
  onmessage = async e => {
    const m = e.data; if (/^(ja|ko|zh)$/.test(m.lang)) lang = '-' + m.lang;
    try {
      ready ??= (async () => {
        const [a, b, c] = await Promise.all(['scan-cards#.json', 'scan-cards#.bin', 'scan-art#.bin'].map(f => fetch(f.replace('#', lang))));
        if (!a.ok || !b.ok || !c.ok) throw Error('missing');
        ids = await a.json(); unpack(new Uint8Array(await b.arrayBuffer()), new Uint8Array(await c.arrayBuffer()));   // ids: [setId, first, cardNumbers]
      })();
      await ready;
      if (m.type === 'load') return postMessage({type: 'ready', sets: ids.map(s => s[0])});
      const s = ids.find(x => x[0] === m.set), from = s ? s[1] : 0, to = s ? s[1] + s[2].length : count;
      const views = m.views.map(d => soften(rgb(new Uint8ClampedArray(d))));
      const top = l => l.sort((x, y) => y.hits[0][1] - x.hits[0][1])[0];
      // frames of one shot: later ones are only searched when the first leaves doubt. Otherwise the views are different crops
      const best = (a, b) => { if (!m.frames) return top(views.map(v => match(v, a, b))); const l = []; for (const v of views) { l.push(match(v, a, b)); if (clear(l.at(-1).hits)) break; } return top(l); };
      const names = l => l.map(([i, v]) => { const g = ids.findLast(x => x[1] <= i); return [g[0], g[2][i - g[1]], v]; });
      // with a set chosen, also look everywhere, to notice a card that slipped in from another set
      const r = best(from, to), any = s && names(best(0, count).hits);
      postMessage({type: 'found', id: m.id, hits: names(r.hits), foil: r.foil, look: m.frames && clear(r.hits) ? finish(views.map(v => surface(v, r.hits[0][0]))) : '', any});
    } catch (err) { ready = undefined; postMessage({type: 'error', id: m.id}); }
  };
} else if (typeof module !== 'undefined') module.exports = {surface, finish, clear, CW, CH, find, match, soften, unpack, pack, ART, all: () => count};
