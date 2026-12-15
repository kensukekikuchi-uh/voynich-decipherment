import unittest
from check import *

class Test(unittest.TestCase):
    def setUp(self):
        self.loci,_=read("""<f10r> <! $I=H>
<f10r.1,@P0> <%>chop,chal.qain
<f10r.2,+P0> y
<f10r.3,=Pt> ar<$>
<f10r.4,*P0> <%>sho<->dy<$>
<f10r.5,+P0> <%>[q:t]ar<$>
<f10r.6,@La> or
<f10r.7,+P0> <$>k
<f10v> <! $I=H>
<f10v.1,@P0> octh
<f10v.2,+P0> sy
""")
    def test_sign_length(self):
        s=take(self.loci[0],'eva',False)
        self.assertEqual(''.join(s),'chopchalqain')
        self.assertEqual(expanded_length(s,MAP_5),13)
        self.assertEqual(expanded_length(s,MAP_10),16)
        self.assertEqual(expanded_length(take(self.loci[0],'bench_split',False),MAP_5),11)
    def test_tail_placement(self):
        ps,n=paragraphs(self.loci,'keep')
        self.assertEqual(n,0)
        self.assertEqual(key(ps[0]),('f10r.1','f10r.2','f10r.3'))
        self.assertEqual(key(lines(self.loci,'physical')[1]),('f10r.2','f10r.3'))
        self.assertEqual(key(paragraphs(self.loci,'trim')[0][0]),('f10r.1','f10r.2'))
    def test_intrusion_unknown_distinguished(self):
        self.assertIsNone(take(self.loci[3],'eva',False))
        self.assertEqual(take(self.loci[3],'eva',True),list('shody'))
        self.assertIsNone(take(self.loci[4],'eva',True))
    def test_ternary_rank(self):
        self.assertEqual(rank3([(1,2,0),(2,1,0),(0,1,0),(0,0,0)],3),2)
        self.assertEqual(rank3([(1,2,0),(2,1,0),(0,1,0),(0,0,2)],3),3)
        self.assertEqual(rank3([],3),0)
    def test_positive_and_inconvenient_layout(self):
        c=calibration()
        self.assertEqual(c['gaines_example_decode'],'ACU')
        self.assertEqual(c['complete_lines']['decode_across_lines'],'NICE')
        self.assertEqual(c['arbitrary_layout']['decode_across_lines'],'NICE')
        self.assertEqual(c['complete_lines']['length_summary']['residues'],[2,0,0])
        self.assertEqual(c['arbitrary_layout']['length_summary']['residues'],[0,1,1])
    def test_physical_wrapping(self):
        s='<f1r>\n<f1r.1,@P0> taiin./\n/okaiin'
        g,_=read(s)
        self.assertEqual(g[0].txt,'taiin.okaiin')
        self.assertEqual(take(g[0],'eva',False),list('taiinokaiin'))

if __name__=='__main__':
    unittest.main()
