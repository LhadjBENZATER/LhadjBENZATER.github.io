"""Build the research profile and CV from the same data as the publication pages."""
from datetime import datetime,timezone
from pathlib import Path
from html import escape as e,unescape
from difflib import SequenceMatcher
import csv,json,os,re,runpy,shutil,sys,time,unicodedata
import urllib.parse,urllib.request
import xml.etree.ElementTree as ET
from research_centers import heading, BASE, TOOL, BENCH

SITE=Path('_site')
P=SITE/'papers'
STATE=Path('dist/research-status.json')
STAMP=datetime.now(timezone.utc).date().isoformat()
SCHOLAR='https://scholar.google.com/citations?user=EIegGugAAAAJ'
ORCID='https://orcid.org/0009-0006-2533-0315'
CV='Hadj_Abdelkader_Benzater_CV.pdf'
NAME='Hadj Abdelkader Benzater'
HOLD='A Hardware-Oriented Haar–SRM–RMP Compressive Spectrum-Sensing Chain with a Proposed PRH–OSCM–CFAR Detector'

def dt(s):
    return datetime.strptime(s,'%Y-%m-%d').strftime('%d %b %Y').lstrip('0') if s else 'Undated'

def norm(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',unescape(re.sub('<[^>]+>','',s))).lower())

def match(p,w):
    doi=w.get('DOI','').lower()
    if w.get('type')!='proceedings-article' or w.get('update-to') or not re.fullmatch(r'10\.\d{4,9}/[a-z0-9./_():;-]+',doi):
        return
    if SequenceMatcher(None,norm(p['title']),norm((w.get('title') or [''])[0]),autojunk=False).ratio()<.94:
        return
    if not any(norm(a.get('family',''))=='benzater' and (norm(a.get('given','')).startswith('h') or a.get('ORCID','').endswith(ORCID[-19:])) for a in w.get('author',[])):
        return
    if (w.get('issued',{}).get('date-parts') or [[0]])[0][0] in (p['year'],p['year']+1):
        return doi

def test_match():
    p=dict(title='Cooperative recovery with compressed measurements',year=2026)
    w={'title':[p['title']],'author':[dict(given='H. A.',family='Benzater')],'type':'proceedings-article',
       'issued':{'date-parts':[[2027]]},'DOI':'10.1000/123.45'}
    assert match(p,w)==w['DOI']
    for other in ({'title':['Different measurements']},{'author':[]},{'issued':{'date-parts':[[2019]]}},{'type':'journal-article'},{'DOI':''}):
        assert not match(p,{**w,**other})

def watch(records,state):
    pending={k:p for k,p in records.items() if not p.get('doi') and 'conference' in p['type'].lower()}
    if not any(norm(p['title'])==norm(HOLD) for p in records.values()):
        pending['isnib']=dict(title=HOLD,year=2026,venue='ISNIB 2026 · Biskra, Algeria')
    old=state.get('checks',{})
    results={}
    enabled=os.getenv('GITHUB_ACTIONS')=='true' and (os.getenv('GITHUB_EVENT_NAME')!='push' or not STATE.exists())
    # Check public titles only. A candidate is never imported or cited from these searches.
    for k,p in pending.items():
        previous=old.get(k,{})
        if previous.get('title')!=p['title']:previous={}
        results[k]=previous
        if not enabled:continue
        try:
            time.sleep(1.2)
            params={'query.bibliographic':p['title'],'rows':6,'filter':'type:proceedings-article'}
            req=urllib.request.Request('https://api.crossref.org/works?'+urllib.parse.urlencode(params),
                                       headers={'User-Agent':'BenzaterResearchPortfolio/1.0 (+'+BASE+')'})
            with urllib.request.urlopen(req,timeout=10) as f:
                items=json.load(f)['message']['items']
            hits=sorted({x for w in items if (x:=match(p,w))})
            results[k]={'date':STAMP,'title':p['title'],'review':bool(hits)}
            if hits:print('::notice::Proceedings to verify for '+k+' — '+', '.join(hits))
        except Exception as err:
            results[k]=dict(previous,attempt=STAMP,title=p['title'])
            print('::warning::Crossref check deferred for',k,type(err).__name__)
    state['checks']=results
    print('Proceedings watch:',len(pending),'titles,',sum(bool(x.get('date')) for x in results.values()),'checked,',
          sum(bool(x.get('review')) for x in results.values()),'to review')
    return pending

def dashboard(records,stats,state,pending):
    points=''.join(f'<tr><td>{dt(d)}</td><td>{v[0]}</td><td>{v[1]}</td><td>{v[2]}</td></tr>' for d,v in sorted(state['history'].items(),reverse=True))
    titles=[]
    for k,p in sorted(pending.items(),key=lambda a:(a[0] not in ('p15','p16','p24','p25','p26','p27','isnib'),-a[1]['year'],a[0])):
        res=state['checks'][k]
        desc=('Possible match · review needed' if res.get('review') else 'No close match')+' · '+dt(res['date']) if res.get('date') else 'Awaiting first successful check'
        if res.get('attempt'):desc+=' · lookup unavailable on '+dt(res['attempt'])
        label=e(p['title'])
        if k!='isnib':label=f'<a href="{k}.html">{label}</a>'
        titles.append(f'<li><strong>{label}</strong><p>{e(p["venue"])}</p><small>{desc}</small></li>')
    rows=[]
    for k,p in records.items():
        row={a:p.get(a) for a in ('year','type','title','citations','checked','crossref','crossrefDate','doi')}
        row['id']=k
        if k=='p07':row['type']='Book chapter'
        rows.append(row)
    with (P/'impact.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for r in rows:w.writerow({a:("'"+v if isinstance(v,str) and v.startswith(('=','@','-','+')) else v) for a,v in r.items()})
    data=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return f"""
<div class="metricStrip">
<div><b>{stats['citations']}</b>Scholar citations</div><div><b>{stats['h_index']}</b>h-index</div>
<div><b>{stats['i10_index']}</b>i10-index</div><div><b>{len(records)}</b>Catalog records</div></div>
<p class="context"><a href="{SCHOLAR}">Google Scholar profile</a> · {dt(stats['date'])}. The first three figures cover the whole profile. The catalog includes presentations and excludes the unconfirmed ITC submission.</p>
<div class="pair"><section class="panel"><h2>Publications by year</h2>
<p class="context">Select a year to filter the list below.</p><div id="years"></div></section>
<section class="panel"><h2>Profile history</h2><table><thead><tr><th>Date</th><th>Citations</th><th>h</th><th>i10</th></tr></thead>
<tbody>{points}</tbody></table><p class="context">Each new dated Google Scholar snapshot adds a row here.</p><a href="#proceedings">Check proceedings status ↓</a></section></div>
<section class="panel"><h2>Explore the publications</h2>
<div class="controls"><label>Citation source<select id="source"><option value="citations">Google Scholar</option><option value="crossref">Crossref</option></select></label>
<label>Publication type<select id="category"><option value="">All types</option></select></label>
<label>Title<input id="findPaper" type="search" placeholder="Search titles"></label><button id="clear">Clear filters</button><a href="impact.csv" download>Full CSV ↓</a></div>
<p class="context" id="coverage" role="status"></p>
<p class="small">Counts are cumulative at the dates shown. A dash means the source has no recorded count. The two sources overlap and are displayed separately.</p>
<ul id="ranked"></ul><button id="next">Show more papers</button><noscript><a href="./">View the publication archive</a></noscript></section>
<section class="panel" id="proceedings"><div class="kicker">Weekly checks · Crossref</div><h2>Proceedings watch</h2>
<p class="context">The site checks {len(pending)} public titles. A potential match needs a similar title, a matching author and a publication year in the event year or the following year. An unsuccessful search cannot establish whether proceedings are available. Confirm any match before citing it.</p>
<details open><summary>Titles under review ({len(pending)})</summary><ul class="tracking">{''.join(titles)}</ul></details></section>
<script type="application/json" id="paperData">{data}</script><script>{DASH_JS}</script>"""

DASH_JS=r"""
(()=>{
 const el=k=>document.getElementById(k), papers=JSON.parse(el('paperData').textContent);
 const add=(parent,type,text,cls)=>{const a=document.createElement(type);if(cls)a.className=cls;a.textContent=text;parent.append(a);return a};
 let year=0,limit=8;
 for(const c of [...new Set(papers.map(p=>p.type))].sort())add(el('category'),'option',c);
 const years=[...new Set(papers.map(p=>p.year))].sort((a,b)=>b-a);
 function render(){
  const key=el('source').value,date=key==='citations'?'checked':'crossrefDate',cat=el('category').value;
  const q=el('findPaper').value.toLowerCase().trim(),list=papers.filter(p=>(!cat||cat===p.type)&&p.title.toLowerCase().includes(q));
  const counts=[list.length,...years.map(y=>list.filter(p=>p.year===y).length)],max=Math.max(1,...counts.slice(1));
  el('years').replaceChildren();
  [0,...years].forEach((y,i)=>{
   const b=add(el('years'),'button','','yearBar');b.setAttribute('aria-pressed',String(y===year));
   add(b,'span',y||'All');const track=add(b,'span','','meter');add(track,'i','').style.width=(i?100*counts[i]/max:100)+'%';add(b,'b',counts[i]);
   b.onclick=()=>{year=y;limit=8;render();el('years').children[i].focus({preventScroll:true})};
  });
  const selected=list.filter(p=>!year||p.year===year).sort((a,b)=>((b[key]??-1)-(a[key]??-1))||b.year-a.year||a.title.localeCompare(b.title));
  const scored=selected.filter(p=>Number.isFinite(p[key]));
  el('coverage').textContent=(year||'All years')+' · '+selected.length+(selected.length===1?' record · ':' records · ')+scored.length+' with data from '+el('source').selectedOptions[0].textContent;
  el('ranked').replaceChildren();
  for(const p of selected.slice(0,limit)){
   const li=add(el('ranked'),'li',''),box=add(li,'div','');add(box,'a',p.title).href=p.id+'.html';
   add(box,'p',p.year+' · '+p.type+(p[date]?' · '+p[date]:''),'small');
   const score=add(li,'strong',p[key]??'—');score.setAttribute('aria-label',p[key]==null?'Count unavailable':p[key]+' citations');
  }
  if(!selected.length)add(el('ranked'),'li','No matching titles. Try clearing filters.');
  el('next').hidden=selected.length<=limit;
 }
 for(const k of ['source','category','findPaper'])el(k).oninput=()=>{limit=8;render()};
 el('clear').onclick=()=>{year=0;limit=8;el('category').value='';el('findPaper').value='';render()};
 el('next').onclick=()=>{limit+=10;render()};render();
})();
"""


EXTRA=r"""
.metricStrip,.pair,.chapters{display:grid;gap:18px;grid-template-columns:repeat(2,minmax(0,1fr))}
.metricStrip{grid-template-columns:repeat(4,minmax(0,1fr));padding:23px clamp(14px,3vw,36px);background:#0d3447;color:#cdf1ec;border-radius:14px;font-size:.95rem}
.metricStrip b{display:block;color:white;font-size:2rem}.panel{padding:clamp(15px,2.7vw,29px);margin:0 0 20px;overflow-wrap:anywhere}
.panel h2+*{margin-top:12px}.context,.tracking p{color:var(--dim);margin:12px 0 18px;font-size:.93rem}
.yearBar{width:100%;display:grid;grid-template-columns:42px 1fr 27px;gap:12px;font-weight:550;border:0;text-align:left;margin-bottom:4px}
.meter{background:#dce9ed;border-radius:5px;overflow:hidden;height:10px}.meter i{display:block;background:#00897c;height:100%}
.yearBar[aria-pressed=true] .meter i{background:#8ce3ca}.yearBar b{text-align:right}
table{width:100%;text-align:right;font-size:.9rem;border-collapse:collapse}td,th{padding:9px 4px;border-bottom:1px solid var(--line)}td:first-child,th:first-child{text-align:left}
.controls{display:flex;flex-wrap:wrap;gap:13px;align-items:end}.controls label{display:grid;color:var(--dim);font-size:.83rem;font-weight:620;gap:5px;min-width:0}
.controls input,.controls select{height:40px;border:1px solid #bfd0d8;border-radius:6px;padding:6px 26px 6px 10px;color:var(--ink);font-size:.93rem;max-width:100%}.controls a{padding:9px}
#ranked,.tracking{padding:0;list-style:none}#ranked li,.tracking li{border-top:1px solid var(--line);padding:14px 0}
#ranked li{display:grid;grid-template-columns:minmax(0,1fr) 44px;gap:15px}#ranked a{font-weight:600}#ranked strong{text-align:right;font-size:1.2rem}
.tracking p{margin:5px 0}.tracking small{color:#80501c}.chapters{margin-top:20px}.chapters .panel{margin:0;display:flex;flex-direction:column}
.chapters p{margin-bottom:25px}.chapters .actions{margin-top:auto;gap:15px}.chapters a{font-weight:600}.thesis{background:#102f42;color:white}
.thesis p{max-width:790px;color:#e0f3f4;margin:14px 0 19px}.thesis .kicker{color:#89e4cc}.thesis a:not(.btn){color:white}
@media(max-width:760px){.pair,.chapters{grid-template-columns:1fr;gap:0}.chapters .panel{margin:0 0 15px}.metricStrip{grid-template-columns:1fr 1fr}.controls label{width:100%}.controls input,.controls select{width:100%}}
"""
def phd(records):
    cards=[
        ('01','How much of a wide band must each radio measure?',
         'A receiver can sample mixtures of frequencies instead of recording the full band at the Nyquist rate. The research asks how much information about occupied channels survives compression and how cooperation changes the answer.',
         [('p02.html','Cooperative sensing'),('p03.html','Recovery model'),('../playground.html','Compare algorithms')]),
        ('02','How can receivers find the same occupied bands?',
         'The radios observe the same occupied frequencies with different amplitudes and phases. Multivector reduced-set matching pursuit (MRMP) ranks candidate frequencies jointly, fits the data and removes weak candidates. Follow one frame through each iteration.',
         [('p11.html','EUSIPCO paper'),('../mrmp.html','Run MRMP'),('citations.html?work=code-p11','Cite the code')]),
        ('03','When does cooperation hurt?',
         'Averaging receivers can suppress independent noise, but phase differences can also cancel the signal. In the synthetic benchmark at −5 dB with 64 measurements per receiver, mean support F1 rose from 0.618 to 0.883 with aligned receivers. After a 180° rotation at two receivers, it fell from 0.623 to 0.264.',
         [('reproduce.html','Reproduce both cases'),('../vds.html','Vary the phase'),('p06.html','Weighted fusion')]),
        ('04','What changes on a software-defined radio?',
         'Before a recovery algorithm sees the samples, the low-noise amplifier and its matching networks affect the received signal. The hardware study examines the gain and noise figure of a receiver front end. The design tool lets readers explore component choices and tolerances.',
         [('p04.html','LNA study'),('p09.html','Matching trade-offs'),('../lna.html','Explore the design')])]
    body="""<section class="panel thesis"><div class="kicker">PhD · 3 March 2023 – 31 December 2026</div>
    <h2>Cooperative compressed spectrum sensing</h2><p>How can several radios detect weak transmissions when each receiver collects only a fraction of the samples needed to reconstruct an entire band?</p>
    <div class="actions"><a class="btn" href="reproduce.html">Try the experiments</a><a href="https://orcid.org/0009-0006-2533-0315">ORCID record ↗</a></div></section><div class="chapters">"""
    for i,title,desc,links in cards:
        body+=f'<article class="panel"><span class="kicker">Question {i}</span><h2>{e(title)}</h2><p>{e(desc)}</p><div class="actions">'
        body+=''.join(f'<a href="{u}">{e(label)} →</a>' for u,label in links)+'</div></article>'
    return body+"""</div><p class="context">The numerical example comes from the CCSS-Benchmark synthetic pilot with 200 paired test trials. The linked papers describe the experimental hardware and the scope of the measurements.</p>"""

def make_cv(records,stats):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase.pdfmetrics import stringWidth
    path=P/CV
    c=Canvas(str(path),pagesize=A4,invariant=1)
    c.setAuthor(NAME);c.setTitle(NAME+' | Academic curriculum vitae')
    W,H=A4
    ink='#102f42';teal='#006d66';muted='#425e72';line='#cbdee3'
    left=41;right=W-left
    def txt(x,y,s,size=10,color=ink,bold=False,link='',align=False):
        face='Helvetica-Bold' if bold else 'Helvetica'
        width=stringWidth(s,face,size)
        if align:x-=width
        assert x>=left-1 and x+width<=right+1 and y<813,(s,x,width,y)
        c.setFont(face,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,s)
        if link:c.linkURL(link,(x,H-y-3,x+width,H-y+size),relative=0,thickness=0)
    def rule(y,x=left,to=right,col=line):
        c.setStrokeColor(HexColor(col));c.setLineWidth(.8);c.line(x,H-y,to,H-y)
    def para(y,s,x=left,size=10.6,leading=15,bold=False,col=ink):
        for l in simpleSplit(s,'Helvetica-Bold' if bold else 'Helvetica',size,right-x):
            txt(x,y,l,size,col,bold);y+=leading
        return y
    def heading(y,s):
        txt(left,y,s,14,ink,True);rule(y+8)
    def page(n,tag):
        txt(left,37,'ACADEMIC CURRICULUM VITAE',9,teal,True)
        txt(right,37,tag,9,teal,True,align=True)
        rule(48,col=teal)
        rule(786)
        txt(left,804,'lhadjbenzater.github.io',9,teal,True,BASE)
        txt(right,804,'Updated '+dt(STAMP)+'     /     '+str(n)+' of 2',9,muted,align=True)
    def item(y,label,s):
        txt(left,y,label,10,teal,True)
        return para(y,s,x=159)
    page(1,'RESEARCH & TEACHING')
    txt(left,88,NAME+', PhD',26,ink,True)
    txt(left,112,'Lecturer and Research Team Leader',13,teal,True)
    txt(left,131,'Laboratoire Télécommunications, École Militaire Polytechnique, Algiers, Algeria',11,muted)
    txt(left,154,'ORCID 0009-0006-2533-0315',10,teal,True,ORCID)
    txt(215,154,'Google Scholar',10,teal,True,SCHOLAR)
    txt(323,154,'Research profile',10,teal,True,BASE+'papers/impact.html')
    txt(right,154,'GitHub',10,teal,True,'https://github.com/LhadjBENZATER',True)
    heading(190,'Research focus')
    para(218,'I study how several receivers can identify occupied frequency bands from compressed measurements. My work connects joint sparse recovery and detection with RF front-end design and experimental evaluation on software-defined radios.',size=11,leading=16)
    heading(289,'Education')
    item(317,'2023 – 2026','PhD, École Militaire Polytechnique, Algiers. Research on cooperative compressed spectrum sensing. Awarded 31 December 2026.')
    item(359,'2007 – 2013','Master of Science, École Militaire Polytechnique, Algiers.')
    heading(400,'Teaching and academic service')
    item(427,'Teaching','Radar transmitter and receiver theory for engineering students. Seminars on spectrum sensing and compressed sensing.')
    item(470,'Research leadership','Coordination of compressed spectrum sensing research and experimental campaigns with software-defined radios.')
    item(513,'Peer review','Selected journals include IEEE Transactions on Signal Processing, IEEE Transactions on Consumer Electronics, Physica Scripta and Scientific Reports. Conference reviewer for EUSIPCO 2026.')
    item(572,'Membership','Associate Member, Institute of Physics (2026).')
    heading(616,'Recognition')
    item(644,'December 2026','Best Paper Award, Computer Networks Track. International Symposium on iNnovative Informatics of Biskra (ISNIB), Algeria.')
    heading(705,'Research profile')
    txt(left,732,'Google Scholar   /   '+dt(stats['date']),10,muted,True,SCHOLAR)
    txt(left,757,f"{stats['citations']} citations      ·      h-index {stats['h_index']}      ·      i10-index {stats['i10_index']}",13,ink,True)
    c.showPage()
    page(2,'SELECTED OUTPUTS')
    txt(left,80,NAME,17,ink,True)
    txt(right,80,'Full publication archive',10,teal,True,BASE+'papers/',True)
    heading(115,'Selected publications')
    y=142
    for k in ('p04','p20','p11','p06','p02','p03'):
        p=records[k]
        txt(left,y,str(p['year']),11,teal,True)
        y=para(y,p['title'],x=92,size=10.7,leading=13.8,bold=True)
        y=para(y+1,p['authors'],x=92,size=9.3,leading=12.6,col=muted)
        y=para(y,p['venue'],x=92,size=9.3,leading=12.6,col=muted)
        txt(92,y,'doi.org/'+p['doi'],9.4,teal,False,'https://doi.org/'+p['doi'])
        y+=23
    assert y<639,y
    heading(max(y+4,596),'Open software and data')
    y=max(y+4,596)+27
    for a,s,d in [('CCSS-Toolbox','MATLAB and Python tools for cooperative spectrum sensing.',TOOL),
                  ('CCSS-Benchmark','Synthetic receiver data with phase and noise impairments.',BENCH),
                  ('MRMP','Multivector reduced-set matching pursuit in MATLAB.','10.5281/zenodo.24430048')]:
        txt(left,y,a,10.5,ink,True)
        txt(168,y,s,10,ink)
        txt(168,y+15,'doi.org/'+d,9.5,teal,False,'https://doi.org/'+d)
        y+=39
    txt(left,769,'Interactive Telecommunications Lab',10,teal,True,BASE+'lab.html')
    txt(right,769,'Experiments and reproducibility guide',10,teal,True,BASE+'papers/reproduce.html',True)
    c.showPage();c.save()


def produce():
    test_match()
    base=runpy.run_path('build_publications.py')
    records={k:info[0] for k,info in base['citation_records'].items()}
    assert 'p08' not in records
    stats=json.JSONDecoder().raw_decode(Path('dist/publications.js').read_text().split('const scholarStats',1)[1].split('=',1)[1].strip())[0]
    state=json.loads(STATE.read_text()) if STATE.exists() else {}
    state.setdefault('history',{})[stats['date']]=[stats[k] for k in ('citations','h_index','i10_index')]
    pending=watch(records,state)
    STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    make_cv(records,stats)
    from signal_labs import build as build_labs
    build_labs(SITE)
    new=[('impact.html','Research impact','Explore citation counts, publication years and the status of conference proceedings.',dashboard(records,stats,state,pending)),
         ('phd.html','Doctoral research','Laboratoire Télécommunications · École Militaire Polytechnique · Algiers, Algeria',phd(records))]
    links=f'<a href="impact.html">Research impact</a><a href="phd.html">PhD research</a><a href="{CV}">Academic CV (PDF)</a>'
    for name,title,desc,body in new:
        (P/name).write_text(heading(title,desc,name,body).replace('</style>',EXTRA+'</style>',1))
    for name in ['impact.html','phd.html','citations.html','reproduce.html']:
        path=P/name
        path.write_text(path.read_text().replace('</nav></div></header>',links.replace('href="'+name+'"','href="'+name+'" aria-current="page"')+'</nav></div></header>',1))
    path=P/'index.html'
    path.write_text(path.read_text().replace('<a href="citations.html">Citation Center',links+'<a href="citations.html">Citation Center',1))
    home=SITE/'index.html'
    intro='<section class="wrap profile-links" aria-label="Research profile">'+links.replace('href="','href="papers/')+'</section>'
    text=home.read_text().replace('<section id="research"',intro+'<section id="research"',1)
    text=text.replace('<p><strong id="impact">','<p><a style="color:#006962" href="papers/impact.html">Explore citation counts by year and source</a> &nbsp; · &nbsp; <a style="color:#006962" href="papers/impact.html#proceedings">Proceedings watch</a></p><p><strong id="impact">',1)
    assert 'profile-links' in text
    home.write_text(text)
    with (SITE/'style.css').open('a') as css:
        css.write('\nsection.profile-links.wrap{display:flex;gap:12px 30px;flex-wrap:wrap;align-items:center;padding-block:18px;border-bottom:1px solid #c8dadd}section.profile-links a{color:#006962;font-weight:650;text-underline-offset:4px;font-size:1rem}\n')
    from research_atlas import connect
    connect(SITE,records)
    new.extend((file,) for file in ('studio.html','map.html','sdr.html'))
    xml=SITE/'sitemap.xml'
    ET.register_namespace('','http://www.sitemaps.org/schemas/sitemap/0.9')
    tree=ET.parse(xml)
    with (SITE/'sitemap.txt').open('a') as txt:
        for name,*_ in new:
            url=BASE+'papers/'+name
            ET.SubElement(ET.SubElement(tree.getroot(),'url'),'loc').text=url
            txt.write(url+'\n')
    ET.indent(tree)
    tree.write(xml,encoding='utf-8',xml_declaration=True)
    assert (P/CV).read_bytes().startswith(b'%PDF')
    print('Profile generated.',len(records),'records, latest profile snapshot',stats['date'])

def browser_checks():
    """Test the generated Pages artifact in isolation, before a release can go live."""
    from playwright.sync_api import sync_playwright
    from urllib.parse import urlsplit
    import threading, http.server
    from functools import partial
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):pass
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(SITE))) as server,sync_playwright() as pw:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        chrome=shutil.which('google-chrome') or shutil.which('chromium')
        br=pw.chromium.launch(executable_path=chrome)
        t=br.new_page()
        t.set_default_timeout(6000)
        t.route('**/*',lambda r: r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' else r.abort())
        errors=[]
        t.on('pageerror',lambda err:errors.append(str(err)))
        def goto(path):
            r=t.goto('http://127.0.0.1:'+str(server.server_port)+'/'+path)
            assert r.ok,path
        goto('')
        for selector in ('#areas article','#work details','#service article','#results article','#impact'):
            assert t.locator(selector).first.inner_text().strip(),selector
        assert t.locator('#nav a[href="lab.html"]').count()==1
        size=t.locator('#results article').count()
        t.locator('#more').click()
        assert t.locator('#results article').count()>size
        t.locator('#query').fill('MRMP')
        assert t.locator('#results').inner_text().find('MRMP')>=0
        t.locator('#query').fill('')
        t.locator('#kind').select_option('Journal')
        assert t.locator('#results article').count() and all('Journal' in v for v in t.locator('#results article small').all_inner_texts())
        t.locator('#sort').select_option(index=2)
        years=[int(s[:4]) for s in t.locator('#results article small').all_inner_texts()]
        assert years and years==sorted(years)
        goto('papers/impact.html')
        t.select_option('#source','crossref');t.fill('#findPaper','MRMP')
        assert 'MRMP' in t.inner_text('#ranked') and 'Crossref' in t.inner_text('#coverage')
        t.click('#clear');t.locator('.yearBar').nth(1).click()
        assert t.locator('.yearBar').nth(1).get_attribute('aria-pressed')=='true'
        t.set_viewport_size(dict(width=375,height=820))
        for path in ('papers/impact.html','papers/phd.html','papers/citations.html','papers/reproduce.html'):
            goto(path)
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),path
        goto('lab.html')
        t.locator('[data-filter="signals"]').click()
        assert t.inner_text('#counter')=='2'
        assert t.locator('[data-topics="signals"]:visible').count()==2
        goto('cfar.html?step=0&pfa=0.01&seed=856')
        assert t.inner_text('#n0')=='1.000%'
        t.click('#again')
        assert t.input_value('#seed')=='857'
        t.click('#reset')
        assert float(t.inner_text('#n0').rstrip('%'))>1
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        goto('array.html')
        assert t.inner_text('#n0')=='34 / 64'
        t.click('#full')
        assert t.inner_text('#n1')==t.inner_text('#n2')=='12.78°'
        with t.expect_download() as down:
            t.click('#download')
        with down.value.path().open() as data:
            rows=list(csv.reader(data))[1:]
            assert len(rows)==721 and all(r[1]==r[2] for r in rows)
        t.locator('#mask button').first.click()
        assert t.inner_text('#n0')=='63 / 64'
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        print('CA-CFAR calibration, beam pattern, grid selection and CSV passed.')
        from research_atlas import check as check_suite
        check_suite(t,goto)
        br.close();server.shutdown()
        assert not errors,errors
        print('Homepage, publications, citation filters and mobile layouts passed.')

if __name__=='__main__':
    if '--test' in sys.argv:browser_checks()
    else:produce()

