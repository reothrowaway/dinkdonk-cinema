// Native CEF coordinates for locating the observed details in the encoded program.
export const pictureState = `(()=>{
  const rect=e=>{const r=e.getBoundingClientRect();return [r.x/innerWidth,r.y/innerHeight,r.width/innerWidth,r.height/innerHeight]};
  const onScreen=r=>r[0]>=0&&r[1]>=0&&r[0]+r[2]<=1&&r[1]+r[3]<=1;
  const ids=window.a24PictureIds ||= new WeakMap();
  window.a24NextPictureId ||= 1;
  const walkers=[...document.querySelectorAll('.w:not(.staff)')].map(w=>{
    if(!ids.has(w))ids.set(w,window.a24NextPictureId++);
    const i=ids.get(w);
    const em=w.querySelector('.sb-emote>.emote');
    if(!em)return null;
    const cs=getComputedStyle(em),box=rect(em);
    if(!onScreen(box)||box[2]<=0)return null;
    const still=em.parentElement.querySelector('.sb-still');
    return {i,box,pose:w.style.transform,visible:cs.visibility==='visible'||!!still,still:!!still,
      animated:cs.animationName!=='none'||/\\.(?:gif|webp)(?:[?#")]|$)/i.test(cs.backgroundImage),
      anim:cs.animationName==='none'?null:em.getAnimations()[0]?.currentTime};
  }).filter(Boolean);
  return {quiet:!!window.DD_QUIET,look:document.querySelector('#stage').dataset.cinemaFilter,walkers,
    videos:[...document.querySelectorAll('#loop,#rainfg')].map(v=>({id:v.id,paused:v.paused,time:v.currentTime,frames:v.getVideoPlaybackQuality().totalVideoFrames})),
    bubbles:[...document.querySelectorAll('.bub')].filter(e=>getComputedStyle(e).opacity>.1).map(rect).filter(onScreen)};
})()`;
