const T=require('topojson-client'),G=require('d3-geo'),fs=require('fs');
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json')),F=T.feature(w,w.objects.countries).features;
const RE=6371;const polys=f=>f.geometry?(f.geometry.type=='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates):[];
const proj=c=>G.geoAzimuthalEqualArea().rotate([-c[0],-c[1]]).scale(RE).translate([0,0]).clipAngle(75).precision(5);
function rings(geo,p,tol,minA){let out=[],cur=null;const s={point(x,y){cur&&cur.push([x,y])},lineStart(){cur=[]},lineEnd(){if(cur&&cur.length>3)out.push(cur);cur=null},polygonStart(){},polygonEnd(){},sphere(){}};
 G.geoStream(geo,p.stream(s));return out.map(r=>{const o=[r[0]];for(const q of r)if(Math.hypot(q[0]-o[o.length-1][0],q[1]-o[o.length-1][1])>tol)o.push(q);return o}).filter(r=>r.length>3&&Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)>minA).map(r=>r.map(q=>q.map(Math.round)))}
const out={base:{},piece:{}};
for(const [k,c] of Object.entries({eu:[14,48],us:[-92,38]})){const p=proj(c);out.base[k]=[];
 F.forEach(f=>polys(f).forEach(pl=>{const g={type:'Polygon',coordinates:[pl[0]]};if(G.geoDistance(G.geoCentroid(g),c)*RE>7500)return;rings(g,p,14,900).forEach(r=>out.base[k].push([f.id||f.properties.name,r]))}))}
for(const [k,id,keep] of [['alaska','840',c=>c[1]>50],['brazil','076',c=>c[0]>-60],['madagascar','450',c=>1],['kazakhstan','398',c=>1]]){
 const f=F.find(f=>f.id==id),ps=polys(f).filter(p=>keep(G.geoCentroid({type:'Polygon',coordinates:p}))),m={type:'MultiPolygon',coordinates:ps.map(p=>[p[0]])};
 const b=G.geoBounds(m);if(b[0][0]>b[1][0])b[1][0]+=360;const c=[(b[0][0]+b[1][0])/2,(b[0][1]+b[1][1])/2];out.piece[k]=rings(m,proj(c),7,250);
 const xs=out.piece[k].flat().map(q=>q[0]),ys=out.piece[k].flat().map(q=>q[1]);console.log(k,'km wide',Math.max(...xs)-Math.min(...xs),'tall',Math.max(...ys)-Math.min(...ys),'area Mkm2',(G.geoArea(m)*RE*RE/1e6).toFixed(2))}
const loc=(c,q)=>proj(c)(q).map(Math.round);console.log('eu N.Norway',loc([14,48],[25,71]),'Lisbon',loc([14,48],[-9,38.7]),'Kyiv',loc([14,48],[30.5,50.4]),'us Miami',loc([-92,38],[-80.2,25.8]),'Jax',loc([-92,38],[-81.6,30.3]),'Maine',loc([-92,38],[-67,45]),'Seattle',loc([-92,38],[-124.5,48]));
const big=r=>Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)<4e7;for(const k in out.base)out.base[k]=out.base[k].filter(x=>big(x[1])); // inside-out rings
fs.writeFileSync('/home/user/rigers/shorts_src/mgw03_bigger_than/map.json',JSON.stringify(out));

for(const [k,c,q] of [['Scot','eu',[-4,58.6]],['Bordeaux','eu',[-.6,44.8]],['Paris','eu',[2.35,48.85]],['Kursk','eu',[36,51.7]],['Miami','us',[-80.2,25.8]],['SanDiego','us',[-117,32.7]]])console.log(k,loc({us:[-92,38],eu:[14,48]}[c],q));
