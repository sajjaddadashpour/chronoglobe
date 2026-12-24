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
let points, offset=[0,0], rect={width:385,right:420,top:240};
const nodes = {};
for (const [, id] of read('index.html').matchAll(/id="(earth[^"]*)"/g)) {
  nodes[id] = {hidden:true, focus(){}, options:[], add(o){this.options.push(o);},
    replaceChildren(){this.options=[];}, style:{setProperty(){}}, setAttribute(){},
    getBoundingClientRect:()=>rect};
}
let tick, year, polygons, labels, url, camera = {lat:10,lng:30,altitude:2};
const g = {
  pointsTransitionDuration(){return g;},pointAltitude(){return g;},pointRadius(){return g;},
  pointColor(fn){assert.match(fn(),/^#[0-9a-f]{6}$/); return g;},
  pointsData(v){ points=v; return g; },
  globeOffset(v){if(!v)return offset;offset=v;return g;},
  pointOfView(v){ if (v) camera = v; return camera; },
  polygonsData(v){ polygons = v; return g; },
  htmlElementsData(v){ labels = v; return g; },
};
const noop = () => {};
const context = {
  g, idx:[{}], siteYear:-123000, window:{earthGlobeReady:true,innerWidth:1200,innerHeight:800,addEventListener:noop}, URLSearchParams,
  document:{getElementById:id => nodes[id], addEventListener:noop,
    body:{classList:{add:noop,remove:noop}}},
  location:{search:'',href:'/'}, history:{replaceState(a,b,v){url=v;}},
  fetch:async () => ({ok:true,json:async()=>data}), Option:class {constructor(label,value){this.value=value;}},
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
  assert.equal(offset[0],210);
  assert.equal(button('topic').options.length,5);
  const visited = new Set();
  for (const {value} of button('topic').options.slice(1)) {
    button('topic').value=value;
    button('topic').onchange();
    const subset=events.filter(e=>e.topic===value);
    assert.equal(button('list').options.length,subset.length);
    assert.equal(button('range').max,subset.length-1);
    subset.forEach((e,i)=>{
      if(i) button('next').onclick();
      assert.equal(url,'?earth='+e.id+'&topic='+value);
      assert.equal(button('title').textContent,e.title);
      assert.equal(points.length,e.view?1:0);
      assert.equal(button('continue').hidden,e!==events.at(-1));
      visited.add(e.id);
    });
    assert(button('next').disabled);
  }
  assert.equal(visited.size,events.length);
  context.window.innerWidth=375;
  rect={width:360,top:340,right:367};
  button('topic').value='all';
  button('topic').onchange();
  assert.equal(button('title').textContent,events.filter(e=>e.topic==='culture').at(-1).title);
  assert.equal(offset[1],-230);
  button('prev').onclick();
  button('ice').onclick();
  assert.equal(url,'?earth=a-lake-in-the-nefud');
  events.forEach((e,i) => {
    button('range').value = i;
    button('range').oninput();
    assert.equal(button('source').href,e.source_url);
    assert.equal(button('watch').hidden,!e.plate);
    if (e.plate) assert.equal(button('watch').href,'stories/?s='+e.plate);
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
  assert.equal(points.length,0);
  assert.equal(offset[1],0);
  assert.equal(camera.lat,10);
  await button('open').onclick();
  button('list').selectedIndex=events.length-1;
  button('list').onchange();
  assert.equal(button('continue').hidden,false);
  button('continue').onclick();
  assert.equal(year,-10000);
  const life=events.find(e=>e.topic==='life');
  context.location.search='?earth='+life.id+'&topic=life';
  vm.runInNewContext(read('earth-history.js'),context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(button('topic').value,'life');
  assert.equal(button('title').textContent,life.title);
  button('ice').onclick();
  assert.equal(button('topic').value,'all');
  button('back').onclick();
  console.log(events.length+' Earth history stops OK');
})().catch(err=>{console.error(err);process.exitCode=1});
