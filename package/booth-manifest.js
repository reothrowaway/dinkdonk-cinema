'use strict';
// Writes booth.sha256 from roxy3d/three/booth. Run it after a new bake (encode.py, then compress.py).
const fs = require('node:fs'), path = require('node:path'), standby = path.resolve(__dirname, '..'), dir = 'roxy3d/three/booth/';
const files = fs.readdirSync(path.join(standby, dir)).filter(file => /^[a-z0-9]+(\.(glb|json|webp|ktx2)|-dim\.webp)$/.test(file) && file !== 'bc7.json').sort();
fs.writeFileSync(path.join(__dirname, 'booth.sha256'), files.map(file =>
  require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(standby, dir, file))).digest('hex') + '  ' + dir + file).join('\n') + '\n');
console.log(files.length + ' files; checked: ' + require('./art').boothArtFiles(standby).length);
