"""An offline-capable plotting, trial scoring and experiment reporting page."""
from research_centers import BASE, LOGO, CSS
from ccss_test import counts

FRAME="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@title@ | Hadj Abdelkader Benzater</title><meta name="description" content="@desc@">
<link rel="canonical" href="@url@"><style>@css@</style></head><body>
<header><div class="wrap top"><a class="brand" href="../">@logo@<b>H. A. Benzater</b></a>
<nav aria-label="Portfolio"><a href="../lab.html">Telecommunications Lab</a><a href="studio.html">Figures &amp; reports</a><a href="map.html">Research map</a><a href="sdr.html">SDR lab</a><a href="citations.html">Citations</a></nav></div></header>
<main class="wrap"><div class="intro"><span class="kicker">Telecommunications Lab</span><h1>@title@</h1><p>@desc@</p></div>
@body@</main><footer class="wrap row"><span>Hadj Abdelkader Benzater · École Militaire Polytechnique</span><nav><a href="../">Overview</a><a href="./">Publication archive</a><a href="reproduce.html">Reproducibility</a></nav></footer>
@script@</body></html>"""

COMMON=r"""
.wrap{max-width:1180px}.intro{padding-top:29px}.intro p{max-width:850px}
main{overflow-wrap:anywhere}.panel{padding:clamp(15px,2.4vw,26px);margin:0 0 16px;min-width:0}
.split{display:grid;grid-template-columns:minmax(275px,31fr) minmax(0,69fr);gap:19px;align-items:start}.split>*{min-width:0}
label{display:block;font-size:.87rem;font-weight:620;margin:11px 0}select,input:not([type=checkbox]),textarea{display:block;padding:9px 10px;max-width:100%;width:100%;border:1px solid #b4cbd3;border-radius:6px;background-color:white;font:inherit;color:var(--ink);margin-top:4px}select{padding-right:27px}
input[type=file]{padding:5px!important;font-weight:400!important;font-size:.79rem!important}
textarea{font:14px/1.45 var(--mono);resize:vertical}h2{margin-bottom:10px}
.noteText,.foot{font-size:.91rem;color:var(--dim);margin:9px 0 14px}.foot{font-size:.84rem;margin-bottom:6px}
.actions{gap:8px;flex-wrap:wrap;margin-top:12px}.actions .btn,.actions button{font-size:.87rem;min-height:38px;padding:8px 11px}
.mode{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:14px}.mode button{flex:1 0 auto}
.kpi{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:15px 0}
.kpi div{padding:13px 14px;background:#eaf5f4;border-radius:9px;font-size:.81rem;color:#194f53}
.kpi strong{display:block;color:#113849;font-size:clamp(1.15rem,2.2vw,1.63rem);font-weight:680}
details{padding:12px 0}summary{font-weight:620;color:var(--teal);cursor:pointer}
a{overflow-wrap:anywhere}button:disabled{opacity:.5;cursor:default}table{width:100%;border-collapse:collapse;font-size:.87rem}th,td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:right}th:first-child,td:first-child{text-align:left}
.scroller{overflow:auto;max-height:360px}.warn{display:block;font-weight:600;color:#923e0e;white-space:pre-line;font-size:.9rem}
.two{display:grid;grid-template-columns:1fr 1fr;gap:13px}.two>*{min-width:0}
@media(max-width:800px){.split{grid-template-columns:minmax(0,1fr);gap:0}.intro{padding:18px 0}.kpi{gap:6px}.kpi div{padding:9px;font-size:.78rem}.panel{padding:14px}.mode button{flex-basis:42%}.actions button{font-size:.82rem}.two{gap:9px}}
@media(max-width:460px){.two{grid-template-columns:minmax(0,1fr);gap:0}.panel h2{font-size:1.14rem}.mode button{padding:7px;font-size:.83rem}}
"""

def page(name,title,desc,body,js,style=''):
    s=FRAME
    for key,val in [('title',title),('desc',desc),('url',BASE+'papers/'+name+'.html'),('logo',LOGO),
                    ('css',CSS+COMMON+style),('body',body),('script','<script>(()=>{\n"use strict";\n'+js+'\n})();</script>')]:
        s=s.replace('@'+key+'@',val)
    return s.replace('href="'+name+'.html"','href="'+name+'.html" aria-current="page"',1)

STUDIO=r"""
<div class="mode" role="group" aria-label="Data source">
<button id="pilot" aria-pressed="true">CCSS-Benchmark</button>
<button id="compare" aria-pressed="false">Compare my algorithm</button>
<button id="custom" aria-pressed="false">Plot a CSV</button></div>
<div class="split">
<div><section class="panel" id="params">
<span class="kicker">01 &nbsp; / &nbsp; Data</span>
<div id="bench">
<h2>Receiver experiment</h2>
<label>Receiver condition<select id="scenario">
<option value="phase_0">Aligned · 0°</option><option value="phase_45">Phase · 45°</option><option value="phase_90">Phase · 90°</option>
<option value="phase_135">Phase · 135°</option><option value="phase_180">Phase · 180°</option><option value="unequal_gain">Unequal gains</option><option value="correlated">Correlated noise</option><option value="iq_image">I/Q image</option><option value="row_gain">Row gain error</option></select></label>
<label>Measurements per receiver<select id="m"><option>32</option><option selected>64</option><option>96</option></select></label>
<label>Reference method<select id="method"><option>MRMP</option><option>SOMP</option><option value="OMP1">OMP1 · column 1</option></select></label>
<label>Metric<select id="metric"><option value="0">Support F1</option><option value="4">Exact recovery</option><option value="8">Gated F1</option></select></label>
<label>Highlighted SNR (dB)<select id="snr"><option>-15</option><option>-10</option><option selected>-5</option><option>0</option><option>5</option><option>10</option></select></label>
<div id="submission" hidden>
<h3>Your predictions</h3><p class="foot">Use the original 200 test trials for each SNR. Select a CSV of predicted bin IDs. Only the file contents are read, never algorithm code.</p>
<label>Compare against<select id="ref"><option value="0">Original measurements</option><option value="1">With VDS</option></select></label>
<label>Method label<input id="alias" maxlength="20" value="My method"></label>
<div class="actions"><button id="template">CSV template</button><button id="example">Try example</button></div>
<label>Prediction CSV<input id="submissionFile" type="file" accept=".csv,text/csv"></label>
<button id="remove" class="quiet">Remove predictions</button>
<p class="foot" id="fileInfo">Load predictions to start scoring.</p></div>
<p class="foot">Synthetic pilot v0.1.0 · 128 bins · 6 occupied · 4 receivers · 200 test trials per SNR.</p>
<a id="explore" class="small" href="../benchmark.html">Open Benchmark Explorer ↗</a></div>
<div id="yourdata" hidden>
<h2>Numeric series</h2><p class="foot">Use a header followed by 2–2,000 rows. The first field is x and the next one to three are y. Separate fields with commas. Use distinct x values.</p>
<details><summary>Import a lab export</summary><p class="foot">Choose the main CSV export from any of the nine lab simulators or the SDR gain sweep. The figure tool selects the data columns automatically. If a file contains several methods or steps, use the view selector.</p></details>
<label>Local CSV<input type="file" id="numeric" accept=".csv,text/csv"></label>
<label>Or paste data<textarea id="paste" rows="7" spellcheck="false">SNR (dB),Series 1,Series 2
-15,0.11,0.15
-10,0.23,0.38
-5,0.55,0.63
0,0.76,0.82
5,0.9,0.98</textarea></label>
<label id="viewControl" hidden>Lab view<select id="view"></select></label>
<label>Y-axis label<input id="ylabel" maxlength="25" value="Response"></label>
<button class="primary" id="apply">Plot data</button><p class="foot">The initial values are a formatting example. Replace them with your data.</p>
</div>
<p id="error" class="warn" role="alert"></p>
</section>
<section class="panel"><span class="kicker">02 &nbsp; / &nbsp; Presentation</span>
<label>Figure title<input id="title" maxlength="53" placeholder="Automatic"></label>
<label>Figure palette<select id="palette"><option value="color">Teal and orange</option><option value="mono">Grayscale</option></select></label>
<label>Figure width<select id="size"><option value="3.5">Single column · 3.5 in</option><option value="7.16">Two columns · 7.16 in</option></select></label>
<p class="foot">Use plain Latin letters for PDF and LaTeX labels. Local files stay in this tab. Reloading clears imported results.</p></section>
</div><div>
<section class="panel" id="output"><div class="row"><span class="kicker">Live preview</span><span id="tag" class="small"></span></div>
<div id="drawing"></div><div id="numbers" class="kpi"></div>
<p id="reading" class="noteText"></p>
<div class="actions" id="save"><button id="report" class="primary">PDF report ↓</button><button id="svg">SVG figure ↓</button><button id="pdf">PDF figure ↓</button><button id="tex">LaTeX ↓</button><button id="csv">Results CSV ↓</button></div>
<p class="foot">The PDF report includes the plot, settings, results and source. Use the LaTeX file with PGFPlots.</p>
<details open><summary id="tableTitle">Results</summary><div class="scroller"><table id="grid"></table></div></details>
</section>
<section class="panel" id="protocol"><h2>Compare a recovery algorithm</h2>
<p class="noteText">Use development data to tune the method. Freeze its settings before evaluating the test split. Choose <b>Compare my algorithm</b> and download the template for your receiver condition and measurement count. Fill all 200 trials for each SNR you include. You can omit entire SNR groups.</p>
<details id="format"><summary>Prediction CSV and Python example</summary>
<p class="noteText">Keep <code>split,trial,m,case,snr_db,predicted_bins</code>. Trials run from 0 to 199. Put six distinct zero-based IDs from 0 to 127 in the final field, separated by spaces. A single algorithm and input policy per file are required. The example below uses a simple joint correlation ranking. Run it in the extracted archive folder.</p>
<pre id="pycode"></pre><button id="python">Download Python example ↓</button></details>
<details><summary>Scores and uncertainty</summary>
<p class="noteText">Each prediction and truth set contains six bins. Support F1 equals the number of correct bins divided by six. Exact recovery scores one for six correct bins. Gated F1 gives zero on trials missed by the benchmark’s frozen detector. Virtual data synthesis (VDS) averages the other three receivers for each output.</p>
<p class="noteText">The paired difference is the second series minus the first for each trial. Its standard error is the sample standard deviation of the 200 differences divided by √200. SNRs share the same base draws. This comparison cannot establish independent replication or certify submitted methods.</p></details>
<div class="actions"><a href="https://zenodo.org/records/25846617/files/CCSS-Benchmark_v0.1.0.zip?download=1">Dataset ZIP</a>
<a href="citations.html?work=benchmark">Cite dataset</a><a href="reproduce.html#benchmark">Protocol and verification</a>
<a download href="studio.html">Save offline ↓</a></div>
<p class="foot">Derived trial counts and plots from Hadj Abdelkader Benzater, CCSS-Benchmark v0.1.0, <a href="https://doi.org/10.5281/zenodo.25846617">Zenodo</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. No SDR measurements are included.</p></section>
</div></div>
"""
PYTHON=r'''# Run at the root of the extracted CCSS-Benchmark v0.1.0 archive.
import sys, csv
sys.path.insert(0, 'code')
from benchmark import load_split, frame
import numpy as np
def predict(A, Y):
    # Replace this simple joint correlation ranking with your method.
    power = (np.abs(A.conj().T @ Y)**2).sum(axis=1)
    return np.argsort(-power, kind="stable")[:6]

data = load_split("test")
m, case = @M@, "@CASE@"
with open("predictions.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["split","trial","m","case","snr_db","predicted_bins"])
    for snr in [-15,-10,-5,0,5,10]:
        for i in range(200):
            A, Y, _ = frame(data, i, m, case, snr)
            bins = predict(A, Y)
            writer.writerow(["test",i,m,case,snr," ".join(map(str,bins))])
'''


VECTOR=r"""
const ink='#123346',gray='#506674',light='#d5e1e5',teal='#006b65',orange='#ad480a';
const xml=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const clean=(s,n=50)=>String(s).replaceAll('°',' deg').replaceAll('·','-').replaceAll('−','-').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^\x20-\x7e]/g,'?').replace(/\s+/g,' ').trim().slice(0,n);
const fmt=(x,d=3)=>Math.abs(x)>=1e5||Math.abs(x)>0&&Math.abs(x)<1e-4?x.toExponential(2):x.toFixed(d);
const tick=x=>Number(x.toPrecision(4)).toString();
const styles=[['#007069','#b64d12','#4b54ae'],['#151515','#676767','#424242']];
function canvas(){
 const ops=[];
 return {ops,line:(a,b,c,d,col=light,w=1,dash='')=>ops.push(['path',[[a,b],[c,d]],col,w,dash]),
 path:(p,c,w,d)=>ops.push(['path',p,c,w,d]),
 rect:(x,y,w,h,color)=>ops.push(['rect',x,y,w,h,color]),
 text:(x,y,s,size=12,c=ink,align='start',bold=false)=>ops.push(['text',x,y,String(s),size,c,align,bold])};
}
function limits(a,fixed){
 if(fixed)return [0,1];
 const lo=Math.min(...a),hi=Math.max(...a),p=(hi-lo)*.056||Math.max(1,Math.abs(lo)*.04);
 return [lo-p,hi+p];
}
function draw(d){
 const g=canvas(),W=554,H=329,x0=73,x1=529,y0=66,y1=272;
 const [xl,xh]=limits(d.x,false),[yl,yh]=limits(d.ys.flat(),d.bench);
 const X=v=>x0+(v-xl)/(xh-xl)*(x1-x0),Y=v=>y1-(v-yl)/(yh-yl)*(y1-y0);
 g.rect(0,0,W,H,'#ffffff');g.text(16,21,d.title,15,ink,'start',true);
 g.text(16,46,d.yLabel,11,gray,'start',true);
 const stride=372/d.names.length;
 d.names.forEach((n,i)=>{let a=W-376+i*stride;g.line(a,42,a+19,42,d.colors[i],2.1,['','6 3','2 2'][i]);g.text(a+24,46,n,Math.min(11,(stride-28)/(.61*n.length)),ink)});
 for(let k=0;k<=5;k++){
  let y=y1-(y1-y0)*k/5;
  g.line(x0,y,x1,y);g.text(x0-10,y+4,tick(yl+(yh-yl)*k/5),11,gray,'end');
 }
 const labels=d.x.length<=6?d.x:Array.from({length:6},(_,i)=>d.x[0]+i*(d.x.at(-1)-d.x[0])/5);
 let prev=-Infinity;
 for(const v of labels){
  const a=X(v),l=tick(v),b=Math.min(550-l.length*3.4,a);
  if(b-prev<l.length*3.2+6)continue;
  g.line(a,y1,a,y1+4,gray);g.text(b,y1+18,l,11,gray,'middle');prev=b+l.length*3.2;
 }
 g.line(x0,y0,x0,y1,gray);g.line(x0,y1,x1,y1,gray);
 g.text((x0+x1)/2,315,d.xLabel,12,ink,'middle',true);
 d.ys.forEach((ys,i)=>{
  const pts=d.x.map((v,k)=>[X(v),Y(ys[k])]),c=d.colors[i];
  if(pts.length>1)g.path(pts,c,2.15,['','7 4','2 3'][i]);
  if(pts.length<=32)for(const [x,y] of pts){
   if(i===0)g.rect(x-3,y-3,6,6,c);
   else if(i===1)g.path([[x,y-4],[x+4,y],[x,y+4],[x-4,y],[x,y-4]],c,1.65,'');
   else{g.line(x-3,y-3,x+3,y+3,c,1.8);g.line(x-3,y+3,x+3,y-3,c,1.8)}
  }
 });
 return g.ops;
}
const point=n=>+n.toFixed(4);
function toSVG(d){
 const content=draw(d).map(([type,...a])=>{
  if(type==='text'){const [x,y,s,f,c,al,b]=a;return '<text x="'+point(x)+'" y="'+point(y)+'" font-size="'+f+'" font-weight="'+(b?700:400)+'" text-anchor="'+al+'" fill="'+c+'">'+xml(s)+'</text>'}
  if(type==='rect'){const [x,y,w,h,c]=a;return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>'}
  const [p,c,w,dash]=a;
  return '<polyline points="'+p.map(([x,y])=>point(x)+','+point(y)).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+(dash||'none')+'"/>';
 }).join('');
 return '<svg xmlns="http://www.w3.org/2000/svg" width="'+d.width+'in" height="'+(329*d.width/554).toFixed(4)+'in" viewBox="0 0 554 329" role="img" aria-label="Scientific plot" font-family="Arial,Helvetica,sans-serif"><title>'+xml(d.title)+'</title><desc>'+xml(d.source)+'</desc>'+content+'</svg>';
}
const pdfString=s=>'('+String(s).replace(/([\\()])/g,'\\$1')+')';
const rgb=s=>s.slice(1).match(/../g).map(v=>point(parseInt(v,16)/255)).join(' ');
function pdfOps(ops,dx,dy,scale,H){
 const X=n=>point(dx+scale*n),Y=n=>point(H-dy-scale*n);
 return ops.map(([t,...a])=>{
  if(t==='rect'){let [x,y,w,h,c]=a;return rgb(c)+' rg '+X(x)+' '+Y(y+h)+' '+point(w*scale)+' '+point(h*scale)+' re f'}
  if(t==='text'){
   let [x,y,s,f,c,al,b]=a;const approx=[...s].reduce((v,k)=>v+(/[ iljI.,:|]/.test(k)?.26:/[MWmw]/.test(k)?.82:/[A-Z]/.test(k)?.66:.54),0);
   x-=approx*f*(al==='middle'?.5:al==='end'?1:0);
   return 'BT /F'+(b?2:1)+' '+point(f*scale)+' Tf '+rgb(c)+' rg '+X(x)+' '+Y(y)+' Td '+pdfString(s)+' Tj ET';
  }
  let [p,c,w,dash]=a;
  return rgb(c)+' RG '+point(w*scale)+' w ['+(dash?dash.split(' ').map(n=>point(n*scale)).join(' '):'')+'] 0 d '+p.map(([x,y],i)=>X(x)+' '+Y(y)+(i?' l':' m')).join(' ')+' S';
 }).join('\n')+'\n';
}
function pdf(d,report){
 const W=report?595:72*d.width,H=report?842:point(W*329/554),g=canvas();
 if(report){
  g.rect(0,0,W,5,teal);g.text(35,34,'TELECOMMUNICATIONS LAB    /    EXPERIMENT REPORT',10,teal,'start',true);
  g.text(560,34,new Date().toISOString().slice(0,10),10,gray,'end');
  g.text(35,63,d.bench?'Cooperative spectrum sensing':'Numeric series',21,ink,'start',true);
  g.text(35,86,d.settings,10.3,gray);g.line(35,99,560,99);
  g.text(35,437,d.bench?'Paired results':'Series summary',14,ink,'start',true);
  g.text(35,456,d.summary,10.3);
  const columns=d.bench?['SNR (dB)',...d.names,'Change','Paired SE']:['Series','Rows','Minimum','Mean','Maximum'];
  const lines=d.bench?d.rows:d.ys.map((a,k)=>[d.names[k],a.length,fmt(Math.min(...a)),fmt(mean(a)),fmt(Math.max(...a))]);
  const pos=d.bench?[36,225,355,448,552]:[36,227,336,443,552];
  g.rect(34,469,527,24,'#e6f3f1');
  [columns,...lines].forEach((row,i)=>{
    row.forEach((v,k)=>g.text(pos[k],485+i*21,v,9.6,i?ink:teal,k?'end':'start',!i));
    g.line(35,493+i*21,560,493+i*21);
  });
  g.text(35,651,'How to read this result',12,ink,'start',true);
  d.notes.forEach((s,i)=>g.text(35,670+i*15,s,9.6,gray));
  g.line(35,735,560,735);g.text(35,755,'Source and reproducibility',11,teal,'start',true);
  g.text(35,773,d.source,9.4,ink);g.text(35,789,d.credit,9.4,gray);
  g.text(35,817,'lhadjbenzater.github.io/papers/studio.html',9,teal);g.text(560,817,'1 / 1',9,gray,'end');
 }
 const stream=pdfOps(g.ops,0,0,1,H)+pdfOps(draw(d),report?28:0,report?106:0,report?.97:W/554,H);
 if(/[^\x09\x0a\x0d\x20-\x7e]/.test(stream))throw Error('Please use plain English letters in the chart labels.');
 const objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
 '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 '+W+' '+H+'] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>',
 '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>','<< /Length '+stream.length+' >>\nstream\n'+stream+'endstream',
 '<< /Title '+pdfString(d.title)+' /Subject '+pdfString(d.source)+' >>'];
 let doc='%PDF-1.4\n',offsets=['0000000000 65535 f \n'];
 objects.forEach((s,i)=>{offsets.push(String(doc.length).padStart(10,'0')+' 00000 n \n');doc+=(i+1)+' 0 obj\n'+s+'\nendobj\n'});
 const start=doc.length;doc+='xref\n0 '+offsets.length+'\n'+offsets.join('')+'trailer\n<< /Size '+offsets.length+' /Root 1 0 R /Info 7 0 R >>\nstartxref\n'+start+'\n%%EOF\n';
 return doc;
}
function latex(d){
 const esc=s=>String(s).replace(/[\\{}%$&_#^~]/g,v=>({'\\':'\\textbackslash{}','^':'\\textasciicircum{}','~':'\\textasciitilde{}'}[v]||'\\'+v));
 let s='% '+d.source+'\n% '+d.credit+'\n\\documentclass[border=2pt]{standalone}\n\\usepackage{pgfplots}\n\\pgfplotsset{compat=1.17}\n';
 d.colors.forEach((c,i)=>s+='\\definecolor{series'+i+'}{HTML}{'+c.slice(1)+'}\n');
 s+='\\begin{document}\n\\begin{tikzpicture}\n\\begin{axis}[width='+d.width+'in,height='+(d.width*.65).toFixed(2)+'in,grid=major,legend style={font=\\scriptsize,at={(0.5,-0.31)},anchor=north,draw=none},legend columns=2,xlabel={'+esc(d.xLabel)+'},ylabel={'+esc(d.yLabel)+'},title={\\small '+esc(d.title)+'}'+(d.bench?',ymin=0,ymax=1':'')+']\n';
 d.ys.forEach((ys,i)=>{
  s+='\\addplot[color=series'+i+','+['solid','dashed','dotted'][i]+',mark='+(ys.length>32?'none':['square*','diamond','x'][i])+'] coordinates {\n'+ys.map((n,k)=>'('+d.x[k]+','+n+')').join('\n')+'\n};\n\\addlegendentry{'+esc(d.names[i])+'}\n';
 });
 return s+'\\end{axis}\n\\end{tikzpicture}\n\\end{document}\n';
}
"""


STUDIO_JS=r"""
const el=id=>document.getElementById(id),val=id=>el(id).value,choice=id=>el(id).selectedOptions[0].textContent;
const db=JSON.parse(el('offline').textContent),snrs=[-15,-10,-5,0,5,10],mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const required=['split','trial','m','case','snr_db','predicted_bins'];
function check(ok,msg){if(!ok)throw Error(msg)}
function parse(text){
 check(text.length<=2*1024*1024,'Choose a CSV smaller than 2 MB.');
 const lines=text.replace(/^\uFEFF/,'').trim().split(/\r?\n/);
 check(lines.length>=2&&lines.length<=20001,'Supply a header and up to 20,000 rows.');
 return lines.map((s,i)=>{
  let line=[],a='',quote=false;
  for(let j=0;j<s.length;j++){
   const c=s[j];
   if(c==='"'){
    if(quote&&s[j+1]==='"'){a+='"';j++}else quote=!quote;
   }else if(c===','&&!quote){line.push(a.trim());a=''}else a+=c;
  }
  check(!quote,'Unclosed quotes on line '+(i+1)+'.');line.push(a.trim());return line;
 });
}
function predictions(text,m,scenario){
 const [header,...rows]=parse(text),idx=k=>header.indexOf(k);
 check(required.every(k=>idx(k)>=0)&&new Set(header).size===header.length,'Use the prediction template with all six required column names.');
 const groups=new Map(),policies=new Set();
 for(const [n,row] of rows.entries()){
  const field=k=>row[idx(k)],where='Line '+(n+2)+'. ';
  check(row.length===header.length,where+'Unexpected number of fields.');
  check(field('split')==='test'&&field('case')===scenario&&field('m')===String(m),where+'Expected test, '+scenario+' and '+m+' measurements. Choose matching settings first.');
  const t=field('trial'),x=field('snr_db');
  check(/^\d{1,3}$/.test(t)&&+t<200,where+'Trial must be 0 to 199.');
  check(snrs.map(String).includes(x),where+'SNR must be -15, -10, -5, 0, 5 or 10.');
  policies.add(JSON.stringify([field('method'),field('vds')]));
  check(policies.size===1,'Use one method and one VDS setting per file.');
  const ids=field('predicted_bins').split(/\s+/);
  check(ids.length===6&&ids.every(k=>/^\d{1,3}$/.test(k)&&+k<128)&&new Set(ids.map(Number)).size===6,where+'Enter six distinct bin IDs from 0 to 127 separated by spaces.');
  if(!groups.has(+x))groups.set(+x,new Map());
  const g=groups.get(+x);
  check(!g.has(+t),where+'Duplicate trial '+t+' at '+x+' dB.');
  g.set(+t,ids.filter(id=>db.truth[+t].includes(+id)).length);
 }
 const result={};
 for(const [x,g] of groups){
  check(g.size===200,x+' dB has '+g.size+' trials. Provide all 200 IDs or omit this SNR.');
  result[x]=Array.from({length:200},(_,i)=>g.get(i)).join('');
 }
 return result;
}
function numeric(text){
 let [names,...rows]=parse(text);
 check(names.length>=2&&names.length<=4&&names.every(n=>n&&n.length<=24&&!/^[=+@-]/.test(n)),'Use 2 to 4 columns with short descriptive headers up to 24 characters.');
 names=names.map(n=>clean(n,24));
 check(new Set(names).size===names.length,'Choose distinct column names.');
 check(rows.length>=2&&rows.length<=2000,'Each plot needs 2 to 2,000 distinct x values.');
 rows=rows.map((r,i)=>{
  check(r.length===names.length&&r.every(v=>/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(v)&&Number.isFinite(+v)&&Math.abs(+v)<=1e100&&(Number(v)===0||Math.abs(+v)>=1e-100)),'Check the numeric fields on line '+(i+2)+'.');
  return r.map(Number);
 }).sort((a,b)=>a[0]-b[0]);
 check(new Set(rows.map(a=>a[0])).size===rows.length,'Use one row per x value. Duplicate x values are ambiguous.');
 return {names:names.slice(1),xLabel:names[0],x:rows.map(a=>a[0]),ys:names.slice(1).map((_,j)=>rows.map(a=>a[j+1]))};
}
const SCORE=(s,gate,metric)=>Array.from(s,(k,i)=>metric===4?+(+k===6):(+k/6)*(metric===8?+gate[i]:1));
function compare(a,b){
 const z=b.map((x,i)=>x-a[i]),delta=mean(z);
 return [mean(a),mean(b),delta,Math.sqrt(z.reduce((sum,x)=>sum+(x-delta)**2,0)/(z.length*(z.length-1)))];
}
function download(name,text,type='text/plain;charset=utf-8'){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),12000);
}
function csvField(t){
 if(typeof t==='number')return String(t);
 t=String(t);if(/^[=+@-]/.test(t))t="'"+t;
 return '"'+t.replaceAll('"','""')+'"';
}
const q=new URLSearchParams(location.search),modes=['pilot','compare','custom'];
let mode='pilot',own=null,source='',series=null,model=null,revision=0;
const presentTsv=(d)=>[d.headers,...d.exactRows].map(r=>r.map(csvField).join(',')).join('\r\n')+'\r\n';
const keys=['method','scenario','m','metric','snr'];
for(const k of keys)if([...el(k).options].some(o=>o.value===q.get(k)))el(k).value=q.get(k);
function address(){
 const params=new URLSearchParams(keys.map(k=>[k,val(k)]));
 el('explore').href='../benchmark.html?'+params;
 el('pycode').textContent=exampleSource.replace('@M@',val('m')).replace('@CASE@',val('scenario'));
 if(location.protocol==='https:'){
  if(mode!=='pilot')params.set('mode',mode);
  try{history.replaceState(null,'',location.pathname+'?'+params)}catch{}
 }
}
function data(){
 const setup={width:+val('size'),colors:styles[+(val('palette')==='mono')],title:clean(val('title'),53)};
 if(mode==='custom'){
  check(series,'Select Plot data after entering a numeric CSV.');
  const d={...series,...setup,bench:false};
  d.yLabel=clean(val('ylabel'),25)||'Response';d.title=d.title||d.yLabel+' vs. '+d.xLabel;
  d.headers=[d.xLabel,...d.names];d.exactRows=d.x.map((v,k)=>[v,...d.ys.map(a=>a[k])]);d.rows=d.exactRows.map(r=>r.map(tick));
  d.summary=d.x.length+' observations per series. Range of '+d.xLabel+' from '+tick(d.x[0])+' to '+tick(d.x.at(-1))+'.';
  d.settings=d.names.length+' numeric series. Rows ordered by ascending '+d.xLabel+'.';
  d.notes=['The summary uses an unweighted arithmetic mean of the plotted points.',
   'Connecting lines only guide the eye. The measurements and units have not been independently verified.',
   'Retain the original CSV and acquisition conditions when reporting these data.'];
  if(series.annotation)d.notes.push(series.annotation);
  d.source=series.origin||'Local input. No data were sent to the website.';d.credit='Generated locally with the Telecommunications Lab figure tool.';
  return d;
 }
 const custom=mode==='compare',x=custom&&own?snrs.filter(x=>x in own):snrs;
 if(custom)check(own,'Choose a prediction file or try the built-in example.');
 const m=val('m'),scenario=val('scenario'),metric=+val('metric'),ref=custom?val('ref'):'0',method=val('method');
 const measure=choice('metric'),refName=method+(ref==='0'?' raw':' + VDS'),names=[refName,custom?(clean(val('alias'),20)||'My method'):method+' + VDS'];
 const exactRows=x.map(s=>{
   const b=db.test[[m,scenario,s].join('/')];
   return [s,...compare(SCORE(b[method+ref],b.gate,metric),SCORE(custom?own[s]:b[method+'1'],b.gate,metric))];
 });
 const rows=exactRows.map(([x,a,b,d,se])=>[String(x),fmt(a),fmt(b),(d>0?'+':'')+fmt(d),fmt(se)]);
 const current=rows[x.indexOf(+val('snr'))];
 const summary='At '+current[0]+' dB, '+names[0]+' = '+current[1]+', '+names[1]+' = '+current[2]+'. Change '+current[3]+' (SE '+current[4]+').';
 return {...setup,bench:true,names,x,exactRows,rows,current,headers:['SNR (dB)',...names,'Change','Paired SE'],
  ys:[exactRows.map(a=>a[1]),exactRows.map(a=>a[2])],xLabel:'Nominal SNR (dB)',yLabel:measure,
  title:setup.title||measure+' / '+clean(choice('scenario')).replace(' ? ',' '),
  summary,settings:scenario+'   |   M = '+m+'/128   |   4 receivers   |   6 occupied bins   |   200 test trials per SNR',
  notes:['Change = second series minus first on the same trial. SE is the paired standard error of the mean.',
   'Each SNR reuses the 200 base trials. Do not combine the rows as independent replications.',
   ['Support F1 is the fraction of six occupied bins recovered.','Exact recovery requires six correct bins in the same trial.','Gated F1 assigns zero on a miss by the frozen frame detector.'][metric/4],
   custom?source:'Synthetic pilot. VDS averages the other three receivers. OMP1 uses column one only.'],
  source:'Derived from H. A. Benzater, CCSS-Benchmark v0.1.0, doi.org/10.5281/zenodo.25846617.',
  credit:'Reference data under CC BY 4.0 (creativecommons.org/licenses/by/4.0/). Scores recomputed by trial.'};
}
function invalidate(msg){
 model=null;el('error').textContent=msg;el('output').hidden=true;
}
function render(){
 const use=mode==='compare'&&own;
 for(const o of el('snr').options)o.disabled=!!use&&!(+o.value in own);
 if(use&&!(+val('snr') in own))el('snr').value=snrs.find(s=>s in own);
 address();
 if(mode==='compare'&&!own){
  el('output').hidden=true;model=null;
  el('fileInfo').textContent='Waiting for your CSV or the example.';return;
 }
 if(mode==='custom'&&!series){el('output').hidden=true;model=null;return}
 try{
  const d=data();model=d;el('output').hidden=false;el('error').textContent='';
  el('tag').textContent=d.group?d.group:d.bench?'CCSS v0.1.0 · '+val('scenario')+' · M = '+val('m'):'Local numeric data';
  el('drawing').innerHTML=toSVG(d);
  el('grid').innerHTML='<thead><tr>'+d.headers.map(v=>'<th scope="col">'+xml(v)+'</th>').join('')+'</tr></thead><tbody>'+d.rows.map(r=>'<tr'+(d.bench&&+r[0]===+val('snr')?' class="selected"':'')+'>'+r.map(v=>'<td>'+xml(v)+'</td>').join('')+'</tr>').join('')+'</tbody>';
  el('reading').textContent=d.summary;
  const metrics=d.bench?[...d.names,'Change ± SE'].map((n,i)=>[n,d.current[i+1]+(i===2?' ± '+d.current[4]:'')]):d.ys.map((a,i)=>[d.names[i]+' · mean',fmt(mean(a))]);
  el('numbers').innerHTML=metrics.map(([a,b])=>'<div>'+xml(a)+'<strong>'+xml(b)+'</strong></div>').join('');
  el('tableTitle').textContent=d.bench?'Results by SNR':'Data table';
  if(use)el('fileInfo').textContent=(d.x.length*200)+' validated trials. '+source;
 }catch(e){invalidate(e.message)}
}
function clearOwn(){
 own=null;revision++;el('submissionFile').value='';el('alias').value='My method';el('error').textContent='';
}
function setMode(next){
 revision++;mode=next;el('error').textContent='';
 for(const id of modes)el(id).setAttribute('aria-pressed',String(id===mode));
 el('bench').hidden=el('protocol').hidden=mode==='custom';
 el('yourdata').hidden=mode!=='custom';el('submission').hidden=mode!=='compare';
 el('title').value='';if(mode==='custom')apply();else render();
}
for(const id of modes)el(id).onclick=()=>setMode(id);
for(const id of keys.concat(['palette','size','title','ref','alias','ylabel']))el(id).oninput=()=>{
 if(['scenario','m'].includes(id))clearOwn();
 render();
};
el('remove').onclick=()=>{clearOwn();render()};
el('python').onclick=()=>download('prepare_predictions.py',el('pycode').textContent);
el('template').onclick=()=>download('ccss-predictions-template.csv',[required.join(','),...snrs.flatMap(s=>db.truth.map((_,i)=>['test',i,val('m'),val('scenario'),s,''].join(',')))].join('\r\n')+'\r\n','text/csv');
el('example').onclick=()=>{
 clearOwn();const m=val('m'),sc=val('scenario');
 // Illustrative bin guesses from a fixed six-bin mask, independent of test labels.
 let demo=[required.join(','),...snrs.flatMap(s=>db.truth.map((_,i)=>['test',i,m,sc,s,'0 1 2 3 4 5'].join(',')))].join('\n');
 own=predictions(demo,m,sc);el('alias').value='Fixed bins 0-5';source='Example only. The same bins 0 through 5 are predicted for every trial.';render();
};
function labCSV(text){
 const [h,...r]=parse(text),has=(...k)=>k.every(n=>h.includes(n)),at=(row,k)=>row[h.indexOf(k)];
 const getNum=(row,k)=>{const s=at(row,k);check(s&&Number.isFinite(Number(s)),'Invalid or missing value in '+k+'.');return Number(s)};
 const unique=(field,rows=r)=>[...new Set(rows.map(v=>at(v,field)))];
 const descriptor=keys=>keys.map(k=>{const vs=unique(k);check(vs.length===1&&vs[0],'Use a single '+k+' setting.');return k+'='+clean(vs[0],18)}).join('  ');
 const pack=(group,name,y,headers,rows,note,extra='')=>{
  check(rows.length>=2,'This selection needs at least two numeric points.');
  const csv=[headers.join(','),...rows.map(a=>a.join(','))].join('\n');
  const plot=numeric(csv);
  return {...plot,group:clean(group,52),defaultTitle:clean(name,52),ylabel:y,origin:clean('Local CSV / '+name+'. '+note,90),annotation:clean(extra,96)};
 };
 const simple=(name,y,headers,cols,opts,rows=r,extra='')=>[pack(name,name,y,headers,rows.map(a=>cols.map(k=>getNum(a,k))),descriptor(opts),extra)];
 if(has('angle_deg','selected_db','full_db','active_elements','steer_deg','spacing_wavelengths','cut_deg')){
  const z=simple('Planar array pattern','Response (dB)',['Angle (deg)','Selected','Full grid'],['angle_deg','selected_db','full_db'],['active_elements','steer_deg','cut_deg']);
  z[0].annotation='Grid spacing '+getNum(r[0],'spacing_wavelengths')+' wavelengths. Both patterns normalized at the steering angle.';return z;
 }
 if(has('cell','power_linear','threshold_linear','pfa_local','pd_if_signal','nominal_pfa')){
  const inside=r.filter(a=>at(a,'threshold_linear')!=='');
  const detail=descriptor(['snr_db','step_db','seed','nominal_pfa']);
  const note='Only complete training windows. '+descriptor(['training_per_side','guards_per_side']);
  return [pack('Power and threshold','CA-CFAR power and threshold','Linear power',['Cell','Power','Threshold'],inside.map(a=>['cell','power_linear','threshold_linear'].map(k=>getNum(a,k))),detail,note),
    pack('Detection and false alarm','CA-CFAR probabilities','Probability',['Cell','Detection','False alarm'],inside.map(a=>['cell','pd_if_signal','pfa_local'].map(k=>getNum(a,k))),detail,note)];
 }
 if(has('version','case','method','original','vds','snr_db','metric','paired_se')){
  const z=simple('CCSS-Benchmark','Score',['SNR (dB)','Original','VDS'],['snr_db','original','vds'],['case','m','method','metric']);
  z[0].annotation='Reference data DOI 10.5281/zenodo.25846617, H. A. Benzater (CC BY 4.0). Local export.';return z;
 }
 if(has('snr_db','solver','case','f1_raw','f1_vds','trials')){
  return unique('solver').flatMap(method=>unique('case').map(c=>{
   const rows=r.filter(v=>at(v,'solver')===method&&at(v,'case')===c);
   return pack(method+' / '+c,'CCSS-Toolbox phase study','Support F1',['SNR (dB)','Original','VDS'],rows.map(v=>['snr_db','f1_raw','f1_vds'].map(k=>getNum(v,k))),method+' / '+c+' / '+at(rows[0],'trials')+' paired trials','Toolbox DOI 10.5281/zenodo.25845846. This study uses different trials from CCSS-Benchmark.');
  }));
 }
 if(has('theory_dB','simulated_dB','record','phase_deg','rho','output_index')){
  const rows=r.filter(a=>at(a,'record')==='sweep'&&at(a,'theory_dB')!=='-Inf'&&at(a,'simulated_dB')!=='-Inf');
  return simple('Virtual data synthesis','SNR gain (dB)',['Phase (deg)','Theory','Simulation'],['phase_deg','theory_dB','simulated_dB'],['L','output_index','rho','seed'],rows,'Finite phase-sweep values only. Exact signal nulls at minus infinity are excluded.');
 }
 if(has('antenna_dBm','pd','path','lna_gain_dB','bandwidth_MHz','actual_pfa')){
  const points=new Map();
  for(const a of r){
    const x=getNum(a,'antenna_dBm'),k=at(a,'path');check(['withLna','bypass'].includes(k),'Unknown receiver path.');
    if(!points.has(x))points.set(x,new Map());
    check(!points.get(x).has(k),'Duplicate input power on a receiver path.');points.get(x).set(k,getNum(a,'pd'));
  }
  return [pack('Detection','RF front-end comparison','Detection probability',['Input power (dBm)','With LNA','Bypass'],Array.from(points,([x,v])=>[x,v.get('withLna'),v.get('bypass')]),descriptor(['bandwidth_MHz','lna_gain_dB','lna_nf_dB']),descriptor(['receiver_nf_dB','target_pfa_pct','complex_samples']))];
 }
 if(has('bin','input','vds','score','step','residual_fro','threshold','snr_db')){
  const groups=new Map();
  for(const a of r){
   const key=(getNum(a,'vds')?'VDS':'Original')+' / step '+getNum(a,'step')+' / input '+getNum(a,'input');
   if(!groups.has(key))groups.set(key,[]);
   groups.get(key).push([getNum(a,'bin'),getNum(a,'score')]);
  }
  const info=descriptor(['trial','m','snr_db','case']);
  return Array.from(groups,([group,rows])=>pack(group,'MRMP / '+group,'Selection score',['Bin','Score'],rows,info,'Single test frame. Scores refer to the specified input and iteration.'));
 }
 if(has('truth_rms_by_bin','estimated_rms_by_bin','method','f1','trial','inputs')){
  const info=descriptor(['M','K','snr_db','seed']);
  if(at(r[0],'truth_rms_by_bin'))return r.map(a=>{
    const key=at(a,'method')+' / '+at(a,'inputs'),truth=at(a,'truth_rms_by_bin').split(' '),fitted=at(a,'estimated_rms_by_bin').split(' ');
    check(truth.length===fitted.length,'Unequal bin counts.');
    return pack(key,'Playground / '+key,'RMS amplitude',['Bin','Truth','Estimate'],truth.map((v,i)=>[i,v,fitted[i]]),info,'One simulated frame. The Playground uses its own draws.');
  });
  return unique('method').map(method=>{
    const grouped=new Map();
    for(const a of r.filter(v=>at(v,'method')===method)){
      const x=getNum(a,'trial'),k=at(a,'inputs');if(!grouped.has(x))grouped.set(x,new Map());
      check(!grouped.get(x).has(k),'Duplicate trial.');grouped.get(x).set(k,getNum(a,'f1'));
    }
    return pack(method,'Playground / '+method,'Support F1',['Trial','Original','VDS'],Array.from(grouped,([x,v])=>[x,v.get('Original'),v.get('VDS')]),info,'Monte Carlo trial scores. The Playground uses its own draws.');
  });
 }
 if(has('case','bias','frequency_GHz','noise_figure_dB','available_gain_dB','cascade_nf_dB')){
  const points=r.filter(a=>at(a,'case')==='circle peak'),info=descriptor(['frequency_GHz','bias']);
  return [pack('Gain','LNA design curve','Available gain (dB)',['Noise figure (dB)','Available gain'],points.map(a=>[getNum(a,'noise_figure_dB'),getNum(a,'available_gain_dB')]),info,'Samples of the peak-gain design curve. Discrete comparison cases are excluded.')];
 }
 if(has('LNA gain (dB)','Cascaded NF (dB)','Bypass NF (dB)'))return simple('SDR gain sweep','Noise figure (dB)',h,h,[],r,'Model estimates from the receive-chain planning tool. These values are not hardware measurements.');
 return null;
}
function chooseLab(){
 const item=views[+val('view')];series=item;el('title').value=item.defaultTitle;el('ylabel').value=item.ylabel;render();
}
let views=null;
el('view').onchange=chooseLab;

const sample=val('paste');
function apply(){
 el('viewControl').hidden=true;
 try{
  views=labCSV(val('paste'));
  if(views){
    el('view').replaceChildren(...views.map((a,i)=>new Option(a.group,i)));
    el('viewControl').hidden=views.length<2;
    chooseLab();return;
  }
  if(series&&series.group){el('title').value='';el('ylabel').value='Response'}
  series=numeric(val('paste'));series.origin=val('paste')===sample?'Illustrative values from the plotting example.':'User-supplied numeric data. No measurements were uploaded.';render()}catch(e){series=null;invalidate(e.message)}
}
el('paste').oninput=()=>{revision++;if(series&&series.group){el('title').value='';el('ylabel').value='Response'}el('viewControl').hidden=true;series=null;invalidate('Select Plot data to refresh the figure.')};
el('apply').onclick=apply;
for(const id of ['submissionFile','numeric'])el(id).onchange=async()=>{
 const f=el(id).files[0];if(!f)return;
 const ticket=++revision;const incoming=id==='submissionFile';
 if(incoming)own=null;else{el('title').value='';el('ylabel').value='Response';el('viewControl').hidden=true;series=null}
 invalidate('Checking file…');
 try{
  check(f.size<=2097152,'File exceeds 2 MB. Use one experiment per CSV.');
  const t=await f.text();if(ticket!==revision)return;
  if(incoming){own=predictions(t,val('m'),val('scenario'));source='User predictions scored locally. Algorithm identity and training conditions are unverified.';el('alias').value='My method';render()}
  else{el('paste').value=t;apply()}
 }catch(e){if(ticket===revision)invalidate(e.message)}
 finally{el(id).value=''}
};
for(const id of ['report','pdf','tex','csv','svg'])el(id).onclick=()=>{
 if(!model)return;
 try{
  const d=model,b=d.bench?'CCSS-'+val('scenario')+'-M'+val('m')+'-'+val('method')+'-'+val('metric'):'Numeric-series';
  if(id==='report'||id==='pdf')download(b+(id==='pdf'?'-figure':'-report')+'.pdf',pdf(d,id==='report'),'application/pdf');
  if(id==='svg')download(b+'.svg',toSVG(d),'image/svg+xml');
  if(id==='tex')download(b+'.tex',latex(d));
  if(id==='csv')download(b+'.csv',presentTsv(d),'text/csv');
 }catch(e){el('error').textContent=e.message}
};
setMode(modes.includes(q.get('mode'))?q.get('mode'):'pilot');
"""

def build(out):
    import json
    html=STUDIO+'<script type="application/json" id="offline">'+counts()+'</script>'
    js='const exampleSource='+json.dumps(PYTHON)+';\n'+VECTOR+STUDIO_JS
    css='#drawing svg{display:block;width:100%;height:auto}#numbers strong{font-size:clamp(1rem,1.55vw,1.35rem)}.selected{background:#e5f5f0;font-weight:700}#grid{min-width:388px}#protocol pre{max-height:315px;overflow:auto}#fileInfo{color:#075d55}#params label{margin:10px 0}#submission{border-top:1px solid var(--line);padding-top:12px}#output .scroller{font-variant-numeric:tabular-nums} @media(max-width:520px){#numbers{grid-template-columns:repeat(2,minmax(0,1fr))}#drawing{margin-inline:-9px}}'
    (out/'papers/studio.html').write_text(page('studio','Scientific figures &amp; reports','Compare predicted frequency bins with CCSS-Benchmark or turn a numeric CSV into a vector figure and a one-page report. Files are processed in your browser.',html,js,css))
    p=out/'benchmark.html'
    s=p.read_text().replace('<span id="hubNote"','<a href="papers/studio.html" id="studio">Figures &amp; report</a><span id="hubNote"',1)
    hook="""const studio=document.getElementById('studio');
function follow(){const params=new URLSearchParams();for(const id of ['method','scenario','m','metric','snr'])params.set(id,document.getElementById(id).value);studio.href='papers/studio.html?'+params}
follow();document.addEventListener('change',follow);studio.addEventListener('click',follow);"""
    marker='</body>' if '</body>' in s else '</html>'
    assert marker in s
    s=s.replace(marker,'<script>(()=>{'+hook+'})();</script>'+marker,1)
    assert 'id="studio"' in s and 'function follow()' in s
    p.write_text(s)
    for name in ('playground','vds','mrmp','ccss','lna','rf-sensing','cfar','array'):
        p=out/(name+'.html')
        src=p.read_text()
        marker='<button id="reset">' if name in ('array','cfar') else '<span id="hubNote"'
        assert marker in src, name
        p.write_text(src.replace(marker,'<a href="papers/studio.html?mode=custom" title="Import the exported CSV to create a figure or PDF report">Plot a CSV</a>'+marker,1))

