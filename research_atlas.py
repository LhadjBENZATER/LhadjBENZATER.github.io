"""Curated topical links and a receive-only SDR teaching bench for the same Pages build."""
from pathlib import Path
import re,json
from html import escape as e
from experiments import page,build as build_studio

TOPICS=[
 ('recovery','Sparse recovery','Recover occupied frequencies from a small set of measurements.','02 03 06 07 11 12 15 18 24 28 29 30 33 34 35 38'),
 ('fusion','Receiver cooperation','Combine evidence from radios whose noise, gain and phase differ.','02 03 06 07 11 12 15 23 28 30 33 34 38'),
 ('radio','RF & software-defined radio','Trace front-end noise, acquisition and reconstruction through the receiver chain.','02 04 06 09 11 14 15 18 24 26 33 35 38'),
 ('detection','Detection & radar','Study how thresholds, clutter and waveform design affect detection.','01 07 10 20 23 26 27 29 30 33 36'),
 ('arrays','Antennas & arrays','Examine impedance matching, broadband radiators and beam steering.','05 17 21 22 31 32 37'),
 ('embedded','Embedded systems','Connect sensing and inference to FPGA implementations and real-time hardware.','13 14 16 19 20 24 25 26 33 35 38')]
TOOLS=[
 ('Compressed Sensing Playground','playground','recovery fusion'),
 ('MRMP Interactive Simulator','mrmp','recovery fusion'),
 ('VDS Demonstrator','vds','fusion recovery'),
 ('CCSS-Benchmark Explorer','benchmark','recovery fusion detection radio'),
 ('CCSS-Toolbox Phase Study','ccss','fusion recovery'),
 ('LNA Design Tool','lna','radio'),
 ('RF Front-End & Sensing Explorer','rf-sensing','radio detection'),
 ('Adaptive CFAR Simulator','cfar','detection'),
 ('Sparse Array & Beamforming Designer','array','arrays'),
 ('SDR Hardware Laboratory','papers/sdr','radio embedded'),
 ('Figures & algorithm comparison','papers/studio','recovery fusion detection radio arrays embedded')]
ATLAS_STYLE=r"""
.network{display:grid;grid-template-columns:minmax(0,49fr) minmax(0,51fr);gap:18px;align-items:start}
.atlas{position:sticky;top:10px}.branches{display:grid;grid-template-columns:minmax(0,1fr) 23% minmax(0,1fr);gap:12px 0;position:relative;align-items:center;margin:16px 0}
.branches svg{width:100%;height:100%;position:absolute;pointer-events:none}
.branches button{position:relative;min-width:0;padding:12px 8px;min-height:98px;flex-direction:column;box-shadow:0 2px 4px #1834480a;text-align:center;font-size:.92rem}
.branches button small{font-size:.78rem;font-weight:500}.branches button:nth-of-type(odd){grid-column:1}
.branches button:nth-of-type(even){grid-column:3}
.branches #center{grid-row:2;grid-column:2;justify-self:center;border-radius:50%;width:85%;aspect-ratio:1;min-height:0;padding:4px;font-size:.81rem}
#matches{list-style:none;padding:0;margin:0}#matches li{border-top:1px solid var(--line);padding:13px 0}
#matches strong{font-weight:630}#matches .actions{margin:4px 0;font-size:.82rem;gap:12px}#matches .actions a{font-size:.82rem;font-weight:500}
#matches .foot{margin:4px 0}#matches li>small{color:#4d6475}#filters{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:14px}#filters button{font-size:.82rem;min-height:32px;padding:6px 10px}
@media(max-width:900px){.network{grid-template-columns:minmax(0,1fr);gap:0}.atlas{position:static}.branches button{min-height:75px;padding:9px 5px;font-size:.82rem}.branches #center{max-width:77px;font-size:.75rem}.branches{gap:6px 0}.branches button small{font-size:.7rem}}
"""

