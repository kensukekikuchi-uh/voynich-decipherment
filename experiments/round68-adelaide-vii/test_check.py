import unittest
from check import classify, repeating, ivt, tt_records, recover_indices, star_retest

class R68Tests(unittest.TestCase):
    def test_exact_is_not_head_or_substring(self):
        self.assertTrue(classify('aii','aii')['exact'])
        self.assertFalse(classify('aiin','aii')['exact'])
        self.assertTrue(classify('aiin','aii')['prefix'])
        self.assertFalse(classify('daiin','aii')['prefix'])
        self.assertTrue(classify('daiin','aii')['contains'])
        self.assertFalse(classify('daiin','aii')['suffix'])

    def test_viii_nested_in_prefix_vii(self):
        self.assertTrue(classify('aiiin','aii')['prefix'])
        self.assertFalse(classify('aiiin','aii')['maximal_prefix'])
        self.assertTrue(classify('aiiin','aiii')['maximal_prefix'])
        self.assertTrue(classify('aiiagaiin','aii')['contains'])
        self.assertEqual(classify('aiiagaiin','aii')['raw_occurrences'],2)
        self.assertFalse(repeating('aiiin',2,'maximal_prefix'))
        self.assertEqual(repeating('aiiin',2,'prefix'),{'aii'})

    def test_visual_barriers_and_uncertain_spaces(self):
        s='<f58r.6,+P0>       otaiin.a.i<->i.a,iin<~>a?i\n'
        self.assertEqual([a.word for a in ivt(s,'strict')],['otaiin','a','i','i'])
        self.assertEqual([a.word for a in ivt(s,'split')],['otaiin','a','i','i','a','iin'])
        self.assertEqual([a.word for a in ivt(s,'join')],['otaiin','a','i','i','aiin'])
        self.assertEqual(list(ivt('<f58r.6,!P0> aii','strict')),[])

    def test_author_ordinal_counts_uncertain_tokens(self):
        s='<f15r>\n<f15r.P.11a;H> name.*.aiiin.\n'
        e=list(tt_records(s,'include-star')); a=[{'form':'aiii','position':'3'}]
        self.assertEqual([x.word for x in e],['name','*','aiiin'])
        self.assertEqual(recover_indices(a,e)['aiii']['recovered']['prefix'],1)
        self.assertEqual(recover_indices(a,e)['aiii']['recovered']['exact'],0)
        self.assertEqual(recover_indices(a,list(tt_records(s)))['aiii']['recovered']['prefix'],0)

    def test_no_eligible_seven_eight_targets_not_success_zero_out_of_face_count(self):
        faces=[{'folio':'f58r','total':'14','white':'7','coloured':'7'}]
        z=star_retest(list(ivt('<f58r.6,+P0> aiin','strict')),faces,{'f58r':[0]*14})
        self.assertEqual(z['coverage']['independent_total_7']['prefix']['target_faces'],0)
        self.assertEqual(z['coverage']['independent_total_7']['prefix']['other_present'],1)
        self.assertEqual(z['coverage']['any_colour_or_total_7']['prefix']['target_faces'],1)
        self.assertEqual(z['coverage']['any_colour_or_total_7']['prefix']['matched'],1)
        self.assertEqual(z['coverage']['any_colour_or_total_7']['exact']['matched'],0)

if __name__=='__main__':
    unittest.main()
