'use strict';

const path = require('node:path');
const assert = require('node:assert/strict');
const {Engine} = require(path.resolve('resources/app/bridge.cjs'));
const engine = new Engine(path.resolve('resources'));

async function run(action, fields = {}) {
  const request = JSON.stringify({action, ...fields});
  const response = JSON.parse(await engine.run(request, () => {}));
  if (response.error) throw new Error(response.error);
  return response.result;
}

async function test() {
  console.log('Node', process.versions.node, 'Electron', process.versions.electron, process.platform);
  const list = await run('list');
  const keys = Object.keys(list.reports);
  assert.equal(keys.length, 1);
  const info = await run('open', {id:keys[0]});
  assert.equal(info.format, 'courrier1');
  assert(info.detail.signature && info.synthese.signature);
  for (const file of ['synthese.pdf', 'detail.pdf']) {
    assert(engine.canOpen(path.join(info.pdf, file)));
  }
  assert(!engine.canOpen(path.join(info.pdf, 'controle.json')));
  console.log('OK pont Electron, rapport et contrôle des accès PDF');
}

test().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
