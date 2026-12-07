// Only the patrol usher uses these routes. The ice-cream server is a separate crew walker.
const AISLES = [3.475, 15.15];
const near = (a, b) => Math.abs(a - b) < .02;

function chooseCast(host, usher) {
  const guests = host.seated().filter(w => w.box && !w.dozing && !w.shushBy && !w.spotBy && !w.pendingSeat);
  let best = null;
  for (const aisle of AISLES) {
    const distance = w => Math.abs(w.seat.u - aisle);
    const rank = w => (w.phone ? 8 : 0) + (w.phone?.classList.contains('on') ? 1 : 0) - distance(w) / 8;
    const nearby = guests.filter(w => distance(w) <= 4.5).sort((a,b) => rank(b) - rank(a));
    const rows = host.phoneRows();
    for (let i = 0; i + 1 < rows.length; i++) {
      const lower = nearby.filter(w => w.seat.row === rows[i]);
      const upper = nearby.filter(w => w.seat.row === rows[i+1]);
      if (!lower.length || !upper.length) continue;
      const cast = [lower[0], upper[0]];
      const third = nearby.find(w => !cast.includes(w) && (w.seat.row === rows[i] || w.seat.row === rows[i+1]));
      if (third) cast.push(third);
      cast.sort((a,b) => a.seat.v - b.seat.v || distance(a) - distance(b));
      const score = cast.reduce((sum,w) => sum + rank(w), 0) + cast.length * 2
        - Math.abs(usher.pos[0] - aisle) * .8 - Math.abs(usher.pos[1] - rows[i].v);
      if (!best || score > best.score) best = {cast, aisle, score};
    }
  }
  return best;
}

// Follow the same treads as aisleTo in either direction. A change of stair aisle
// always crosses the level cross-aisle at its foot.
function route(host, from, aisle, row) {
  const cross = host.phoneCrossV();
  const path = [[...from]];
  const currentAisle = AISLES.find(u => near(from[0], u));
  const treads = host.phoneTreads();
  function along(u, v, z) {
    const start = path.at(-1)[1];
    const between = treads.filter(([a,b]) => {
      const mid = (a+b)/2;
      return mid > Math.min(start,v) && mid < Math.max(start,v);
    });
    if (start > v) between.reverse();
    for (const [a,b,height] of between) path.push([u,(a+b)/2,height]);
    path.push([u,v,z]);
  }
  if (currentAisle !== aisle) {
    if (!near(from[1], cross) && currentAisle != null) along(currentAisle, cross, 24);
    path.push([aisle,cross,24]);
  }
  if (row) along(aisle, host.phoneLegV(row), row.z);
  else along(aisle, cross, 24);
  return path;
}

export function startPhoneCheck(host, reduced) {
  const u = host.phoneUsher();
  if (!u || u.leaving || !u.seen || !u.box || u.task) return null;
  if (!u.atPatrolHandoff && (!u.round || u.spotQ || u.queued)) return null;
  const group = chooseCast(host, u);
  if (!group) return null;
  const {cast, aisle} = group;
  u.round = u.sweep = u.spot = null;
  u.task = 'phone-check';
  u.wait = 0;
  u.pace = .7;
  const borrowed = cast.filter(w => !w.phone);
  for (const w of cast) {
    w.checkPhone = true;
    host.raisePhone(w);
    w.shushCool = Infinity;
  }
  const started = performance.now();
  const floats = [];
  let state = 'playing', index = 0, dipAt = 0, releaseAt = 0;
  const finish = result => {
    if (state !== 'playing') return;
    state = result;
    for (const el of floats) el.remove();
    for (const w of cast) {
      w.phone.classList.remove('on','check-phone');
      if (borrowed.includes(w)) { w.phone.remove(); w.phone = null; }
      w.checkPhone = w.texting = false;
      w.phoneT = 60 + Math.random() * 60;
      w.shushCool = performance.now() + 120000;
    }
    u.phoneTarget = null;
    u.wait = 0;
    if (host.present(u) && u.task === 'phone-check') {
      // Even if interrupted during approach, return by the aisle under the usher's feet.
      const side = AISLES.find(x => near(x,u.pos[0])) ?? aisle;
      u.task = 'phone-return';
      host.go(u, route(host,u.pos,side,null), host.resumePatrol);
    }
  };
  function check() {
    const w = cast[index];
    u.phoneTarget = w;
    host.hold(u, .85, () => {
      w.phone.classList.remove('on');
      floats.push(host.phoneFloat(w));
      if (w === cast.at(-1)) dipAt = performance.now();
      host.hold(u, .95, () => {
        u.phoneTarget = null;
        if (++index === cast.length) {
          // Keep the walk-away in the show. Short approaches get a few more
          // steps with the torch lowered before ordinary patrol duties resume.
          releaseAt = Math.max(started + 15000, performance.now() + 1200);
          host.go(u, route(host,u.pos,aisle,null), null);
          return;
        }
        if (cast[index].seat.row === w.seat.row) check();
        else walkToRow();
      });
    });
  }
  function walkToRow() {
    host.go(u, route(host,u.pos,aisle,cast[index].seat.row), check);
  }
  walkToRow();
  // One small keep-clear rectangle covers the two neighboring rows, their
  // floats and the aisle end of the beam. Existing bubbles still run normally.
  const castBoxes = cast.map(w => w.box);
  const left = Math.min(...castBoxes.map(b => b[0])) - 6;
  const right = Math.max(...castBoxes.map(b => b[2])) + 6;
  const top = Math.min(...castBoxes.map(b => b[1])) - 66;
  const bottom = Math.max(...castBoxes.map(b => b[3])) + 5;
  return {
    bubbleClearance(project) {
      const b = u.box;
      const [x0,y0] = project(Math.min(left,b[0]), Math.min(top,b[1]));
      const [x1,y1] = project(Math.max(right,b[2]), Math.max(bottom,b[3]));
      return [{x0,y0,x1,y1}];
    },
    state() {
      if (state === 'playing' && (!host.present(u) || u.leaving || cast.some(w => !host.active(w)))) finish('interrupted');
      if (state === 'playing' && releaseAt && performance.now() >= releaseAt) finish('complete');
      return state;
    },
    cancel: () => finish('interrupted'),
    pose(w) {
      if (reduced || w !== cast.at(-1) || !dipAt) return null;
      const t = (performance.now() - dipAt) / 1050;
      if (t >= 1) return null;
      const k = Math.sin(Math.PI * t);
      return {lift:-6*k, tilt:8*k, sq:1-.12*k};
    }
  };
}
