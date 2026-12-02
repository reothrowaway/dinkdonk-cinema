// The same timings and commands as stut60 and the A14 comparison.
export function scenario(room) {
  const wide = {cmd:'wide'}, random = {cmd:'random'}, zoom = {cmd:'zoom', value:2.6};
  const up = {cmd:'phase', value:'seating'}, down = {cmd:'phase', value:'dim'};
  const steps = [['settled wide', [], 20]];
  for (let i=1; i <= (room === 'lobby' ? 4 : 3); i++) {
    steps.push(['zoom 2.6 follow #' + i, [zoom, random], 5], ['back to wide #' + i, [wide], 4]);
  }
  if (room === 'lobby') return steps.concat([
    ['follow next arrival', [{cmd:'next'}], 10], ['wide', [wide], 5], ['settled wide 2', [], 15]
  ]);
  return steps.concat([
    ['lights down', [down], 8], ['settled dark', [], 8], ['zoom follow (dark)', [zoom,random], 5],
    ['wide (dark)', [wide], 4], ['lights up + zoom follow', [up,random], 8], ['wide', [wide], 4],
    ['lights down + wide', [down], 8], ['lights up', [up], 8], ['settled wide 2', [], 10]
  ]);
}
