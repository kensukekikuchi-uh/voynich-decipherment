from pathlib import Path
from collections import Counter
import json, unittest
import check

p=Path(__file__).resolve().parent
class Basics(unittest.TestCase):
    def test_comma_holds_and_split_reverses(self):
        w='4ohae.4oh,ae.ae,4oh'
        self.assertEqual(list(check.parts(w,'strict')),[['4ohae','4oh,ae','ae,4oh']])
        self.assertEqual(list(check.parts(w,'split')),[['4ohae','4oh','ae','ae','4oh']])
        self.assertEqual(list(check.parts(w,'join')),[['4ohae','4ohae','ae4oh']])

    def test_no_bridging_interruption_or_unknown(self):
        w='4oh.<~>.ae.<->.4oh.[x:y].ae.4oh.@150;.ae'
        rows=[check.Row('f75r',1,'P0',w,'B')]
        self.assertEqual(list(check.parts(w,'strict')),[['4oh'],['ae'],['4oh','?','ae','4oh','?','ae']])
        d=check.candidates(rows,check.PROMPTS['GC'],'strict')
        self.assertEqual(d['summary']['split_pair'],0)
        self.assertEqual(d['summary']['positions'],8)
        self.assertEqual(d['summary']['prefix_next_opportunities'],2)

    def test_persian_normalization(self):
        self.assertEqual(check.normalized('گفت، بِـي‌تو کِتاب و بيتو؛ تو بي'),['گفت','بی','تو','کتاب','و','بیتو','تو','بی'])
        self.assertNotIn(('بی','تو'),check.unitlabels(check.normalized('بی تاب تو')))

    def test_preserve_word_substrings_and_reverse(self):
        r=[check.Row('f80v',22,'P0','4ohae.r4ohaec.4oh.ae.ae.4oh','X')]
        t=check.candidates(r,check.PROMPTS['GC'],'strict')['summary']
        self.assertEqual((t['positions'],t['joined'],t['contains_joined'],t['split_pair'],t['reverse_pair']),(6,1,2,1,1))

    def test_frozen_result(self):
        z=json.loads((p/'RESULT.json').read_text())
        for k,v in z['voynich'].items():
            self.assertEqual(v['primary']['f80v.22']['P0_ordinal'],22)
            for scopes in v['forms'].values():
                for mode in scopes.values():
                    self.assertEqual(mode['summary']['split_pair'],0)
            x=v['forms']['all_P0']['strict']['first_after_f80']['joined']
            self.assertEqual((x['locus'],x['ordinal_in_fragment']),('f81r.21',2))
        a=z['jami']['output']; self.assertEqual(a['scope'],'haft-awrang-only-2017')
        self.assertEqual(sum(d['split'] for d in a['books'].values()),16)
        self.assertEqual(sum(d['hemistichs'] for d in a['books'].values()),44566)
        self.assertEqual(sum(d['tokens'] for d in a['books'].values()),261577)
        self.assertEqual(sum(d['reverse'] for d in a['books'].values()),13)
        self.assertEqual(sum(d['joined'] for d in a['books'].values()),0)
        self.assertEqual(len(a['sample']),12)
        self.assertEqual(max(Counter(v['book'] for v in a['sample']).values()),4)
        self.assertEqual([v['selection'] for v in a['sample']],sorted(v['selection'] for v in a['sample']))

if __name__=='__main__':unittest.main()
