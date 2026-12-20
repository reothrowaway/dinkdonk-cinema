// Queue 109 layout study. All coordinates share the lobby's X / height / Z axes.
import * as T from 'three';

// The winter export batches the sky shell, distant facades and oversize
// multiplex roof with the shop fronts. Keep a second index for the pullback.
// The original buffers stay available for the wide shot and the flight.
function backdrop(root) {
  const swaps = [];
  root.getObjectByName('Static')?.traverse(o => {
    if (!o.isMesh || !o.geometry.index) return;
    const g = o.geometry, original = g.index;
    if (!g.boundingBox) g.computeBoundingBox();
    const {min, max} = g.boundingBox;
    if (min.x > -7.6 && min.z > -9.6 && max.x < 15 && max.z < 22) return;
    const p = g.attributes.position, indices = original.array;
    function outside(i) {
      const x = p.getX(i), z = p.getZ(i);
      return z < -9.6 || z > 22 || x > 23.1 || x < -12.1 || (x < -7.6 && z < 6.4) ||
        (x > 15 && z < -.45 && p.getY(i) > 2.9);
    }
    let keep, n = 0;
    for (let i = 0; i < indices.length; i += 3) {
      const a = indices[i], b = indices[i+1], c = indices[i+2];
      if (outside(a) || outside(b) || outside(c)) {
        keep ??= indices.slice();
        continue;
      }
      if (keep) { keep[n] = a; keep[n+1] = b; keep[n+2] = c; }
      n += 3;
    }
    if (keep) swaps.push({g, original, city: new T.BufferAttribute(keep.subarray(0,n), 1)});
  });
  return on => {
    for (const {g, original, city} of swaps) g.setIndex(on ? city : original);
  };
}

