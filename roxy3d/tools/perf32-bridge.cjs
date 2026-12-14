const net = require('node:net');
const path = require('node:path');
const listen = net.Server.prototype.listen;
net.Server.prototype.listen = function(port, host, ...rest) {
  if (Number(port) !== 18783 || host !== '0.0.0.0') throw Error('Unexpected QA bind');
  return listen.call(this, port, '127.0.0.1', ...rest);
};
process.env.OBS_WS='ws://127.0.0.1:18787';
process.env.STANDBY_PORT='18782';
process.env.OBS_BRIDGE_PORT='18783';
process.env.APPDATA=path.resolve('roxy3d/perf32/config');
delete process.env.OBS_PASSWORD;
require('../../obs-bridge.js');
