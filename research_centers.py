"""Static research pages for the portfolio build. No remote data or runtime dependencies."""
import json
import re
from html import escape as esc
from pathlib import Path

BASE = 'https://lhadjbenzater.github.io/'
GH = 'https://github.com/LhadjBENZATER/CCSS-Toolbox'
BENCH = '10.5281/zenodo.25846617'
TOOL = '10.5281/zenodo.25845846'
DEMO_TITLES = {
    'p02':'Cooperative Compressed Spectrum Sensing',
    'p03':'Support Tracking in Compressed Spectrum Sensing',
    'p04':'LNA Gain–Noise Figure Design',
    'p06':'Overlapping-Subband Spectrum Fusion',
    'p11':'MRMP: Multivector Reduced-Set Matching Pursuit',
}
CITE_HTML = """<div class="tools"><input type="search" id="search" aria-label="Search by title, author, year or DOI" placeholder="Search by title, author, year or DOI">
<div id="filters" class="actions" role="group" aria-label="Work type"></div></div>
<div class="layout"><section aria-label="Matching works">
<div class="minor"><span id="count" role="status"></span><button id="bulk" class="quiet">Download results (.bib) ↓</button></div>
<div id="results"></div></section>
<section class="panel detail" id="detail" aria-labelledby="headline"><div class="kicker" id="kind"></div>
<h2 id="headline"></h2><p id="meta"></p><p id="venue" class="muted"></p>
<div id="links" class="actions"></div><p id="warning" class="note" hidden></p>
<div id="tabs" role="group" aria-label="Citation format"></div><pre id="cite" tabindex="0"></pre>
<div class="actions"><button class="primary" id="copy">Copy citation</button><button id="save">Download ↓</button></div>
<p class="muted" id="announce" role="status"></p></section>
<section id="empty" hidden><h2>No matching works</h2><p>Try a shorter title or a DOI without the URL.</p><button id="reset">Clear search and filters</button></section></div>
<noscript><p>For citations without JavaScript, <a href="research.bib">download all BibTeX entries</a>.</p></noscript>"""

def fmt_author(name):
    m = re.match(r'^((?:[A-ZÀ-Ž]\.\s*)+)\s+(.+)$',name.strip())
    if m:
        return m[2]+', '+m[1]
    words=name.split()
    if len(words)>1 and ',' not in name:
        return words[-1]+', '+' '.join(part[0]+'.' for part in words[:-1])
    return name

def record(key, p, names, cite, venue, demos):
    year=str(p['year'])
    title=p['title'].strip()
    doi=p.get('doi','').strip()
    repo=doi.lower().startswith('10.5281/zenodo.')
    journal=p['type']=='Journal'
    label= p['type'] if key!='p07' else 'Book chapter'
    first=[fmt_author(n) for n in names]
    author=first[0] if len(first)==1 else ', '.join(first[:-1])+', & '+first[-1]
    fields=dict(re.findall(r'^\s*([a-z]+) = \{(.*)\},?$',cite,flags=re.M))
    vol,issue,pp=[fields.get(k,'').replace('--','–') for k in ('volume','number','pages')]
    issue=('('+issue+')') if issue else ''
    if journal:
        apa_venue=venue+(', '+vol+issue if vol else '')+(', '+('Article ' if '–' not in pp else '')+pp if pp else '')
        ieee_venue=venue+(', vol. '+vol if vol else '')+(', no. '+fields['number'] if issue else '')
        if pp:
            ieee_venue+=(', pp. ' if '–' in pp else ', Art. no. ')+pp
    elif key=='p07':
        chapter=fields.get('booktitle',venue)
        apa_venue='In '+chapter+' (Vol. '+vol+', pp. '+pp+'). Springer'
        ieee_venue='in '+chapter+', vol. '+vol+', Springer, pp. '+pp
    elif repo:
        apa_venue=p['venue'].replace(', '+year,'')+'. Zenodo'
        ieee_venue=p['venue']+', Zenodo'
    else:
        apa_venue=venue+(' (pp. '+pp+')' if pp else '')
        ieee_venue='in '+venue+(', pp. '+pp if pp else '')
    suffix=' https://doi.org/'+doi if doi else ''
    note=('This DOI identifies the archived presentation on Zenodo.' if repo else
          'Check the final proceedings details before citing this catalogue entry.' if not doi else '')
    who=p['authors'] if len(names)<=6 else names[0]+' et al.'
    when='' if re.search(r'\b'+year+r'\b',ieee_venue) else ', '+year
    return dict(id=key,group='Papers',label=label+' · '+year,authors=p['authors'],title=title,
        venue=p['venue'],doi=doi,paper=key,note=note,guide=key if key in demos else 'resources-'+key,
        BibTeX=cite.strip(),APA=f'{author} ({year}). {title.rstrip(".")}. {apa_venue.rstrip(".")}.'+suffix,
        IEEE=who+', “'+title.rstrip('.')+',” '+ieee_venue.rstrip('.')+when+(', doi: '+doi if doi else '')+'.')

