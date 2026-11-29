// Cardboard red/cyan 3-D glasses that some seated chatters just wear (owner, 28 Nov 2026). Kept from the retired
// "Paris in 3-D" preshow: the same viewer, now always on the face, no slide and no camera move.
import {node, path, group} from '../incidents/stage.js';

// About one chatter in ten, always the same people (a hash of the name), so a seat change doesn't reroll it.
export function wantsGlasses(key, share = .1) {
  let h = 2166136261;
  for (const c of String(key)) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return ((h >>> 0) % 1000) / 1000 < share;
}

// Draws the glasses inside the emote box itself, so they follow the seated lift, scale and facing.
// Returns the element (remove() takes them off).
export function wearGlasses(w) {
  const box = w.em;
  if (!box || box.tagName === 'IMG') return null;
  if (getComputedStyle(box).position === 'static') box.style.position = 'relative';
  const root = node(box, 'svg', {viewBox: '-36 -16 72 30', 'aria-hidden': 'true', 'data-3d-glasses': ''});
  // across the upper face: two thirds of the emote's width, the lenses a quarter of the way down
  root.style.cssText = 'position:absolute;left:17%;width:66%;top:24%;height:auto;overflow:visible;pointer-events:none';
  const mask = group(root);
  const openings = 'M-27-10H-9Q-6-10-6-7V3Q-6 6-9 6H-27Q-30 6-30 3V-7Q-30-10-27-10ZM9-10H27Q30-10 30-7V3Q30 6 27 6H9Q6 6 6 3V-7Q6-10 9-10Z';
  path(mask, 'M-35-12Q-35-15-31-15H30Q35-15 35-11V9Q35 13 30 13H9L3 5H-2L-8 13H-31Q-35 13-35 9Z' + openings,
    '#ffedbd', {stroke: '#3a302a', 'stroke-width': 2, 'fill-rule': 'evenodd'});
  node(mask, 'rect', {x: -30, y: -10, width: 24, height: 16, rx: 3, fill: '#00c3da', 'fill-opacity': .65, stroke: '#6e6657', 'stroke-width': 1.2});
  node(mask, 'rect', {x: 6, y: -10, width: 24, height: 16, rx: 3, fill: '#ef3834', 'fill-opacity': .68, stroke: '#755747', 'stroke-width': 1.2});
  window.auditoriumItemArt?.glasses(root);
  return root;
}
