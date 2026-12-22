// Which filter this room shows now: the panel's setting, or the timed change (look-director.js). The choice goes on the room's
// #stage (data-cinema-filter); the 3D world draws it (three-looks.js).
(() => {
  'use strict';
  const room = window.DD_ROOM_PAGE, stage = document.getElementById('stage'), director = window.CinemaLookDirector;
  let settings = {}, timer, serverEpoch;
  function update(values = settings, serverTime) {
    // The same settings snapshot reaches every screen. Anchor its wall time to the
    // monotonic clock so a viewer's local clock setting cannot shift the rotation.
    if (Number.isFinite(serverTime)) serverEpoch = serverTime - performance.now();
    settings = values || {};
    clearTimeout(timer);
    const now = serverEpoch === undefined ? Date.now() : serverEpoch + performance.now();
    stage.dataset.cinemaFilter = director.choosePreset(room, settings, '', now);
    if (settings.filterDirector === true) timer = setTimeout(update, Math.ceil(director.untilNextPreset(room, settings, '', now)));
  }
  window.CinemaPageLook = { update };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) update(); });
  update();
})();
