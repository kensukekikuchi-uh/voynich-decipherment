import unittest
from check import Locus, read, group_stats, balance


class FixedUnits(unittest.TestCase):
    def l(self, body, face='f7v', n=1):
        return Locus(face,n,'+','P0','H','2','B',body)

    def test_eligibility_no_bridging_uncertainty_or_figure(self):
        a=self.l("qokedy<?other>.qokedy,shy.qokedy<->qokedy.qokedy")
        x=group_stats([a],'strict','P0')
        self.assertEqual(x['totals']['raw_slots'],5)
        self.assertEqual(x['totals']['legible_slots'],3)
        self.assertEqual(x['repetitions']['qokedy']['pairs'],1)
        self.assertEqual(x['repetitions']['qokedy']['triples'],0)

    def test_split_clear_pair_and_count_runs(self):
        a=self.l("<%>qokedy.qokedy,qokedy<$>")
        x=group_stats([a],'split','P0')
        z=x['repetitions']['qokedy']
        self.assertEqual((z['pairs'],z['triples'],z['runs']),(2,1,1))
        self.assertEqual(z['expected_pairs']['exact'],'2')
        self.assertEqual(z['expected_triples']['exact'],'1')
        self.assertEqual(group_stats([a],'strict','P0')['repetitions']['qokedy']['pairs'],0)

    def test_unassignable_contrast_is_not_zero_rate(self):
        x=balance({'H':{'clean':100,'shedy':11,'chedy':8},'C':{'clean':333}},'C')
        self.assertIsNone(x['direction'])
        self.assertIsNone(x['share_other'])
        self.assertEqual(x['other'],[0,0,333])

    def test_faces_are_not_distinct_physical_leaves(self):
        r=group_stats([self.l('qokedy',face='f7r'),self.l('qokedy',face='f7v')],'strict','P0')
        self.assertEqual(r['sections']['H']['n_panels_with_exact_form']['qokedy'],2)
        self.assertEqual(r['sections']['H']['n_numbered_physical_leaves_with_exact_form']['qokedy'],1)

    def test_fabricated_locus_and_hand_override(self):
        r,log=read(b'<f7v>  <! $I=H $L=A $H=1>\n<f7v.1,!L0> shedy\n<f7v.2,+P0> <@H=2>qokedy.qokedy\n<f7v.3,+P0> shedy\n')
        self.assertEqual([(k.n,k.hand)for k in r],[(2,'2'),(3,'2')])
        self.assertEqual(log['fabricated_loci_skipped'],1)

if __name__=='__main__':
    unittest.main()
