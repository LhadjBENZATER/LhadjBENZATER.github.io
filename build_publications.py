"""Build linked research pages in the Pages staging directory after the existing file copy."""
from pathlib import Path
from html import escape as e
import hashlib,json,re,shutil
src=Path('dist')
out=Path('_site')
folder=out/'papers'
folder.mkdir(exist_ok=True)
root='https://lhadjbenzater.github.io/'
upload='https://github.com/LhadjBENZATER/LhadjBENZATER.github.io/upload/main/dist'
# Stable IDs do not depend on citation rankings or future imports.
mapping=["10.5815/ijitcs.2016.10.06","10.1002/ett.70000","10.1088/1402-4896/ad87bf","10.1007/s00034-025-03316-1","10.1088/1402-4896/ae0bc0","10.1088/1402-4896/ae19aa","10.1007/978-3-031-60632-8_28","Improving Compressed Spectrum Sensing in Cognitive Radio Networks Through Cooperation","10.1109/ic2em63689.2025.11100394","10.1109/ic2em63689.2025.11100941","10.23919/eusipco63237.2025.11226247","10.1109/icaeccs68240.2025.11384779","10.1109/icaeccs68240.2025.11384737","10.1109/icaeccs68240.2025.11384739","Distributed Compressive Spectrum Sensing Implementation in Cognitive Radio Networks","A Low-Power FPGA Implementation of HW-Accelerated DNN for Autonomous Vehicle Traffic Sign Detection","Frequency-Dependent Optimization of Interdigitated Photoconductive Antennas Considering Capacitive Effects","10.1109/icsmacs68968.2026.11628090","10.1109/icsmacs68968.2026.11628492","10.1109/icecet65726.2026.11633053","10.1109/icton71309.2026.11704973","10.1109/icton71309.2026.11705210","10.1109/cistem68888.2026.11807664","Real-Time Random Demodulator Front-End for Sub-Nyquist Spectrum Sensing on Low-Cost SDRs","Real-Time Pattern Recognition Using Machine Learning on FPGA: A Scalable Approach for Video Stream Processing","Novel UAV Datalink Interference Detection and Classification using a DNN Hardware Acceleration on FPGA","Statistical Performance of Logarithmic-Linearization-based CFAR processors in Maritime Radar Scenarios","Dynamic SNR Estimation and Worst-Channel Elimination in Cooperative Compressed Sensing","Sidelobe Suppression and Data Compression","Performance Assessment of Cooperative Spectrum Sensing Based on CNN Model","Multiband Tuning of Photoconductive Antennas through Substrate Thickness Optimization for Terahertz Broadband Applications","Adaptive Impedance Matching in Terahertz Photoconductive Antennas Integrating Analytical Modeling and Full-Wave Simulation","Cooperative Compressed Sensing for Spectrum and Activity Detection","Intelligent Wideband Spectrum Awareness for 5G and Beyond via Dependence-Aware Compressed Sensing","AI Integration to the Compressed Spectrum Sensing Framework","Enhanced Geometric Mean CFAR Processor for Radar Detection in Heavy-Tailed Clutter","Development of an Interactive Framework for Photoconductive Antennas Optimization and Evaluation","Reliability-Aware Cooperative Compressed Spectrum Sensing for Distributed SDR-Based Embedded Systems"]
ideas="""FH/BFSK mixture|Source separation|Interference rejection
Multiple receivers|Compressed samples|Spectrum occupancy
Noisy observations|Cooperative recovery|Active bands
Source and load|LNA matching|SDR noise figure
Laser excitation|Impedance tuning|THz emission
Subbands|Weighted fusion|Sparse recovery
Compressed data|Reconstruction|Band detection
Radio observations|Cooperation|Spectrum sensing
Gain target|Matching design|Noise trade-off
Weibull clutter|Log-t processing|Detection study
Multiple channels|Joint recovery|Occupied bands
Asynchronous nodes|KL divergence|Spectrum sensing
Plate images|FPGA inference|Recognition latency
Radio and video|PetaLinux platform|Composite stream
Distributed radios|Compressed data|Spectrum decision
Sign images|FPGA inference|Power demand
Frequency sweep|Capacitance model|Antenna design
Wideband input|Random modulation|Sensing matrix
Input datasets|FPGA acceleration|MLP inference
Clutter maps|CFAR processing|FPGA evaluation
Four elements|Full-wave analysis|Beam steering
Analytical model|Full-wave analysis|Antenna design
Clutter statistics|Adaptive fusion|CFAR evaluation
Wideband input|Random demodulator|SDR acquisition
Video stream|FPGA processing|Pattern recognition
Datalink signals|FPGA inference|Signal classes
Maritime clutter|Log processing|Statistical analysis
Channel estimates|Channel selection|Joint recovery
Signal structure|Data compression|Sidelobe levels
Multiple sensors|CNN inference|Sensing accuracy
Substrate thickness|Antenna tuning|THz bands
Antenna model|Field simulation|Impedance match
Sparse activity|Joint recovery|Occupied bands
Wideband signals|Dependence model|Spectrum activity
Compressed data|Machine learning|Spectrum sensing
Heavy-tailed clutter|Geometric mean|CFAR evaluation
Design variables|Interactive model|Antenna evaluation
Distributed SDRs|Reliability weights|Band occupancy""".splitlines()
summaries={
1:'Can blind source separation isolate a frequency-hopping signal from interference? The study examines how to identify the desired component after separation.',
2:'Several radios observe the same spectrum. The study combines compressed measurements and cooperation to estimate occupied bands, with software-defined radios used for validation.',
3:'This study examines reduced-set matching pursuit and cooperation between receivers when noise makes individual spectral estimates unreliable.',
4:'The design balances gain and noise figure for an ATF-34143 low-noise amplifier. The authors evaluate its effect on a USRP B210 receiver as part of the full sensing chain.',
5:'How can a photoconductive antenna change its impedance under laser excitation? This work examines a trapezoidal log-periodic geometry for broadband terahertz emission.',
6:'The study combines blind weighting with overlapping subbands to recover sparse spectra. Multiple USRP receivers supply measurements to a central fusion system.',
7:'How do errors in reconstructing a sparse spectrum affect the decision that a band is occupied? This contribution considers both stages of cognitive radio sensing.',
9:'The study examines how the choice of a matching network changes the balance between gain and noise figure in a receiver for compressed sensing.',
11:'Multivector reduced-set matching pursuit (MRMP) can select several frequency bins in one iteration. The study compares it with simultaneous orthogonal matching pursuit and evaluates virtual data synthesis on signals recorded with four USRP B210 radios.',
18:'A random demodulator mixes a wideband input with a pseudorandom sequence before low-rate sampling. The paper examines how different architectures shape the sensing matrix.'}
ready={2,3,4,5,6,7,9,10,12,13,14,18,19,20,21,22,23,24,25,26}
external={1:('Open article at MECS','https://www.mecs-press.org/ijitcs/ijitcs-v8-n10/v8n10-6.html'),11:('Read proceedings PDF','https://eurasip.org/Proceedings/Eusipco/Eusipco2025/pdfs/0002732.pdf')}
css="""*{box-sizing:border-box}body{margin:0;color:#122e46;background:#f7faf9;font:17px/1.55 system-ui,sans-serif}main,nav{width:min(92%,860px);margin:auto}header{background:#0c2942}nav{padding:20px 0;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}nav a{color:white;text-decoration:none}h1,h2{font-family:Georgia,serif;line-height:1.13;font-weight:normal}h1{font-size:clamp(29px,4.4vw,46px);margin:14px 0}h2{font-size:26px}main{margin:44px auto 90px}a{color:#006861;text-underline-offset:4px;overflow-wrap:anywhere}small{font-size:14px;color:#006861;font-weight:650}p{color:#425b70}article{border-top:1px solid #cadbd8;padding:19px 0}article a{font-size:19px;font-weight:600;text-decoration:none}a:hover{text-decoration:underline}pre{white-space:pre-wrap;font-size:14px;overflow-wrap:anywhere;background:#e9f2f1;padding:20px}figure{margin:32px 0;padding:25px 5%;background:#0c2942;color:white;border-radius:12px}figcaption{color:#80e5d3;font-size:14px;letter-spacing:1px}.flow,.actions{display:flex;align-items:center;gap:14px;flex-wrap:wrap}.flow{justify-content:space-between;font-size:19px;margin:18px 0 5px;text-align:center}.flow span{flex:1}.flow b{color:#80e5d3}.actions a,button{background:#006861;color:white;border-radius:6px;text-decoration:none;font:600 16px system-ui;border:none;padding:12px 17px;cursor:pointer}.actions{margin:22px 0}input,select{max-width:100%;font:inherit;padding:10px;margin:6px 0}input{width:100%}button:disabled{opacity:.4}label{display:block;margin:16px 0}footer{margin-top:40px;border-top:1px solid #c9dad9;padding-top:16px}@media(max-width:680px){.flow{flex-direction:column;gap:4px}.flow b{transform:rotate(90deg)}main{margin-top:24px}}"""
(folder/'papers.css').write_text(css)
def page(title,inner,meta=''):
 return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} | H. A. Benzater</title>{meta}<link rel="stylesheet" href="papers.css"><header><nav><a href="../index.html">H. A. Benzater</a><a href="index.html">Publication archive</a></nav></header><main>{inner}<footer><a href="../index.html#publications">Back to portfolio</a></footer></main></html>'''
def read(name):
 return json.JSONDecoder().raw_decode((src/name).read_text().split('=',1)[1].lstrip())[0]
records=read('publications.js')
for p in read('changes.js')['papers']:
 if not any(x['title']==p['title'] or (p['doi'] and x['doi'].lower()==p['doi'].lower()) for x in records):records.append(p)
def authorlist(p):return re.split(r',? and |, ',p['authors'])
def safe(s):return re.sub(r'([&%#_$])',r'\\\1',s.replace('{','').replace('}','').replace(chr(92),'')).replace('–','--').replace('’',"'")
def bib(p,key,i):
 j=p['type']=='Journal'
 kind='article' if j else 'inproceedings' if 'conference' in p['type'].lower() and p['doi'] else 'misc'
 a={'author':' and '.join(authorlist(p)),'title':p['title'],'year':str(p['year'])}
 if j:
  a['journal']=p['venue'].split(',')[0].split(' 99')[0].split(' 100')[0].split(' 45')[0]
  if i in range(1,7):
   v,n,pg=[('8','10','47--55'),('35','11','e70000'),('99','11','115123'),('45','3','2109--2122'),('100','10','105534'),('100','11','115210')][i-1]
   a.update(volume=v,number=n,pages=pg)
 elif kind=='inproceedings':
  a['booktitle']=p['venue'].split(', pp.')[0]
  if i==17:a.update(booktitle=p['venue'].split(',')[0],address='Batna, Algeria',publisher='IEEE')
  if i==7:a.update(booktitle='IoT-Enabled Energy Efficiency Assessment of Renewable Energy Systems and Micro-grids in Smart Cities',series='Lecture Notes in Networks and Systems',volume='983',publisher='Springer')
  m=re.search(r'pp\. (\d+)[–-](\d+)',p['venue'])
  if m:a['pages']='--'.join(m.groups())
 else:a['howpublished']=p['venue']
 if p['doi']:a['doi']=p['doi']
 return '@'+kind+'{Benzater'+key+',\n'+',\n'.join('  '+k+' = {'+('{'+safe(v)+'}' if k=='title' else safe(v))+'}' for k,v in a.items())+'\n}\n'
links={};entries=[];allbib=[];options=[];urls=[]
iceeat = {"doi":"10.1109/ICEEAT69776.2026.11827094","venue":"2026 2nd International Conference on Electrical Engineering and Advanced Technology (ICEEAT), Batna, Algeria, pp. 1–6","authors":"H. Zeraoula, D. Benyahia, M. Lazoul, C. Slimani, H. A. Benzater, and S. Hanfoug","year":2026,"type":"International conference"}
summaries[17] = "We compared antennas with 4, 12, 20 and 30 interdigitated electrodes by combining a circuit model of the gap capacitance with full-wave simulations. The best electrode count depends on the operating frequency. Adding more electrodes does not always increase terahertz output."
for p in records:
 identity=p['doi'].lower() or p['title']
 if identity == iceeat["doi"].lower(): identity = mapping[16]
 i=mapping.index(identity)+1 if identity in mapping else 0
 if i==17:p.update(iceeat)
 key=f'p{i:02}' if i else 'pub-'+hashlib.sha256(identity.encode()).hexdigest()[:12]
 title=p['title']; name=e(title)
 links[title]=key
 if i==7:p.update(year=2024,venue='IC-AIRES 2023 · Lecture Notes in Networks and Systems 983, pp. 333–343, Springer, 2024')
 if i==8:p.update(type='Record under review')
 if i==33:p.update(type='Conference poster')
 if i==29:title+=': Exploring LFM and NLFM in Compressed Sensing for Cooperative Systems';name=e(title)
 if i==8:
  (folder/(key+'.html')).write_text(page(title,f'<small>Record under review</small><h1>{name}</h1><p>The publication details for this conference submission remain unconfirmed.</p>','<meta name="robots" content="noindex">'))
  continue
 url=root+'papers/'+key+'.html';urls.append(url)
 cite=bib(dict(p,title=title),key,i)
 (folder/(key+'.bib')).write_text(cite);allbib.append(cite)
 fields=[('title',title),('publication_date',str(p['year']))]+[('author',a) for a in authorlist(p)]
 if p['doi']:fields.append(('doi',p['doi']))
 fields.append(('journal_title' if p['type']=='Journal' else 'conference_title',p['venue'].split(',')[0] if i not in range(1,7) else cite.split('journal = {')[1].split('}')[0]))
 actions=[];badges=[]
 if p['doi']:actions.append(f'<a href="https://doi.org/{e(p["doi"])}">Publisher record</a>')
 if i in external:
  label,href=external[i];actions=[f'<a href="{href}">{label}</a>']+actions[1 if i==1 else 0:]
 allowed=[('matlab.zip','MATLAB code'),('data.zip','Dataset'),('graphic.png','Graphical abstract')]
 if i in ready:allowed.insert(0,('aam.pdf','Accepted manuscript'))
 options.append((key,title,allowed))
 visual=''
 for suffix,label in allowed:
  filename=key+'-'+suffix; f=src/filename
  if f.is_symlink() or not f.is_file():continue
  with f.open('rb') as stream:
   if not stream.read(8).startswith({'pdf':b'%PDF-','png':b'\x89PNG\r\n\x1a\n','zip':b'PK\x03\x04'}[f.suffix[1:]]):continue
  shutil.copyfile(f,folder/filename)
  badges.append(label)
  if suffix=='aam.pdf':fields.append(('pdf_url',root+'papers/'+filename))
  if suffix=='graphic.png':visual=f'<img style="width:100%" src="{filename}" alt="Graphical abstract for {name}">'
  actions.append(f'<a download href="{filename}">{label}</a>')
 meta=f'<link rel="canonical" href="{url}">'+''.join(f'<meta name="citation_{k}" content="{e(v)}">' for k,v in fields)
 abstract=src/(key+'-abstract.txt')
 summary=e(summaries.get(i,''))
 if abstract.is_file() and not abstract.is_symlink() and abstract.read_text().strip():
  summary='<h2>Abstract</h2>'+e(abstract.read_text().strip())
 if not visual and i:
  visual='<figure><figcaption>RESEARCH OVERVIEW</figcaption><div class="flow">'+'<b aria-hidden="true">→</b>'.join('<span>'+e(x)+'</span>' for x in ideas[i-1].split('|'))+'</div></figure>'
 if i==11 and 'Graphical abstract' not in badges:
  visual+='<figure><figcaption>ESTIMATED COMPUTATIONAL COST · 20 SIMULATED USERS</figcaption><p style="color:white">SOMP · 100%</p><div style="background:#9eb9c3;height:15px"></div><p style="color:white">MRMP · 40.82%</p><div style="background:#76e4cb;width:40.82%;height:15px"></div><br>Relative cost in Section IV of the EUSIPCO paper. The separate radio experiment used up to eight sensing channels.</figure>'
 label=f'{p["year"]} · {e(p["type"])}'
 actions.append(f'<a href="{key}.bib" download>Download BibTeX</a>')
 note='' if p['doi'] else '<p>Conference metadata from the author’s catalogue. Verify the final proceedings details before citing.</p>'
 content=f'''<small>{label}</small><h1>{name}</h1><p>{e(p['authors'])}</p><p>{e(p['venue'])}</p><div>{summary}</div><div class="actions">{''.join(actions)}</div>{visual}<h2>Cite this work</h2>{note}<pre>{e(cite)}</pre><button onclick="navigator.clipboard.writeText(document.querySelector('pre').textContent).then(()=>this.textContent='Copied').catch(()=>this.textContent='Select the citation above')">Copy BibTeX</button>'''
 (folder/(key+'.html')).write_text(page(title,content,meta))
 entries.append((-p['year'],f'<article><small>{label} {" · ".join(badges)}</small><br><a href="{key}.html">{name}</a><br>{e(p["authors"])}<br>{e(p["venue"])}</article>'))
(folder/'all.bib').write_text('\n'.join(allbib))
(folder/'index.html').write_text(page('Publication archive','<h1>Publication archive</h1><p>Explore individual papers, research summaries and available files.</p><div class="actions"><a download href="all.bib">Download all BibTeX</a></div><input type="search" aria-label="Filter papers" placeholder="Search by author, topic, venue or year" oninput="for(let a of document.querySelectorAll(\'article\'))a.hidden=!a.textContent.toLowerCase().includes(this.value.toLowerCase())"><p id="empty" hidden>No matching records</p>'+''.join(x for _,x in sorted(entries))+'<script>document.querySelector("input").addEventListener("input",()=>document.getElementById("empty").hidden=!!document.querySelector("article:not([hidden])"))</script>'))
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+x+'</loc></url>' for x in [root,root+'papers/']+urls)+'</urlset>')
opts=e(json.dumps(options,ensure_ascii=False))
(folder/'files.html').write_text(page('Add research files',f'''<h1>Add research files</h1><p>Only share material cleared for public release. The website and repository history are public. Use the final author manuscript with required notices where permitted. Keep publisher proofs and agreements private.</p><label>Publication<select id="work"></select></label><label>Material<select id="kind"></select></label><p id="info"></p><input aria-label="Choose local file" type="file" id="file"><label><input style="width:auto" type="checkbox" id="ok"> I have the rights to publish this file and have included required credits.</label><button id="save" disabled>Save named copy</button><p id="note" role="status"></p><p>Upload the named copy to <a href="{upload}" target="_blank" rel="noopener">GitHub / dist</a> and commit to main. The next successful build adds it to the paper. Save and upload each file separately. Replace an existing file using the same name. Use a PNG for custom graphics and a plain UTF-8 text file for your own abstract.</p><a href="../edit.html">Return to editor</a><div id="data" hidden data-records="{opts}"></div><script>
const records=JSON.parse(document.getElementById('data').dataset.records),[work,kind,file,ok,save,info,note]=['work','kind','file','ok','save','info','note'].map(id=>document.getElementById(id))
records.forEach(([id,title],i)=>work.add(new Option(id+' · '+title,i)))
function validate(){{save.disabled=!ok.checked||!file.files.length||!file.files[0].name.toLowerCase().endsWith(file.accept)}}
function reset(){{file.accept='.'+kind.value.split('.').pop();file.value='';ok.checked=false;note.textContent='';info.textContent='Target filename · '+records[work.value][0]+'-'+kind.value;validate()}}
function select(){{kind.replaceChildren();for(const [suffix,label] of [...records[work.value][2],['abstract.txt','Author abstract']])kind.add(new Option(label,suffix));reset()}}
work.onchange=select;kind.onchange=reset;file.onchange=ok.onchange=validate;select()
save.onclick=()=>{{let a=document.createElement('a');a.href=URL.createObjectURL(file.files[0]);a.download=records[work.value][0]+'-'+kind.value;a.click();note.textContent='Upload '+a.download+' to GitHub to publish it.';setTimeout(()=>URL.revokeObjectURL(a.href),30000)}}
</script>''','<meta name="robots" content="noindex">'))
def change(file,a,b):
 path=out/file; s=path.read_text()
 assert a in s,a
 path.write_text(s.replace(a,b,1))
change('edit.html','<main>','<main><p><a class="link" href="papers/files.html">Add manuscripts, MATLAB code, data or graphics</a></p>')
change('index.html','<h2>Publications</h2>','<h2>Publications</h2><p><a style="color:#006962" href="papers/index.html">Browse all papers and resources</a> &nbsp; · &nbsp; <a style="color:#006962" download href="papers/all.bib">Download BibTeX collection</a></p>')
change('app.js',"el('h3',row,p.title);",'''const heading=el('h3',row),id=paperLinks.get(p.title)
if(id){let link=el('a',heading,p.title);link.href='papers/'+id+'.html';link.style.cssText='color:inherit;text-decoration:none'
if(id==='p08')row.querySelector('small').textContent='Record under review'
}else heading.textContent=p.title;
''')
change('app.js',"let doi='https://doi.org/'+p.doi","""if(id){el('a',row,id==='p08'?'Record status':'Details & resources').href='papers/'+id+'.html';if(id!=='p08'){row.append(' · ');const bib=el('a',row,'BibTeX');bib.href='papers/'+id+'.bib';bib.download=id+'.bib'}row.append(document.createElement('br'))}
let doi='https://doi.org/'+p.doi""")
change('app.js','function show(){','const paperLinks=new Map('+json.dumps(list(links.items()))+')\nfunction show(){')
change('app.js','function show(){',"""for(const item of papers){
  const key=paperLinks.get(item.title)
  if(key==='p07')Object.assign(item,{year:2024,venue:'IC-AIRES 2023 · LNNS 983, pp. 333–343, Springer, 2024'})
  if(key==='p17')Object.assign(item,"""+json.dumps(iceeat)+""")
  if(key==='p08')item.type='Record under review'
}
function show(){""")

with (folder/'papers.css').open('a') as style:
    style.write('article a{display:block;padding:6px 0}article a+br{display:none}article a:hover{color:#084744}')
with (out/'style.css').open('a') as style:
    style.write('#results h3 a{display:block}#results h3 a:hover{color:#006962!important}')

css_hash = hashlib.sha256((folder/'papers.css').read_bytes()).hexdigest()[:16]
for record in folder.glob('*.html'):
    change('papers/'+record.name, 'href="papers.css"', f'href="papers.css?v={css_hash}"')

# Keep the Search Console verification file at the site root.
shutil.copyfile(src / 'google3330ac2c2726f102.html', out / 'google3330ac2c2726f102.html')
shutil.copyfile(src / 'robots.txt', out / 'robots.txt')

# Optional journal lists in the academic activities section.
change('app.js','for(let [name,body] of entries)', 'for(let [name,body,journals] of entries)')
change('app.js',"el('p',row,body)}","""el('p',row,body)
if(journals?.length){
  const list=el('ul',row);list.className='journal-list'
  for(const journal of journals) el('li',list,journal)
}}""")
with (out/'style.css').open('a') as style:
    style.write('#service .journal-list{grid-column:1/-1;columns:17rem 2;column-gap:2rem;padding-left:1.2rem;line-height:1.5;margin:1rem 0}#service .journal-list li{break-inside:avoid;margin:0 0 .55rem}#service .journal-list li::marker{color:#006962}')
