// The way from the projectionist's booth into the auditorium (owner, 31 Dec 2026: "connect somehow via a small secret door
// ... so on free standing mode the user can walk in to the auditorium too", "some stairs that go down inside the room").
// Where somebody can stand, and how high: booth coordinates (the hall's x is DX less); plan in roxy3d/booth/STAIRS.md.
export const WELL={x0:12.05,x1:15.85,z0:15.12,z1:15.98,first:12.75,last:14.75,low:2.177,door:[14.86,15.76],wall:14.93};
const HALF=.17;                                                       // half a person, sideways between two rows
// the hall's own floor, from cinema_layout_16.json (rows, stairs, rails), in metres
const ROWS=[[4.95,.871],[6.6,1.089],[8,1.306],[9.4,1.524],[10.8,1.742],[12.2,1.960],[13.6,2.177]];
const TREADS=[[4.5,.463],[4.85,.599],[5.2,.735],[5.55,.871],[5.9,.980],[6.6,1.089],[7.3,1.198],[8,1.306],[8.7,1.415],[9.4,1.524],[10.1,1.633],[10.8,1.742],[11.5,1.851],[12.2,1.960],[12.9,2.069],[13.6,2.177]];
const MAIN=Array.from({length:13},(_,i)=>4.5+.8*i),LEFT=[.8,1.6,2.4],RIGHT=[16.1,16.9];
const SEATS=[2.9,5.9,7.3,8.7,10.1,11.5,12.9,14.3].map((v,i)=>[v,[...(i===0||i>3?LEFT:[]),...MAIN,...RIGHT]]);
const step=(list,v,h)=>{for(const [from,y] of list)if(v>=from)h=y;return h;};
export function hallFloor(u,v){
  if(u<.32||u>17.2||v<.85||v>14.84)return null;
  if(Math.hypot(u-16.75,v-.4)<1.15)return null;                        // the tree and its flowers
  for(const [row,us] of SEATS)if(v>row-.35-HALF&&v<row+.27+HALF*.9)for(const s of us)if(Math.abs(u-s)<.35+HALF)return null;
  for(const rail of [2.92,14.62])if(Math.abs(u-rail)<.10&&v>4.45&&v<14.3)return null;
  if(u>2.92&&u<4||u>14.62&&u<15.65)return step(TREADS,v,.327);
  if(u<=2.92)return v<5.9?.327:v<7.4?.218:v<9.1?.109:v<9.6?null:step(ROWS,v,.327);   // (under the back rows runs the guests' tunnel: too low)
  return step(ROWS,v,.327);
}
/** the way down: height of the floor at a place, or null; `open` = the door stands open */
export function stairFloor(x,z,open){
  const w=WELL;
  if(x>12.2&&x<w.x1-.22&&z>w.z0+.20&&z<w.z1-.20)return x<w.first?4.2:x>w.last?w.low:4.2-(4.2-w.low)*(x-w.first)/(w.last-w.first);
  if(open&&x>w.door[0]+.16&&x<w.door[1]-.16&&z>14.6&&z<=w.z0+.20)return w.low;
  return null;
}
