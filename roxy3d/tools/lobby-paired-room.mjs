// Pair the authoritative lobby input across isolated browser visits. Chat's
// own WebSocket, media, room simulation and camera remain live in both legs.
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';

function install(tape) {
  const NativeEventSource=window.EventSource;
  const input=window.pairedRoom={events:[],count:0};
  window.EventSource=class extends NativeEventSource {
    constructor(url,...options) {
      if (new URL(url,location.href).pathname!=='/ctl/room') {super(url,...options);return;}
      input.connected=performance.now();
      if (!tape) {
        super(url,...options);
        const start=performance.now();
        this.addEventListener('message',e=>{
          input.events.push([performance.now()-start,e.data]);input.count++;
        });
        return;
      }
      // The exact SSE payload strings from the HTML visit, on their original
      // relative schedule. No panel messages or chat messages are generated.
      const source=new EventTarget();
      const timers=tape.map(([dt,data])=>setTimeout(()=>{
        input.count++;
        source.onmessage?.(new MessageEvent('message',{data}));
      },dt));
      source.close=()=>timers.forEach(clearTimeout);
      return source;
    }
  };
}

export async function pairRoom(send,ev) {
  const record=process.argv.find(v=>v.startsWith('--record-room='));
  const replay=process.argv.find(v=>v.startsWith('--repeat-room='));
  if (!record && !replay) return null;
  const path=(record||replay).split('=').slice(1).join('=');
  const tape=replay ? JSON.parse(await readFile(path,'utf8')) : null;
  await send('Page.addScriptToEvaluateOnNewDocument',{source:'('+install.toString()+')('+JSON.stringify(tape)+')'});
  return async ()=>{
    const events=tape||await ev('pairedRoom.events');
    const count=await ev('pairedRoom.count');
    const seed=JSON.parse(events[0][1]);
    if (seed.t!=='snapshot' || !seed.roster.length) throw Error('Missing real lobby snapshot');
    const encoded=JSON.stringify(events);
    if (record) await writeFile(path,encoded);
    return {seed:seed.roster.length,events:events.length,delivered:count,
      sha256:createHash('sha256').update(encoded).digest('hex')};
  };
}