def atlas(folder,records):
    def topics(k):
        return [slug for slug,_,_,ids in TOPICS if k[1:] in ids.split()]
    data=[]
    for k,p in records.items():
        if k=='p08':continue
        data.append(dict(title=p['title'],url=k+'.html',type='Papers',groups=topics(k),by=p['authors'],
                         meta=str(p['year'])+' · '+('Book chapter' if k=='p07' else p['type'])+(' · Confirm proceedings' if not p.get('doi') else ''),
                         doi=p.get('doi',''),links={'Cite':'citations.html?work='+k,'Resources':'reproduce.html#resources-'+k}))
    s=(folder/'citations.html').read_text()
    for item in json.loads(re.search(r'id="catalog">(.*?)</script>',s,re.S)[1]):
        if item['group']=='Papers':continue
        groups=topics(item['paper']) if item['paper'] else ['recovery','fusion','radio','detection']
        if item['id']=='code-p11':groups=['recovery','fusion','radio']
        data.append(dict(title=item['title'],type=item['group'],url='https://doi.org/'+item['doi'],groups=groups,by='H. A. Benzater',
                         meta=item['label'],doi=item['doi'],links={'Cite':'citations.html?work='+item['id'],'Run example':'reproduce.html#'+item['guide']}))
    for title,path,labels in TOOLS:
        data.append(dict(title=title,url='../'+path+'.html',type='Tools',groups=labels.split(),meta='Interactive tool',by='',doi='',links={}))
    nodes=''
    for slug,name,desc,_ in TOPICS:
        n=sum(slug in x['groups'] for x in data)
        nodes+=f'<button data-key="{slug}" data-hint="{e(desc)}" aria-pressed="false">{e(name)}<small>{n} resources</small></button>'
    body="""<div class="network"><section class="panel atlas"><span class="kicker">Browse by question</span><h2>Explore a research area</h2>
    <p class="noteText" id="hint">Select a branch to see related papers, archived software, datasets and experiments.</p>
    <div class="branches" role="group" aria-label="Research areas">
    <svg aria-hidden="true" viewBox="0 0 500 360" preserveAspectRatio="none"><path d="M124 54 Q250 54 250 180 T376 306 M124 306 Q250 306 250 180 T376 54 M124 180H376" fill="none" stroke="#89b6b4" stroke-width="2.4"/></svg>
    """+nodes+"""<button id="center" data-key="all" data-hint="Search across the full public catalog and interactive tools." aria-pressed="true">All</button>
    </div><p class="foot">Connections show shared topics. A resource can appear under several branches. Counts include each matching item once.</p>
    <div class="actions"><a href="phd.html">Doctoral research</a><a href="impact.html">Research impact</a><a href="reproduce.html">Reproduce a study</a></div></section>
    <section class="panel"><label>Search by title, author, DOI or year<input type="search" id="searchMap" placeholder="Try MRMP, 2025 or CFAR"></label>
    <div id="filters" role="group" aria-label="Resource type"></div><p role="status" class="noteText" id="matchesCount"></p>
    <ul id="matches"></ul><div class="actions"><button id="moreMap">More results</button><button id="resetMap">Clear filters</button></div></section></div>
    <script id="links" type="application/json">"""+json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
    return page('map','Research map','Follow a topic from a paper to its code, data and interactive experiments.',body,MAP_JS,ATLAS_STYLE)

