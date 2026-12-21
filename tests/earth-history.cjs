// node tests/earth-history.cjs — exercise the real controller against a small globe/DOM double.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const read = p => fs.readFileSync(__dirname + '/../public/' + p, 'utf8');
const data = JSON.parse(read('data/earth-history.json'));
const {events} = data;
assert.equal(new Set(events.map(e => e.id)).size, events.length);
let last = Infinity;
for (const e of events) {
  assert(e.older >= e.younger && e.younger > 0 && e.older + e.younger <= last);
  last = e.older + e.younger;
  assert(e.source_name && new URL(e.source_url).protocol === 'https:' && e.accessed);
  assert(!e.view || Math.abs(e.view[0]) <= 90 && Math.abs(e.view[1]) <= 180);
  assert(e.story && e.place && e.title && e.confidence);
}
const nodes = {};
for (const [, id] of read('index.html').matchAll(/id="(earth[^"]*)"/g)) {
  nodes[id] = {hidden:true, focus(){}, add(){}, setAttribute(){}};
}
let tick, year, polygons, labels, url, camera = {lat:10,lng:30,altitude:2};
const g = {
  pointOfView(v){ if (v) camera = v; return camera; },
  polygonsData(v){ polygons = v; return g; },
  htmlElementsData(v){ labels = v; return g; },
};
const noop = () => {};
const context = {
  g, idx:[{}], siteYear:-123000, window:{earthGlobeReady:true}, URLSearchParams,
  document:{getElementById:id => nodes[id], addEventListener:noop,
    body:{classList:{add:noop,remove:noop}}},
  location:{search:'',href:'/'}, history:{replaceState(a,b,v){url=v;}},
  fetch:async () => ({ok:true,json:async()=>data}), Option:class {},
  matchMedia:()=>({matches:false}), setInterval:f=>tick=f, clearInterval:()=>tick=null,
  stopPlay:noop, clearTimeout:noop, urlT:null, closePicker:noop, closeCard:noop,
  intro:noop, jump:y=>year=y
};
const button = id => nodes['earth-'+id];
vm.runInNewContext(read('earth-history.js'),context);
(async () => {
  await button('open').onclick();
  assert.equal(url,'?earth=a-lake-in-the-nefud');
  assert(!polygons.length && !labels.length);
  button('prev').onclick();
  button('ice').onclick();
  assert.equal(url,'?earth=a-lake-in-the-nefud');
  events.forEach((e,i) => {
    button('range').value = i;
    button('range').oninput();
    assert.equal(button('source').href,e.source_url);
    assert.equal(button('title').textContent,e.title);
    assert.equal(camera.lat,e.view?.[0] ?? 15);
    if (e.age_type === 'minimum') assert.match(button('age').textContent,/At least/);
  });
  button('play').onclick();
  assert.equal(url,'?earth='+events[0].id);
  for (let i=1; i<events.length; i++) tick();
  assert.equal(tick,null);
  button('back').onclick();
  assert.equal(year,-123000);
  assert.equal(camera.lat,10);
  await button('open').onclick();
  button('list').selectedIndex=events.length-1;
  button('list').onchange();
  assert.equal(button('continue').hidden,false);
  button('continue').onclick();
  assert.equal(year,-10000);
  console.log(events.length+' Earth history stops OK');
})().catch(err=>{console.error(err);process.exitCode=1});
