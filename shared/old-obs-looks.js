// OBS collections saved before 28 Nov 2026 can still hold the retired color looks as shader filters on the cinema's browser
// sources. They are switched off when OBS connects (obs-bridge.js, web/room-looks.js); nothing here draws anything.
((root, factory) => {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinemaOldLooks = api;
})(globalThis, () => {
  'use strict';
  const packaged = new Set(['Neon rain · 85%', 'After-hours mall · 75%', 'Chrome & cyan · 65%', 'Miami dusk · 65%', 'Ultraviolet arcade · 60%',
    'Curved CRT · 65%', 'Pearl diffusion · 55%', '35 mm midnight · 70%']);
  function localRoom(value, port, addresses = new Set(['127.0.0.1', '::1'])) {
    let url;
    try { url = new URL(value); } catch { return null; }
    const host = url.hostname.replace(/^\[|\]$/g, '');
    if (url.protocol !== 'http:' || url.port !== String(port) || (host !== 'localhost' && !addresses.has(host)) ||
        url.username || url.password || url.searchParams.has('k')) return null;
    if (/^\/(lobby|roxy)(-qa)?\.html$/.test(url.pathname)) return 'lobby';
    return /^\/auditorium(-qa)?\.html$/.test(url.pathname) ? 'auditorium' : null;
  }
  function managed(filter) {
    if (filter.filterKind !== 'shader_filter') return false;
    const name = filter.filterName;
    if (!packaged.has(name) && name !== 'Cinema look' && !/^DinkDonk Cinema Look \(director\)(?: [2-9]\d*| 1\d+)?$/.test(name)) return false;
    const s = filter.filterSettings || {};
    return s.from_file ? /(?:^|\/)cinema-looks\.shader$/i.test(String(s.shader_file_name || '').replace(/\\/g, '/')) :
      /uniform int Preset/.test(s.shader_text) && /Keyed_Plate/.test(s.shader_text);
  }
  // Migration for collections saved by the old OBS director. This runs on connection
  // or a collection change. The caller cancels pending work if either changes.
  async function disableLegacy({ request, matchSource, current }) {
    const { inputs = [] } = await request('GetInputList', { inputKind: 'browser_source' });
    let firstError;
    for (const input of inputs) {
      if (!current()) return;
      if (input.inputKind && input.inputKind !== 'browser_source') continue;
      const id = input.inputUuid ? { inputUuid: input.inputUuid } : { inputName: input.inputName };
      const source = input.inputUuid ? { sourceUuid: input.inputUuid } : { sourceName: input.inputName };
      try {
        const { inputSettings } = await request('GetInputSettings', id);
        if (!current()) return;
        if (inputSettings?.is_local_file || !matchSource(inputSettings?.url)) continue;
        const { filters = [] } = await request('GetSourceFilterList', source);
        for (const f of filters) {
          if (!current()) return;
          if (!f.filterEnabled || f.filterKind !== 'shader_filter') continue;
          if (!managed(f)) continue;
          const latest = await request('GetInputSettings', id);
          if (!current()) return;
          if (latest.inputSettings?.is_local_file || latest.inputSettings?.url !== inputSettings.url) break;
          const filter = { ...source, filterName: f.filterName };
          const details = await request('GetSourceFilter', filter);
          if (current() && details.filterEnabled && managed({ ...details, filterName: f.filterName })) {
            await request('SetSourceFilterEnabled', { ...filter, filterEnabled: false });
          }
        }
      } catch (error) { firstError ||= error; }
    }
    if (firstError && current()) throw firstError;
  }
  return { disableLegacy, localRoom };
});
