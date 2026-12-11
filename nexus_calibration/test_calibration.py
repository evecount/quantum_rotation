import unittest
from stats import wilson, clopper_pearson, summarise
from sweep_9q import plan, FIELDS
from recalibrate_rus import recalibrate
class CalibrationTests(unittest.TestCase):
    def test_intervals(self):
        for lo,hi in (wilson(90,100),clopper_pearson(90,100)): self.assertTrue(0<lo<0.9<hi<1)
        self.assertEqual(summarise(100,0)["p0_empirical"],1.0)
    def test_plan_has_no_results(self):
        rows=plan(); self.assertEqual(len(rows),60)
        self.assertTrue(all(r["count_0"] is None and r["backend_id"] is None for r in rows))
        self.assertTrue(all(set(r)<=set(FIELDS) for r in rows))
    def test_recalibrate_refuses_dry_run(self):
        with self.assertRaises(ValueError): recalibrate(plan())
if __name__=="__main__": unittest.main()
