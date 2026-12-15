import unittest
from check import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.r=parse("""<f70r> <! $I=Z $H=4 $L=B>
<f70r.1,@P0> <%>qokey.qokeedy.chol.daiin<->chol<~>daiin<$>
<f70r.2,+La> o,teo.oteo.okeeo.otey.okeey.oo?
<f70r.3,@L0> oteedo
<f70r.4,@Lx> oteedo
<f70v> <! $I=Z $H=4 $L=B>
<f70v.1,@P0> qokedy.qokeey
<f70v.2,@Lz> otedo
<f28r> <! $I=H $H=1 $L=A>
<f28r.1,@P0> choldaiin.chol
<f28r.2,+P0> daiin
""")
    def test_target_generation(self):
        for x,y in zip(FORMATS.values(),('oteedo','okeedo','oteedy','okeedy')):
            self.assertEqual(x('eed'),y)
    def test_legible_pairs(self):
        z=fixed_strings(self.r,'strict')
        self.assertEqual(z['choldaiin']['locations'],[['f28r.1','P0',1]])
        self.assertEqual(z['chol.daiin']['locations'],[['f70r.1','P0',1]])
    def test_spaces(self):
        self.assertEqual(next(segments(self.r[1],'strict'))[:3],[None,'oteo','okeeo'])
        self.assertEqual(next(segments(self.r[1],'join'))[:2],['oteo','oteo'])
        self.assertEqual(next(segments(self.r[1],'split'))[:3],['o','teo','oteo'])
    def test_scope_opportunity(self):
        z=transfer(roles(self.r,'strict',False,'late'))
        self.assertEqual(z['source_eligible_types'],4)
        self.assertEqual(z['source_face_type_pairs_eligible'],4)
        self.assertEqual(z['tests']['full_t_o']['source_face_type_pairs_matched'],2)
        self.assertEqual(z['tests']['keep_k_o']['source_types_with_any_exact_label'],1)
        self.assertEqual(z['tests']['full_t_o']['label_tokens_matched'],2)
        zn=transfer(roles(self.r,'strict',True,'late'))
        self.assertEqual(zn['tests']['full_t_o']['label_tokens_matched'],3)
    def test_one_global_mirror_map_would_conflict(self):
        self.assertEqual(reflect('oteedo'),[(2,'t','d')])
        self.assertEqual(reflect('eeoldoee'),[(4,'l','d')])
        self.assertEqual(map_conflict(('oteedo','eeoldoee')),{'d':['l','t']})
    def test_expected_is_half_shuffle(self):
        a=self.r[0]
        t=[(a,w) for w in ('abcba','abcbc','xyzwv')]
        m=compare_mirror(t,lambda s:s)
        self.assertEqual(m['observed'],1)
        self.assertAlmostEqual(m['expected_fixed_halves'],2/3)
    def test_square(self):
        x=hist('sator arepo tenet opera rotas'.split())
        y=hist('sator arepo tenet spera rotas'.split())
        self.assertEqual((x['center'],x['transpose_mismatch_cells'],x['half_turn_mismatch_cells']),('n',0,0))
        self.assertEqual((y['center'],y['transpose_mismatch_cells'],y['half_turn_mismatch_cells']),('n',2,2))
if __name__=='__main__': unittest.main()