def release(key,title,year,v,doi,guide,repo='',paper='',explorer=''):
    group='Dataset' if key=='benchmark' else 'Software'
    kind='Dataset' if group=='Dataset' else 'Computer software'
    bib=('@misc{Benzater'+key.replace('-','')+str(year)+',\n  author = {Benzater, Hadj Abdelkader},\n'
         '  title = {{'+title+'}},\n  year = {'+str(year)+'},\n  publisher = {Zenodo},\n'
         '  version = {'+v+'},\n  note = {'+kind+', version '+v+'},\n'
         '  doi = {'+doi+'},\n  url = {https://doi.org/'+doi+'}\n}')
    return dict(id=key,group=group,label=f'{group} · {year} · v{v}',authors='Hadj Abdelkader Benzater',
        title=title,venue='Zenodo · '+doi,doi=doi,paper=paper,guide=guide,repo=repo,explorer=explorer,
        note='',BibTeX=bib,APA=f'Benzater, H. A. ({year}). {title} (Version {v}) [{kind}]. Zenodo. https://doi.org/{doi}',
        IEEE=f'H. A. Benzater, “{title},” ver. {v}, Zenodo, {year}, doi: {doi}.')

def heading(name,desc,path,body):
    nav=[('../','Overview'),('../lab.html','Telecommunications Lab'),('./','Publications'),('citations.html','Citations'),('reproduce.html','Reproducibility')]
    links=''.join('<a href="'+url+'"'+(' aria-current="page"' if url==path else '')+'>'+text+'</a>' for url,text in nav)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | Hadj Abdelkader Benzater</title><link rel="canonical" href="{BASE}papers/{path}">
<meta name="description" content="{esc(desc)}"><style>{CSS}</style></head>
<body><header><div class="wrap top"><a class="brand" href="../">{LOGO}<b>H. A. Benzater</b></a><nav aria-label="Research portfolio">{links}</nav></div></header>
<main class="wrap"><div class="intro"><h1>{name}</h1><p>{esc(desc)}</p></div>{body}</main>
<footer class="wrap row"><span>Hadj Abdelkader Benzater · École Militaire Polytechnique</span>
<nav><a href="https://orcid.org/0009-0006-2533-0315">ORCID</a><a href="../lab.html">Lab tools</a><a href="./">Publication archive</a></nav></footer></body></html>"""

def case(name,s,old,new):
    bars=''.join(f'<div class="bar"><span>{k}</span><i><b style="width:{x*100:.1f}%"></b></i><strong>{x:.3f}</strong></div>' for k,x in [('Original',old),('With VDS',new)])
    return f'<section class="case"><h3>{name}</h3><p>Mean support F1</p>{bars}<a href="../benchmark.html?scenario={s}&amp;method=MRMP&amp;m=64&amp;snr=-5&amp;metric=0">Open this experiment →</a></section>'

def reproduce(papers,demos,folder):
    cases=case('All four receivers aligned','phase_0',0.618,0.883)+case('Receivers 2 and 4 rotated by 180°','phase_180',0.623,0.264)
    html=GUIDES.replace('$CASES',cases)
    byid={p['id']:p for p in papers}
    for key,title in DEMO_TITLES.items():
        if key not in demos or key not in byid:continue
        repo,cmd,tag,doi=demos[key]
        html+=f"""<article class="demo" id="{key}"><div><span class="kicker">MATLAB · {esc(tag)}</span><h3>{esc(title)}</h3>
        <p class="muted">Run <code>{esc(cmd)}</code> from the extracted project folder.</p></div>
        <div><div class="actions"><a href="{key}.html">Read paper</a><a href="{esc(repo)}">Source</a><a href="https://doi.org/{esc(doi)}">Archive</a>
        <a href="citations.html?work=code-{key}">Cite code</a></div></div></article>"""
    html+='</div><h2 class="sub">Resources by publication</h2><p class="muted">Each entry lists the files available on this site and any linked MATLAB example.</p><ul id="paperList">'
    for p in papers:
        k=p['id']
        items=[]
        for suffix,label in [('aam.pdf','Manuscript'),('graphic.png','Graphical abstract'),('matlab.zip','MATLAB ZIP'),('data.zip','Dataset')]:
            f=folder/(k+'-'+suffix)
            if f.is_file():items.append(f'<a href="{f.name}">{label}</a>')
        if k in demos:items.append(f'<a href="#{k}">MATLAB example</a>')
        if k in ('p04','p09'):items.append('<a href="../lna.html">LNA design</a>')
        if k=='p11':items.append('<a href="../mrmp.html">MRMP simulator</a>')
        items.append(f'<a href="citations.html?work={k}">Cite</a>')
        html+=f'<li id="resources-{k}"><a href="{k}.html">{esc(p["title"])}</a><div class="muted">{esc(p["label"])} · {" · ".join(items)}</div></li>'
    return html+'</ul>'


def patch(path,anchor,addition):
    s=path.read_text(encoding='utf-8')
    if anchor not in s:raise ValueError(f'Missing link target in {path}: {anchor}')
    path.write_text(s.replace(anchor,addition+anchor,1),encoding='utf-8')

def extend_tool(out,name):
    path=out/(name+'.html')
    s=path.read_text(encoding='utf-8')
    guide,work={
        'ccss':('toolbox','toolbox'),'benchmark':('benchmark','benchmark'),
        'vds':('benchmark','toolbox'),'mrmp':('p11','p11'),'lna':('p04','p04'),
        'rf-sensing':('p04','p04'),'playground':('p11','p11')
    }[name]
    existing=name in ('rf-sensing','playground')
    controls='' if existing else '<button id="hubCopy" type="button">Copy experiment link</button>'
    if name=='benchmark':controls+='<button id="hubCSV" type="button">Export CSV ↓</button>'
    bar=f"""<div id="hubBar" role="group" aria-label="Research resources"><a href="lab.html">Lab tools</a>
