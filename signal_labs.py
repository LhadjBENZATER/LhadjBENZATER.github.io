"""Two self-contained teaching experiments for the Telecommunications Lab."""
from math import sin,cos,pi,log10
from html import escape
from research_centers import BASE,LOGO,CSS

STYLE=r"""
.experiment{display:grid;grid-template-columns:minmax(260px,30%) minmax(0,1fr);gap:20px;align-items:start}
aside,section.panel{padding:clamp(14px,2vw,25px);min-width:0}aside h2{margin-bottom:18px}
label{display:block;font-size:.92rem;font-weight:615;margin-bottom:15px}
output{float:right;color:var(--teal);font-weight:700}select,input{display:block;width:100%;margin:6px 0 0}input[type=range]{cursor:pointer}
#seed,#manual{border:1px solid #b8cbd4;border-radius:6px;padding:7px;min-width:0}
#manual{font-size:.9rem;margin-top:12px}.numbers{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin-bottom:16px}
.numbers div{background:#eaf4f3;border-radius:9px;padding:12px;font-size:.85rem;color:#255563}.numbers strong{display:block;color:var(--ink);font-size:clamp(1rem,2.3vw,1.62rem);letter-spacing:-.02em}
#plot svg,.map svg{display:block;width:100%;height:auto}#plot{margin-top:8px}.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:.85rem;margin:9px 0 3px;color:var(--dim)}.legend span:before{display:inline-block;width:18px;height:3px;margin-right:7px;content:'';vertical-align:middle;background:#00726c}.legend span+span:before{background:#bf550f}
#feedback{font-size:.96rem;line-height:1.5;margin:10px 0 19px}.guide{margin:19px auto 0}.guide p{margin-top:12px;max-width:90ch}
#mask{display:grid;grid-template-columns:repeat(8,1fr);gap:4px;max-width:330px;margin:10px 0}
#mask button{padding:0;min-height:0;min-width:0;border-radius:4px;aspect-ratio:1;background:#eaf0f2;border-color:#bbcfd7}
#mask button[aria-pressed=true]{background:#006c65;border-color:#004f4a}
#mask button:hover{box-shadow:0 0 0 2px #ce702f}.actions{margin-top:9px;gap:8px}
#note{color:#075f60;margin-top:6px;font-size:.87rem;overflow-wrap:anywhere}
.numbers div,.panel p{overflow-wrap:anywhere}
@media(max-width:830px){.experiment{grid-template-columns:minmax(0,1fr)}#mask{width:100%;margin:10px auto}.adjust{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:15px}.intro{padding:24px 0 16px}.numbers div{font-size:.77rem;padding:8px}.experiment{gap:12px}.experiment .panel{padding:14px}label{font-size:.85rem}output{float:none;display:block}.guide{margin-top:12px}}
@media(max-width:380px){.numbers{gap:4px}.numbers div{padding:7px}.numbers strong{font-size:.93rem}}
"""
COMMON=r"""
const get=k=>document.getElementById(k),q=new URLSearchParams(location.search);
const all=[...document.querySelectorAll('.adjust input,.adjust select')];
for(const a of all){
 const raw=q.get(a.id);if(raw===null)continue;
 if(a.tagName==='SELECT'){if([...a.options].some(o=>o.value===raw))a.value=raw}
 else if(/^-?\d+(\.\d+)?$/.test(raw)&&Number.isFinite(+raw)&&+raw>=+a.min&&+raw<=+a.max){a.value=raw;if(!a.validity.valid)a.value=a.defaultValue}
}
let csv='',url='';
const num=id=>+get(id).value, log=p=>10*Math.log10(Math.max(p,1e-12)), clamp=(x,m,M)=>Math.max(m,Math.min(M,x));
const pct=x=>x>0&&x<.0001?(100*x).toExponential(2)+'%':(100*x).toFixed(3)+'%';
function plot(series,xlo,xhi,lo,hi,nt,unit,marked='',extras=''){
 const w=Math.min(760,Math.max(310,get('plot').clientWidth||660)),h=w<440?270:320;
 const left=42,right=w-17,top=15,bottom=h-49;
 const x=i=>left+(right-left)*(i-xlo)/(xhi-xlo),y=z=>bottom-(bottom-top)*(clamp(z,lo,hi)-lo)/(hi-lo);
 let g='<svg role="img" aria-label="'+get('chartTitle').innerText+'" viewBox="0 0 '+w+' '+h+'"><g font-family="system-ui" font-size="12" fill="#425e72">';
 if(marked!=='')g+='<rect x="'+x(marked[0])+'" y="'+top+'" width="'+(x(marked[1])-x(marked[0]))+'" height="'+(bottom-top)+'" fill="#e3f4f2"/>';
 for(let j=0;j<=5;j++){
  const z=lo+j*(hi-lo)/5;
  g+='<path d="M'+left+' '+y(z)+'H'+right+'" stroke="#dbe4e9"/><text text-anchor="end" x="35" y="'+(y(z)+4)+'">'+Math.round(z)+'</text>';
 }
 for(let j=0;j<=nt;j++){
  const z=xlo+(xhi-xlo)*j/nt;
  g+='<text text-anchor="middle" x="'+x(z)+'" y="'+(bottom+18)+'">'+Math.round(z)+'</text>';
 }
 g+='<text text-anchor="middle" x="'+((left+right)/2)+'" y="'+(h-5)+'">'+unit+'</text>';
 for(const [points,color,dash] of series){
  const d=points.map(([a,b],i)=>(i?'L':'M')+x(a).toFixed(2)+' '+y(b).toFixed(2)).join('');
  g+='<path d="'+d+'" fill="none" stroke="'+color+'" stroke-width="2" '+(dash?'stroke-dasharray="6 4"':'')+'/>';
 }
 get('plot').innerHTML=g+(extras?extras(x,y):'')+'</g></svg>';
}
function update(){
 const query=new URLSearchParams();
 for(const a of all){
   if(!a.validity.valid||a.value===''){get('note').textContent='Choose a valid value in the indicated range.';return}
   query.set(a.id,a.value);const o=get(a.id+'V');if(o)o.textContent=a.value+(a.dataset.unit||'');
 }
 draw(query);url=canonical+'?'+query.toString();
 get('manual').hidden=true;get('note').textContent='';
 if(location.protocol==='https:'&&location.search!==('?'+query.toString()))history.replaceState(null,'',url);
}
for(const a of all)a.oninput=update;
get('reset').onclick=()=>{for(const a of all){if(a.tagName==='SELECT')a.selectedIndex=0;else a.value=a.defaultValue}defaults();update()};
get('share').onclick=async()=>{
 if(!all.every(a=>a.reportValidity()))return;
 try{await navigator.clipboard.writeText(url);get('note').textContent='Experiment link copied.'}
 catch{const t=get('manual');t.value=url;t.hidden=false;t.select();get('note').textContent='Select and copy the link above.'}
};
get('download').onclick=()=>{
 if(!all.every(a=>a.reportValidity()))return;
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download=file+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
};
window.addEventListener('resize',()=>requestAnimationFrame(update));
update();
"""
CFAR_JS=r"""
function defaults(){}
function draw(params){
 const n=num('refs'),guard=num('guard'),pfa=num('pfa'),snr=num('snr'),step=num('step'),probe=num('probe');
 const alpha=2*n*Math.expm1(-Math.log(pfa)/(2*n));
 let seed=num('seed');
 const rand=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return (seed+.5)/4294967296};
 const scale=i=>i<64?1:10**(step/10);
 const observed=Array.from({length:129},(_,i)=>-Math.log(rand())*scale(i)*(i===probe?1+10**(snr/10):1));
 const signal=observed.map((v,i)=>[i,log(v)]),threshold=[],hits=[];
 let p0,p1,det,level;
 let rows=['cell,power_linear,threshold_linear,above_threshold,signal_cell,pfa_local,pd_if_signal,training_per_side,guards_per_side,snr_db,step_db,nominal_pfa,seed'];
 for(let i=0;i<=128;i++){
   let cutoff='',hit='',a='',b='';
   if(i>=n+guard&&i<=128-n-guard){
     let total=0;a=1;b=1;
     for(let j=guard+1;j<=guard+n;j++)for(const k of [i-j,i+j]){
       total+=observed[k];const ratio=alpha*scale(k)/(2*n*scale(i));
       a/=1+ratio;b/=1+ratio/(1+10**(snr/10));
     }
     cutoff=total*alpha/(2*n);hit=+(observed[i]>cutoff);
     threshold.push([i,log(cutoff)]);if(hit)hits.push([i,log(observed[i])]);
     if(i===probe){p0=a;p1=b;det=hit;level=cutoff}
   }
   rows.push([i,observed[i],cutoff,hit,+(i===probe),a,b,n,guard,snr,step,pfa,params.get('seed')].join(','));
 }
 csv=rows.join('\r\n')+'\r\n';
 get('n0').textContent=pct(p0);get('n1').textContent=pct(p1);get('n2').textContent=alpha.toFixed(2);
 const high=Math.max(20,Math.ceil(Math.max(...signal.concat(threshold).map(t=>t[1]))/5)*5);
 plot([[signal,'#00726c'],[threshold,'#bf550f']],0,128,-30,high,4,'Cell index',[probe-guard-.5,probe+guard+.5],(x,y)=>{
   let s='<path d="M'+x(probe)+' 15V'+y(-30)+'" stroke="#24435a" stroke-dasharray="3 3"/>';
   for(const [i,z] of hits)s+='<circle cx="'+x(i)+'" cy="'+y(z)+'" r="3.6" fill="#a34812"/>';
   return s;
 });
 get('feedback').textContent='Cell '+probe+' '+(det?'crossed':'stayed below')+' the threshold. Its power was '+log(observed[probe]).toFixed(1)+' dB and the threshold was '+log(level).toFixed(1)+' dB. '+(hits.length-det)+' other cells crossed the threshold. The shaded band excludes the test cell and its guards from the noise estimate.';
}
get('again').onclick=()=>{get('seed').value=num('seed')%99999+1;update()};
"""
ARRAY_JS=r"""
const full='1'.repeat(64),edge=Array.from({length:64},(_,i)=>i<8||i>=56||i%8===0||i%8===7||[10,13,27,36,50,53].includes(i)?'1':'0').join('');
let mask=/^[01]{64}$/.test(q.get('mask'))&&q.get('mask').includes('1')?q.get('mask'):edge;
const nodes=Array.from({length:64},(_,i)=>{
 let a=document.createElement('button');a.type='button';a.setAttribute('aria-label','Row '+(1+(i>>3))+', column '+(1+i%8));get('mask').append(a);
 a.onclick=()=>{if(mask[i]==='1'&&mask.indexOf('1')===mask.lastIndexOf('1')){get('note').textContent='Keep at least one element active.';return}
 mask=mask.slice(0,i)+(mask[i]==='1'?'0':'1')+mask.slice(i+1);update()};return a;
});
function defaults(){mask=edge}
for(const [id,m] of [['edge',edge],['full',full],['checker','1010101001010101'.repeat(4)]])get(id).onclick=()=>{mask=m;update()};
function draw(params){
 params.set('mask',mask);
 const rad=Math.PI/180,spacing=num('space'),theta=num('scan'),phi=num('cut')*rad,pts=[],allPts=[];
 nodes.forEach((n,i)=>{
  n.setAttribute('aria-pressed',String(mask[i]==='1'));
  const a=2*Math.PI*spacing*((i%8)*Math.cos(phi)+(i>>3)*Math.sin(phi));
  allPts.push(a);if(mask[i]==='1')pts.push(a);
 });
 function level(p,t){
  const u=Math.sin(t*rad)-Math.sin(theta*rad);let a=0,b=0;
  for(const v of p){a+=Math.cos(u*v);b+=Math.sin(u*v)}
  return log((a*a+b*b)/(p.length*p.length));
 }
 const values=[],fullData=[];
 let lines=['angle_deg,selected_db,full_db,active_elements,spacing_wavelengths,steer_deg,cut_deg,active_indices_zero_based'];
 const active=[...mask].flatMap((x,i)=>x==='1'?[i]:[]).join(' ');
 for(let i=-360;i<=360;i++){
  const t=i/4,z=level(pts,t),f=level(allPts,t);values.push([t,z]);fullData.push([t,f]);
  lines.push([t,z,f,pts.length,spacing,theta,num('cut'),active].join(','));
 }
 csv=lines.join('\r\n')+'\r\n';
 function width(data){
  const k=360+theta*4;let a=k,b=k;
  while(a>0&&data[a][1]>-3)a--;
  while(b<720&&data[b][1]>-3)b++;
  if(data[a][1]>-3||data[b][1]>-3)return null;
  const cross=(i,j)=>data[i][0]+(-3-data[i][1])*(data[j][0]-data[i][0])/(data[j][1]-data[i][1]);
  return cross(b,b-1)-cross(a,a+1);
 }
 const fmt=n=>n===null?'Open':n.toFixed(2)+'°';
 get('n0').textContent=pts.length+' / 64';get('n1').textContent=fmt(width(values));get('n2').textContent=fmt(width(fullData));
 plot([[fullData,'#bf550f',true],[values,'#00726c']],-90,90,-40,0,6,'Angle from broadside (°)','',(x,y)=>'<path stroke="#617689" stroke-dasharray="3 4" d="M'+x(-90)+' '+y(-3)+'H'+x(90)+'M'+x(theta)+' '+y(0)+'V'+y(-40)+'"/>');
 get('feedback').textContent='The selected array uses '+(pts.length*100/64).toFixed(1)+'% of the grid. Both patterns are normalized to 0 dB at '+theta+'°. The dashed guides mark the steering angle and −3 dB level.'+(width(values)===null?' An open width means a crossing falls outside the visible cut.':'');
}
"""