MAP_JS=r"""
const $=id=>document.getElementById(id),items=JSON.parse($('links').textContent),params=new URLSearchParams(location.search);
const branches=[...document.querySelectorAll('[data-key]')],groups=['All','Papers','Software','Dataset','Tools'];
let topic=branches.find(b=>b.dataset.key===params.get('topic'))||$('center'),type=groups.includes(params.get('type'))?params.get('type'):'All',limit=10;
const add=(parent,tag,text,cls)=>{let n=document.createElement(tag);if(cls)n.className=cls;n.textContent=text;parent.append(n);return n};
function select(b){topic=b;type='All';limit=10;$('searchMap').value='';draw()}
const filters=groups.map(t=>{const b=add($('filters'),'button',t);b.onclick=()=>{type=t;limit=10;draw()};return b});
for(const b of branches)b.onclick=()=>select(b);
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
function draw(){
 const key=topic.dataset.key,terms=fold($('searchMap').value).split(/\s+/);
 const found=items.filter(x=>(key==='all'||x.groups.includes(key))&&terms.every(t=>fold([x.title,x.by,x.doi,x.meta,x.type].join(' ')).includes(t)));
 for(const b of branches)b.setAttribute('aria-pressed',String(topic===b));
 $('hint').textContent=topic.dataset.hint;
 filters.forEach((b,i)=>{b.textContent=groups[i]+' ('+found.filter(x=>i===0||x.type===groups[i]).length+')';b.setAttribute('aria-pressed',String(groups[i]===type))});
 const shown=found.filter(x=>type==='All'||x.type===type).sort((a,b)=>groups.indexOf(b.type)-groups.indexOf(a.type)||b.meta.slice(0,4).localeCompare(a.meta.slice(0,4))||a.title.localeCompare(b.title));
 $('matchesCount').textContent=shown.length?'Showing '+Math.min(limit,shown.length)+' of '+shown.length+' results':'No results. Try a different term or clear the filters.';
 const ul=$('matches');ul.replaceChildren();
 for(const x of shown.slice(0,limit)){
   const li=add(ul,'li','');add(li,'small',x.meta);
   add(add(li,'div',''),'a',x.title).href=x.url;
   if(x.by)add(li,'p',x.by,'foot');
   const actions=add(li,'div','','actions');
   for(const [caption,url] of Object.entries(x.links))add(actions,'a',caption).href=url;
   if(x.doi)add(actions,'a',x.doi).href='https://doi.org/'+x.doi;
 }
 $('moreMap').hidden=limit>=shown.length;
 if(location.protocol==='https:'){
   const u=new URL(location.href);u.search='';if(key!=='all')u.searchParams.set('topic',key);if(type!=='All')u.searchParams.set('type',type);
   history.replaceState(null,'',u);
 }
}
$('searchMap').oninput=()=>{limit=10;draw()};
$('moreMap').onclick=()=>{limit+=12;draw()};
$('resetMap').onclick=()=>select($('center'));draw();
"""

