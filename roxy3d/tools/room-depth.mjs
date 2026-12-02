// node room-depth.mjs <art dir> <layout json> [--2x] [--check]   (1 Dec 2026, Claude; WebGL rooms, roxy3d/WEBGL-ROOMS-PLAN.md)
// Bakes a room's depth slices (page_layers.slices: the pre-rendered pieces that cover a chatter standing behind them)
// into one depth map for the WebGL renderer. Per pixel: the z_index of the nearest slice with any coverage there, and
// that slice's alpha. RGBA8 PNG: R = z_index >> 8, G = z_index & 255, B = alpha, A = 255 (no slice: 0, 0, 0).
// Writes <image name>_depth(@2x).png next to the room's plate, and <image name>_depth2(@2x).png: the same for every
// OTHER slice under that pixel (R, G = the highest of their z_index, B = their alpha combined, 1 - prod(1 - a)). Without
// it a pixel on the soft edge of a nearer slice (alpha < 255) over a farther one let a chatter behind both show through
// by 1 - the edge's alpha: thin bright flecks along the seat backs in close-ups (Astra job 15b, 2 Dec 2026). --check also compares every slice's opaque pixels with
// the lit plate (the page relies on the plate already holding every slice's pixels) and counts overlaps.
import { readFileSync, writeFileSync } from 'node:fs';
import { inflateSync, deflateSync, crc32 } from 'node:zlib';
import { join } from 'node:path';

const [dir, layoutFile, ...flags] = process.argv.slice(2);
const TWO = flags.includes('--2x'), CHECK = flags.includes('--check');

function readPng(file) {
  const b = readFileSync(file);
  let o = 8, w, h, ct;
  const idat = [];
  while (o < b.length) {
    const n = b.readUInt32BE(o), t = b.toString('ascii', o + 4, o + 8);
    if (t === 'IHDR') {
      w = b.readUInt32BE(o + 8); h = b.readUInt32BE(o + 12); ct = b[o + 17];
      if (b[o + 16] !== 8 || (ct !== 6 && ct !== 2) || b[o + 20] !== 0) throw new Error(`${file}: only RGB(A)8 non-interlaced`);
    }
    if (t === 'IDAT') idat.push(b.subarray(o + 8, o + 8 + n));
    o += 12 + n;
  }
  const raw = inflateSync(Buffer.concat(idat)), bpp = ct === 6 ? 4 : 3, s = w * bpp;
  const un = Buffer.alloc(w * h * bpp);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (s + 1)], r = y * (s + 1) + 1, d = y * s;
    for (let x = 0; x < s; x++) {
      const a = x >= bpp ? un[d + x - bpp] : 0, u = y ? un[d - s + x] : 0, c = x >= bpp && y ? un[d - s + x - bpp] : 0;
      let v = raw[r + x];
      if (f === 1) v += a; else if (f === 2) v += u; else if (f === 3) v += (a + u) >> 1;
      else if (f === 4) { const p = a + u - c, pa = Math.abs(p - a), pb = Math.abs(p - u), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? u : c; }
      un[d + x] = v & 255;
    }
  }
  if (bpp === 4) return { w, h, px: un };
  const px = Buffer.alloc(w * h * 4);
  for (let i = 0, j = 0; i < w * h; i++, j += 3) { px[i * 4] = un[j]; px[i * 4 + 1] = un[j + 1]; px[i * 4 + 2] = un[j + 2]; px[i * 4 + 3] = 255; }
  return { w, h, px };
}
function chunk(type, data) {
  const out = Buffer.alloc(12 + data.length);
  out.writeUInt32BE(data.length, 0); out.write(type, 4, 'ascii'); data.copy(out, 8);
  out.writeUInt32BE(crc32(Buffer.concat([Buffer.from(type, 'ascii'), data])), 8 + data.length);
  return out;
}
function writePng(file, { w, h, px }) {
  const s = w * 4, raw = Buffer.alloc(h * (s + 1));
  for (let y = 0; y < h; y++) {   // filter 1 (sub): the depth map is flat runs, sub compresses it well
    raw[y * (s + 1)] = 1;
    for (let x = 0; x < s; x++) raw[y * (s + 1) + 1 + x] = (px[y * s + x] - (x >= 4 ? px[y * s + x - 4] : 0)) & 255;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]));
}