def slider(label,key,low,high,value,step=1,unit=''):
    return f'<label>{label} <output id="{key}V" for="{key}">{value}{unit}</output><input type="range" id="{key}" min="{low}" max="{high}" value="{value}" step="{step}" data-unit="{unit}" aria-label="{label}"></label>'

def page(name,title,info,controls,extra,metrics,chart,legend,guide,js):
    canonical=BASE+name+'.html'
    kpis=''.join(f'<div><strong id="n{i}">…</strong>{s}</div>' for i,s in enumerate(metrics))
    js=COMMON.replace('function update(){',js+'\nfunction update(){')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Telecommunications Lab</title><meta name="description" content="{escape(info)}"><link rel="canonical" href="{canonical}">
<style>{CSS}{STYLE}</style></head><body>
<header><div class="wrap top"><a class="brand" href="./">{LOGO}<b>H. A. Benzater</b></a>
<nav><a href="lab.html">Telecommunications Lab</a><a href="papers/impact.html">Research impact</a>
<a href="papers/reproduce.html">Reproducibility</a><a href="papers/citations.html">Citations</a></nav></div></header>
<main class="wrap"><div class="intro"><span class="kicker">Telecommunications Lab · Teaching experiment</span><h1>{title}</h1><p>{escape(info)}</p></div>
<div class="experiment"><aside class="panel"><h2>Experiment settings</h2><div class="adjust">{controls}</div>{extra}</aside>
<section class="panel"><div class="numbers" aria-live="polite">{kpis}</div>
<h2 id="chartTitle">{chart}</h2><div class="legend"><span>{legend[0]}</span><span>{legend[1]}</span></div>
<div id="plot"></div><p id="feedback"></p><div class="actions"><button class="primary" id="share">Copy experiment link</button><button id="download">Export CSV ↓</button><button id="reset">Reset</button></div>
<input id="manual" readonly hidden aria-label="Experiment link"><p role="status" id="note"></p></section></div>
<section class="panel guide">{guide}</section></main>
<footer class="wrap row">Hadj Abdelkader Benzater<a href="lab.html">All lab tools →</a></footer>
<script>(()=>{{'use strict';const canonical='{canonical}',file='{name}';{js}}})();</script></body></html>"""

def cover(name):
    def line(vals,color):
        return '<polyline points="'+' '.join(f'{18+i*368/(len(vals)-1):.2f},{145-v*115:.2f}' for i,v in enumerate(vals))+f'" stroke="{color}" stroke-width="2.4" fill="none"/>'
    grid=''.join(f'<path stroke="#3d5e71" d="M18 {n}H386"/>' for n in (30,68,106,145))
    if name=='cfar':
        v=[.1+.33*abs(sin(i*13.42)*cos(i*4.23))+.16*(i>60) for i in range(95)]
        v[35]=.98;v[76]=.89
        graphic=line(v,'#60e2d0')+line([.48+.16*min(1,max(0,(i-50)/20))+.02*cos(i*.3) for i in range(95)],'#ffc472')
    else:
        def af(positions):
            data=[]
            for i in range(-100,101):
                u=pi*sin(i*pi/200)
                a=sum(cos(u*k) for k in positions);b=sum(sin(u*k) for k in positions)
                data.append(max(0,1+log10(max(1e-6,(a*a+b*b)/len(positions)**2))/4))
            return data
        graphic=line(af(range(8)),'#ffc472')+line(af([0,0,1,2,3,4,5,6,7,7]),'#60e2d0')
    return f'<svg viewBox="0 0 404 174" aria-hidden="true">{grid}{graphic}</svg>'

def build(out):
    tools=[
        ('cfar','Adaptive CFAR Simulator','Detection',
         'Set a false-alarm target and move a test cell across a change in noise power. Compare a single simulated realization with the predicted probabilities.',
         '<label>Nominal false alarm<select id="pfa"><option value="0.01">1%</option><option value="0.001">0.1%</option><option value="0.05">5%</option></select></label>'
         +slider('Training cells per side','refs',4,24,12)+slider('Guard cells per side','guard',0,6,2)
         +slider('Signal-to-noise ratio','snr',-10,30,12,1,' dB')+slider('Noise step at cell 64','step',0,20,8,1,' dB')
         +slider('Test cell','probe',30,98,64)+'<label>Seed (1–99999)<input id="seed" type="number" value="2027" required min="1" max="99999" step="1"></label>',
         '<button id="again">New realization</button>',
         ('Local false alarm','Detection probability','Threshold factor'),
         'Power relative to the left noise mean (dB)',('Simulated power','CA-CFAR threshold'),
         """<h2>Why the local false-alarm rate can change</h2>
         <p>The cell-averaging constant false alarm rate detector (CA-CFAR) estimates local noise from <em>N</em> reference cells, half on each side. The threshold is the sample mean times α = N(P<sub>FA</sub><sup>−1/N</sup> − 1). Edge cells with incomplete training windows have no threshold.</p>
         <p>Each noise power is an independent exponential draw with mean μ<sub>j</sub>. In the signal cell the mean increases by a factor of 1 + SNR in linear units. For test mean μ, the crossing probability is the product over training cells of (1 + αμ<sub>j</sub> / (Nμ))<sup>−1</sup>. The two probabilities above use the noise-only and signal-present means at the selected cell. The CSV probabilities treat each row as the only potential signal cell.</p>
         <p><b>Try it.</b> Set the noise step to 0 dB. The local false-alarm probability equals the nominal setting. Increase the step and compare cells 63 and 64. Dots show threshold crossings in a single draw. The plot clips values below −30 dB.</p>
         <p><a href="papers/p20.html">Related research on clutter-map CFAR</a>. This illustration uses cell averaging and independent exponential powers.</p>""",CFAR_JS),
        ('array','Sparse Array &amp; Beamforming Designer','Antenna arrays',
         'Switch elements on an 8 × 8 grid and compare an angular cut of the array pattern with the complete grid at the same spacing.',
         slider('Grid spacing','space',.25,1,.5,.05,' λ')+slider('Steering angle','scan',-70,70,0,1,'°')
         +slider('Cut orientation','cut',0,180,0,5,'°'),
         """<h3>Active elements</h3><div class="actions"><button id="edge">34 elements</button><button id="checker">Checkerboard</button><button id="full">Full grid</button></div><div id="mask" role="group" aria-label="Toggle grid elements"></div><p class="small">Teal cells are active. The upper-left site is the phase reference.</p>""",
         ('Active elements','Selected −3 dB width','Full −3 dB width'),
         'Normalized array factor (dB)',('Selected geometry','Full grid'),
         """<h2>Reading the beam pattern</h2><p>Each enabled element has the same amplitude. For column c and row r counted from the upper left, the projected position in wavelengths is s = d(c cos φ + r sin φ), with φ measured from the row direction toward increasing row index. The plot sums exp[j2πs(sin θ − sin θ₀)] over the active sites and divides its magnitude by the number of active sites. Steering and observation use the same cut.</p>
         <p>The width uses the nearest −3 dB crossings around the steering angle, interpolated on a 0.25° grid. The plot clips values below −40 dB. CSV values have a −120 dB numerical floor. Equal peak normalization hides differences in absolute gain.</p>
         <p><b>Try it.</b> Compare the 34-element example with the full grid at half-wavelength spacing, then rotate the cut to 45°. Watch for additional peaks as spacing increases. The example uses 28 boundary elements and six interior elements. It is an illustrative mask with ideal isotropic elements, no mutual coupling and no calibration errors.</p>""",ARRAY_JS)]
    cards=''
    for args in tools:
        name,title,topic,desc=args[:4]
        (out/(name+'.html')).write_text(page(args[0],args[1],*args[3:]),encoding='utf-8')
        cards+=f"""<article class="tool" data-topics="signals"><a class="cover" href="{name}.html" tabindex="-1" aria-hidden="true">{cover(name)}</a>