SDR_STYLE=r"""
.chain{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}
.chain a{position:relative;background:#103548;padding:19px;border-radius:12px;color:white;text-decoration:none;display:block}
.chain a:hover{background:#075952}.chain a small{color:#99e9d6;font-size:.76rem;font-weight:640;letter-spacing:.075em}
.chain a strong{display:block;font-size:1.13rem;margin:6px 0}.chain a span{color:#dbecee;font-size:.91rem}
.chain a:not(:last-child):after{content:'→';position:absolute;left:calc(100% + 3px);color:#056c61;top:40%}
#benchGrid{display:grid;gap:18px;grid-template-columns:minmax(0,47fr) minmax(0,53fr);align-items:start;margin:20px 0}
#benchGrid .panel{margin-bottom:0}
#benchGrid .two{grid-template-columns:repeat(2,minmax(0,1fr));gap:0 13px}
#benchGrid input,#benchGrid select{margin:6px 0 0}#benchGrid label{margin:6px 0}
.readings{display:grid;grid-template-columns:98px minmax(0,1fr) 69px;gap:7px;align-items:center;margin-top:10px;font-size:.88rem}
.readings div{background:#e7eff1;border-radius:6px;overflow:hidden;height:15px}.readings i{display:block;background:#006e68;height:100%}
.checks label{font-weight:480;display:flex;align-items:start;gap:9px}.checks input{margin-top:4px}
#sdrError{margin:10px 0;color:#914515}.prep{padding-left:19px}.prep li{margin-bottom:14px}#record{margin-top:22px}
@media(max-width:840px){.chain{grid-template-columns:1fr 1fr;gap:12px}.chain a:not(:last-child):after{display:none}#benchGrid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:520px){.chain a{padding:12px}.chain a strong{font-size:1rem}.chain a span{font-size:.83rem}.chain a small{font-size:.68rem}}
"""
SDR=r"""
<div class="chain" aria-label="Receiver chain and related papers">
<a href="p09.html"><small>01 · RF INPUT</small><strong>Source &amp; matching</strong><span>Set a common reference plane and track losses.</span></a>
<a href="p04.html"><small>02 · FRONT END</small><strong>Low-noise amplifier</strong><span>Compare gain and cascaded noise figure.</span></a>
<a href="p33.html"><small>03 · SAMPLING</small><strong>USRP B210</strong><span>Keep complex samples and their timing metadata together.</span></a>
<a href="p11.html"><small>04 · RECOVERY</small><strong>Joint processing</strong><span>Compare support estimates across receivers.</span></a>
</div>
<div id="benchGrid">
<section class="panel">
<span class="kicker">01 &nbsp; / &nbsp; Plan</span><h2>Receive-chain calculator</h2>
<p class="noteText">All starting values are editable teaching examples. Enter measured values from your own setup.</p>
<div class="two">
<label>Pre-LNA loss (dB)<input type="number" id="loss" min="0" max="60" step="any" value="1" required></label>
<label>Noise bandwidth (kHz)<input type="number" id="bw" min=".001" max="1000000" step="any" value="1000" required></label>
<label>LNA gain (dB)<input type="number" id="gain" min="-20" max="80" step="any" value="15" required></label>
<label>LNA NF (dB)<input type="number" id="nf" min="0" max="50" step="any" value="1.2" required></label>
<label>Receiver NF (dB)<input type="number" id="receiver" min="0" max="60" step="any" value="8" required></label>
<label>Target SNR (dB)<input type="number" id="target" min="-60" max="80" step="any" value="10" required></label>
</div>
<div class="readings"><span>Bypass NF</span><div><i id="withoutBar" style="background:#b76026"></i></div><b id="without"></b>
<span>With LNA</span><div><i id="withBar"></i></div><b id="with"></b></div>
<p id="effect" role="status" class="noteText"></p>
<details><summary>Calculation and limitations</summary>
<p class="noteText">At 290 K the passive input loss L precedes both paths. In linear units F<sub>with</sub> = L[F<sub>LNA</sub> + (F<sub>RX</sub> − 1)/G<sub>LNA</sub>] and F<sub>bypass</sub> = L F<sub>RX</sub>. The required input power is 10 log₁₀(kTB / 1 mW) + NF + target SNR in dBm. B is the equivalent noise bandwidth in hertz.</p>
<p class="foot">This matched, linear model omits compression, mismatch, ADC clipping and quantization. It gives a planning estimate. Verify the actual receiver response.</p></details>
<div class="actions"><a href="../lna.html">LNA design tool</a><a href="../rf-sensing.html">Sensing explorer</a></div></section>
<section class="panel"><span class="kicker">02 &nbsp; / &nbsp; Capture</span><h2>Record the configuration</h2>
<div class="two">
<label>Receiver count<input id="count" type="number" required min="1" max="32" step="1" value="4"></label>
<label>Complex sample rate (MS/s)<input id="rate" type="number" required min=".001" max="1000" step="any" value="2"></label>
<label>Duration (s)<input id="duration" type="number" required min=".001" max="86400" step="any" value="10"></label>
<label>Stored I/Q format<select id="format"><option value="4">int16 · I + Q</option><option value="8">float32 · I + Q</option></select></label>
<label>Center frequency (MHz)<input id="freq" type="number" min="0.001" max="1000000" step="any" placeholder="Enter measured setting"></label>
<label>Run label<input id="run" maxlength="64" placeholder="Example A01"></label></div>
<label>Receiver models, fixed gains, clock source and notes<textarea id="notes" rows="3" maxlength="1800" placeholder="Record the setup, software versions and run conditions here."></textarea></label>
<p id="storage" class="noteText"></p>
<p class="foot">File sizes use decimal units and exclude headers. No hardware is accessed. Site settings do not establish equipment limits.</p>
</section></div>
<section class="panel">
<span class="kicker">03 &nbsp; / &nbsp; Verify</span><h2>Repeatable receive-only protocol</h2>
<div class="two"><div class="checks">
<label><input type="checkbox" id="clock">Document the timing reference and check alignment using a common reference capture.</label>
<label><input type="checkbox" id="fixed">Disable automatic gain changes for the comparison. Record fixed gain and filter settings for each radio.</label>
<label><input type="checkbox" id="noise">Record a noise-only reference with the same bandwidth, impedance and gain settings.</label>
<label><input type="checkbox" id="gaps">Check for clipping, dropped samples, gain drift and inconsistent timestamps.</label>
<label><input type="checkbox" id="paired">Pair the LNA and bypass measurements under the same input conditions. Keep calibration and evaluation captures separate.</label>
</div><div>
<p class="noteText">Use a controlled laboratory source or authorized reference recording. For each run, record the calibrated input reference plane and any changes in gain or cable loss. Report missing data explicitly.</p>
<p id="complete" role="status"></p><div class="actions"><button class="primary" id="manifest">Save run sheet · JSON ↓</button><button id="sheet">Measurement template · CSV ↓</button><button id="sweep">Gain sweep · CSV ↓</button><button id="reset">Reset</button></div>
<p class="warn" id="sdrError" role="alert"></p>
<p class="foot">The JSON includes your notes and checklist. It stays on your device. The template leaves all observation fields empty. Open the gain sweep in <a href="studio.html?mode=custom">Plot a CSV</a> to generate a figure or report.</p>
</div></div></section>
<section class="panel" id="record"><h2>What the research documents</h2>
<p class="noteText">The <a href="p33.html">ISSPA 2025 poster</a> describes four USRP B210 receivers with GNU Radio and MATLAB. The <a href="p15.html">CSA 2026 presentation</a> describes a separate three-radio setup. The <a href="p04.html">front-end study</a> examines the ATF-34143 and a B210 receiver. Each configuration belongs to its own experiment.</p>
<p class="noteText">For a controlled software comparison, use <a href="studio.html?mode=compare">CCSS-Benchmark</a>. It contains synthetic observations. This page distributes a measurement protocol and planning tools only.</p>
<div class="actions"><a href="map.html?topic=radio">Explore radio research</a><a href="sdr.html" download>Save this lab offline ↓</a></div></section>
"""


