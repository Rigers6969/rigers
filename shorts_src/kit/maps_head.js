const T=require('topojson-client'),G=require('d3-geo'),fs=require('fs');
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json')),F=T.feature(w,w.objects.countries).features;
const RE=6371;const polys=f=>f.geometry?(f.geometry.type=='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates):[];
const proj=c=>G.geoAzimuthalEqualArea().rotate([-c[0],-c[1]]).scale(RE).translate([0,0]).clipAngle(100).precision(5);
function rings(geo,p,tol,minA){let out=[],cur=null;const s={point(x,y){cur&&cur.push([x,y])},lineStart(){cur=[]},lineEnd(){if(cur&&cur.length>3)out.push(cur);cur=null},polygonStart(){},polygonEnd(){},sphere(){}};
 G.geoStream(geo,p.stream(s));return out.map(r=>{const o=[r[0]];for(const q of r)if(Math.hypot(q[0]-o[o.length-1][0],q[1]-o[o.length-1][1])>tol)o.push(q);return o}).filter(r=>r.length>3&&Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)>minA).map(r=>r.map(q=>q.map(Math.round)))}

const half=(r,lo)=>{const o=[];for(let i=0;i<r.length;i++){const a=r[i],b=r[(i+1)%r.length],A=a[0]>=lo,B=b[0]>=lo;if(A)o.push(a);if(A!=B){const u=(lo-a[0])/(b[0]-a[0]);o.push([lo,a[1]+u*(b[1]-a[1])])}}if(o.length)o.push(o[0]);return o};
const fix=r=>G.geoArea({type:'Polygon',coordinates:[r]})>6.28?r.slice().reverse():r;
const get=(ids,c,tol=9,minA=400,keep=()=>1,clip)=>{const p=proj(c);let o=[];for(const id of ids){const f=typeof id=='object'?id:F.find(f=>f.id==id);if(!f){console.log('missing',id);continue}for(const pl of polys(f)){let r=pl[0];if(clip&&f.id=='643'){r=half(r.map(q=>[q[0]<-100?q[0]+360:q[0],q[1]]),60);if(r.length<4)continue}r=fix(r);if(!keep(G.geoCentroid({type:'Polygon',coordinates:[r]})))continue;o.push(...rings({type:'Polygon',coordinates:[r]},p,tol,minA))}}
 const xs=o.flat().map(q=>q[0]),ys=o.flat().map(q=>q[1]);const mx=Math.round((Math.max(...xs)+Math.min(...xs))/2),my=Math.round((Math.max(...ys)+Math.min(...ys))/2);console.log(String(ids[0].id||ids[0]),ids.length,'wide',Math.max(...xs)-Math.min(...xs),'tall',Math.max(...ys)-Math.min(...ys));return o.map(r=>r.map(q=>[q[0]-mx,q[1]-my]))};
const W=(d,o)=>fs.writeFileSync((process.env.SHORTS||'.')+'/'+d+'/map.json',JSON.stringify(o));
// Run in a folder with: npm i world-atlas us-atlas topojson-client d3-geo ; SHORTS=/path/shorts_src node <this file + your lines>
const us=JSON.parse(fs.readFileSync('node_modules/us-atlas/states-10m.json')),SF=T.feature(us,us.objects.states).features,st=n=>SF.find(f=>f.properties.name==n);
const byName=n=>F.find(f=>f.properties.name==n);
const base=(c,maxd,tol=12,minA=500)=>{const p=proj(c),o=[];F.forEach(f=>polys(f).forEach(pl=>{const g={type:'Polygon',coordinates:[pl[0]]};if(G.geoDistance(G.geoCentroid(g),c)*RE>maxd)return;rings(g,p,tol,minA).forEach(r=>{if(Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)<4e7)o.push(['',r])})}));return o};
const loc=(c,q)=>proj(c)(q).map(Math.round),area=f=>Math.round(G.geoArea(f)*RE*RE/1e3)+'k km2';
const anti=q=>[q[0]>0?q[0]-180:q[0]+180,-q[1]];
