import unittest
from analysis import DATA, REPORTS, load_bookings
import json

class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.cleaned = load_bookings(DATA / "hotels.csv")
        cls.metrics = json.loads((REPORTS / "metrics.json").read_text())

    def test_cleaning_and_counts(self):
        self.assertTrue(self.cleaned.guest_count.gt(0).all())
        self.assertEqual(len(self.raw), 119390)
        self.assertEqual(len(self.cleaned), self.metrics["bookings"])
        self.assertEqual(len(self.raw)-len(self.cleaned),self.metrics["excluded_zero_guest"])

    def test_metrics(self):
        self.assertEqual(int(self.cleaned.is_canceled.sum()), self.metrics["canceled"])
        self.assertAlmostEqual(float(self.cleaned.is_canceled.mean()*100),self.metrics["cancellation_pct"],places=3)
        for segment,key in [("Direct","direct_pct"),("Online TA","online_ta_pct")]:
            self.assertAlmostEqual(float(self.cleaned.query("market_segment == @segment").is_canceled.mean()*100),self.metrics[key],places=3)

    def test_outputs(self):
        self.assertEqual(len(list((REPORTS/"sql").glob("query-*.csv"))),14)
        self.assertEqual(len(list(REPORTS.glob("page-*.png"))),5)
        for p in ["dashboard.pdf","dashboard.html","bookings.sqlite"]:
            self.assertGreater((REPORTS/p).stat().st_size,100)