SDR_JS=r"""
const el=k=>document.getElementById(k),fields=[...document.querySelectorAll('input:not([type=checkbox]),select,textarea')],checks=[...document.querySelectorAll('input[type=checkbox]')];
const db=x=>10*Math.log10(x),lin=x=>10**(x/10),f=(z,g)=>z.loss+db(lin(z.nf)+(lin(z.receiver)-1)/lin(g));
let record;
function update(){
 const bad=fields.find(a=>!a.validity.valid);
 el('sdrError').textContent=bad?'Check the highlighted field and its allowed range.':'';
 el('complete').textContent=checks.filter(a=>a.checked).length+' of '+checks.length+' protocol steps checked.';
 for(const k of ['manifest','sheet','sweep'])el(k).disabled=!!bad;
 if(bad){
  record=null;for(const k of ['without','with','effect','storage'])el(k).textContent='—';
  for(const k of ['withoutBar','withBar'])el(k).style.width='0';return;
 }
 const v=Object.fromEntries(fields.map(a=>[a.id,a.type==='number'?(a.value===''?null:+a.value):a.value]));
 const base=v.loss+v.receiver,amp=f(v,v.gain),max=Math.max(base,amp,1),thermal=db(1.380649e-23*290*v.bw*1e6);
 el('without').textContent=base.toFixed(2)+' dB';el('with').textContent=amp.toFixed(2)+' dB';
 el('withoutBar').style.width=100*base/max+'%';el('withBar').style.width=100*amp/max+'%';
 el('effect').textContent='Required input power is '+(thermal+base+v.target).toFixed(2)+' dBm in bypass and '+(thermal+amp+v.target).toFixed(2)+' dBm with the LNA. The input requirement '+(Math.abs(amp-base)<.005?'is unchanged.':(amp<base?'falls':'rises')+' by '+Math.abs(base-amp).toFixed(2)+' dB.');
 const samples=Math.round(v.rate*1e6*v.duration),bytes=samples*+v.format*v.count;
 const fmt=n=>n>=1e9?(n/1e9).toFixed(2)+' GB':n>=1e6?(n/1e6).toFixed(2)+' MB':n.toLocaleString('en-US')+' bytes';
 el('storage').textContent=samples.toLocaleString('en-US')+' complex samples per receiver. Allow '+fmt(bytes)+' per capture or '+fmt(2*bytes)+' for a pair.';
 record={schema:'sdr-plan-v1',generated_utc:new Date().toISOString(),run:v.run,notes:v.notes,setup:{
  loss_db:v.loss,lna_gain_db:v.gain,lna_nf_db:v.nf,receiver_nf_db:v.receiver,noise_bandwidth_khz:v.bw,target_snr_db:v.target,
  center_mhz:v.freq,receivers:v.count,rate_msps:v.rate,seconds:v.duration,iq:el('format').selectedOptions[0].textContent},
  modeled:{bypass_nf_db:base,lna_path_nf_db:amp,bypass_required_dbm:thermal+base+v.target,lna_required_dbm:thermal+amp+v.target,bytes_per_capture:bytes},
  checks:checks.map(a=>({step:a.parentElement.textContent.trim(),checked:a.checked}))};
 return v;
}
function save(file,text,type){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
for(const x of [...fields,...checks])x.oninput=update;
el('manifest').onclick=()=>{if(record)save('SDR-plan.json',JSON.stringify(record,null,2),'application/json')};
el('sheet').onclick=()=>{
 const v=update();if(!v)return;
 const rows=['receiver,path,center_mhz,sample_rate_msps,duration_s,run_id,utc_start,rx_gain_db,reference_input_dbm,noise_dbfs,signal_plus_noise_dbfs,clipped_samples,dropped_samples,notes'];
 for(let i=1;i<=v.count;i++)for(const path of ['bypass','LNA'])rows.push([i,path,v.freq,v.rate,v.duration,...Array(9).fill('')].join(','));
 save('SDR-measurements.csv',rows.join('\r\n')+'\r\n','text/csv');
};
el('sweep').onclick=()=>{
 const v=update();if(!v)return;
 const rows=['LNA gain (dB),Cascaded NF (dB),Bypass NF (dB)'];
 for(let g=0;g<=40;g++)rows.push([g,f(v,g).toFixed(6),v.loss+v.receiver].join(','));
 save('SDR-modeled-sweep.csv',rows.join('\r\n')+'\r\n','text/csv');
};
el('reset').onclick=()=>{for(const a of fields){if(a.tagName==='SELECT')a.selectedIndex=0;else a.value=a.defaultValue}for(const a of checks)a.checked=false;update()};
update();
"""

