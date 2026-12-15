import unittest
from recheck import words,markers,norm,ent,possible,joint_satisfiable,SpansOnly

class AuditChecks(unittest.TestCase):
    def test_ivtff_opaque_code_vs_literal_digit_extraction(self):
        self.assertEqual(norm('{c@132;h}da,@168;oto','brackets'),['da','168','oto'])
        self.assertEqual(norm('@138;aiin','literal'),['138','aiin'])
        self.assertEqual(norm('{c@132;h}da,@168;oto','literal'),['c','132','h','da','168','oto'])
        self.assertEqual(words('@138;aiin',True),[['?aiin']])

    def test_two_illustration_boundary_variants(self):
        row='xes<->qokaly<~>daiin.cheky'
        self.assertEqual(words(row,False),[['xes'],['qokalydaiin','cheky']])
        self.assertEqual(words(row,True),[['xes'],['qokaly'],['daiin','cheky']])
        self.assertEqual(markers(words(row,True))['edge'],1)
        self.assertEqual(markers(words(row,False))['markers'],0)

    def test_entropy_signed_first_order_not_unigram(self):
        sample=ent([['aabc']])
        self.assertAlmostEqual(sample['row']['conditional_drop'],2/3,places=8)
        self.assertEqual(sample['row']['H0_drop'],0)

    def test_segmentation_collisions_and_no_slots_are_different(self):
        self.assertEqual(possible('ava','ABC',{}),(True,[],False))
        self.assertEqual(possible('ava','AB',{'a':{('A',)}}),(False,[],True))
        loose,sol,constrained=possible('ava','ACDA',{'a':{('A',)}})
        self.assertTrue(loose and constrained)
        self.assertEqual(sol,[{'a':('A',),'v':('C','D')}])
        self.assertFalse(joint_satisfiable([sol,[{'v':('C',)}]]))

    def test_html_whitespace_grouping_signal(self):
        h=SpansOnly();h.feed('<span class="a">[A]</span><span class="b">{B}</span> <span class="c">(C)</span>')
        self.assertEqual(h.result,[('a','A',''),('b','B',''),('c','C',' ')])

if __name__=='__main__':
    unittest.main()
