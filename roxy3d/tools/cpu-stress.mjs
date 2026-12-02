import { availableParallelism } from 'node:os';
import { isMainThread, Worker } from 'node:worker_threads';

// Half of the logical processors, busy for 95 ms out of each 100 ms.
// The parent owns all threads. Stopping this exact node process ends the load.
if (isMainThread) {
  const count = Math.max(1, Math.round(availableParallelism()/2));
  for (let i=0;i<count;i++) new Worker(new URL(import.meta.url));
  console.log(count + ' CPU workers at 95% duty');
} else {
  const gate = new Int32Array(new SharedArrayBuffer(4));
  for (;;) {
    const until = performance.now() + 95;
    while (performance.now() < until) { /* intentional busy period */ }
    Atomics.wait(gate, 0, 0, 5);
  }
}
