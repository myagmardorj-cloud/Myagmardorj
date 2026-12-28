'use strict';
const el=id=>document.getElementById(id), data=window.NEXCORE_RESULTS;
const lags=[2,3,5,7,11,13,17,19,23,29,31,37];
const colors={prime:'#59e4cc',power:'#ffbf66',other:'#95b5ff'};
let mn=true;
try{mn=localStorage.lang!=='en'}catch{}
const tx=(m,e)=>mn?m:e, fmt=(x,k=3)=>Number(x).toFixed(k);
const names=k=>({prime:tx('Анхны','Prime'),power:tx('Анхны тооны зэрэг','Prime power'),other:tx('Бусад','Other')})[k];
el('omit').innerHTML=lags.map(k=>'<option>'+k+'</option>').join('');
const selected=()=>data[el('sample').value];
function stability(){
 const d=selected(), k=el('omit').selectedIndex;
 el('compare').textContent=tx('Бүтэн файл','Full file')+'  r = '+fmt(d.full_r,4)+'   →   '+tx('хассан','omitted')+' k = '+lags[k]+'   r = '+fmt(d.omit_r[k],4);
 el('stability').textContent=tx('Сонгосон түүвэр','Sample')+'  r = '+fmt(d.window_r,4)+'   ·   '+tx('10 хэсгийн хүрээ','10-block range')+'  '+fmt(Math.min(...d.block_r))+' … '+fmt(Math.max(...d.block_r));
 el('blocks').innerHTML=d.block_r.map((v,i)=>'<div><span>#'+(i+1)+'</span>'+fmt(v)+'<i style="background:'+(v<0?colors.power:colors.prime)+';width:'+Math.abs(v*100)+'%"></i></div>').join('');
}
function draw(){
 const d=selected(), group=el('range').value, s=d[group], err=el('mode').value==='err';
 const rows=d.rows.filter(r=>group==='base'?r.x<60:r.x>=60);
 const slider=el('x');slider.max=rows.at(-1).x;slider.min=rows[0].x;
 const cursor=+slider.value, point=rows.find(r=>r.x===cursor);
 el('source').textContent=tx('Мөр','Records')+' '+(d.start+1).toLocaleString('en-US')+' – '+(d.start+d.n).toLocaleString('en-US')+' / '+d.total.toLocaleString('en-US')+'   ·   γ ≈ '+fmt(d.low,2)+' … '+fmt(d.high,2);
 const metric=(a,b)=>'<div>'+a+'<strong>'+b+'</strong></div>';
 el('metrics').innerHTML=metric(tx('Эерэг · анхны','Positive · primes'),s.positive[0]+'/'+s.counts[0])+metric(tx('Эерэг · зэрэг','Positive · powers'),s.positive[1]+'/'+s.counts[1])+metric(tx('Эерэг · бусад','Positive · other'),s.positive[2]+'/'+s.counts[2])+metric('Cohen’s d',fmt(s.d,4));
 const val=r=>r.f-(err?r.expected:0), values=rows.map(val);
 const lo=Math.min(0,...values), hi=Math.max(0,...values,...rows.map(r=>err?0:r.expected));
 const y=v=>240-(v-lo)*213/(hi-lo), step=858/rows.length, x=i=>66+(i+.5)*step;
 let svg='';
 for(let i=0;i<=4;i++){
  const v=lo+(hi-lo)*i/4;
  svg+='<path stroke="#304560" d="M66 '+y(v)+'H928"/><text x="59" y="'+(y(v)+4)+'" text-anchor="end">'+fmt(v,hi>100?0:2)+'</text>';
 }
 svg+='<path stroke="#8095aa" d="M66 '+y(0)+'H928"/>';
 rows.forEach((r,i)=>{
  const cx=x(i),top=y(val(r)),z=y(0);
  if(r.x===cursor)svg+='<rect x="'+(cx-step/2)+'" y="15" width="'+step+'" height="235" fill="#ffffff1c"/>';
  svg+='<g data-pos="'+r.x+'" style="cursor:pointer"><rect x="'+(cx-step/2)+'" width="'+step+'" y="12" height="239" fill="transparent"/><rect x="'+(cx-4)+'" y="'+Math.min(top,z)+'" width="8" height="'+Math.max(1,Math.abs(top-z))+'" fill="'+colors[r.group]+'"/>';
  if(!err&&r.expected)svg+='<path stroke="white" stroke-width="2" d="M'+(cx-6)+' '+y(r.expected)+'h12"/>';
  if(i%5===0||i===rows.length-1)svg+='<text x="'+cx+'" y="266" text-anchor="middle">'+r.x+'</text>';
  svg+='</g>';
 });
 el('plot').innerHTML=svg;el('ref').hidden=err;
 el('read').textContent='x = '+cursor+' · '+names(point.group)+'   |   f = '+fmt(point.f,4)+'   ·   L = '+fmt(point.expected,4)+'   ·   f − L = '+fmt(point.f-point.expected,4);
 el('rows').innerHTML='<table><tr><th>x</th><th>'+tx('Бүлэг','Group')+'</th><th>f</th><th>L</th><th>f − L</th></tr>'+rows.map(r=>'<tr><td>'+r.x+'</td><td class="'+r.group+'">'+names(r.group)+'</td><td>'+fmt(r.f,5)+'</td><td>'+fmt(r.expected,5)+'</td><td>'+fmt(r.f-r.expected,5)+'</td></tr>').join('')+'</table>';
 stability();
}
function render(){
 document.documentElement.lang=mn?'mn':'en';el('lang').textContent=tx('EN','MN');
 document.querySelectorAll('[data-m]').forEach(e=>e.textContent=tx(e.dataset.m,e.dataset.e));draw();
}
el('lang').onclick=()=>{mn=!mn;try{localStorage.lang=mn?'mn':'en'}catch{}render()};
el('plot').onclick=e=>{const g=e.target.closest('g[data-pos]');if(g){el('x').value=g.dataset.pos;draw()}};
el('omit').onchange=stability;
el('range').onchange=()=>{draw();el('x').value=el('range').value==='base'?4:64;draw()};
el('sample').onchange=el('mode').onchange=el('x').oninput=draw;
render();
