// The page owns poll state, sorting, votes and countdown. Draw the current
// contents at the physical screen's aspect, including the scrolling strip.
export function pollPicture(source){
  const W=1180,H=630,cache=new Map();
  // A short LRU spans ballot changes. Keep failed URLs out of the image
  // cache and throttle retries even when the scrolling strip redraws.
  const failed=new Map(), limit=32;
  function remember(map,key,value){
    map.delete(key);
    map.set(key,value);
    if(map.size>limit)map.delete(map.keys().next().value);
  }
  let rev=0,root,suggestions,last=-Infinity,texture;
  const observer=new MutationObserver(()=>rev++);
  function picture(url){
    if(!url)return;
    if(performance.now()<failed.get(url))return;
    let im=cache.get(url);
    if(!im){
      im=new Image();
      im.crossOrigin='anonymous';
      im.onload=()=>rev++;
      im.onerror=()=>{
        if(cache.get(url)!==im)return;
        cache.delete(url);
        remember(failed,url,performance.now()+10000);
        setTimeout(()=>rev++,10000);
      };
      // TMDB's CDN adds CORS headers only to requests that send an Origin and does not vary on it. The page's own
      // poll screen shows the same URL as a CSS background first, so the cached copy has no CORS header and this
      // crossOrigin load would be blocked (19 Dec 2026). A query of its own gives this load its own cache entry.
      im.src=/^https?:/.test(url)?url+(url.includes('?')?'&':'?')+'cors=1':url;
    }
    remember(cache,url,im);
    if(im.complete&&im.naturalWidth)return im;
  }
  function draw(c){
    const find=s=>root.querySelector('.pscr-'+s);
    const text=s=>find(s)?.textContent||'';
    const bg=c.createRadialGradient(590,310,50,590,310,685);
    bg.addColorStop(0,'#321d49');bg.addColorStop(1,'#0e071c');
    c.fillStyle=bg;c.fillRect(0,0,W,H);
    function line(str,x,y,size,color,limit,align='left',font='Bebas Neue'){
      c.textAlign=align;c.fillStyle=color;c.font=size+'px "'+font+'",sans-serif';
      c.fillText(str,x,y,limit);
    }
    const logo=picture('roxy3d/three/lobby/poll-logo.png');
    if(logo)c.drawImage(logo,25,18,56,52);
    line(text('kick'),logo?96:32,61,40,find('kick.vote')?'#7dff9a':find('kick.res')?'#ff7af0':'#ffd23f',650);
    line(text('meta'),1148,58,25,'#cec0ff',450,'right','Oswald');
    // The suggestion strip is a sibling of the picture in each mounted
    // band. Use the same hint or the newest two rejection stamps as live.
    const prompts=suggestions?.classList.contains('on');
    if(prompts){
      const hint=suggestions.querySelector('.pscr-ms-hint');
      if(hint){
        const spans=Array.from(hint.childNodes,n=>{
          const bold=n.nodeName==='B';
          const font=(bold?'600':'500')+' 30px Oswald,sans-serif';
          c.font=font;
          return {font,bold,text:n.textContent,width:c.measureText(n.textContent).width};
        });
        const width=spans.reduce((sum,n)=>sum+n.width,0);
        c.save();c.translate(W/2,H-28);c.scale(Math.min(1,(W-68)/(width||1)),1);
        let x=-width/2;
        for(const n of spans){
          c.font=n.font;c.fillStyle=n.bold?'#ffd23f':'#c9b8ff';c.textAlign='left';
          c.fillText(n.text,x,0);x+=n.width;
        }
        c.restore();
      }
      const stamps=suggestions.querySelectorAll('.pscr-stamp');
      stamps.forEach((stamp,i)=>{
        const x=W/2+(i-(stamps.length-1)/2)*555;
        c.fillStyle='#100b21';c.fillRect(x-270,H-70,540,54);
        line(stamp.querySelector('.t').textContent,x-256,H-34,28,'#e8dcff',252,'left','Oswald');
        line(stamp.querySelector('.n').textContent,x+8,H-34,22,'#b6abd5',112,'left','Oswald');
        const badge=stamp.querySelector('b'),style=getComputedStyle(badge);
        const m=new DOMMatrix(style.transform==='none'?undefined:style.transform);
        c.save();c.translate(x+196,H-43);c.transform(m.a,m.b,m.c,m.d,m.e,m.f);
        c.globalAlpha=Number(style.opacity);
        c.strokeStyle='#ff4d5e';c.lineWidth=3;c.strokeRect(-64,-19,128,38);
        line(badge.textContent,0,12,32,'#ff4d5e',118,'center');
        c.restore();
      });
    }
    const empty=find('empty');
    if(empty){
      line(empty.firstChild?.textContent||'',590,298,58,'#dacfff',1080,'center');
      line(empty.querySelector('small')?.textContent||'',590,343,26,'#c9b8ff',1080,'center','Oswald');
    }else{
      const clock=find('clock');
      line(text('title'),32,126,48,'white',clock?835:1110);
      if(clock){
        const color=clock.classList.contains('last')?'#ff4d5e':clock.classList.contains('soon')?'#ffb23f':'#7dff9a';
        line(text('clock b'),1020,113,48,color,242,'center');
        line(text('clock small'),1020,136,18,color,242,'center','Oswald');
      }
      const list=find('list');
      if(list){
        const cols=Math.ceil(list.children.length/9),width=1116/cols;
        Array.from(list.children).forEach((el,i)=>line(el.textContent,32+width*Math.floor(i/9),185+46*(i%9),26,
          el.classList.contains('win')?'#ffd23f':'white',width-12,'left','Oswald'));
      }
      const grid=find('grid')||find('track');
      if(grid){
        const cards=grid.querySelectorAll('.pscr-card');
        const cols=find('track')?6:Math.max(1,parseInt(grid.style.gridTemplateColumns.match(/repeat\((\d+)/)?.[1])||cards.length);
        const rows=find('track')?1:Math.ceil(cards.length/cols);
        const step=1120/cols,rh=(450-(prompts?68:0))/rows;
        const strip=find('strip'),dx=strip?new DOMMatrix(getComputedStyle(strip).transform).e:0;
        const stride=strip&&cards[1]?cards[1].offsetLeft-cards[0].offsetLeft:1;
        c.save();c.beginPath();c.rect(30,143,1120,473);c.clip();
        cards.forEach((card,i)=>{
          const cx=30+step*((strip?i:i%cols)+.5+dx/(stride||step)),y=152+(strip?0:Math.floor(i/cols)*rh);
          if(cx<-step||cx>1180+step)return;
          const post=card.querySelector('.pscr-post');
          const im=picture(post.style.backgroundImage.match(/url\("(.*)"\)/)?.[1]);
          const votes=card.querySelector('.pscr-pct'),bar=card.querySelector('i');
          const h=Math.min(rh-(votes?72:43),(step-16)*1.5),w=h/1.5;
          const win=card.classList.contains('win'),fresh=card.classList.contains('fresh');
          c.save();
          if(card.classList.contains('new')){
            const style=getComputedStyle(card);
            const m=new DOMMatrix(style.transform==='none'?undefined:style.transform);
            c.globalAlpha=Number(style.opacity);
            c.translate(cx,y+h/2+m.f);c.scale(m.a,m.d);c.translate(-cx,-y-h/2);
          }
          if(win||fresh){
            c.fillStyle=win?'#ffd23f':'#ff3d7f';c.fillRect(cx-w/2-4,y-4,w+8,h+8);
          }
          c.fillStyle='#231538';c.fillRect(cx-w/2,y,w,h);
          if(im)c.drawImage(im,cx-w/2,y,w,h);
          const title=card.querySelector('.pscr-name').textContent;
          if(!im)line(post.textContent||title,cx,y+h/2,Math.min(40,w*.16),'#e8dcff',w-10,'center');
          if(win){
            c.fillStyle='#ffd23f';c.fillRect(cx-46,y-6,92,26);
            line('WINNER',cx,y+16,24,'#1b102c',86,'center');
          }
          const year=card.querySelector('.pscr-year')?.textContent;
          const label=year?title.slice(0,-year.length).trimEnd():title;
          const size=Math.min(votes?29:36,Math.max(18,w*.14)),yearWidth=year?size*2.15:0;
          line(label,cx-w/2,y+h+size,size,win?'#ffd23f':'white',w-yearWidth,'left','Oswald');
          if(year)line(year,cx+w/2,y+h+size,size,'#ffd27a',yearWidth-3,'right','Oswald');
          if(votes){
            c.fillStyle='#82efc3';c.fillRect(cx-w/2,y+h+35,w*parseFloat(bar.style.width)/100,5);
            line(votes.textContent,cx,y+h+61,20,'#7dff9a',step-12,'center','Oswald');
          }
          c.restore();
        });
        c.restore();
      }
    }
  }
  return (paint,density)=>{
    // poll-screen.js detaches the original after installing the four
    // mirrors. Only a mounted strip has a stride and an animated transform.
    const img=root?.isConnected ? root :
      document.querySelector('.poll-render-picture .pscr-img')||source();
    if(!img)return;
    if(root!==img){
      root=img;last=-Infinity;observer.disconnect();
      suggestions=root.parentElement?.querySelector('.pscr-ms');
      const options={childList:true,attributes:true,characterData:true,subtree:true};
      observer.observe(root,options);
      if(suggestions)observer.observe(suggestions,options);
      rev++;
    }
    const now=performance.now();
    if(now-last<100&&texture?.width===W*density)return texture;
    last=now;
    // Read the animated transform once, inside draw(), at most 10 Hz.
    const moving=root.querySelector('.pscr-strip')||
      [root,suggestions].some(el=>el?.getAnimations({subtree:true}).some(a=>a.playState==='running'));
    texture=paint('poll',moving?'motion'+now:rev,W,H,draw,density);
    return texture;
  };
}
