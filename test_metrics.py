import unittest
import numpy as np
import pandas as pd
from metrics import DATA, KPIS, load_metrics, annual_values
from charts import comparison_chart

class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly, cls.counts = load_metrics()
    def test_reconcile_step5(self):
        ref = pd.read_excel(DATA/'step5_reference.xlsx',sheet_name='MONTHLY_KPIS').sort_values(['Year','Month'])
        actual = self.monthly.sort_values(['Year','Month'])
        self.assertEqual(len(actual),24)
        for col in ref.columns:
            np.testing.assert_allclose(actual[col].to_numpy(dtype=float),ref[col].to_numpy(dtype=float),atol=.000051,rtol=0,equal_nan=True,err_msg=col)
    def test_annual_values(self):
        a=annual_values(self.monthly)
        self.assertEqual(a.loc['Total Orders',2025],1200)
        self.assertEqual(a.loc['Total Orders',2026],1224)
        self.assertAlmostEqual(a.loc['Sales Revenue',2026],14180.20)
        self.assertAlmostEqual(a.loc['Attributed %',2026],25)
        self.assertTrue(pd.isna(a.loc['Known Source %',2025]))
    def test_feedback_overlap(self):
        c=self.counts
        self.assertEqual((c['campaign_only'],c['both'],c['feedback_only'],c['unknown']),(185,121,307,611))
        self.assertEqual(c['responded'],490)
        self.assertEqual(c['classifiable'],428)
    def test_chart_generation(self):
        for key,title,unit,_,_ in KPIS:
            fig=comparison_chart(self.monthly,key,title,unit)
            self.assertEqual(fig.layout.yaxis.range[0],0)
            self.assertEqual(fig.layout.yaxis.range,fig.layout.yaxis2.range)
            self.assertTrue(fig.to_json())

if __name__=='__main__': unittest.main()