def connect(site,records):
    build_studio(site)
    folder=site/'papers'
    (folder/'map.html').write_text(atlas(folder,records))
    (folder/'sdr.html').write_text(page('sdr','SDR Hardware Laboratory','Plan a receive-only experiment, compare an amplifier with a bypass path and prepare a run sheet. Select a stage to read the related research.',SDR,SDR_JS,SDR_STYLE))
    nav=[('studio.html','Figures &amp; reports'),('studio.html?mode=compare','Compare my algorithm'),('map.html','Research map'),('sdr.html','SDR hardware lab')]
    def row(prefix):
        return ''.join(f'<a href="{prefix+url}">{label}</a>' for url,label in nav)
    def before(p,k,s):
        src=p.read_text()
        assert k in src,(p,k)
        p.write_text(src.replace(k,s+k,1))
    before(site/'index.html','<div class="ccss-resources">','<div class="soft-links" style="display:flex;grid-column:1/-1;flex-wrap:wrap;gap:1rem">'+row('papers/')+'</div>')
    block="""<section aria-label="Research resources" style="margin-bottom:24px;padding:16px 20px;background:#e2f3f0;border:1px solid #bbdad6;border-radius:13px">
    <nav style="display:flex;flex-wrap:wrap;gap:10px 24px">"""+row('papers/')+'</nav></section>'
    before(site/'lab.html','<section aria-labelledby="all" id="tools">',block)
    before(folder/'index.html','<a href="citations.html">Citation Center',row(''))
    for name in ['citations','reproduce','impact','phd']:
        before(folder/(name+'.html'),'</header>', '<div class="wrap"><nav style="padding-bottom:12px;flex-wrap:wrap" aria-label="Research tools">'+row('')+'</nav></div>')
    for k in records:
        tags=[(slug,name) for slug,name,_,ids in TOPICS if k[1:] in ids.split()]
        links=''.join(f'<a href="map.html?topic={slug}">{e(label)}</a>' for slug,label in tags)
        if any(slug=='radio' for slug,_ in tags):links+='<a href="sdr.html">SDR lab</a>'
        if k in ('p02','p03','p06','p11','p33'):links+='<a href="studio.html">Compare results</a>'
        if links:before(folder/(k+'.html'),'<h2>Cite this work</h2>','<h2>Explore related research</h2><div class="actions">'+links+'</div>')
    print('Published research map, SDR lab and CCSS experiment studio')

