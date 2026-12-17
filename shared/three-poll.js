// The page owns poll state, sorting, votes and countdown. Draw the current
// contents at the physical screen's aspect, including the scrolling strip.
export function pollPicture(source){
  const W=1180,H=630,cache=new Map();
  let rev=0,root,last=-Infinity,texture;
  const observer=new MutationObserver(()=>rev++);
  function picture(url){
    if(!url)return;
    if(!cache.has(url)){
      const im=new Image();
      im.crossOrigin='anonymous';im.onload=()=>rev++;im.src=url;
      cache.set(url,im);
    }
    const im=cache.get(url);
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
        const step=1120/cols,rh=450/rows;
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
          line(title,cx,y+h+28,23,win?'#ffd23f':'white',step-10,'center','Oswald');
          if(votes){
            c.fillStyle='#82efc3';c.fillRect(cx-w/2,y+h+35,w*parseFloat(bar.style.width)/100,5);
            line(votes.textContent,cx,y+h+61,20,'#7dff9a',step-12,'center','Oswald');
          }
        });
        c.restore();
      }
    }
  }
  return paint=>{
    // poll-screen.js detaches the original after installing the four
    // mirrors. Only a mounted strip has a stride and an animated transform.
    const img=root?.isConnected ? root :
      document.querySelector('.poll-render-picture .pscr-img')||source();
    if(!img)return;
    if(root!==img){
      root=img;last=-Infinity;observer.disconnect();
      observer.observe(root,{childList:true,attributes:true,characterData:true,subtree:true});rev++;
    }
    const now=performance.now();
    if(now-last<100)return texture;
    last=now;
    // Read the animated transform once, inside draw(), at most 10 Hz.
    const scrolling=root.querySelector('.pscr-strip');
    texture=paint('poll',scrolling?'scroll'+now:rev,W,H,draw,2);
    return texture;
  };
}
