"""Weekly refresh. Only validated bibliographic fields are written to the site."""
import datetime as dt
import json
import os
import re
import time
import urllib.parse as url
import urllib.request as http
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'dist'
ORCID = '0009-0006-2533-0315'
AUTHOR = 'EIegGugAAAAJ'
DAY = dt.datetime.now(dt.timezone.utc).date().isoformat()
PROFILE = 'https://scholar.google.com/citations?user=' + AUTHOR
ALIAS = {'hwsw': 'hardwaresoftware'}


def norm(title):
    key = re.sub('[^a-z0-9]', '', title.lower())
    for short, long in ALIAS.items():
        key = key.replace(short, long)
    return key.removesuffix('codesignapproach')+'codesign' if key.endswith('codesignapproach') else key


def number(n):
    if type(n) is not int or n < 0:
        raise ValueError('invalid metric')
    return n


def get(address):
    req = http.Request(address, headers={'Accept':'application/json',
        'User-Agent':'BenzaterPortfolio/1.0 (https://lhadjbenzater.github.io/)'})
    with http.urlopen(req, timeout=15) as f:
        return json.load(f)


def scholar(papers, key, fetch=get):
    entries = {}
    for offset in range(0, 500, 100):
        query = url.urlencode(dict(engine='google_scholar_author', author_id=AUTHOR,
                                   hl='en', num=100, start=offset, api_key=key))
        result = fetch('https://serpapi.com/search.json?' + query)
        if result.get('error') or result['search_parameters']['author_id'] != AUTHOR:
            raise ValueError('invalid profile')
        if offset == 0:
            table = {k:v['all'] for row in result['cited_by']['table'] for k,v in row.items()}
            stats = {k:number(table[k]) for k in ('citations','h_index','i10_index')}
            if stats['citations'] < max(1, stats['h_index']**2, 10*stats['i10_index']):
                raise ValueError('inconsistent profile')
        if not result['articles']:
            raise ValueError('no articles')
        for article in result['articles']:
            value = (article.get('cited_by') or {}).get('value')
            if value is not None:
                entries.setdefault(norm(article['title']), []).append((str(article.get('year')),number(value)))
        if not result.get('serpapi_pagination',{}).get('next'):
            break
    else:
        raise ValueError('incomplete pagination')
    updates = []
    for p in papers:
        candidates = entries.get(norm(p['title']), [])
        if len(candidates)>1:
            candidates = [x for x in candidates if x[0]==str(p['year'])]
        if len(candidates)==1:
            updates.append((p,candidates[0][1]))
    if not updates or max(n for _,n in updates)>stats['citations']:
        raise ValueError('unexpected profile data')
    for p,n in updates:
        p.update(citations=n,source='Google Scholar',checked=DAY,url=PROFILE)
    print('Scholar records matched:',len(updates))
    return dict(stats, date=DAY, via='SerpApi')


def orcid_ids(record):
    found = set()
    for group in record['group']:
        for work in group['work-summary']:
            for item in (work.get('external-ids') or {}).get('external-id',[]):
                if item.get('external-id-type')!='doi' or item.get('external-id-relationship')!='self':
                    continue
                doi = re.sub(r'^https?://(dx\.)?doi.org/', '', item['external-id-value'].strip().lower())
                if re.fullmatch(r'10\.\d{4,9}/\S+',doi) and not doi.startswith('10.5281/'):
                    found.add(doi)
    return found


def apply_work(papers, doi, work):
    if work['DOI'].lower()!=doi:
        raise ValueError('DOI mismatch')
    count = number(work['is-referenced-by-count'])
    match = next((p for p in papers if p['doi'].lower()==doi),None)
    if match is None:
        kinds = {'journal-article':'Journal','proceedings-article':'Conference','book-chapter':'Book chapter'}
        if work.get('type') not in kinds or work.get('update-to'):
            return
        authors = work['author']
        if not any(a.get('family','').lower()=='benzater' and
                   (a.get('ORCID','').endswith(ORCID) or a.get('given','').lower().startswith('h')) for a in authors):
            return
        title = re.sub('<[^>]+>', '',work['title'][0]).strip()
        key = norm(title)
        if len(key)<12 or key.startswith(('correction','erratum','corrigendum','retraction')):
            return
        match = next((p for p in papers if norm(p['title'])==key),None)
        if match:
            if match['doi']:
                return
            match['doi'] = doi
        else:
            if any(SequenceMatcher(None,key,norm(p['title'])).ratio()>.88 for p in papers):
                print('Check possible duplicate:',doi)
                return
            year = number(work['issued']['date-parts'][0][0])
            if not 1900<=year<=int(DAY[:4])+1:
                return
            match = dict(title=title,year=year,venue=work['container-title'][0],
                         authors=', '.join(' '.join([a.get('given',''),a['family']]).strip() for a in authors),
                         type=kinds[work['type']], doi=doi, citations=None,source='',checked='')
            papers.append(match)
    match.update(crossref=count,crossrefDate=DAY)


def refresh(papers, stats, key, fetch=get, pause=time.sleep):
    if key:
        try:
            stats = scholar(papers,key,fetch)
        except Exception:
            # Never log provider exceptions. Request URLs may contain a key.
            print('::warning::Scholar unavailable. Previous snapshot retained.')
    else:
        print('::warning::No SERPAPI_KEY. Previous Scholar snapshot retained.')
    ids = {p['doi'].lower() for p in papers if p['doi'] and not p['doi'].startswith('10.5281/')}
    try:
        ids |= orcid_ids(fetch('https://pub.orcid.org/v3.0/'+ORCID+'/works'))
    except Exception:
        print('::warning::ORCID unavailable. Checking stored DOIs only.')
    failed = 0
    for doi in sorted(ids):
        try:
            pause(1.1)
            work = fetch('https://api.crossref.org/works/'+url.quote(doi,safe='/'))['message']
            apply_work(papers,doi,work)
        except Exception:
            failed += 1
    print('Crossref counts checked today:',sum(p.get('crossrefDate')==DAY for p in papers))
    if failed:
        print('::warning::Crossref lookups unavailable:',failed)
    return stats


def main():
    path = DATA/'publications.js'
    raw = path.read_text(encoding='utf8')
    papers,stats = [json.loads(line.split(' = ',1)[1]) for line in raw.split('\n\nconst ')]
    original = len(papers)
    stats = refresh(papers,stats,os.environ.get('SERPAPI_KEY','').strip())
    print('New works:',len(papers)-original)
    assert len(papers)>=original>=38
    data = 'const papers = '+json.dumps(papers,ensure_ascii=False,indent=2)
    data += '\n\nconst scholarStats = '+json.dumps(stats,ensure_ascii=False)+'\n'
    path.write_text(data,encoding='utf8')


if __name__=='__main__':
    main()
