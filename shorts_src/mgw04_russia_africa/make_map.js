const T=require('topojson-client'),G=require('d3-geo'),fs=require('fs');
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json')),F=T.feature(w,w.objects.countries).features;
const RE=6371;const polys=f=>f.geometry?(f.geometry.type=='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates):[];
const proj=c=>G.geoAzimuthalEqualArea().rotate([-c[0],-c[1]]).scale(RE).translate([0,0]).clipAngle(75).precision(5);
function rings(geo,p,tol,minA){let out=[],cur=null;const s={point(x,y){cur&&cur.push([x,y])},lineStart(){cur=[]},lineEnd(){if(cur&&cur.length>3)out.push(cur);cur=null},polygonStart(){},polygonEnd(){},sphere(){}};
 G.geoStream(geo,p.stream(s));return out.map(r=>{const o=[r[0]];for(const q of r)if(Math.hypot(q[0]-o[o.length-1][0],q[1]-o[o.length-1][1])>tol)o.push(q);return o}).filter(r=>r.length>3&&Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)>minA).map(r=>r.map(q=>q.map(Math.round)))}
const out={base:{},piece:{}};
for(const [k,c] of Object.entries({eu:[14,48],us:[-92,38],af:[18,3]})){const p=proj(c);out.base[k]=[];
 F.forEach(f=>polys(f).forEach(pl=>{const g={type:'Polygon',coordinates:[pl[0]]};if(G.geoDistance(G.geoCentroid(g),c)*RE>7500)return;rings(g,p,14,900).forEach(r=>out.base[k].push([f.id||f.properties.name,r]))}))}
for(const [k,id,keep] of [['russia','643',c=>1],['greenland','304',c=>1],['india','356',c=>c[0]<90],['antarctica','010',c=>1]]){
 const f=F.find(f=>f.id==id),ps=polys(f).filter(p=>keep(G.geoCentroid({type:'Polygon',coordinates:p}))),m={type:'MultiPolygon',coordinates:ps.map(p=>[G.geoArea({type:'Polygon',coordinates:[p[0]]})>6.28?p[0].slice().reverse():p[0]])};
 const b=G.geoBounds(m);if(b[0][0]>b[1][0])b[1][0]+=360;const c=[(b[0][0]+b[1][0])/2,(b[0][1]+b[1][1])/2];if(k=='antarctica'){c[0]=0;c[1]=-90}out.piece[k]=rings(m,proj(c),7,250);
 const xs=out.piece[k].flat().map(q=>q[0]),ys=out.piece[k].flat().map(q=>q[1]);console.log(k,'km wide',Math.max(...xs)-Math.min(...xs),'tall',Math.max(...ys)-Math.min(...ys),'area Mkm2',(G.geoArea(m)*RE*RE/1e6).toFixed(2))}
const loc=(c,q)=>proj(c)(q).map(Math.round);console.log('eu N.Norway',loc([14,48],[25,71]),'Lisbon',loc([14,48],[-9,38.7]),'Kyiv',loc([14,48],[30.5,50.4]),'us Miami',loc([-92,38],[-80.2,25.8]),'Jax',loc([-92,38],[-81.6,30.3]),'Maine',loc([-92,38],[-67,45]),'Seattle',loc([-92,38],[-124.5,48]));
const big=r=>Math.abs(r.reduce((a,q,i)=>{const n=r[(i+1)%r.length];return a+q[0]*n[1]-n[0]*q[1]},0)/2)<4e7;for(const k in out.base)out.base[k]=out.base[k].filter(x=>big(x[1])); // inside-out rings
{const r=polys(F.find(f=>f.id=='010')).flat().filter(r=>Math.min(...r.map(q=>q[1]))>-89.5).sort((a,b)=>b.length-a.length)[0]; // the mainland, projected by hand around the pole (d3 clips it inside-out)
const o=[];for(const [lo,la] of r){const R=2*RE*Math.sin((90+la)*Math.PI/360),q=[Math.round(R*Math.sin(lo*Math.PI/180)),Math.round(-R*Math.cos(lo*Math.PI/180))];if(!o.length||Math.hypot(q[0]-o[o.length-1][0],q[1]-o[o.length-1][1])>12)o.push(q)}out.piece.antarctica=[o]}
fs.writeFileSync('/home/user/rigers/shorts_src/mgw04_russia_africa/map.json',JSON.stringify(out));

for(const [k,q] of [['Oslo',[10.7,59.9]],['Trondheim',[10.4,63.4]],['Sicily',[14,37]],['Tunis',[10,36.8]],['London',[0,51.5]],['Kyiv',[30.5,50.4]]])console.log(k,loc([14,48],q));
