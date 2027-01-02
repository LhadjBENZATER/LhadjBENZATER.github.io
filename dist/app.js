const $=id=>document.getElementById(id), el=(tag,parent,txt)=>{const e=document.createElement(tag);parent.append(e);if(txt!=null)e.textContent=txt;return e}
$('city').textContent=profile.location
document.querySelector('h1').append(profile.name.slice(0,profile.name.lastIndexOf(' ')),document.createElement('br'),profile.name.split(' ').pop())
$('role').textContent=profile.role
$('bio').textContent=profile.bio
$('scholar').href=profile.scholar
$('menu').onclick=()=>$('menu').setAttribute('aria-expanded',$('nav').classList.toggle('open'))
$('nav').onclick=()=>{$('nav').classList.remove('open');$('menu').setAttribute('aria-expanded',false)}
function active(){let a=[...$('nav').children],current=a.filter(x=>x.hash && document.getElementById(x.hash.slice(1))?.getBoundingClientRect().top<150).pop()
if(innerHeight+scrollY>=document.body.scrollHeight-3)current=a.at(-1)
a.forEach(x=>x.classList.toggle('active',x===current))}
onscroll=active;active()
const icons=['M2 21h5l3-9 4 20 5-28 5 33 5-24 3 8h7','M21 20L36 5M36 12a17 17 0 1 1-7-7M31 17a11 11 0 1 1-8-8M24 20a3 3 0 1 1-6 0 3 3 0 1 1 6 0','', 'M11 11h20v20H11zM16 16h10v10H16zM15 5v6m6-6v6m6-6v6M15 31v6m6-6v6m6-6v6M5 15h6m-6 6h6m-6 6h6m20-12h6m-6 6h6m-6 6h6','M5 12l24-8v26L5 38zM13 9v26m8-28v26M5 21l24-8M5 30l24-8M33 12q6 5 0 10m3-14q10 9 0 18','M21 16v21m-8 0h16M16 10q-7 6 0 12m10-12q7 6 0 12M11 5q-12 11 0 22M31 5q12 11 0 22M18 16a3 3 0 1 0 6 0 3 3 0 1 0-6 0M14 37l7-13 7 13']
profile.interests.forEach(([title,desc],i)=>{
let a=el('article',$('areas'))
a.innerHTML='<svg aria-hidden="true" viewBox="0 0 42 42"><path d="'+icons[i]+'"/>'+(i===2?Array.from({length:16},(_,k)=>'<circle cx="'+(6+k%4*10)+'" cy="'+(6+Math.floor(k/4)*10)+'" r="2.6" fill="'+([5,7,10,13].includes(k)?'none':'currentColor')+'"/>').join(''):'')+'</svg>'
let box=el('div',a);el('h3',box,title);el('p',box,desc)})
for(let [entries,id,tag,head] of [[profile.projects,'work','details','summary'],[profile.activities,'service','article','h3']])for(let [name,body] of entries){let row=el(tag,$(id));el(head,row,name);el('p',row,body)}
$('work').firstChild.open=true
$('impact').textContent='Google Scholar   ·   '+scholarStats.citations+' citations   ·   h-index '+scholarStats.h_index+'   ·   i10-index '+scholarStats.i10_index
$('snapshot').textContent='Profile totals as of '+scholarStats.date+' ('+scholarStats.via+')'
for (const kind of new Set(papers.map(p=>p.type))) {
 if(!Array.from($('kind').options).some(o=>o.value===kind))el('option',$('kind'),kind)
}
let limit=5
function show(){
let q=$('query').value.toLowerCase().trim(),type=$('kind').value,order=$('sort').selectedIndex
let list=papers.filter(p=>(!type||p.type===type)&&[p.title,p.authors,p.venue,p.year,p.doi].join(' ').toLowerCase().includes(q))
let priority=p=>p.title.startsWith('Multivector')?3:p.citations!=null?2:p.title.startsWith('Improved Signal Quality')?1:0
list.sort((a,b)=>[(b.citations??-1)-(a.citations??-1),0,0,priority(b)-priority(a),(b.crossref??-1)-(a.crossref??-1)][order]||(order===2?a.year-b.year:b.year-a.year))
$('subtotal').textContent=list.filter(p=>p.citations!=null).length+' of '+list.length+' matching records have Scholar counts.'
$('results').replaceChildren()
$('status').textContent=list.length?'Showing '+Math.min(limit,list.length)+' of '+list.length+' publications':'No matches. Try a different title or publication type.'
for(let p of list.slice(0,limit)){
let row=el('article',$('results'));el('small',row,p.year+'   ·   '+p.type)
el('h3',row,p.title);el('p',row,p.authors);el('p',row,p.venue)
let doi='https://doi.org/'+p.doi
if(p.doi)el('a',row,'DOI '+p.doi).href=doi
if(p.citations!=null){let line=el('span',row,p.citations+' citation'+(p.citations===1?'':'s')+' · ');line.className='count';let link=el('a',line,p.source);if(/^https:\/\//.test(p.url||''))link.href=p.url;else if(p.doi)link.href=doi;line.append(' · Snapshot '+p.checked)}
if(p.crossref!=null){let line=el('span',row,p.crossref+' citation'+(p.crossref===1?'':'s')+' · ');line.className='count';el('a',line,'Crossref').href='https://api.crossref.org/works/'+encodeURIComponent(p.doi);line.append(' · Snapshot '+p.crossrefDate)}
}
$('more').hidden=limit>=list.length}
for(let id of ['kind','query','sort'])$(id).oninput=()=>{limit=5;show()}
$('more').onclick=()=>{limit+=10;show()};show()
function draw(){
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(2,devicePixelRatio)
canvas.width=w*d;canvas.height=h*d;ctx.scale(d,d)
const mobile=w<=700,span=mobile?w*1.2:w*.65,center=mobile?w*.51:w*.77
let seed=53,rand=()=>((seed=seed*16807%2147483647)/2147483647)
for(let k=0;k<640;k++){ctx.fillStyle='rgba(116,228,235,'+rand()*.5+')';ctx.fillRect(w*rand(),h*rand(),1.35,1.35)}
function point(u,v){
let r=Math.hypot((u-.53)*11,(v-.47)*8),z=.44*Math.exp(-r*r*.78)+.155*Math.cos(r*3.3-.6)*Math.exp(-r*.27)+.085*Math.sin(12*u+5*v)*Math.cos(6*v)+.12*Math.exp(-((u-.8)**2+(v-.29)**2)*64)
return [center+span*(u-.5+(v-.5)*.32),h*(.64+(v-.5)*.52-.16*(u-.5)-z*.87)]}
for(let j=0;j<=86;j++){
let v=j/86,pts=Array.from({length:201},(_,i)=>point(i/200,v))
ctx.beginPath();pts.forEach(([x,y])=>ctx.lineTo(x,y));ctx.strokeStyle='rgba('+(j<52?'76,240,215':'65,184,242')+','+(.42+.37*Math.sin(v*3.14))+')';ctx.lineWidth=.85;ctx.stroke()
ctx.lineTo(w*2,h*2);ctx.lineTo(-w,h*2);ctx.fillStyle='rgba(4,28,54,.10)';ctx.fill()
for(let i=0;i<=200;i+=2){let [x,y]=pts[i];ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(...point(i/200,v+1/86));ctx.strokeStyle='#48dae955';ctx.stroke();ctx.fillStyle='#a2fff6';let size=rand()>.95?2.2:1;ctx.fillRect(x,y,size,size)}
}}
onresize=draw;draw()
