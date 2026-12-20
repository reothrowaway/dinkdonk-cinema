'use strict';

// Old OBS links can carry a room key, tag and relay. Leave the fragment
// (including hosted OBS settings) to the browser on the same-origin hop.
module.exports = function redirectCinema(url, res) {
  const page = url.pathname.toLowerCase();
  const hall = /^\/auditorium(-qa)?\.html$/.test(page);
  const panel = page === '/control-qa.html';
  if (!hall && !panel && !/^\/(?:index\.html|(?:lobby|roxy)(?:-qa)?\.html)?$/.test(page)) return false;
  if (hall) url.searchParams.set('room', 'aud');
  const target = panel ? '/control.html' : '/cinema-3d.html';
  res.writeHead(302, { Location: target + url.search, 'Cache-Control': 'no-store' });
  res.end();
  return true;
};