<div class="copy"><span class="topic">{topic}</span><h3><a href="{name}.html">{title}</a></h3><p>{escape(desc)}</p>
<div class="actions"><a class="btn primary" href="{name}.html" aria-label="Open tool · {title}">Open tool</a>
<a href="{name}.html" class="save" download="{name}.html" aria-label="Save {title} offline">Save offline</a></div></div></article>"""
    lab=out/'lab.html'
    s=lab.read_text().replace('aria-live="polite">7</span>','aria-live="polite">9</span>',1)
    s=s.replace('Sparse recovery</button>','Sparse recovery</button><button data-filter="signals" aria-pressed="false">Detection &amp; arrays</button>',1)
    k=s.index('</div>',s.rindex('</article>',0,s.index('<section id="resources"')))
    s=s[:k]+cards+s[k:]
    assert s.count('data-topics="signals"')==2 and 'data-filter="signals"' in s
    lab.write_text(s)
    home=out/'index.html'
    s=home.read_text()
    anchor='<div class="ccss-resources">'
    assert anchor in s
    home.write_text(s.replace(anchor,'<div class="soft-links" style="display:flex;grid-column:1/-1;flex-wrap:wrap;gap:1rem"><a href="cfar.html">Adaptive CFAR Simulator</a><a href="array.html">Sparse Array &amp; Beamforming Designer</a></div>'+anchor,1))

