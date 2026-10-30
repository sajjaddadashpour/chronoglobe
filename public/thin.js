// Mobile polygon thinning shared by the site and tools/qa/geom_check.cjs. A thinned ring is kept only if it has
// the same winding and roughly the same area as the original; otherwise the original ring is used (a flipped ring
// makes globe.gl paint the rest of the globe).
(function(root){
function sa(r){let a=0;for(let i=0,j=r.length-1;i<r.length;j=i++)a+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);return a/2}
function thin(r,k){if(r.length<=24)return r;const o=r.filter((_,i)=>i%k===0);if(o[o.length-1]!==r[r.length-1])o.push(r[r.length-1]);
  if(o.length<4)return r;const a0=sa(r),a1=sa(o);if(Math.abs(a0)<1e-3)return r;if(Math.sign(a0)!==Math.sign(a1)||Math.abs(a1)<0.6*Math.abs(a0)||Math.abs(a1)>1.4*Math.abs(a0))return r;return o}
function thinGeom(G,k){if(G.type==='Polygon')G.coordinates=G.coordinates.map(r=>thin(r,k));else if(G.type==='MultiPolygon')G.coordinates=G.coordinates.map(p=>p.map(r=>thin(r,k)));return G}
// zero-area slivers are numerically unstable on the sphere (can flip to 'everything but this'); drop them everywhere
function clean(G){const ok=r=>r.length>=4&&Math.abs(sa(r))>1e-6;const P=G.type==='Polygon'?[G.coordinates]:G.type==='MultiPolygon'?G.coordinates:null;if(!P)return G;
  const Q=P.filter(p=>ok(p[0])).map(p=>[p[0],...p.slice(1).filter(ok)]);G.type='MultiPolygon';G.coordinates=Q;return G}
const api={thin,thinGeom,clean};if(typeof module!=='undefined')module.exports=api;else root.CGThin=api})(this);
