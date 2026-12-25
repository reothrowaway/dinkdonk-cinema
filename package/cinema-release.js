'use strict';

// Both editions keep the module paths used by the scenes. The event drawings
// are created by the modules from the live room geometry and guest sprites.
// Shared dependencies of the world, panel and servers. Keep local QA copies out of both builds.
const sharedFiles = [
  'auditorium-items.js', 'base.css', 'cinema-redirect.js', 'cinema.js',
  'core.js', 'discussion.js', 'emote-facing.json', 'emote-sleep.json',
  'flight-paths/fly-3.js', 'fps-cap.js', 'gl-emotes.js', 'gl-lobby-emotes.js',
  'house-notice.css', 'house-notice.js', 'live.js', 'look-director.js', 'old-obs-looks.js',
  'page-look.js', 'poll-screen.js', 'room-loading.js', 'room.js',
  'scene-filter-menu.js', 'settings.js', 'three-aud-cards.js', 'three-aud-life.js',
  'three-aud-light.js', 'three-aud-template.html', 'three-aud.js', 'three-city.js', 'three-crowd.js',
  'three-events.js', 'three-faces.js', 'three-flight.js', 'three-lights.js', 'three-looks.js', 'three-windows.js',
  'three-materials.js', 'three-model.js', 'three-poll.js', 'three-post.js',
  'three-preshow.js', 'three-scenery.js', 'three-shots.js', 'three-snow.js',
  'three-traffic.js', 'three-winter.js', 'three-cut.js', 'room-cut.bin', 'room-wide.bin',
  'three-aud-dust.js', 'ktx2-worker.js', 'three-props.js',
  'cataclysm.js', 'quake-sound.js', 'three-torches.js', 'quake-unfolds.mp3', 'quake-after.mp3', 'three-cataclysm.js', 'three-rift.js', 'three-embers.js', 'three-ruins.js', 'three-bath.js', 'three-heli.js', 'three-falls.js', 'three-hall-quake.js', 'three-hall-more.js',
].map(file => 'shared/' + file);

const base = 'concepts/cinema-mods/';
const eventFiles = [
  'lobby-props/payphone.webp', 'lobby-props/gumball.webp',
  'lobby-events.js', 'guest-routes.js', 'guest-travel.js',
  'incidents/arcade.js', 'incidents/paper-stage.js', 'incidents/sidewalk.js', 'incidents/stage.js',
  'incidents/marquee-photo.js', 'events.html',
  'cue-desk.js',
  'preshow/transition-cues.js', 'preshow/house-events.js', 'preshow/popcorn-pass.js',
  'preshow/house-velvet.webp',
  'preshow/beach-ball.js', 'preshow/beach-ball.webp',
  'preshow/visual-applause.js', 'preshow/glasses.js',
  'preshow/interval-ices.js',
  'preshow/phone-check.js', 'preshow/phone-check-glow.png',
].map(file => base + file);
const extrasFiles = [
  'ticket-counter/index.html', 'ticket-counter/ticket.js',
  'preshow-quiz/index.html', 'preshow-quiz/quiz.js', 'preshow-quiz/deck.js',
  'cinema-guide/index.html', 'cinema-guide/guide.js',
  'cinema-guide/first-visit.html', 'cinema-guide/first-visit.js',
  'cinema-guide/archive.html', 'cinema-guide/archive.js',
  'film-diary/index.html', 'film-diary/diary.js',
  'movie-bingo/index.html', 'movie-bingo/bingo.js',
  'mutoscope/index.html', 'mutoscope/viewer.js', 'mutoscope/sallie-gardner.webp',
  'mutoscope/foley.html', 'mutoscope/foley.js',
  'mutoscope/thaumatrope.html', 'mutoscope/thaumatrope.js',
  'mutoscope/stereoscope.html', 'mutoscope/stereoscope.js', 'mutoscope/paris-opera-stereograph.webp',
  'question-desk/panel.js',
  'double-bill/index.html', 'double-bill/bill.js',
  'double-bill/rundown.html', 'double-bill/rundown.js',
  'double-bill/handbill.html', 'double-bill/handbill.js',
  'seating-plan/plan.js', 'seating-plan/plan.css',
  'projection-booth/index.html', 'projection-booth/booth.js',
  'projection-booth/sync-leader.html', 'projection-booth/sync-leader.js', 'projection-booth/sync-leader.mp4',
  'projection-booth/framing.html', 'projection-booth/framing.js',
  'projection-booth/captions.html', 'projection-booth/caption-file.js', 'projection-booth/captions.js',
  'projection-booth/reel-sheet.html', 'projection-booth/reel-sheet.js',
  'house-organ/index.html', 'house-organ/instrument.js', 'house-organ/organ.js', 'house-organ/console.webp',
  'house-organ/save-me-a-seat.mp4',
].map(file => 'concepts/' + file);

module.exports = { sharedFiles, eventFiles, extrasFiles };