const L = JSON.parse(readFileSync(layoutFile, 'utf8')).page_layers;
const S = TWO ? 2 : 1;
const plateName = TWO ? L.image_2x : L.image;
const W = 1920 * S, H = 1080 * S;
const zbuf = new Uint16Array(W * H), abuf = new Uint8Array(W * H), cover = new Uint8Array(W * H);
const z2buf = new Uint16Array(W * H), t2buf = new Float32Array(W * H).fill(1);   // the others: highest z, prod(1 - a)
const plate = CHECK ? readPng(join(dir, plateName)) : null;
let diffPx = 0, maxDiff = 0, opaquePx = 0, overlapPx = 0, overlapNear = 0;
for (const s of L.slices) {
  const file = TWO ? s.file_2x : s.file;
  const img = readPng(join(dir, file));
  const x0 = Math.round(s.x * S), y0 = Math.round(s.y * S);
  if (img.w !== Math.round(s.w * S) || img.h !== Math.round(s.h * S)) console.warn(`${file}: ${img.w}x${img.h}, layout says ${s.w * S}x${s.h * S}`);
  for (let y = 0; y < img.h; y++) {
    const Y = y0 + y;
    if (Y < 0 || Y >= H) continue;
    for (let x = 0; x < img.w; x++) {
      const X = x0 + x;
      if (X < 0 || X >= W) continue;
      const a = img.px[(y * img.w + x) * 4 + 3];
      if (!a) continue;
      const i = Y * W + X;
      if (cover[i]) { overlapPx++; if (Math.abs(zbuf[i] - s.z_index) <= 1) overlapNear++; }
      cover[i] = Math.min(255, cover[i] + 1);
      if (!cover[i] || s.z_index >= zbuf[i]) {
        if (abuf[i]) { z2buf[i] = Math.max(z2buf[i], zbuf[i]); t2buf[i] *= 1 - abuf[i] / 255; }   // the old nearest joins the others
        zbuf[i] = s.z_index; abuf[i] = a;
      } else { z2buf[i] = Math.max(z2buf[i], s.z_index); t2buf[i] *= 1 - a / 255; }
      if (CHECK && a === 255) {
        opaquePx++;
        let d = 0;
        for (let c = 0; c < 3; c++) d = Math.max(d, Math.abs(img.px[(y * img.w + x) * 4 + c] - plate.px[i * 4 + c]));
        if (d) { diffPx++; maxDiff = Math.max(maxDiff, d); }
      }
    }
  }
}
const out = Buffer.alloc(W * H * 4), out2 = Buffer.alloc(W * H * 4);
let covered = 0, fringe = 0;
for (let i = 0; i < W * H; i++) {
  if (!abuf[i]) { out[i * 4 + 3] = 255; continue; }
  covered++;
  out[i * 4] = zbuf[i] >> 8; out[i * 4 + 1] = zbuf[i] & 255; out[i * 4 + 2] = abuf[i]; out[i * 4 + 3] = 255;
  const a2 = Math.round((1 - t2buf[i]) * 255);
  out2[i * 4 + 3] = 255;
  if (a2) { out2[i * 4] = z2buf[i] >> 8; out2[i * 4 + 1] = z2buf[i] & 255; out2[i * 4 + 2] = a2; if (abuf[i] < 255) fringe++; }
}
const name = plateName.replace(/(@2x)?\.png$/, (m, two) => `_depth${two || ''}.png`);
writePng(join(dir, name), { w: W, h: H, px: out });
writePng(join(dir, name.replace('_depth', '_depth2')), { w: W, h: H, px: out2 });
console.log(`${name}: ${W}x${H}, ${L.slices.length} slices, ${(covered / (W * H) * 100).toFixed(1)}% of pixels covered, ` +
  `${overlapPx} pixels where slices overlap (${overlapNear} of them within 1 z step); ${fringe} soft-edge pixels over another slice (depth2)`);
if (CHECK) console.log(`slices vs lit plate: ${opaquePx} opaque slice pixels, ${diffPx} differ (max ${maxDiff}/255)`);