function district() {
  const boxes = [];
  const road = 0x292f40, curb = 0x596378, lot = 0x926f58, stripe = 0xc3a17b;
  const shops = [0x718493, 0x8293a1, 0x647988];
  const mids = [0x50659a, 0x5e73a6, 0x536e98];
  const towers = 0x8770a3;
  // Corners rather than centers keep all adjoining curbs on the same line.
  function box(x,z,r,b,top,color,base = 0) {
    boxes.push([x,z,r,b,top,color,base]);
  }
  function parking(x,z,r,b) {
    box(x,z,r,b,.15,lot,.1);
    for (let a = x+.55; a < r-.4; a += 1.15) {
      box(a,z+.18,a+.075,z+1.9,.18,stripe,.15);
      box(a,b-1.9,a+.075,b-.18,.18,stripe,.15);
    }
  }
  function park(x,z,r,b) {
    box(x,z,r,b,.18,0x39907c,.1);
    const u = (x+r)/2, v = (z+b)/2;
    box(u-.55,z,u+.55,b,.2,0xa9b8a8,.18);
    box(x,v-.5,r,v+.5,.21,0xa9b8a8,.18);
    box(u-1.85,v-1.85,u+1.85,v+1.85,.24,0xbecab8,.21);
  }
  // The actual bus stop / two-way road runs from X -12 to 23, Z 10.6 to 13.5.
  // Leave the entire strip open, including its curbs and the opposite workshops.
  box(-260,-260,260,260,-.05,road,-.3);
  const asphalt = .0133195864; // Walk_doors-3-asphalt, p63
  for (const [left,right] of [[-260,-12],[23,260]]) {
    box(left,-260,right,10.6,.055,road);
    box(left,13.5,right,260,.055,road);
    box(left,10.6,right,13.5,asphalt,0x353a48,-.05);
    for (let x = left+.18; x < right-1.1; x += 2.15)
      box(x,12.01,x+1,12.09,.036,0xe6b870,asphalt);
  }
  box(-12,-260,23,-1,.055,road);
  box(-12,16.35,23,260,.055,road);

  // Cinema parcel, retained neighbors, low cross-street infill and rear service lane.
  box(-15,-15,25,-1,.12,curb,.06);
  box(-15,-1,-12,10.6,.12,curb,.06);
  box(23,-1,25,10.6,.12,curb,.06);
  box(-4,-9.6,15,-.4,3.253,0x364459);
  box(-4,-14,5,-10.3,1.9,shops[2]);
  box(5.3,-14,15,-10.3,2.4,shops[1]);
  box(-14,-14,-8,5.9,3.25,shops[0]);
  box(-14,6.1,-9,9.12,1.8,shops[1]);
  box(-7.7,-14,-4.8,-2,2.4,shops[2]);
  parking(15.8,-13.8,23.9,-2);
  box(-15,16.35,25,33,.12,curb,.06);
  box(-15,13.5,-12,16.35,.12,curb,.06);
  box(23,13.5,25,16.35,.12,curb,.06);
  parking(-14,16.6,-2.5,23);
  box(14.55,16.6,19,21.5,1.7,shops[2]);
  box(19.2,16.6,24,21.5,2.2,shops[0]);
  park(3.6,22.4,17.4,32.4);
  box(-14,24,-6,32,3.2,mids[0]);
  box(-5.8,24,3,32,2.1,shops[0]);
  box(18,23,24,32,3.4,mids[1]);

  // Shorter cross streets and longer shopping frontages. Seed each block
  // separately so changes to the outskirts don't reshuffle the center.
  function block(i,j,left,back,right,front) {
    let seed = Math.imul(i+31,73856093) ^ Math.imul(j+37,19349663);
    function random() {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
      return seed/4294967296;
    }
    box(left,back,right,front,.12,curb,.06);
    const x = left+1, r = right-1, z = back+1, b = front-1;
    const lane = z+(b-z)*(.42+.15*random());
    const high = Math.abs(i)+Math.abs(j) >= 2 && j <= 0 && random() < .28;
    const low = (i === 0 || j === 0) && Math.abs(i)+Math.abs(j) <= 1;
    for (const [start,end] of [[z,lane-.55],[lane+.55,b]]) {
      const count = Math.max(2,Math.round((r-x)/(5.3+random()*3.5)));
      let a = x;
      for (let k = 0; k < count; k++) {
        const c = k === count-1 ? r : x+(r-x)*(k+1)/count+random()*1.7-.85;
        const d = c-a, depth = end-start;
        const tall = high && k === 0 && start === z;
        const frontage = j === 1 && start === z;
        const mid = !frontage && !low && random() < .54;
        const colors = mid ? mids : shops;
        const color = colors[Math.floor(random()*colors.length)];
        const h = frontage ? 1.15+random()*.85 : mid ? 3.8+random()*3.6 : 1.45+random()*1.85;
        if (tall) {
          box(a,start,c,end,3.2,mids[2]);
          box(a+.65,start+.65,c-.65,end-.65,10+random()*6,towers,3.2);
        } else if (random() < .105 && depth > 5.3) {
          parking(a,start,c,end);
        } else {
          const inset = random()*depth*.32;
          const f = frontage ? start+1.6 : start === z ? start : start+inset;
          const l = start === z ? end-inset : end;
          box(a,f,c,l,h,color);
          if (random() < .48) box(a+d*.14,f+.5,c-d*.32,l-.85,h+.55,color,h);
        }
        a = c+.18;
      }
    }
  }
  for (let i = -9; i <= 9; i++) {
    const x = i < 0 ? -15+28*i : i === 0 ? -15 : 28.6+28*(i-1);
    const r = i === 0 ? 25 : x+25.5;
    for (let j = -11; j <= 11; j++) {
      if (i === 0 && (j === 0 || j === 1)) continue;
      const z = j <= 0 ? -15+22*j : j === 1 ? 13.5 : 35.5+22*(j-2);
      const b = j === 0 ? 10.6 : z+19.5;
      // Conservative diamond around the four corners at the .08 slider stop.
      if (x-b > 225 || r-z < -225 || x+z > 293 || r+b < -240) continue;
      if (i === 0 && j === 2) {
        box(x,z,r,b,.12,curb,.06);
        for (let k = x+1; k < r-1; k += 7.6) {
          box(k,z+1,k+7.25,z+7,2.15,shops[1]);
          box(k,z+9,k+7.25,b-1,4.2,mids[0]);
        }
      } else block(i,j,x,z,r,b);
    }
  }

  // Three flat face values distinguish roof and returns without scene lights.
  const geometry = new T.BoxGeometry(), normal = geometry.attributes.normal;
  const values = [];
  for (let k = 0; k < normal.count; k++) {
    const v = normal.getY(k) > 0 ? 1 : normal.getX(k) ? .26 : .5;
    values.push(v,v,v);
  }
  geometry.setAttribute('color',new T.Float32BufferAttribute(values,3));
  const mesh = new T.InstancedMesh(geometry,new T.MeshBasicMaterial({vertexColors:true}),boxes.length);
  const matrix = new T.Matrix4(), tint = new T.Color();
  boxes.forEach(([x,z,r,b,top,color,base],i) => {
    mesh.setMatrixAt(i,matrix.makeScale(r-x,top-base,b-z).setPosition((x+r)/2,(top+base)/2,(z+b)/2));
    mesh.setColorAt(i,tint.setHex(color).multiplyScalar(.7));
  });
  mesh.name = 'City blocks';
  return mesh;
}

export function mountCity(room) {
  const city = district(), swap = backdrop(room.lobbyRoot);
  city.visible = false;
  room.lobbyRoot.add(city);
  const draw = room.draw;
  room.draw = (cam,scale,t) => {
    const on = cam.z < .995 && !room.controls.manual && (!room.flight ||
      (room.flight.part === 'lobby' && !room.flight.direction));
    if (on !== city.visible) {
      swap(on);
      city.visible = on;
    }
    draw(cam,scale,t);
  };
}
