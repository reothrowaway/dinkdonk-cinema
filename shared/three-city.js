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

// A gable and a single low-poly tree share the box transform convention.
// Duplicate vertices at the creases for flat, unlit face colors.
function shape(faces) {
  const vertices = [], colors = [], indices = [];
  for (const [value,...face] of faces) {
    const first = vertices.length/3;
    for (const p of face) {
      vertices.push(...p);
      colors.push(value,value,value);
    }
    for (let k=2; k<face.length; k++) indices.push(first,first+k-1,first+k);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  g.setIndex(indices);
  return g;
}

function gable() {
  const a=[-.5,-.5,-.5], b=[.5,-.5,-.5], c=[.5,-.5,.5], d=[-.5,-.5,.5];
  const e=[0,.5,-.5], f=[0,.5,.5];
  return shape([[.7,d,c,f],[.5,b,a,e],[1,a,d,f,e],[.48,b,e,f,c]]);
}

function tree() {
  const faces = [], top=[0,.5,0];
  const ring = (radius,y) => Array.from({length:6},(_,k) =>
    [radius*Math.cos(k*Math.PI/3),y,radius*Math.sin(k*Math.PI/3)]);
  const foot=ring(.08,-.5), trunk=ring(.08,-.23), crown=ring(.5,-.13);
  for (let k=0;k<6;k++) {
    const n=(k+1)%6;
    faces.push([.2,foot[k],trunk[k],trunk[n],foot[n]],
      [.35,trunk[k],crown[k],crown[n],trunk[n]],
      [[.5,.78,1,.8,.62,.44][k],crown[k],top,crown[n]]);
  }
  return shape(faces);
}

function district() {
  const boxes = [], roofs = [], trees = [];
  const road = 0x292f40, curb = 0x596378, lot = 0x926f58, stripe = 0xc3a17b;
  const shops = [0x718493, 0x8293a1, 0x647988];
  const mids = [0x50659a, 0x5e73a6, 0x536e98];
  const towers = [0x917aad,0xa18db8,0x8069a1];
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
  // Quiet bus-stop street. Continue the wet wheel tracks for a few units,
  // narrowing the GLB opening to the usual 2.5-unit side street at each end.
  box(-260,-260,260,260,-.05,road,-.3);
  const asphalt = .0133195864; // Walk_doors-3-asphalt, p63
  for (const [left,right] of [[-260,-12],[23,260]]) {
    box(left,-260,right,10.6,.055,road);
    box(left,13.5,right,260,.055,road);
    box(left,10.6,right,13.5,asphalt,road,-.05);
    for (let k=0;k<7;k++) {
      const a = left===23 ? left+k*.65 : right-(k+1)*.65;
      const wet = new T.Color(0x171a20).lerp(new T.Color(road),k/7);
      box(a,10.6,a+.65,13.5,asphalt+.003,wet.getHex(),asphalt);
      for (const z of [10.85,11.64,12.43,13.2]) {
        const w = .14*(1-k/7);
        box(a,z-w,a+.65,z+w,asphalt+.008,wet.clone().lerp(new T.Color(0x625e61),.65*(1-k/7)).getHex(),asphalt);
      }
    }
  }
  // Two blocks back, a wider avenue separates the tower lots from the shops.
  box(-260,-40.65,260,-35.85,.068,0x343b4f,.055);
  for (let x=-250;x<250;x+=3.1)
    box(x,-38.34,x+1.65,-38.16,.086,0xe6b870,.068);
  box(-12,-260,23,-1,.055,road);
  box(-12,16.35,23,260,.055,road);

  // Cinema parcel, retained neighbors, low cross-street infill and rear service lane.
  box(-15,-15,25,-1,.12,curb,.06);
  box(-15,-1,-12,10.6,.12,curb,.06);
  box(23,-1,25,10.6,.12,curb,.06);
  box(-4,-9.6,15,-.4,3.253,0x44576b);
  for (const [a,c,h] of [[-4,2,2.2],[2.25,9,3.05],[9.2,15,2.5]]) {
    box(a,-14,c,-10.3,h,shops[2]);
    box(a+.55,-13.6,c-1.5,-11.7,h+.46,shops[0],h);
  }
  box(-14,-14,-8,-6.8,3.15,shops[0]);
  box(-14,-6.55,-8,-1.2,2.3,shops[2]);
  box(-14,-.95,-8,5.9,2.85,shops[0]);
  box(-14,6.1,-9,9.12,1.8,shops[1]);
  box(-7.7,-14,-4.8,-2,2.4,shops[2]);
  parking(15.8,-13.8,23.9,-2);
  // Match the flat roofs of the annex and service wing to the surrounding
  // shops while leaving the existing street-facing windows in place.
  box(15,.5,17.5,6.5,1.03,shops[2],.78);
  box(18,-1,22,6.5,2.88,shops[0],2.62);
  box(18.6,-.25,20.2,2,3.2,shops[2],2.88);
  box(-15,16.35,25,33,.12,curb,.06);
  box(-15,13.5,-12,16.35,.12,curb,.06);
  box(23,13.5,25,16.35,.12,curb,.06);
  parking(-14,16.6,-2.5,23);
  box(14.55,16.6,19,21.5,1.7,shops[0]);
  box(19.2,16.6,24,21.5,2.2,shops[1]);
  park(3.6,22.4,17.4,32.4);
  box(-14,24,-6,32,3.2,mids[0]);
  box(-5.8,24,3,32,2.1,shops[0]);
  box(18,23,24,32,3.4,mids[1]);

  function downtown(x,z,r,b,random,plaza) {
    // The projected climb to the upper right is primarily along -Z.
    const rise = Math.min(1,(-z-35)/95);
    const count = plaza || r-x>30 || random()<.7 ? 2 : 1;
    const split = x+(r-x)*(.45+.1*random());
    for (let k=0;k<count;k++) {
      const a=k===0?x:split+.6, c=k===count-1?r:split-.6;
      if (plaza && k===0) {
        box(a,z,c,b,.19,0xb6b6bd,.12);
        box(a+1,z+1,c-1,z+3,.28,0x648f82,.19);
        box(a+1,z+4,a+3,b-1,.28,0x648f82,.19);
        box(a+4,z+5,c-1,b-4,.3,0x85a4ba,.19);
        continue;
      }
      const base=2.2+random()*1.7, h=6.8+rise*17+random()*4;
      const tint=towers[Math.floor(random()*towers.length)];
      const width=Math.min(c-a-1.6,6+random()*4.6), depth=6+random()*5;
      const u=a+.8+random()*(c-a-width-1.6), v=z+1+random()*(b-z-depth-2);
      box(a,z,c,b,base,0x655e87);
      const style=random();
      if (style<.35) {
        const shoulder=base+(h-base)*.6;
        box(u,v,u+width,v+depth,shoulder,tint,base);
        box(u+.35,v+.45,u+width*.73,v+depth-.8,h+1.4,tint,shoulder);
      } else {
        box(u,v,u+width,v+depth,h,tint,base);
        if (style<.68) box(u+.8,v+.8,u+width-.8,v+depth-.8,h+1.55,tint,h);
      }
    }
  }

  // A single neighborhood below and left of the cinema. The two axes
  // follow the screen diagonals of the street grid. Vary the edge by a lot.
  const uses = new Map();
  function use(i,j,side,depth,random) {
    // Anchor the one-off sites at crossings. The apartments span two
    // parcels, bridging a local lane well clear of both through streets.
    if (i===1 && j===1) return 'school';
    if (i===1 && j===2) return 'garden';
    if (i===1 && j===3) return 'merged';
    if (i===0 && j===4) return 'church';
    if (i===2 && j===1) return 'gas';
    if (i===3 && j===0) return 'grocery';

    const radius=Math.hypot((side+88)/95,(depth-140)/83);
    const residential=radius<.84+random()*.34;
    // Earlier neighbors include both diagonals across intersections.
    const near=[uses.get(i+','+(j-1))];
    for (let k=j-1;k<=j+1;k++) near.push(uses.get((i-1)+','+k));
    if (!residential) return !near.includes('park') && random()<.09 ? 'park' : 'city';
    const choices=[['house',40],['row',15],['mixed',12],['walkup',10],['park',8]]
      .filter(([kind]) => kind==='house' ||
        (!near.includes(kind) && (kind!=='walkup' || Math.abs(side)>55)));
    let roll=random()*choices.reduce((sum,c) => sum+c[1],0);
    return choices.find(([,weight]) => (roll-=weight)<0)[0];
  }

  function homes(x,z,r,b,random,kind) {
    const mid=(b+z)/2, u=(x+r)/2;
    const pick=colors => colors[Math.floor(random()*colors.length)];
    const lawn=pick([0x648568,0x829365,0x53796a,0x729174,0x577d71]);
    const canopy=pick([0x377462,0x336353,0x458366]);
    function plant(a,f) {
      const radius=.56+random()*.42;
      trees.push([a-radius,f-radius,a+radius,f+radius,2.1+random()*1.7,canopy,.16]);
    }
    if (kind==='park') {
      park(x,z,r,b);
      for (let a=x+1;a<r-1;a+=3) {
        if (Math.abs(a-u)<2) continue;
        plant(a,z+1.4);
        if (random()<.7) plant(a,b-1.4);
      }
      return;
    }
    if (kind==='grocery') {
      box(x,z,r-4,mid,2.65,shops[1]);
      box(x+1,z+1,r-5,z+3,3.15,shops[2],2.65);
      box(x,mid,r-4,mid+1,2.3,0xb4c5bc,2);
      parking(x,mid+1.5,r,b);
      return;
    }
    if (kind==='gas') {
      box(x,z,r,b,.15,0x868993,.12);
      box(x+1,z+1,u+2,z+5,2.2,shops[2]);
      for (const a of [u-5,u,u+5]) {
        box(a-.5,mid+1,a+.5,mid+4,.85,shops[2]);
        box(a-.24,mid+2,a+.24,mid+3,2.9,shops[1],.85);
      }
      box(u-7,mid-.5,u+7,mid+5.5,3.35,0xe5bb76,2.9);
      return;
    }
    if (kind==='garden') {
      box(x,z,r,b,.14,lawn,.12);
      box(x+1,z+1,r-1,z+6,3.6,0x8497b2);
      box(x+1,z+6,x+6,b-4,3.6,0x8497b2);
      box(r-6,z+6,r-1,b-8,3.1,0x95acbe);
      parking(x+7,z+8,r-7,mid-1);
      parking(x+7,mid+2,r-7,b-6);
      box(u-1,z+9,u+1,b,.17,lot,.15);
      for (let a=x+1;a<r;a+=2.6) if (Math.abs(a-u)>2) plant(a,b-2);
      for (let a=x+7;a<r-6;a+=2.5) if (Math.abs(a-u)>2) plant(a,mid+.5);
      return;
    }
    box(x,z,r,b,.16,lawn,.12);
    if (kind==='school') {
      box(x+1,z+1,r-2,z+5,2.6,0xc39265);
      box(x+1,z+5,x+6,b-1,2.6,0xc39265);
      box(x+6,z+5,x+10,mid+2,3.1,0xe0b57e);
      box(x+11,z+6.5,r-1,b-1,.19,0xc1bd90,.16);
      for (let a=x+7;a<x+11;a+=2.5) plant(a,b-1.25);
      return;
    }
    if (kind==='church') {
      box(u-10,mid-3,u+6,mid+3,3,0xe1c7a4);
      roofs.push([u-10.2,mid-3.2,u+6,mid+3.2,5.25,0x605674,3,true]);
      box(u+6,mid-1.35,u+8.7,mid+1.35,6.1,0xead6b8);
      box(u+6.5,mid-.84,u+8.2,mid+.84,8.2,0x85789a,6.1);
      box(u+8.7,mid-1,r,mid+1,.18,0xc2b8a6,.16);
      for (let a=x+2;a<r-1;a+=3.5) { plant(a,z+1.3); plant(a,b-1.4); }
      return;
    }

    const row=kind==='row', walkup=kind==='walkup';
    const store=kind==='mixed' || random()<.25;
    const corner=Math.floor(random()*64)%4;
    const density=.26+.68*random(), setback=.7+random()*1.15;
    const walls=[0xc9a789,0xb78a78,0xc3a198,0xae9081], tiles=[0xa66458,0x8c5a58,0xbd7962,0x76575b];
    for (const front of [false,true]) {
      let left=x, right=r;
      if (store && front===(corner>=2)) {
        const width=5.5+random()*2;
        if (corner%2) right-=width;
        else left+=width;
        const a=corner%2 ? right : x;
        box(a,front?b-6:z,a+width,front?b:z+6,1.7+random()*1.1,pick(shops));
      }
      const pitch=walkup ? 10 : row ? 3.2 : 5.2+random()*2.2;
      const count=Math.max(1,Math.round((right-left)/pitch)), step=(right-left)/count;
      for (let k=0;k<count;k++) {
        const ranch=!row && !walkup && random()<.42;
        const yard=row ? .05 : walkup ? .65 : step*(ranch ? .09 : .18);
        const a=left+step*k+yard, c=left+step*(k+1)-yard;
        const inset=setback+(row?0:random()*.75);
        const depth=walkup ? 5 : row ? 4.7 : ranch ? 2.85 : 3.65;
        const f=front ? b-inset-depth : z+inset, l=f+depth;
        const h=walkup ? 3.85 : row ? 2.25 : ranch ? 1.17 : 1.55+random()*.65;
        box(a,f,c,l,h,walkup?0x607b96:pick(walls),.16);
        if (walkup) box(a+.75,f+.8,c-1,l-.9,h+.35,0x8097ad,h);
        else roofs.push([a-.04,f-.1,c+.04,l+.1,h+(ranch ? .68 : .96),pick(tiles),h,
          ranch || k===0 || k===count-1]);
        if (!row && !walkup) {
          const duplex=!ranch && step>5.6;
          for (const t of duplex?[.27,.73]:[.5]) {
            const door=a+(c-a)*t;
            box(door-.22,front?l:z,door+.22,front?b:f,.18,0xc6bda8,.16);
          }
          if (duplex) box((a+c)/2-.08,f-.08,(a+c)/2+.08,l+.08,h,0x88604e,.16);
          if (random()<.44) {
            const v=front ? mid+.25 : mid-2.25;
            box(a,v,a+2,v+2,1.05,0x9a8b81,.16);
          }
        }
        if (random()<density) plant(c-.32,mid+(front?1:-1)*(walkup ? .55 : 1));
      }
    }
  }

  // Shorter cross streets and longer shopping frontages. Seed each block
  // separately so changes to the outskirts don't reshuffle the center.
  function block(i,j,left,back,right,front) {
    let seed = Math.imul(i+31,73856093) ^ Math.imul(j+37,19349663);
    function random() {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
      return seed/4294967296;
    }
    const distance=(left+right+back+front)/2;
    const side=(left+right-back-front)/2;
    if (distance>57) seed^=Math.imul(362,0x9e3779b9); // Foreground layout seed
    const kind=distance>57 ? use(i,j,side,distance,random) : 'city';
    if (kind==='merged') return;
    if (kind!=='city') {
      uses.set(i+','+j,kind);
      if (kind==='garden') front+=22;
      left+=.48; right-=.48; back+=.48; front-=.48;
    }
    box(left,back,right,front,.12,curb,.06);
    const x = left+1, r = right-1, z = back+1, b = front-1;
    if (j<=-2 && (x+r-z-b)/2>47 && distance<5)
      return downtown(x,z,r,b,random,i===1 && j===-2);
    const low = (Math.abs(i)<=1 && Math.abs(j)<=1) || (distance>57 && Math.abs(side)<54);
    if (kind!=='city') return homes(x,z,r,b,random,kind);
    const lane = z+(b-z)*(.42+.15*random());
    for (const [start,end] of [[z,lane-.55],[lane+.55,b]]) {
      const count = Math.max(2,Math.round((r-x)/(5.3+random()*3.5)));
      let a = x;
      for (let k = 0; k < count; k++) {
        const c = k === count-1 ? r : x+(r-x)*(k+1)/count+random()*1.7-.85;
        const d = c-a, depth = end-start;
        const frontage = j === 1 && start === z;
        const mid = !frontage && !low && random() < .54;
        const colors = mid ? mids : shops;
        const color = colors[Math.floor(random()*colors.length)];
        const h = frontage ? 1.15+random()*.85 : mid ? 3.8+random()*3.6 : 1.45+random()*1.85;
        if (random() < .105 && depth > 5.3) {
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
      let z = j <= 0 ? -15+22*j : j === 1 ? 13.5 : 35.5+22*(j-2);
      let b = j === 0 ? 10.8 : z+19.5;
      if (j===1) z=13.3;
      if (j===-2) b=-40.65;
      if (j===-1) z=-35.85;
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
  const city = new T.Group(), material = new T.MeshBasicMaterial({vertexColors:true});
  const matrix = new T.Matrix4(), tint = new T.Color();
  for (const [name,g,instances] of [['Blocks',geometry,boxes],['Gables',gable(),roofs],['Trees',tree(),trees]]) {
    const mesh = new T.InstancedMesh(g,material,instances.length);
    instances.forEach(([x,z,r,b,top,color,base,turned],i) => {
      // Rotate the ridge a quarter turn while keeping the same footprint.
      if (turned) matrix.set(0,0,r-x,0, 0,top-base,0,0, z-b,0,0,0, 0,0,0,1);
      else matrix.makeScale(r-x,top-base,b-z);
      mesh.setMatrixAt(i,matrix.setPosition((x+r)/2,(top+base)/2,(z+b)/2));
      mesh.setColorAt(i,tint.setHex(color).multiplyScalar(.7));
    });
    mesh.name = name;
    city.add(mesh);
  }
  city.name = 'City blocks';
  return city;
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