def check(t,goto):
    """Run against the generated static artifact before release."""
    import json
    def download(selector):
        with t.expect_download() as event:t.click(selector)
        return event.value.path().read_bytes()
    goto('papers/studio.html')
    assert '0.618' in t.inner_text('#numbers') and '0.883' in t.inner_text('#numbers')
    t.select_option('#scenario','phase_180')
    assert '0.264' in t.inner_text('#numbers')
    for id,mark in [('report',b'%PDF'),('pdf',b'%PDF'),('tex',b'pgfplots'),('csv',b'Paired SE'),('svg',b'<svg')]:
        assert mark in download('#'+id),id
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    t.click('#compare');t.click('#example')
    assert '1200' in t.inner_text('#fileInfo')
    t.set_input_files('#submissionFile',{'name':'check.csv','mimeType':'text/csv','buffer':b'split,trial,m,case,snr_db,predicted_bins\ntest,0,64,phase_180,-5,0 1 2 3 4 5\n'})
    t.get_by_text('Provide all 200 IDs',exact=False).wait_for()
    # Exercise a complete group as well as incomplete input.
    test_rows='split,trial,m,case,snr_db,predicted_bins\n'+''.join(f'test,{i},64,phase_180,-5,0 1 2 3 4 5\n' for i in range(200))
    t.set_input_files('#submissionFile',{'name':'test.csv','mimeType':'text/csv','buffer':test_rows.encode()})
    t.get_by_text('200 validated trials.',exact=False).wait_for()
    assert len(download('#csv').splitlines())==2
    t.click('#custom');t.fill('#paste','x,y\n0,1\n1,2');t.click('#apply')
    assert '1.500' in t.inner_text('#numbers')
    t.fill('#paste','x,y\n0,1\n0,2');t.click('#apply')
    assert 'Duplicate x' in t.inner_text('#error') and t.locator('#output').is_hidden()
    goto('papers/map.html?topic=radio')
    t.fill('#searchMap','MRMP')
    assert 'MRMP' in t.inner_text('#matches')
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    goto('papers/sdr.html')
    assert '320.00 MB' in t.inner_text('#storage')
    result=json.loads(download('#manifest'))
    assert result['modeled']['bypass_nf_db']==9
    assert len(download('#sheet').splitlines())==9
    assert len(download('#sweep').splitlines())==42
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    goto('benchmark.html?scenario=phase_180&m=64&snr=-5&metric=0&method=MRMP')
    assert 'scenario=phase_180' in t.locator('#studio').get_attribute('href')
    t.set_viewport_size(dict(width=1180,height=820))
    for page,button in [('benchmark','hubCSV'),('array','download'),('cfar','download'),('vds','csv'),('ccss','export'),('playground','csv'),('mrmp','csv'),('rf-sensing','csv'),('lna','csv'),('papers/sdr','sweep')]:
        print('Checking CSV from',page,flush=True)
        goto(page+'.html')
        if page=='playground':t.click('#exp')
        t.locator('#'+button).wait_for(state='visible')
        assert t.locator('#'+button).is_enabled(),page
        file=download('#'+button)
        goto('papers/studio.html?mode=custom')
        t.set_input_files('#numeric',dict(name='experiment.csv',mimeType='text/csv',buffer=file))
        t.wait_for_function("document.getElementById('error').textContent !== 'Checking file…' && document.getElementById('paste').value !== document.getElementById('paste').defaultValue")
        assert t.locator('#output').is_visible(),(page,t.inner_text('#error'))
        assert t.inner_text('#tag')!='Local numeric data',page
        assert download('#report').startswith(b'%PDF'),page
        print('Lab CSV to report passed',page)
    print('CCSS scoring, validation, vector downloads, topic filters and SDR files passed.')

