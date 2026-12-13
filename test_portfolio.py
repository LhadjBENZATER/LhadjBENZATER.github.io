from unittest import mock
import json
import unittest
from copy import deepcopy
import refresh_portfolio as r


class Test(unittest.TestCase):
    def setUp(self):
        self.papers=[dict(title='A cooperative spectrum sensing method',year=2024,doi='10.1234/a',citations=7)]
        self.stats={'citations':75}
        self.row=dict(title=self.papers[0]['title'],year='2024',cited_by={'value':18})
        self.results=dict(search_parameters={'author_id':r.AUTHOR},articles=[self.row],
                          cited_by={'table':[{k:{'all':n}} for k,n in zip(['citations','h_index','i10_index'],[75,6,2])]})
        self.work={'DOI':'10.1234/b','title':['A new design for antenna arrays'],'author':[dict(given='Hadj',family='Benzater')],
            'issued':{'date-parts':[[2026]]},'container-title':['Journal'],'type':'journal-article','is-referenced-by-count':9}

    def test_catalogue(self):
        rows,stats=[json.loads(line.split(' = ',1)[1]) for line in (r.DATA/'publications.js').read_text().split('\n\nconst ')]
        self.assertGreaterEqual(len(rows),38)
        self.assertEqual(len(rows),len(set(r.norm(p['title']) for p in rows)))
        ids=[p['doi'].lower() for p in rows if p['doi']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertGreater(stats['citations'],0)

    @mock.patch('builtins.print')
    def test_failure_preserves_data(self, output):
        before=deepcopy(self.papers)
        def fail(address):
            raise TimeoutError()
        for key in ('','example'):
            self.assertEqual(self.stats,r.refresh(self.papers,self.stats,key,fail,lambda _:None))
            self.assertEqual(self.papers,before)

    def test_pagination_and_duplicate(self):
        first=dict(self.results,serpapi_pagination={'next':'next'})
        second=dict(self.results,articles=[dict(self.row,year='2025',cited_by={'value':1})])
        stats=r.scholar(self.papers,'example',lambda query:second if 'start=100' in query else first)
        self.assertEqual(stats['citations'],75)
        self.assertEqual(self.papers[0]['citations'],18)

    def test_ambiguous(self):
        self.results['articles'].append(self.row)
        with self.assertRaises(ValueError):
            r.scholar(self.papers,'example',lambda q:self.results)
        self.assertEqual(self.papers[0]['citations'],7)

    def test_discovery(self):
        ids=r.orcid_ids({'group':[{'work-summary':[{'external-ids':{'external-id':[
            {'external-id-type':'doi','external-id-value':'https://doi.org/10.1234/B','external-id-relationship':'self'}]}}]}]})
        self.assertEqual(ids,{'10.1234/b'})
        for _ in range(2):
            r.apply_work(self.papers,'10.1234/b',self.work)
        self.assertEqual(len(self.papers),2)
        self.assertEqual(self.papers[-1]['crossref'],9)
        self.assertIsNone(self.papers[-1]['citations'])

    def test_wrong_author(self):
        r.apply_work(self.papers,'10.1234/b',dict(self.work,author=[{'family':'Jones'}]))
        self.assertEqual(len(self.papers),1)

if __name__=='__main__':
    unittest.main()
