// Shared by the three channel pages. Titles come from strangers: always pass them through E().
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const F=n=>Number(n).toLocaleString('en'),S=n=>n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e4?Math.round(n/1e3)+'K':F(n);
const age=h=>h<48?F(h)+' hours old':Math.round(h/24)+' days old',yt=i=>'https://www.youtube.com/shorts/'+encodeURIComponent(i);
const clean=t=>String(t).replace(/#\S+/g,'').replace(/\p{Extended_Pictographic}|\uFE0F/gu,'').replace(/\s+/g,' ').trim();
const chg=n=>n==null?'Change shows after tomorrow\u2019s check':(n>=0?'+':'')+F(n)+' since the last day';
const word={winner:'Winner',flop:'Flop',ok:'Normal',early:'Too new to judge'};
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const gains=c=>c.days.slice(1).map((d,i)=>({day:d[0],n:Math.max(0,d[1]-c.days[i][1])}));
const when=a=>new Date(a).toLocaleString('en-GB',{weekday:'long',day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'});
const load=f=>fetch('data.json').then(r=>r.json()).then(f).catch(e=>{console.error(e);$('find').textContent='The numbers did not load. Open the page again.'});
const old=d=>d+(d==1?' day old':' days old');
