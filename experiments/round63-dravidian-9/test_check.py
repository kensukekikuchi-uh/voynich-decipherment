import unittest
from check import Line, flags, scope_result, dist_hypergeometric, report_uncertain_endpoints


def line(folio, n, text):
    return Line(folio, f"{folio}.{n}", "H", "1", "A", text)


class PipelineTests(unittest.TestCase):
    def test_v101_pipe_is_not_a_gap(self):
        x = line("f9r", 1, "<%><@H=2>4o9.o|9<$>")
        self.assertEqual(x.chunks("strict"), [["4o9", "o|9"]])
        out = scope_result([x], {}, flags([x])[0], "strict", "GC2a")
        self.assertNotIn("para_ends", out["contexts"]["all"])
        self.assertNotIn("image_break_ends", out["contexts"]["all"])
        self.assertEqual(out["all_marked_bounds"]["unknown"], 1)
        self.assertEqual(out["contexts"]["all"]["positions_any"]["target"], 1)

    def test_only_graphic_tags_cut_chunks(self):
        x = line("f9r", 1, "<%>che<!note>y<~>ol<->dy<$>")
        self.assertEqual(x.chunks("strict"), [["chey"], ["ol"], ["dy"]])
        self.assertTrue(x.start)
        self.assertTrue(x.end)
        out = scope_result([x], {}, flags([x])[0], "strict", "ZL3b")
        self.assertEqual(out["contexts"]["all"]["image_break_ends"]["target"], 1)
        self.assertEqual(out["contexts"]["all"]["image_break_ends"]["n"], 2)
        self.assertEqual(out["contexts"]["all"]["para_ends"]["target"], 1)

    def test_uncertain_comma_does_not_move_tail_to_earlier_word(self):
        x = line("f9r", 1, "qoy.d,aiin<$>")
        self.assertEqual(x.chunks("strict"), [["qoy", "d,aiin"]])
        self.assertEqual(x.chunks("join"), [["qoy", "daiin"]])
        self.assertEqual(x.chunks("split"), [["qoy", "d", "aiin"]])
        for mode, want in [("strict", 1), ("join", 0), ("split", 0)]:
            report = scope_result([x], {}, flags([x])[0], mode, "ZL3b")
            self.assertEqual(report["all_marked_bounds"]["observed_target"], 0)
            self.assertEqual(report["all_marked_bounds"]["unknown"], want)

    def test_double_markers_cannot_cross_page(self):
        a, b = line("f9r", 1, "dy<$>"), line("f9r", 2, "<%>ol<$>")
        c = line("f9v", 1, "<%>dain")
        table, _ = flags([a, b, c])
        self.assertEqual([table[x.loc][1] for x in [a,b,c]], [True,False,False])

    def test_conditional_small_exact(self):
        p = dist_hypergeometric([(2,1,1),(2,1,1)])
        self.assertEqual(p, {0:.25,1:.5,2:.25})
        b = report_uncertain_endpoints({"target":3,"n":5},
                                      {"paragraph_marked":10,"paragraph_lost_unreadable":5})
        self.assertEqual((b["min_all_marked"],b["max_all_marked"]),(0.3,0.8))


if __name__ == "__main__":
    unittest.main()
