'use strict';
// Outside pictures the rooms show (dinkdonk.mov's logo, TMDB and Cinemeta posters), kept on this server's disk once
// fetched and served from here. A slow or offline site then can't hold up a room's loading screen (owner, 20 Dec 2026:
// dinkdonk.mov's CDN not answering held the reveal ~18 s), and the pages read them same-origin (WebGL textures).
// Used by standby-server.js (cache/ext-img) and the hosted web/server.js (its data folder).
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const IMAGE = /^https:\/\/(?:cdn\.dinkdonk\.mov|image\.tmdb\.org|images\.metahub\.space)\/[^\s"'<>\\]+$/;
const TYPES = new Set(['image/png', 'image/jpeg', 'image/webp', 'image/gif', 'image/avif']);
const TIMEOUT_MS = 4000, RETRY_MS = 60000, MAX_BYTES = 8 * 1024 * 1024;

function createExtImages(dir) {
  const pending = new Map(), failedAt = new Map();
  const fileOf = (u) => path.join(dir, crypto.createHash('sha1').update(u).digest('hex'));
  // -> { type, body } or null (not allowed, or not reachable and never stored)
  async function get(u) {
    if (!IMAGE.test(u)) return null;
    const file = fileOf(u);
    try {
      const { type } = JSON.parse(fs.readFileSync(file + '.json', 'utf8'));
      return { type, body: fs.readFileSync(file) };
    } catch { /* not stored yet */ }
    if (Date.now() - (failedAt.get(u) || 0) < RETRY_MS) return null;
    if (!pending.has(u)) {
      pending.set(u, (async () => {
        try {
          const r = await fetch(u, { signal: AbortSignal.timeout(TIMEOUT_MS) });
          const type = (r.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
          if (!r.ok || !TYPES.has(type)) throw Error(`${r.status} ${type}`);
          const body = Buffer.from(await r.arrayBuffer());
          if (!body.length || body.length > MAX_BYTES) throw Error('size ' + body.length);
          fs.mkdirSync(dir, { recursive: true });
          fs.writeFileSync(file, body);
          fs.writeFileSync(file + '.json', JSON.stringify({ url: u, type }));
          return { type, body };
        } catch (error) {
          failedAt.set(u, Date.now());
          console.error(`Outside picture ${u}: ${error.message}`);
          return null;
        } finally { pending.delete(u); }
      })());
    }
    return pending.get(u);
  }
  // A JSON-able value with every allowed picture URL swapped for this server's copy.
  function local(v) {
    if (typeof v === 'string') return IMAGE.test(v) ? '/ext/img?u=' + encodeURIComponent(v) : v;
    if (Array.isArray(v)) return v.map(local);
    if (v && typeof v === 'object') { const o = {}; for (const k of Object.keys(v)) o[k] = local(v[k]); return o; }
    return v;
  }
  return { get, local };
}

module.exports = { createExtImages, IMAGE };
