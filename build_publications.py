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
css+='''
main p,main h1{overflow-wrap:anywhere}
.extended p{line-height:1.65}
.display-equation>div{min-width:0}
@media(max-width:420px){#eq-2>div{overflow-x:auto;padding-block:8px}}
.display-equation math{flex:none}
.plots>div{min-width:0}
@media(max-width:420px){#eq-2{grid-template-columns:1fr;row-gap:5px}#eq-2>span{text-align:right}#eq-2>div{justify-content:safe center}}
.extended sub,.extended sup{line-height:0}
.display-equation{margin:20px 0;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;column-gap:9px;color:#0c2942;font-family:Georgia,serif;padding:12px 0;border-block:1px solid #cbdcd9}
.display-equation>div{font-size:1.08em;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:8px 22px}
.display-equation>div>span{white-space:nowrap}
.display-equation math{font-family:math;font-size:1.07em}
.extended figure{background:white;color:#173247;border:1px solid #cbdcd9;padding:14px 12px;margin:26px 0}
.extended img{width:100%;height:auto;display:block}
.extended figure a{display:block}
.extended figcaption{color:#344e63;letter-spacing:normal;font-size:15px;border-top:1px solid #dfebe9;margin-top:13px;padding:12px 3px 2px}
.plots{display:grid;gap:14px;grid-template-columns:1fr 1fr;text-align:center;font-size:14px}
.plots span{display:block;margin-top:6px}
@media(max-width:700px){.plots{grid-template-columns:1fr}.display-equation>div{font-size:1em}.extended figure{padding:9px 6px}}
@media(max-width:410px){.display-equation>div{font-size:0.92em}.display-equation math{font-size:1em}}
@media print{.extended figure,.display-equation{break-inside:avoid}}
'''
(folder/'papers.css').write_text(css)
def page(title,inner,meta=''):
 return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} | H. A. Benzater</title>{meta}<link rel="stylesheet" href="papers.css"><header><nav><a href="../">H. A. Benzater</a><a href="./">Publication archive</a></nav></header><main>{inner}<footer><a href="../#publications">Back to portfolio</a></footer></main></html>'''
def read(name):
 return json.JSONDecoder().raw_decode((src/name).read_text().split('=',1)[1].lstrip())[0]
records=read('publications.js')
for p in read('changes.js')['papers']:
 if not any(x['title']==p['title'] or (p['doi'] and x['doi'].lower()==p['doi'].lower()) for x in records):records.append(p)
def authorlist(p):return re.split(r',? and |, ',p['authors'])
def safe(s):return re.sub(r'([&%#_$])',r'\\\1',s.replace('{','').replace('}','').replace(chr(92),'')).replace('–','--').replace('’',"'")
# Treat commas within journal and conference names as part of the name.
venues = {
 1: 'International Journal of Information Technology and Computer Science',
 2: 'Transactions on Emerging Telecommunications Technologies',
 3: 'Physica Scripta', 4: 'Circuits, Systems, and Signal Processing',
 5: 'Physica Scripta', 6: 'Physica Scripta',
 7: 'IC-AIRES 2023',
 11: 'European Signal Processing Conference (EUSIPCO)',
 17: '2026 2nd International Conference on Electrical Engineering and Advanced Technology (ICEEAT)',
 20: '2026 6th International Conference on Electrical, Computer and Energy Technologies (ICECET)',
 23: '2026 International Conference on Electrical Sciences and Technologies in Maghreb (CISTEM)',
 33: 'ISSPA 2025',
}
for ids, venue_name in [
 ((9, 10), 'International Conference on Electronics, Energy and Measurement (IC2EM)'),
 ((12, 13, 14), '2025 2nd International Conference on Advances in Electronics, Control and Communication Systems (ICAECCS)'),
 ((18, 19), 'International Conference on Speech, Multimodal and Advanced Communication Systems (ICSMACS)'),
 ((21, 22), '2026 26th International Conference on Transparent Optical Networks (ICTON)'),
 ((29, 30, 32), '4th International Conference on Electrical Engineering (CEE2025)'),
]:
 venues.update(dict.fromkeys(ids,venue_name))

def venue_for(p,i):
 if i in venues:return venues[i]
 if p['type']=='Journal':return re.split(r', (?:vol[.]? |pp[.]? |[0-9])',p['venue'],maxsplit=1,flags=re.I)[0]
 return p['venue'].split('),')[0]+')' if '),' in p['venue'] else p['venue'].split(',')[0]

# These are Zenodo identifiers, not DOIs assigned by a proceedings publisher.
repository = {28:'10.5281/zenodo.18173936',29:'10.5281/zenodo.18174323',33:'10.5281/zenodo.18174481'}
repo_ids = {doi:key for key,doi in repository.items()}
cee_title = mapping[28]+': Exploring LFM and NLFM in Compressed Sensing for Cooperative Systems'
def bib(p,key,i):
 j=p['type']=='Journal'
 kind='article' if j else 'inproceedings' if 'conference' in p['type'].lower() and p['doi'] and i not in repository else 'misc'
 a={'author':' and '.join(authorlist(p)),'title':p['title'],'year':str(p['year'])}
 if j:
  a['journal']=venue_for(p,i)
  if i in range(1,7):
   v,n,pg=[('8','10','47--55'),('35','11','e70000'),('99','11','115123'),('45','3','2109--2122'),('100','10','105534'),('100','11','115210')][i-1]
   a.update(volume=v,number=n,pages=pg)
 elif kind=='inproceedings':
  a['booktitle']=venue_for(p,i)
  if i==17:a.update(address='Batna, Algeria',publisher='IEEE')
  if i==7:a.update(booktitle='IoT-Enabled Energy Efficiency Assessment of Renewable Energy Systems and Micro-grids in Smart Cities',series='Lecture Notes in Networks and Systems',volume='983',publisher='Springer')
  m=re.search(r'pp\. (\d+)[–-](\d+)',p['venue'])
  if m:a['pages']='--'.join(m.groups())
 else:a['howpublished']=('Conference poster, ' if i==33 else '')+p['venue']
 if p['doi']:a['doi']=p['doi']
 return '@'+kind+'{Benzater'+key+',\n'+',\n'.join('  '+k+' = {'+('{'+safe(v)+'}' if k=='title' else v if k=='doi' and re.fullmatch(r'[0-9A-Za-z./_()-]+',v) else safe(v))+'}' for k,v in a.items())+'\n}\n'
links={};entries=[];allbib=[];options=[];urls=[]
iceeat = {"doi":"10.1109/ICEEAT69776.2026.11827094","venue":"2026 2nd International Conference on Electrical Engineering and Advanced Technology (ICEEAT), Batna, Algeria, pp. 1–6","authors":"H. Zeraoula, D. Benyahia, M. Lazoul, C. Slimani, H. A. Benzater, and S. Hanfoug","year":2026,"type":"International conference"}
summaries[17] = "We compared antennas with 4, 12, 20 and 30 interdigitated electrodes by combining a circuit model of the gap capacitance with full-wave simulations. The best electrode count depends on the operating frequency. Adding more electrodes does not always increase terahertz output."
# Preserve the authors' supplied abstracts. A per-paper text file takes precedence.
author_abstracts = {
  "20": "Clutter-map constant false alarm rate (CM-CFAR) detectors provide an effective temporal alternative to conventional spatial CFAR schemes by exploiting scan-to-scan clutter estimation. However, their performance degrades in non-homogeneous environments, especially in the presence of interference, masking, and slowly moving targets. This paper reviews and compares several CM-CFAR derivatives, including classical CM-CFAR, CA-CM, OS-CM, CM/L-CFAR, CM/ODV-CFAR, ALC-CM-CFAR, and knowledge-based variants. A knowledge-based adaptive linear-combination CM-CFAR detector is analyzed to show how environmental information can improve reference-cell selection and reduce false alarms. MATLAB simulations are used to compare detection probability and effective false alarms under homogeneous and non-homogeneous scenarios. The results show that the knowledge-based ALC-CM-CFAR approach provides the best robustness against interference and self-masking. In addition, a classical CM-CFAR detector is implemented on a Xilinx ML605 FPGA board to assess real-time feasibility and hardware resource consumption.",
  "9": "This paper presents a comprehensive study on the design and validation of Low-Noise Amplifiers (LNAs) optimized for Software-Defined Radio (SDR)-based Cognitive Radio Networks (CRNs). Aimed at enhancing the Signal-to-Noise Ratio (SNR) and improving compressed sensing efficiency, we developed a MATLAB-based graphical user interface to facilitate LNA design. The GUI integrates analytical methods to calculate critical parameters, including available gain, reflection coefficients, and matching networks, ensuring accuracy through comparison with simulations in Advanced Design System software. The proposed method delivers a peak gain of 17.16 dB, representing an improvement of 3.71 dB, while maintaining a noise figure of 0.35 dB, which is only 0.13 dB higher than the minimum achievable value, demonstrating an optimized trade-off between gain and noise performance. Real-case LNA parameters were used to validate the design, with ADS simulations confirming a negligible deviation of 0.02 dB in gain. These results highlight the effectiveness of the proposed approach in improving the SNR (by 7 dB) and detection efficiency for SDR-based systems.",
  "12": "This work introduces a selective cooperation strategy for compressed spectrum sensing in cognitive radio networks, where the Kullback–Leibler (KL) divergence serves as a channel quality metric. The recovered spectra of multiple secondary users are compared against a cooperative reference spectrum, and users are dynamically ranked according to their KL divergence. Since KL divergence acts as a surrogate for effective signal-to-noise ratio (SNR), users with large divergence values—indicative of poor channel quality—are excluded from cooperation. This selective participation mitigates the impact of noisy contributors (which arise from the erroneous bin positions) and strengthens detection reliability. Simulation and software-defined radio (SDR) experiments confirm that the proposed approach yields substantial gains in sparse signal recovery for small-scale networks, particularly under adverse noise and interference conditions.",
  "4": "This work presents a novel low-noise amplifier (LNA) design methodology that addresses the trade-off between gain and noise figure, aiming to improve signal quality in compressed spectrum sensing (CSS) applications. Using the Agilent ATF-34143 transistor, we developed a mathematical framework to optimize source and load reflection coefficients based on constant noise and gain circles. The design achieves a reduction in global noise figure from 8dB to 0.76dB when cascaded with a USRP B210 SDR, and a global gain of 57.14dB. Experimental validation demonstrates a 5× sensitivity improvement over a standalone SDR setup. This approach supports enhanced spectrum recovery in low-SNR scenarios and is directly applicable to software-defined radio platforms used in communication laboratories.",
  "3": "This study addresses key challenges in sparse signal recovery and compressed spectrum sensing (CSS), focusing on low signal-to-noise ratios (SNR), and the computational complexity of cooperative systems. Motivated by the need for faster and more accurate recovery techniques, we first investigate and generalize the Reduced-set Matching Pursuit (RMP) algorithm, which overcomes the speed and accuracy limitations of conventional greedy algorithms. Secondly, we propose a novel spatial averaging technique that enhances detection performance by exploiting data from multiple users to counteract low SNR. Lastly, we integrate cooperation into CSS, further improving the detection capabilities during the recovery process. Compared to existing techniques like Joint Sparse Recovery (JSR) and CoSaMP, which face computational and accuracy constraints in real-time applications, the RMP algorithm, combined with the Virtual method (data transformation) and AND fusion rule, delivers superior performance than JSR methods. Moreover, spatial averaging significantly boosts cooperative detection probability Qd, with SNR increasing linearly by a factor of L −1 per channel. Results are validated through SDR implementation. These findings demonstrate the potential of RMP and cooperation to overcome current limitations in CSS, advancing the state-of-the-art in spectrum sensing for collaborative networks.",
  "18": "The Random Demodulator (RD) is a widely adopted Analog-to-Information Conversion (AIC) architecture for sub-Nyquist acquisition of wideband sparse signals, relying on pseudo-random modulation followed by low-rate sampling. By alleviating ADC speed requirements through analog preprocessing, RD offers a practical alternative to direct high-rate digitization. This paper reviews recent advances in RD-based compressed acquisition, including constrained-switching, polyphase, and multichannel architectures, as well as calibration methods addressing analog non-idealities. Emphasis is placed on sensing matrix design, coherence behavior, and hardware-induced constraints. Simulation results highlight the trade-offs between ideal random sampling and realizable compressed sensing front-ends.",
  "2": "The demand for bandwidth in cognitive radio networks (CRNs) is growing as applications become increasingly data-intensive. Techniques such as compressed spectrum sensing (CSS) and cooperative spectrum sensing (C-SS) are employed to address this challenge. C-SS enhances overall detection accuracy and reliability by enabling multiple nodes to share and combine their local sensing data. In contrast, CSS effectively reduces the information required for spectrum usage decision making, thereby improving bandwidth utilization. Integrating these two methods allows CRNs to utilize the spectrum reliably and efficiently, leading to increased spectral efficiency. To further improve reconstruction performance, we leverage the sparsity concept to transcend hardware constraints and merge restrictions from both real and synthesized channels. This approach involves the virtual synthesis of channels, which linearly enhances the Signal-to-Noise Ratio (SNR) within the network’s size range. Simulation results demonstrate that our proposed method offers significant advantages over single-node recovery, as validated by simulations and Software Defined Radio (SDR) Implementation. The integration of spectral estimations from various local CR detectors enhances spatial diversity gain and sensing quality, particularly in fading channels. Compared to traditional approaches, our method achieves better performance, evidenced by an increase in Pd (from 93.97% to 96.52%) with almost the same Pfa.",
  "11": "This paper explores joint sparse recovery in the context of cooperative compressed spectrum sensing. We introduce the Multi-Vector Reduced-Set Matching Pursuit (MRMP) algorithm, an enhanced version of the Reduced-Set Matching Pursuit (RMP) method, designed to efficiently process multivector models without redundant computations. Unlike conventional approaches that handle each vector separately, MRMP jointly exploits the underlying sparsity structure, leading to improved performance. We benchmark MRMP against Simultaneous Orthogonal Matching Pursuit (SOMP) and further enhance recovery accuracy by incorporating a virtual data synthesis technique that boosts the signal-to-noise ratio (SNR) before reconstruction. Simulation and real-world SDR implementation results demonstrate that MRMP significantly reduces computational complexity while maintaining high recovery accuracy. Overall, the proposed method improves processing speed by approximately 2.5 times compared to SOMP and by a factor of 23 compared to cooperative RMP recovery using raw compressed measurements.",
  "17": "Photoconductive antennas (PCAs) represent a key advanced technology enabling terahertz (THz) generation for sensing, imaging, and spectroscopy systems. Interdigitated PCAs (IPCAs) are widely used to enhance THz radiation, yet conventional optimization often assumes increased digit count improves performance, neglecting capacitive and frequency-dependent effects. This work introduces a comprehensive frequency-dependent optimization methodology that integrates an enhanced equivalent circuit model (ECM), explicitly including the intrinsic capacitive effect of the interdigitated gap, with full-wave electromagnetic impedance extraction. Using different IPCA configurations (4, 12, 20, and 30 digits), we demonstrate that optimal performance is not strictly proportional to digit count but is strongly frequency dependent. Comparison with conventional models reveals severe inaccuracies when capacitive and reactive effects are neglected, leading to relative overestimation exceeding 120% in THz mean power and 250% in optical-to-THz conversion efficiency for high-digit configurations. The proposed approach provides a more physically accurate and practically relevant framework for the design and optimization of high-performance IPCAs for next-generation THz systems."
}
def structured(data):
 return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**data},ensure_ascii=False).replace('<',r'\u003c')+'</script>'
# Reviewed text keyed to permanent publication pages. Keep the import feed intact.
publication_texts=json.loads((src/'publication-texts.json').read_text(encoding='utf-8'))
# Continue recognizing the original URL when a later import uses a corrected title.
title_alias={item['title']:mapping[int(key[1:])-1] for key,item in publication_texts.items() if 'title' in item}
profile_id=root+'#researcher'
catalogue_by_url={}
corrections={}
fallback=[]

# Paper ID → repository, MATLAB entry point, archived release and software DOI.
mrmp_simulator = root + 'mrmp.html'
ccss_benchmark = 'https://zenodo.org/records/25846617'
matlab_demos = {
    'p02': ('https://github.com/LhadjBENZATER/Cooperative-Compressed-Spectrum-Sensing', 'demo_ccss', 'v1.1.0', '10.5281/zenodo.24430035'),
    'p03': ('https://github.com/LhadjBENZATER/Support-Tracking-in-CS', 'demo_support_tracking', 'v1.1.0', '10.5281/zenodo.24430031'),
    'p04': ('https://github.com/LhadjBENZATER/LNA-Design', 'demo_lna', 'v1.1.0', '10.5281/zenodo.24430034'),
    'p06': ('https://github.com/LhadjBENZATER/Overlap-and-Correlation-based-fusion-rule', 'demo_fusion', 'v1.1.0', '10.5281/zenodo.24430037'),
    'p11': ('https://github.com/LhadjBENZATER/Multivector-Redused-set-Matching-Pursuit', 'demo_mrmp', 'v1.1.0', '10.5281/zenodo.24430048'),
}

citation_records={}
for p in records:
 identity=p['doi'].lower() or p['title']
 identity=title_alias.get(identity,identity)
 if identity in repo_ids:identity=mapping[repo_ids[identity]-1]
 if identity==cee_title:identity=mapping[28]
 if identity == iceeat["doi"].lower(): identity = mapping[16]
 if identity == '10.23919/eusipco63237.2025.11226247': identity=mapping[10]
 i=mapping.index(identity)+1 if identity in mapping else 0
 if i==17:p.update(iceeat)
 if i==11:p['doi']='10.23919/EUSIPCO63237.2025.11226247'
 key=f'p{i:02}' if i else 'pub-'+hashlib.sha256(identity.encode()).hexdigest()[:12]
 title=p['title']; name=e(title)
 links[title]=key
 if i==7:p.update(year=2024,venue='IC-AIRES 2023 · Lecture Notes in Networks and Systems 983, pp. 333–343, Springer, 2024')
 if i==8:p.update(type='Record under review')
 entry=publication_texts.get(key,{})
 update={field:entry[field] for field in ('title','authors') if field in entry}
 if i in repository:
  update['doi']=repository[i]
  if i==29:update['title']=cee_title
  if i==33:update.update(type='Conference poster',authors='H. A. Benzater, D. Teguig, and N. Lassami')
  # Preserve published landing-page IDs and avoid changing the raw import feed.
  if p['doi'] and p['doi'].lower()!=repository[i]:update.pop('doi')
 if update:
  corrections[key]=update
  p=dict(p,**update)
  title=p['title'];name=e(title);links[title]=key
 if i==8:
  (folder/(key+'.html')).write_text(page(title,f'<small>Record under review</small><h1>{name}</h1><p>The publication details for this conference submission remain unconfirmed.</p>','<meta name="robots" content="noindex">'))
  continue
 url=root+'papers/'+key+'.html';urls.append(url)
 cite=bib(dict(p,title=title),key,i)
 citation_records[key]=(dict(p,title=title),authorlist(p),cite,venue_for(p,i))
 (folder/(key+'.bib')).write_text(cite);allbib.append(cite)
 fields=[('title',title),('publication_date',str(p['year']))]+[('author',a) for a in authorlist(p)]
 if p['doi']:fields.append(('doi',p['doi']))
 fields.append(('journal_title' if p['type']=='Journal' else 'conference_title',venue_for(p,i)))
 catalogue_by_url[url]=title
 actions=[];badges=[]
 if p['doi']:actions.append(f'<a href="https://doi.org/{e(p["doi"])}">Publisher record</a>')
 if i in repository and p['doi']==repository[i]:
  actions=[f'<a href="https://doi.org/{p["doi"]}">View on Zenodo</a>']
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
 if key == 'p11':
  actions.append(f'<a href="{mrmp_simulator}">Open MRMP Interactive Simulator</a>')
  badges.append('Interactive simulator')
 if key in ('p04', 'p09'):
  actions.append('<a href="../lna.html">Open LNA Design Tool</a>')
  badges.append('Interactive design tool')
 demo=matlab_demos.get(key)
 if demo:
  repo,entry_point,release,software_doi=demo
  actions.append(f'<a href="{e(repo)}">View MATLAB demo on GitHub</a>')
  actions.append(f'<a href="https://doi.org/{e(software_doi)}" title="Zenodo {e(release)}" style="overflow-wrap:anywhere">Software DOI · {e(software_doi)}</a>')
  badges.append('MATLAB demo')
 abstract=src/(key+'-abstract.txt')
 text=entry.get('text',author_abstracts.get(str(i),''))
 heading=entry.get('heading','Abstract')
 if abstract.is_file() and not abstract.is_symlink() and abstract.read_text().strip():
  text=abstract.read_text().strip()
  heading='Abstract'
 if i==38 and heading=='Extended abstract':
  for asset in ('p38-fig1a.png','p38-fig1b.png','p38-fig2.png'):
   assert not (src/asset).is_symlink() and (src/asset).is_file()
   shutil.copyfile(src/asset,folder/asset)
  body=(src/'p38-extended.inc').read_text(encoding='utf-8')
  summary='<section class="extended"><h2>Extended abstract</h2>'+body+'</section>'
 else:
  summary=f'<h2>{e(heading)}</h2><p>{e(text)}</p>' if text else e(summaries.get(i,''))
 detail=dict(fields)
 venue=detail.get('journal_title') or detail.get('conference_title')
 data={'@type':'ScholarlyArticle' if p['type']!='Conference poster' else 'CreativeWork',
       '@id':url+'#paper','url':url,'name':title,'headline':title,
       'datePublished':str(p['year']),'author':[]}
 for person in authorlist(p):
  author={'@type':'Person','name':person}
  if 'benzater' in person.lower():author.update({'@id':profile_id,'url':root,'sameAs':'https://orcid.org/0009-0006-2533-0315'})
  data['author'].append(author)
 if venue:data['isPartOf']={'@type':'Periodical' if p['type']=='Journal' else 'CreativeWork','name':venue}
 if text:data['description' if heading=='Poster description' else 'abstract']=text
 if p['doi']:
  data['sameAs']='https://doi.org/'+p['doi']
  data['identifier']={'@type':'PropertyValue','propertyID':'DOI','value':p['doi']}
 if 'pdf_url' in detail:data['encoding']={'@type':'MediaObject','contentUrl':detail['pdf_url'],'encodingFormat':'application/pdf'}
 for field,value in re.findall(r'^  (volume|number|pages) = [{]([^}]+)[}]',cite,re.M):
  if field=='pages':
   pg=value.split('--')
   if pg[0].isdigit():
    fields.append(('firstpage',pg[0]))
    data['pageStart']=pg[0]
    if len(pg)>1:
     fields.append(('lastpage',pg[-1]))
     data['pageEnd']=pg[-1]
  else:
   fields.append(('issue' if field=='number' else 'volume',value))
   if p['type']=='Journal':
    part={'@type':'PublicationIssue' if field=='number' else 'PublicationVolume','isPartOf':data['isPartOf']}
    part['issueNumber' if field=='number' else 'volumeNumber']=value
    data['isPartOf']=part
 desc=(text or summaries.get(i) or p['authors']+' — '+p['venue'])
 if len(desc)>176:desc=desc[:173].rsplit(' ',1)[0]+'…'
 meta=f'<link rel="canonical" href="{url}"><meta name="description" content="{e(desc)}">'
 meta+=f'<link rel="alternate" type="application/x-bibtex" href="{url[:-5]}.bib">'
 meta+=''.join(f'<meta name="citation_{k}" content="{e(v)}">' for k,v in fields)+structured(data)
 if not visual and i and heading!='Extended abstract':
  visual='<figure><figcaption>RESEARCH OVERVIEW</figcaption><div class="flow">'+'<b aria-hidden="true">→</b>'.join('<span>'+e(x)+'</span>' for x in ideas[i-1].split('|'))+'</div></figure>'
 if i==11 and 'Graphical abstract' not in badges:
  visual+='<figure><figcaption>ESTIMATED COMPUTATIONAL COST · 20 SIMULATED USERS</figcaption><p style="color:white">SOMP · 100%</p><div style="background:#9eb9c3;height:15px"></div><p style="color:white">MRMP · 40.82%</p><div style="background:#76e4cb;width:40.82%;height:15px"></div><br>Relative cost in Section IV of the EUSIPCO paper. The separate radio experiment used up to eight sensing channels.</figure>'
 label=f'{p["year"]} · {e(p["type"])}'
 actions.append(f'<a href="{key}.bib" download>Download BibTeX</a>')
 demo_note=''
 if demo:
  demo_note=(f'<p>To run the archived example, download {e(release)} from Zenodo, open the extracted folder in MATLAB and run '
             f'<code>{e(entry_point)}</code>. The example uses generated inputs and '
             'illustrates the method. See the paper for the full experiments.</p>')
 note='' if p['doi'] else '<p>Conference metadata from the author’s catalogue. Verify the final proceedings details before citing.</p>'
 content=f'''<small>{label}</small><h1>{name}</h1><p>{e(p['authors'])}</p><p>{e(p['venue'])}</p><div>{summary}</div><div class="actions">{''.join(actions)}</div>{demo_note}{visual}<h2>Cite this work</h2>{note}<pre>{e(cite)}</pre><button onclick="navigator.clipboard.writeText(document.querySelector('pre').textContent).then(()=>this.textContent='Copied').catch(()=>this.textContent='Select the citation above')">Copy BibTeX</button>'''
 (folder/(key+'.html')).write_text(page(title,content,meta))
 if i in (2,3,6,7,9):
  fallback.append(f'<article><small>{label}</small><h3><a href="papers/{key}.html">{name}</a></h3><p>{e(p["authors"])}</p><p>{e(p["venue"])}</p></article>')
 entries.append((-p['year'],f'<article><small>{label} {" · ".join(badges)}</small><br><a href="{key}.html">{name}</a><br>{e(p["authors"])}<br>{e(p["venue"])}</article>',url))
(folder/'all.bib').write_text('\n'.join(allbib))
(folder/'index.html').write_text(page('Publication archive','<h1>Publication archive</h1><p>Explore individual papers, research summaries and available files.</p><div class="actions"><a download href="all.bib">Download all BibTeX</a></div><input type="search" aria-label="Filter papers" placeholder="Search by author, topic, venue or year" oninput="for(let a of document.querySelectorAll(\'article\'))a.hidden=!a.textContent.toLowerCase().includes(this.value.toLowerCase())"><p id="empty" hidden>No matching records</p>'+''.join(x for _,x,_ in sorted(entries))+'<script>document.querySelector("input").addEventListener("input",()=>document.getElementById("empty").hidden=!!document.querySelector("article:not([hidden])"))</script>'))
# List only canonical, public URLs. Keep the text version as an independent fallback.
import xml.etree.ElementTree as ET
public_urls=list(dict.fromkeys([root,root+'papers/',root+'papers/citations.html',root+'papers/reproduce.html']+urls))
assert all(u.startswith(root) and 'p08.html' not in u for u in public_urls)
urlset=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for addr in public_urls:
 ET.SubElement(ET.SubElement(urlset,'url'),'loc').text=addr
ET.indent(urlset)
ET.ElementTree(urlset).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(out/'sitemap.txt').write_text('\n'.join(public_urls)+'\n')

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
# The playground is self-contained so the same file also works offline.
shutil.copyfile(src / 'playground.html', out / 'playground.html')
shutil.copyfile(src / 'vds.html', out / 'vds.html')
shutil.copyfile(src / 'mrmp.html', out / 'mrmp.html')
shutil.copyfile(src / 'benchmark.html', out / 'benchmark.html')
shutil.copyfile(src / 'lna.html', out / 'lna.html')
# The directory and RF explorer are standalone pages on the portfolio domain.
shutil.copyfile(src / 'lab.html', out / 'lab.html')
shutil.copyfile(src / 'rf-sensing.html', out / 'rf-sensing.html')
# List the labs and the supporting dataset together in Software.
resources = f"""<div class="ccss-resources">
<article id="compressed-sensing-playground">
<div class="soft-label">Interactive lab</div>
<h3><a href="playground.html">Compressed Sensing Playground</a></h3>
<p>Compare OMP, SOMP, CoSaMP, SP and MRMP on the same sparse signal. Vary the compression ratio, noise and receiver phases, then export paired Monte Carlo results.</p>
<div class="soft-links"><a href="playground.html">Open playground</a><a href="playground.html" download="Compressed_Sensing_Playground.html">Save offline copy</a></div>
</article>
<article id="vds-demonstrator">
<div class="soft-label">Interactive experiment</div>
<h3><a href="vds.html">VDS Demonstrator</a></h3>
<p>Explore Virtual Data Synthesis with two to eight receivers. Adjust phase and noise correlation, then compare predicted SNR gain and noise covariance with simulated values.</p>
<div class="soft-links"><a href="vds.html">Open demonstrator</a><a href="vds.html" download="VDS_Demonstrator.html">Save offline copy</a></div>
</article>
<article id="mrmp-simulator">
<div class="soft-label">Interactive demo</div>
<h3><a href="{mrmp_simulator}">MRMP Interactive Simulator</a></h3>
<p>Follow each iteration of MRMP on a single test frame. Inspect the selected bins and residuals, then compare recovery with and without virtual data synthesis.</p>
<div class="soft-links"><a href="{mrmp_simulator}">Launch simulator</a><a href="mrmp.html" download="MRMP_Interactive_Simulator.html">Save offline copy</a><a href="papers/p11.html">Read the MRMP paper</a></div>
</article>
<article id="ccss-benchmark">
<div class="soft-label">Synthetic dataset · v0.1.0</div>
<h3><a href="benchmark.html">CCSS-Benchmark</a></h3>
<p>Compare OMP, SOMP and MRMP across nine receiver conditions using 200 held-out trials. Explore recovery rates and false alarms online, or download the data and MATLAB and Python readers.</p>
<div class="soft-links"><a href="benchmark.html">Explore results</a><a href="benchmark.html" download="CCSS-Benchmark.html">Save offline copy</a><a href="{ccss_benchmark}">Zenodo record</a><a href="{ccss_benchmark}/files/CCSS-Benchmark_v0.1.0.zip?download=1">Download ZIP (48.8 MB)</a></div>
</article>
<article id="rf-sensing">
<div class="soft-label">RF front ends · Spectrum sensing</div>
<h3><a href="rf-sensing.html">RF Front-End &amp; Sensing Explorer</a></h3>
<p>Compare energy detection with and without a low-noise amplifier. See how input loss, gain, noise figure and calibration errors affect sensitivity and false alarms.</p>
<div class="soft-links"><a href="rf-sensing.html">Open explorer</a><a href="rf-sensing.html" download="RF_Sensing_Explorer.html">Save offline copy</a><a href="lna.html">Design an LNA</a></div>
</article>
<article id="lna-design">
<div class="soft-label">Interactive RF design</div>
<h3><a href="lna.html">LNA Design Tool</a></h3>
<p>Design an ATF-34143 low-noise amplifier on a Smith chart. Compare ideal matching with E24 components, tune for finite Q and parasitics, and test how component tolerances affect gain and noise figure.</p>
<div class="soft-links"><a href="lna.html">Open design tool</a><a href="lna.html" download="LNA_Design_Tool.html">Save offline copy</a><a href="https://github.com/LhadjBENZATER/LNA-Design">MATLAB source</a><a href="papers/p04.html">Read the LNA paper</a></div>
</article>
</div>"""
home_file = out / 'index.html'
home_html = home_file.read_text()
# Preserve the Software anchor for existing bookmarks and link directly to the lab.
home_html = home_html.replace('<a href="#software">Software</a>', '<a href="#software">Software</a><a href="lab.html">Lab</a>', 1)
home_html = home_html.replace('Telecommunications Lab &nbsp;·&nbsp; MATLAB and Python', '<a href="lab.html">Telecommunications Lab</a> &nbsp;·&nbsp; MATLAB and Python', 1)
software_end = home_html.index('</section>', home_html.index('<section id="software"'))
home_file.write_text(home_html[:software_end] + resources + '\n' + home_html[software_end:])
with (out / 'style.css').open('a') as style:
 style.write("""
#software{row-gap:30px}
#software .ccss-resources{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 4%;padding-top:28px;border-top:1px solid #cfdee2}
#software .ccss-resources article{display:flex;flex-direction:column;align-items:flex-start;min-width:0;scroll-margin-top:100px}
#software .ccss-resources h3{margin:8px 0 0;font-size:clamp(1.25rem,2vw,1.55rem);line-height:1.25}
#software .ccss-resources h3 a{color:inherit;text-decoration:none}
#software .ccss-resources h3 a:hover{text-decoration:underline}
#software .ccss-resources p{margin:12px 0 16px}
#software .ccss-resources .soft-links{margin-top:auto}
#software .soft-label a{color:inherit;text-decoration:underline;text-underline-offset:3px}
#software .soft-label a:hover{color:#006c65}
@media(max-width:940px){#software .ccss-resources{grid-template-columns:1fr}}
""")
change('index.html','<h2>Publications</h2>','<h2>Publications</h2><p><a style="color:#006962" href="papers/">Browse all papers and resources</a> &nbsp; · &nbsp; <a style="color:#006962" download href="papers/all.bib">Download BibTeX collection</a></p><p><small>Excluded from publication totals · <a href="papers/p08.html">ITC 2024 submission awaiting verification</a></small></p>')

isnib = """<aside id="isnib-2026" aria-label="ISNIB 2026 award and presentation" style="scroll-margin-top:96px;border-left:4px solid #00766f;padding:16px 20px;margin:24px 0;background:#e6f2ef;color:#102443;overflow-wrap:anywhere">
<small style="font-weight:700;letter-spacing:.045em">ISNIB 2026 &nbsp; · &nbsp; AWARDS &amp; PRESENTATIONS</small>
<h3 style="margin:6px 0 10px;font-size:1.2rem;line-height:1.35">Best Paper Award — Computer Networks Track</h3>
<p style="margin:0 0 8px;color:#102443"><cite style="font-style:normal">A Hardware-Oriented Haar–SRM–RMP Compressive Spectrum-Sensing Chain with a Proposed PRH–OSCM–CFAR Detector</cite></p>
<p style="margin:0 0 6px;color:#40586b">International Symposium on iNnovative Informatics of Biskra · Biskra, Algeria · 9–10 December 2026</p>
<strong style="font-size:.94rem;color:#005e59">Presented · Proceedings pending</strong>
</aside>"""
change('index.html','<p><strong id="impact">',isnib+'<p><strong id="impact">')
change('papers/index.html','<input type="search"',isnib+'<input type="search"')

change('app.js',"el('h3',row,p.title);",'''const heading=el('h3',row),id=paperLinks.get(p.title)
if(id){let link=el('a',heading,p.title);link.href='papers/'+id+'.html';link.style.cssText='color:inherit;text-decoration:none'
if(id==='p08')row.querySelector('small').textContent='Record under review'
}else heading.textContent=p.title;
''')
change('app.js',"let doi='https://doi.org/'+p.doi","""if(id){el('a',row,id==='p08'?'Record status':'Details & resources').href='papers/'+id+'.html';if(id!=='p08'){row.append(' · ');const bib=el('a',row,'BibTeX');bib.href='papers/'+id+'.bib';bib.download=id+'.bib'
if(matlabDemos[id]){
 const [repo,release,softwareDoi]=matlabDemos[id]
 row.append(' · ');el('a',row,'MATLAB demo').href=repo
 row.append(' · ');const softwareLink=el('a',row,'Software DOI')
 softwareLink.href='https://doi.org/'+softwareDoi
 softwareLink.title='Zenodo '+release+' · '+softwareDoi
 softwareLink.setAttribute('aria-label','Software DOI for '+p.title+' ('+release+')')
}
}row.append(document.createElement('br'))}
let doi='https://doi.org/'+p.doi""")
change('app.js',"for (const kind of new Set(papers.map(p=>p.type)))",
       "const matlabDemos="+json.dumps({k:[r,v,d] for k,(r,_,v,d) in matlab_demos.items()})+"\nconst paperLinks=new Map("+json.dumps(list(links.items()))+")\nconst recordUpdates="+json.dumps(corrections)+"\nfor(const item of papers){const update=recordUpdates[paperLinks.get(item.title)];if(update)Object.assign(item,update)}\nfor (const kind of new Set(papers.map(p=>p.type)))")
change('app.js','function show(){',"""for(const item of papers){
  const key=paperLinks.get(item.title)
  if(key==='p07')Object.assign(item,{year:2024,venue:'IC-AIRES 2023 · LNNS 983, pp. 333–343, Springer, 2024'})
  if(key==='p11')item.doi='10.23919/EUSIPCO63237.2025.11226247'
  if(key==='p17')Object.assign(item,"""+json.dumps(iceeat)+""")
  if(key==='p08')item.type='Record under review'
}
for(let i=papers.length-1;i>=0;i--){
  if(paperLinks.get(papers[i].title)==='p08')papers.splice(i,1)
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
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+root+'sitemap.xml\n')
def headmeta(path,address,extra):
 html=path.read_text()
 html=re.sub(r'<link\b[^>]*rel=["\x27]canonical["\x27][^>]*>','',html,flags=re.I)
 tag='<link rel="canonical" href="'+address+'">'+extra
 html=html.replace('</title>','</title>'+tag,1)
 path.write_text(html)
headmeta(folder/'index.html',root+'papers/','<meta name="description" content="Browse publications by Hadj Abdelkader Benzater, including author manuscripts, citations and research resources.">')
person={'@type':'Person','@id':profile_id,'name':'Hadj Abdelkader Benzater','url':root,
        'affiliation':{'@type':'Organization','name':'École Militaire Polytechnique'},
        'sameAs':['https://scholar.google.com/citations?user=EIegGugAAAAJ','https://orcid.org/0009-0006-2533-0315']}

# Display public research profiles and distinguish unconfirmed submissions.
profiles = [
    ('Google Scholar', person['sameAs'][0]),
    ('ORCID', person['sameAs'][1]),
    ('Scopus', 'https://www.scopus.com/authid/detail.uri?authorId=59378066900'),
    ('ResearchGate', 'https://www.researchgate.net/profile/Hadj-Benzater'),
    ('Web of Science', 'https://www.webofscience.com/wos/author/record/KBB-2975-2024'),
    ('LinkedIn', 'https://www.linkedin.com/in/hadj-abdelkader-benzater/'),
    ('Academia.edu', 'https://emp.academia.edu/HadjAbdelkaderBenzater'),
    ('GitHub', 'https://github.com/LhadjBENZATER'),
]
person.update(jobTitle='Lecturer & Research Team Leader', honorificSuffix='PhD',
              sameAs=[url for label,url in profiles])
profile_links = ''.join(('<a id="code" ' if label=='GitHub' else '<a ')+f'href="{e(url)}">{e(label)}</a>' for label,url in profiles)
homepage = out / 'index.html'
markup = homepage.read_text()
change('app.js', "$('role').textContent=profile.role", "$('role').textContent=/PhD/i.test(profile.role)?profile.role:'PhD · '+profile.role")
directory = '<section id="contact" class="wrap academic-links" aria-label="Academic profiles">' + profile_links + '</section>'
homepage.write_text(markup.replace('<footer>', directory+'<footer>',1))
with (out/'style.css').open('a') as style:
    style.write('.academic-links{display:flex;flex-wrap:wrap;gap:12px 24px;padding-block:24px}.academic-links a{color:#006962;font-weight:600;text-decoration:underline;text-underline-offset:4px}')

# Render core identity and selected links in HTML, before JavaScript runs.
profile_source=(src/'profile.js').read_text()
def profile_value(field,default):
 m=re.search(r'(?:^|[,{])\s*'+field+r'\s*:\s*("(?:[^"\\]|\\.)*")',profile_source,re.M)
 return json.loads(m[1]) if m else default
researcher=profile_value('name',person['name'])
biography=profile_value('bio','Research on compressed sensing, radar and RF engineering at École Militaire Polytechnique.')
description='Hadj Abdelkader Benzater at École Militaire Polytechnique, Algiers. Publications on compressed sensing, radar, RF engineering, SDR and FPGA experiments.'
change('index.html','<title>Hadj Abdelkader Benzater | Research portfolio</title>',
       '<title>Hadj Abdelkader Benzater | Compressed sensing, radar and RF engineering</title>')
change('index.html','<h1></h1>','<h1>'+e(researcher)+'</h1>')
change('app.js',"document.querySelector('h1').append(","document.querySelector('h1').replaceChildren(")
change('index.html','<span id="city"></span>','<span id="city">'+e(profile_value("location","Algiers, Algeria"))+'</span>')
change('index.html','<div id="role"></div>','<div id="role">'+e(profile_value("role",person["jobTitle"]))+'</div>')
change('index.html','<p id="bio"></p>','<p id="bio">'+e(biography)+'</p>')
change('index.html','<a id="scholar">','<a id="scholar" href="'+e(profile_value("scholar",profiles[0][1]))+'">')
change('index.html','<div id="results"></div>','<div id="results">'+''.join(fallback)+'</div>')
change('edit.html','</title>','</title><meta name="robots" content="noindex">')
person.update(name=researcher,description=biography,knowsAbout=['Compressed sensing','Radar signal processing','RF engineering','Software-defined radio','FPGA'])
headmeta(homepage,root,'<meta name="description" content="'+e(description)+'">'+structured({'@type':'ProfilePage','url':root,'mainEntity':person}))
catalogue=[{'@type':'ListItem','position':pos,'url':url,'name':catalogue_by_url[url]}
           for pos,(_,_,url) in enumerate(sorted(entries),1)]
change('papers/index.html','</title>','</title>'+structured({'@type':'CollectionPage','url':root+'papers/','name':'Publication archive of '+researcher,'mainEntity':{'@type':'ItemList','numberOfItems':len(catalogue),'itemListElement':catalogue}}))

# Optional journal lists in the academic activities section.
change('app.js','for(let [name,body] of entries)', 'for(let [name,body,journals] of entries)')
change('app.js',"el('p',row,body)}","""el('p',row,body)
if(journals?.length){
  const list=el('ul',row);list.className='journal-list'
  for(const journal of journals) el('li',list,journal)
}}""")
with (out/'style.css').open('a') as style:
    style.write('#service .journal-list{grid-column:1/-1;columns:17rem 2;column-gap:2rem;padding-left:1.2rem;line-height:1.5;margin:1rem 0}#service .journal-list li{break-inside:avoid;margin:0 0 .55rem}#service .journal-list li::marker{color:#006962}')


# Publish the Bing ownership file with each GitHub Pages build.
(out / 'BingSiteAuth.xml').write_bytes(b'<?xml version="1.0"?>\n<users>\n\t<user>A783AD80D61F988791AC9FC23AAF0127</user>\n</users>')

# Use the same corrected records, exclusions and DOIs as the publication archive.
from research_centers import publish
publish(out, citation_records, matlab_demos)