<a href="papers/citations.html?work={work}">Cite related work</a>
<a href="papers/reproduce.html#{guide}">Reproducibility</a>
{controls}<span id="hubNote" role="status"></span><input id="hubLink" aria-label="Copy experiment URL" readonly hidden></div>"""
    if '</header>' not in s:raise ValueError('Missing tool header '+name)
    s=s.replace('</header>','</header>\n'+bar,1).replace('</style>',BAR_CSS+'\n</style>',1)
    if not existing:
        marker='})();\n</script>' if name=='vds' else '</script>'
        pos=s.rfind(marker)
        if pos<0:raise ValueError('Missing tool script '+name)
        s=s[:pos]+'\n;'+SHARE.replace('__LAB_TOOL__',name)+'\n'+s[pos:]
    path.write_text(s,encoding='utf-8')

def publish(out, archive, demos):
    folder=out/'papers'
    papers=[record(k,p,a,c,v,demos) for k,(p,a,c,v) in archive.items()]
    papers.sort(key=lambda p:(-int(p['label'].split(' · ')[-1]),p['title']))
    assets=[
        release('benchmark','CCSS-Benchmark: A synthetic dataset for cooperative compressive spectrum sensing under phase mismatch, correlated noise and receiver impairments',2027,'0.1.0',BENCH,'benchmark',explorer='benchmark.html'),
        release('toolbox','CCSS-Toolbox: Cooperative Compressive Spectrum Sensing in MATLAB and Python',2026,'0.1.0',TOOL,'toolbox',GH,'p11','ccss.html')]
    for k,t in DEMO_TITLES.items():
        repo,cmd,version,doi=demos[k]
        assets.append(release('code-'+k,t,2026,version.lstrip('v'),doi,k,repo,k))
    catalogue=assets+papers
    assert len({p['id'] for p in catalogue})==len(catalogue) and 'p08' not in archive
    (folder/'research.bib').write_text('\n\n'.join(p['BibTeX'] for p in catalogue)+'\n',encoding='utf-8')
    data=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    body=CITE_HTML+'<script type="application/json" id="catalog">'+data+'</script><script>'+CITE_JS+'</script>'
    title='Citation Center'
    desc='Search publications, software and data by Hadj Abdelkader Benzater. Copy a reference in BibTeX, IEEE or APA format, or download a bibliography.'
    (folder/'citations.html').write_text(heading(title,desc,'citations.html',body),encoding='utf-8')
    body=reproduce(papers,demos,folder)
    (folder/'reproduce.html').write_text(heading('Reproducibility Center','Reproduce the receiver experiments, check numerical results and find the software behind each paper.','reproduce.html',body),encoding='utf-8')
    for r in papers:
        key=r['id']
        patch(folder/(key+'.html'),'<h2>Cite this work</h2>',
            f'<div class="actions"><a href="citations.html?work={key}">Cite in IEEE, APA or BibTeX</a>'
            f'<a href="reproduce.html#{r["guide"]}">Reproducibility &amp; files</a></div>')
    nav='<a href="citations.html">Citation Center</a><a href="reproduce.html">Reproducibility Center</a>'
    patch(folder/'index.html','<a download href="all.bib">',nav)
    patch(out/'lab.html','<a href="./#publications">Publications</a>',nav.replace('href="','href="papers/'))
    patch(out/'index.html','<div class="ccss-resources">','<div class="soft-links" style="grid-column:1/-1;display:flex;flex-wrap:wrap;gap:1rem">'+nav.replace('href="','href="papers/')+'</div>')
    patch(out/'index.html','<p><strong id="impact">','<div class="soft-links" style="display:flex;flex-wrap:wrap;gap:1rem">'+nav.replace('href="','href="papers/')+'</div>')
    for name in ('benchmark','ccss','mrmp','vds','lna','rf-sensing','playground'):
        extend_tool(out,name)
    print(f'Research centers built from {len(papers)} papers and {len(assets)} archived research outputs.')


LOGO = r"""<svg width="40" height="34" viewBox="0 0 40 34" aria-hidden="true"><path d="M2 15v4m6-10v16m6-22v28m6-20v12m6-17v22m6-15v8m6-5v2" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/></svg>"""

CSS = r""":root{--ink:#102f42;--dim:#516878;--teal:#006c65;--line:#d5e1e7;--orange:#ab4a11;--paper:#f3f7f9;--mono:ui-monospace,Consolas,monospace;font:16px/1.53 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--paper);font-variant-numeric:tabular-nums}
*{box-sizing:border-box}body,h1,h2,h3,p{margin:0}.wrap{width:min(93%,1270px);margin:auto}a{color:var(--teal);text-underline-offset:3px}button,input,select{color:inherit;font:inherit;accent-color:var(--teal);min-width:0}
button,.btn,select{cursor:pointer;font-size:.88rem;font-weight:620;border:1px solid #c6d6de;padding:8px 14px;min-height:39px;border-radius:7px;background:white;text-decoration:none;line-height:1.35}button,.btn{display:inline-flex;justify-content:center;align-items:center;gap:8px}
button:hover,.btn:hover{background-color:#edf6f6}button[aria-pressed=true],.primary,.primary:visited{color:white;background:var(--teal);border-color:var(--teal)}button[aria-pressed=true]:hover,.primary:hover{background:#005852}.quiet{border-color:transparent;color:var(--teal);background:transparent;padding:4px 6px;min-height:34px}
:focus-visible{outline:3px solid #d9861c;outline-offset:4px}[hidden]{display:none!important}
select{appearance:none;padding:6px 27px 6px 9px;min-height:34px;background-image:linear-gradient(45deg,transparent 50%,#496172 50%),linear-gradient(135deg,#496172 50%,transparent 50%);background-position:calc(100% - 14px) center,calc(100% - 9px) center;background-size:5px 5px;background-repeat:no-repeat}
.top,.row,.brand,nav{display:flex;align-items:center;gap:12px}.top,.row,nav{flex-wrap:wrap}.top,.row{justify-content:space-between}header{background:white;border-bottom:1px solid var(--line)}.top{padding:15px 0}.brand{color:inherit;text-decoration:none;font-size:1.34rem;letter-spacing:-.035em}.brand span{color:var(--dim);font-size:.96rem;letter-spacing:0;font-weight:570;border-left:1px solid #c5d5dc;padding-left:15px;margin-left:3px}.brand svg{color:var(--teal);flex:none}nav a{font-size:.9rem;font-weight:600;text-decoration:none}nav a:hover,.brand:hover span{text-decoration:underline}nav{gap:18px}h1{letter-spacing:-.045em;line-height:1.15;font-size:clamp(2rem,3.35vw,2.8rem)}h2{letter-spacing:-.023em;font-size:1.21rem;line-height:1.3}h3{font-size:1rem;line-height:1.4}.small{font-size:.85rem;color:var(--dim)}footer{font-size:.9rem;color:var(--dim);padding:25px 0 32px}
@media(max-width:720px){nav{gap:12px}.top{gap:10px;padding:12px 0}.brand{font-size:1.09rem;gap:7px}.brand span{font-size:.86rem;padding-left:10px}.brand svg{width:30px;height:28px}nav a,nav button{font-size:.82rem}.wrap{width:93%}h2{font-size:1.11rem}}
body{min-height:100vh}.wrap{max-width:1140px}nav a[aria-current]{color:var(--ink);border-bottom:2px solid #078378}
.intro{padding:38px 0 24px}.intro p{max-width:760px;font-size:1.05rem;color:var(--dim);margin-top:12px}
h1{font-size:clamp(2rem,4vw,3rem)}h2{font-size:1.36rem;line-height:1.32}h3{font-size:1.05rem}
.kicker{font-weight:700;color:var(--teal);font-size:.73rem;text-transform:uppercase;letter-spacing:.105em;display:block;margin-bottom:9px}
.panel{background:white;border:1px solid var(--line);border-radius:13px;box-shadow:0 4px 14px #18344805}
.tools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:18px}#search{flex:1 1 260px;border:1px solid #b2c8d1;border-radius:8px;padding:10px 14px;background:white}
#results{display:grid;gap:7px;max-height:65vh;overflow:auto;scrollbar-width:thin;align-content:start;padding:5px;margin:0 -5px}
.layout{display:grid;grid-template-columns:minmax(0,43fr) minmax(0,57fr);gap:26px;align-items:start}
.record{width:100%;display:block;text-align:left;line-height:1.43;border:1px solid var(--line);border-radius:9px;padding:13px 15px;font-size:.96rem;font-weight:615}
.record .kind{display:block;font-size:.76rem;color:var(--dim);font-weight:500;margin-bottom:5px}
.record[aria-pressed=true]{background:#e2f3ef;color:#074141;border-color:#258e81;box-shadow:inset 4px 0 #00746a}
.record[aria-pressed=true] .kind{color:#00665c}.record[aria-pressed=true]:hover{background:#e2f3ef}
.minor,.muted{color:var(--dim);font-size:.89rem}.minor{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:7px}
.minor button{font-size:.85rem}.detail{padding:clamp(15px,3vw,27px);overflow-wrap:anywhere}.detail h2{margin-bottom:10px}
.detail p+p{margin-top:7px}.actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.detail .actions{margin:16px 0 0}.actions a{font-weight:620;font-size:.9rem}
pre{font-family:var(--mono);font-size:.86rem;line-height:1.65;color:#152f41;background:#f3f7fa;overflow-wrap:anywhere;white-space:pre-wrap;padding:16px;border-radius:8px;margin:13px 0}
#cite:not(.code){font-family:inherit;font-size:1rem;line-height:1.65}
#tabs{display:flex;flex-wrap:wrap;gap:7px;margin-top:21px;padding-top:18px;border-top:1px solid var(--line)}
.actions button,.actions .btn{padding:9px 13px}.note{padding:10px 13px;border-left:3px solid #bc692c;background:#fff7ec;color:#6e381a;font-size:.9rem;margin-top:14px}
#announce{color:var(--teal);font-weight:570;min-height:24px;margin-top:7px}
.sub{margin:27px 0 12px}.guide{padding:clamp(18px,3vw,30px);margin-bottom:18px;scroll-margin-top:14px}
.guide:target,article:target{outline:2px solid #108579;outline-offset:3px}
.guide p{margin:10px 0 15px;max-width:82ch}.guide details{border-top:1px solid var(--line);margin-top:18px;padding-top:14px}
summary{cursor:pointer;color:var(--teal);font-weight:650}.guide li{margin:7px 0}code{font-family:var(--mono);overflow-wrap:anywhere}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}
.case{border-radius:9px;background:var(--paper);padding:16px 20px}.case p{font-size:.86rem;color:var(--dim);margin:3px 0 0}
.bar{display:flex;align-items:center;gap:9px;font-size:.83rem;margin-top:9px}.bar i{background:#dfe7ec;border-radius:3px;flex:1;overflow:hidden}.bar i b{height:10px;display:block;background:#5162a3}.bar:last-of-type i b{background:#00786c}.bar span{width:69px}
.case>a{display:inline-block;margin-top:15px;font-size:.92rem;font-weight:650}
.guide .actions{gap:12px 18px}.guide h3{margin:12px 0 6px}.guide .actions a:first-child{text-decoration:none}
.ledger{overflow:hidden}.demo{border-top:1px solid var(--line);display:grid;grid-template-columns:1fr minmax(210px,34%);padding:19px 23px;align-items:center;gap:8px 22px;scroll-margin-top:50px}
.demo:first-child{border:0}.demo p{margin-top:5px}.demo code{font-size:.86rem}.demo .actions{margin-top:8px}
#paperList{padding:0;margin:0;list-style:none}#paperList>li{padding:12px 0;border-bottom:1px solid var(--line)}#paperList a{font-weight:570}
footer{margin-top:24px!important;border-top:1px solid var(--line)}
@media(max-width:760px){.intro{padding:25px 0 19px}.intro p{font-size:.98rem}.layout,.pair,.demo{grid-template-columns:100%;gap:12px}#results{max-height:222px}.record{padding:10px 12px;font-size:.89rem}.record .kind{margin-bottom:3px}.tools{gap:7px}.tools button{padding:6px 10px;font-size:.82rem}.tools #search{flex-basis:100%}.guide .actions{gap:11px}.demo{padding:15px}pre{font-size:.8rem}.detail h2{font-size:1.13rem}.top nav{gap:8px 14px}.intro h1{font-size:1.9rem}}
@media print{header,footer,.tools,.actions,#results,.layout>section:first-child,#tabs,.minor,button,#announce{display:none!important}.layout{display:block}.panel{border:none;box-shadow:none}.guide,.case,.demo,pre{break-inside:avoid}}
"""

GUIDES = r"""<section class="panel guide" id="benchmark">
<span class="kicker">01 &nbsp; CCSS-Benchmark · v0.1.0 &nbsp; / &nbsp; 200 paired test trials</span>
<h2>When does receiver averaging hurt?</h2>
<p>Start with four receivers, six occupied bins out of 128, 64 measurements per receiver and −5 dB nominal SNR. Compare MRMP before and after virtual data synthesis (VDS) on the same simulated frames. VDS averages the other three receivers for each output.</p>
<div class="pair">$CASES</div>
<p>With aligned phases the signals add coherently. Reversing two phases causes partial cancellation. The method knows the number of occupied bins. The results describe the synthetic pilot.</p>
<div class="actions"><a class="btn primary" href="https://zenodo.org/records/25846617/files/CCSS-Benchmark_v0.1.0.zip?download=1">Download data · 48.8 MB ↓</a><a href="citations.html?work=benchmark">Cite dataset</a><a href="p11.html">MRMP paper</a><a href="../vds.html?count=4&amp;angle=180&amp;rho=0&amp;seed=2027">Inspect phase cancellation</a></div>
<details><summary>Verify the data in Python or MATLAB</summary>
<p>Extract the archive and open its root folder. The offline file <code>CCSS-Benchmark.html</code> shows the precomputed test results. For independent verification, use Python 3.12 in a fresh virtual environment.</p>
<pre>python -m pip install -r code/requirements.txt
python code/quickstart.py
python code/verify.py</pre>
<p>The verifier checks 439 base draws, 3,951 silent scores, 233,280 scored masks and 972 paired summaries. In <code>results/summary.csv</code>, filter to test, MRMP, 64 measurements and −5 dB. Compare <code>phase_0</code> with <code>phase_180</code>. Keep development, calibration and test draws separate.</p>
<p>For a MATLAB check, run the following from the extracted folder.</p>
<pre>addpath('code',fullfile('code','matlab'))
check_benchmark</pre><p class="muted">Data and documentation under CC BY 4.0. Code under MIT with upstream notices.</p></details>
<details><summary>Check false alarms with correlated receiver noise</summary><p>For a 5% target and noise correlation 0.6, a threshold calibrated for independent noise flags 126 of 200 silent frames. Matching the calibration to the noise reduces that to 9 of 200. On active frames at −5 dB the detection rate drops from 100% to 88.5%. The detector uses the original receiver data independently of the recovery algorithm.</p>
<a href="../benchmark.html?scenario=correlated&amp;method=MRMP&amp;m=64&amp;snr=-5&amp;metric=0">Check both thresholds →</a></details>
</section>
<section class="panel guide" id="toolbox">
<span class="kicker">02 &nbsp; CCSS-Toolbox · v0.1.0 &nbsp; / &nbsp; 100 paired trials</span>
<h2>Rebuild the receiver phase study</h2>
<p>The toolbox pilot uses a separate set of synthetic draws. At −5 dB, mean MRMP support F1 changes from <strong>0.602 to 0.873</strong> for aligned receivers and from <strong>0.608 to 0.300</strong> when two receivers reverse phase.</p>
<div class="actions"><a class="btn primary" href="../ccss.html?method=MRMP&amp;metric=f1&amp;snr=-5">Open phase study →</a><a href="https://doi.org/10.5281/zenodo.25845846">Archived code</a><a href="https://github.com/LhadjBENZATER/CCSS-Toolbox">GitHub</a><a href="citations.html?work=toolbox">Cite software</a></div>
<details><summary>Run tests and regenerate the 100-trial report</summary>
<p>Use Python 3.10 or later in a fresh environment. Run these commands from the extracted toolbox root.</p>
<pre>python -m pip install numpy scipy
python -m unittest discover -s tests -v
python -m ccss.pilot --out runs/pilot --seed 20261231 --trials 100
python -m examples.build_report runs/pilot</pre>
<p>Compare <code>runs/pilot/summary.csv</code> with <code>results/summary.csv</code>. Open <code>runs/pilot/CCSS_Phase_Study.html</code> for the regenerated report.</p>
<p>In MATLAB, run the fixture check and the shorter demonstration from the same root.</p>
<pre>check_ccss
scores = demo_ccss_toolbox();</pre>
<p>The MATLAB demo uses 20 paired trials and a different random-number generator. Use the shared fixture for agreement across languages.</p></details>
</section>
<h2 class="sub">MATLAB examples by paper</h2><p class="muted" style="margin-bottom:14px">These examples illustrate the methods using synthetic or analytical inputs. See each repository for the scope of the example and its MATLAB requirements.</p><div class="panel ledger">
"""

CITE_JS = r"""(()=>{
'use strict';
const g=id=>document.getElementById(id),all=JSON.parse(g('catalog').textContent);
let current,style='BibTeX',filter='All',found=[];
const slug=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
function download(name,data){
 const a=document.createElement('a');
 a.download=name;a.href=URL.createObjectURL(new Blob([data],{type:name.endsWith('.bib')?'application/x-bibtex;charset=utf-8':'text/plain;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
function button(text,action){
 const b=document.createElement('button'); b.type='button';b.textContent=text;b.onclick=action;return b
}
function link(text,url){
 const a=document.createElement('a');a.href=url;a.textContent=text;g('links').append(a);
}
function address(){
 const url=new URL(location.href);
 url.searchParams.set('work',current.id);url.searchParams.set('style',style);
 try{history.replaceState(null,'',url)}catch{}
}
function present(){
 if(!current)return;
 g('cite').classList.toggle('code',style==='BibTeX');g('cite').textContent=current[style];
 for(const b of g('tabs').children)b.setAttribute('aria-pressed',String(b.textContent===style));
 g('announce').textContent='';
}
function choose(p,write=true){
 current=p;g('detail').hidden=!p;g('empty').hidden=!!p;
 if(!p)return;
 for(const b of g('results').children)b.setAttribute('aria-pressed',String(b.dataset.id===p.id));
 g('headline').textContent=p.title;g('meta').textContent=p.authors;g('kind').textContent=p.label;
 g('venue').textContent=p.venue;g('warning').textContent=p.note;g('warning').hidden=!p.note;
 g('links').replaceChildren();
 if(p.doi)link('DOI ↗','https://doi.org/'+p.doi);
 if(p.paper)link('Paper & resources',p.paper+'.html');
 if(p.guide)link('Reproduce','reproduce.html#'+p.guide);
 if(p.repo)link('Code ↗',p.repo);
 if(p.explorer)link('Experiment','../'+p.explorer);
 present();if(write)address();
}
function draw(select=null,write=true){
 const q=slug(g('search').value).split(/\s+/).filter(Boolean);
 found=all.filter(p=>(filter==='All'||p.group===filter)&&q.every(w=>slug([p.title,p.authors,p.venue,p.label,p.doi,p.id].join(' ')).includes(w)));
 for(const b of g('filters').children) b.setAttribute('aria-pressed',String(b.dataset.group===filter));
 g('count').textContent=found.length+' of '+all.length+' works';
 g('bulk').disabled=!found.length;
 g('results').replaceChildren(...found.map(p=>{
   const b=button(p.title,()=>choose(p));b.className='record';b.dataset.id=p.id;
   const hint=document.createElement('span');hint.className='kind';hint.textContent=p.label;b.prepend(hint);
   return b;
 }));
 choose(found.find(p=>p.id===select)||found[0],write);
 const hit=g('results').querySelector('[aria-pressed=true]');
 if(hit)g('results').scrollTop=hit.offsetTop-g('results').firstChild.offsetTop;
}
function start(){
 const query=new URLSearchParams(location.search),fmt=query.get('style');
 style=['APA','IEEE','BibTeX'].includes(fmt)?fmt:'BibTeX';filter='All';g('search').value='';draw(query.get('work'),false);
}
for(const label of ['All','Papers','Software','Dataset']){
 const b=button(label,()=>{filter=label;draw()});b.dataset.group=label;g('filters').append(b);
}
for(const format of ['BibTeX','IEEE','APA'])g('tabs').append(button(format,()=>{style=format;present();address()}));
g('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(current[style]);g('announce').textContent=style+' citation copied.'}
 catch{const r=document.createRange();r.selectNodeContents(g('cite'));getSelection().removeAllRanges();getSelection().addRange(r);g('announce').textContent='Citation selected. Use Ctrl+C or ⌘C.'}
};
g('save').onclick=()=>download('Benzater-'+current.id+(style==='BibTeX'?'.bib':'-'+style+'.txt'),current[style]+'\n');
g('bulk').onclick=()=>download('Benzater-'+filter+'.bib',found.map(p=>p.BibTeX).join('\n\n')+'\n');
g('search').oninput=()=>draw();
g('reset').onclick=()=>{g('search').value='';filter='All';draw();g('search').focus()};
window.addEventListener('popstate',start);start();
})();
"""

SHARE = r"""/* The controls on the current tool define all permitted values. */
(()=>{
'use strict';
const page='__LAB_TOOL__', get=id=>document.getElementById(id);
const query=new URLSearchParams(location.search), is=(key,v)=>query.get(key)===v;
const ids={
  benchmark:['method','scenario','m','metric','snr'],
  mrmp:['c','m','s','rule'],
  ccss:['metric'],
  vds:['count','angle','rho','shots','seed','receiver'],
  lna:['bias','freq','target','next','inBranch','outBranch','ql','qc','tl','tc','cp','esl','via','temp','gmin','nmax','count']
}[page];
const at=(k,last,def)=>{const n=Number(query.get(k));return query.has(k)&&Number.isInteger(n)&&n>=0&&n<=last?n:def};
function assign(el,key){
  const v=query.get(key);
  if(!el||v===null||!v.trim()||v.length>60)return;
  if(el.tagName==='SELECT'){
    if([...el.options].some(o=>o.value===v&&!o.disabled))el.value=v;
    return;
  }
  const old=el.value;
  if(!/^-?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(v)||!Number.isFinite(Number(v)))return;
  el.value=v;
  if(el.value===''||+el.value!==+v||!el.validity.valid)el.value=old;
}
const parameters=()=>{
 const q=new URLSearchParams();
 for(const id of ids) {
   const el=get(id);
   if(el&&el.value!==''&&el.validity.valid)q.set(id,el.value);
 }
 if(page==='mrmp'){q.set('input',mix?'vds':'raw');q.set('iteration',index+1);q.set('bin',bin)}
 if(page==='ccss'){q.set('method',method);q.set('snr',grid[point])}
 if(page==='vds'){q.set('matrix',kind);q.set('row',row);q.set('col',col)}
 if(page==='lna'){
   if(mode==='Manual'){q.set('re',current.s[0]);q.set('im',current.s[1])}
   if(mode==='Minimum NF')q.set('minimum','1');
   for(const el of document.querySelectorAll('#bom select[data-part]'))q.set('part'+el.dataset.part,el.value);
 }
 return q;
};
function restore(){
 if(!ids.some(id=>query.has(id))&&!['method','snr','input','iteration','bin','matrix','re','minimum'].some(k=>query.has(k)))return;
 if(page==='lna'){
   assign(get('bias'),'bias');setup();assign(get('freq'),'freq');setup();
   ids.slice(2).forEach(k=>assign(get(k),k));
   select(is('minimum','1')?0:Math.round((+get('target').value-P.nf)*100));
   if(query.has('re')&&query.has('im')){
     const a=Number(query.get('re')),b=Number(query.get('im'));
     if(Number.isFinite(a)&&Number.isFinite(b)&&Math.hypot(a,b)<=.995)manual([a,b]);
   }
   let fixed=false;
   for(const el of document.querySelectorAll('#bom select[data-part]')){
     const i=Number(el.dataset.part),old=el.value;
     assign(el,'part'+i);
     if(el.value!==old){chosen[i]=+el.value;fixed=true}
   }
   if(fixed)setStrategy('Fixed E24');
   refreshPractical();
   return;
 }
 for(const k of ids){
   if(k==='receiver')render();
   assign(get(k),k);
 }
 if(page==='benchmark')update();
 if(page==='vds'){
   const n=+get('count');
   row=at('row',n-1,0);col=at('col',n-1,1);kind=is('matrix','input')?'input':'output';render();
 }
 if(page==='mrmp'){
   mix=is('input','vds')?1:0;compute();
   index=Math.max(0,at('iteration',runs[mix].trace.length,1)-1);
   render();inspect(at('bin',127,bin));
 }
 if(page==='ccss'){
   method=is('method','SOMP')?'SOMP':'MRMP';metric=get('metric').value;
   const n=grid.findIndex(x=>String(x)===query.get('snr'));if(n>=0)point=n;
   draw();
 }
}
restore();
const share=get('hubCopy'),manualUrl=get('hubLink'),status=get('hubNote');
const baseURL='https://lhadjbenzater.github.io/'+page+'.html';
function saveState(){
 const q=parameters().toString();
 if(location.protocol==='https:'||location.protocol==='http:'){
   if(location.search.slice(1)!==q)try{history.replaceState(null,'',location.pathname+'?'+q+location.hash)}catch{}
 }
 status.textContent='';manualUrl.hidden=true;
}
let frame=0;
const schedule=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(saveState)};
for(const ev of ['change','input','click','keydown'])document.addEventListener(ev,e=>{
 if(e.target.closest('#hubBar')||e.target.closest('a')||e.target.closest('dialog'))return;
 if(e.target.matches('select,input,button')||e.target.closest('button,#chart,#curve,#plot,canvas,svg,[data-part]'))schedule();
});
share.onclick=async()=>{
 if(ids.some(id=>get(id)&&(!get(id).validity.valid||get(id).value===''))){
   status.textContent='Check the inputs before copying.';return;
 }
 const link=baseURL+'?'+parameters().toString();
 try{await navigator.clipboard.writeText(link);status.textContent='Experiment link copied.'}
 catch{manualUrl.hidden=false;manualUrl.value=link;manualUrl.focus();manualUrl.select();status.textContent='Select and copy this link.'}
};
if(page==='benchmark'){
 get('hubCSV').onclick=()=>{
 const m=get('m').value, met=+get('metric').value, scenario=get('scenario').value, method=get('method').value;
 const rows=['version,split,trials,method,case,m,snr_db,metric,original,vds,delta,paired_se,pd_frozen,pd_matched,doi'];
 for(const snr of dbs){
   const v=results[[m,method,scenario,snr].join('/')];
   rows.push(['0.1.0','test',200,method,scenario,m,snr,['support_f1','exact','gated_f1'][met/4],...v.slice(met,met+4),v[12],v[13],'10.5281/zenodo.25846617'].join(','));
 }
 const a=document.createElement('a');a.download='CCSS-'+method+'-'+scenario+'-m'+m+'.csv';
 a.href=URL.createObjectURL(new Blob([rows.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
 };
}
})();
"""

BAR_CSS = r"""#hubBar{color:#123749;font:600 14px/1.4 system-ui,Arial,sans-serif;display:flex;align-items:center;justify-content:flex-end;flex-wrap:wrap;gap:8px 17px;width:min(94%,1240px);margin:12px auto 0}
#hubBar a{color:#00675f;text-decoration:underline;text-underline-offset:3px;font:inherit}#hubBar a:hover{text-decoration-thickness:2px}
#hubBar button{margin:0;min-height:36px;display:inline-flex;align-items:center;font:inherit;cursor:pointer;padding:7px 12px;background:white;border:1px solid #a9c3ca;border-radius:7px;color:#07504e}
#hubBar button:hover{background:#dbf3ed}#hubBar #hubCopy{background:#00675f;color:white;border-color:#00675f}#hubBar #hubCopy:hover{background:#07534d}#hubBar button:focus-visible{outline:3px solid #dc8217;outline-offset:3px}
#hubBar input{width:100%;background:white;color:#123749;padding:7px}#hubBar input[hidden],#hubNote:empty{display:none}#hubNote{color:#00675f}
@media(max-width:660px){#hubBar{justify-content:flex-start;font-size:13px;gap:7px 13px}}@media print{#hubBar{display:none}}
"""
