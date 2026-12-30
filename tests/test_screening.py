import unittest
import numpy as np
import pandas as pd
from screening import analyze, category, compare, demo_data, egfr_2021, ids, proportion


class ScreeningTests(unittest.TestCase):
    def test_nkf_reference_values(self):
        for age, sex, scr, expected in [(18,"male",.9,127),(18,"male",.91,125),
                (18,"female",.7,128),(18,"female",.71,126),(90,"male",.5,97),
                (90,"male",1.5,44),(90,"female",.5,89),(90,"female",1.5,33)]:
            self.assertEqual(round(egfr_2021(age,sex,scr)),expected)
    def test_invalid_inputs(self):
        for age,sex,scr in [(17,"female",.7),(None,"male",1),(45,None,1),(45,"male",0),
                            (45,"unknown",1),(45,"male",np.inf)]:
            self.assertTrue(np.isnan(egfr_2021(age,sex,scr)))
    def test_boundaries(self):
        for value,expected in [(14.999,"G5"),(15,"G4"),(30,"G3b"),(45,"G3a"),(60,"G2"),(90,"G1")]:
            self.assertEqual(category(value),expected)
    def test_linkage_rejects_bad_keys(self):
        for values in [["unap1","UNAP1 "],["abc1"],[None],["unap1-other"]]:
            with self.assertRaises(ValueError): ids(pd.Series(values),"example")
    def test_linkage_no_numeric_coercion(self):
        self.assertEqual(ids(pd.Series(["unap01","unap1"]),"example").nunique(),2)
    def test_unknown_and_missing_not_negative(self):
        c=compare(pd.Series([True,False,None]),pd.Series([True,True,True]))
        self.assertEqual(c["n"],2)
        self.assertEqual(c["recalculated_only"],1)
    def test_zero_denominator(self):
        self.assertIsNone(proportion(0,0)["percent"])
    def test_demo_and_eligibility(self):
        a,b=demo_data()
        r=analyze(a,b)
        self.assertEqual(r["flow"]["clinical_records"],60)
        self.assertEqual(r["flow"]["under18"],3)
        self.assertEqual(r["flow"]["adults_with_valid_egfr"],57)
        self.assertEqual(r["linkage"]["matched_keys"],20)
        self.assertEqual(r["linkage"]["eligible_adult_links"],19)
        self.assertEqual(sum(c["n"] for c in r["adults"]["g_categories"].values()),57)
    def test_discordant_link_excluded(self):
        a,b=demo_data()
        b.loc[1,"EDAD"]=90
        r=analyze(a,b)
        self.assertEqual(r["linkage"]["age_discordance"],1)
        self.assertEqual(r["linkage"]["eligible_adult_links"],18)
    def test_missing_sex_excluded(self):
        a,b=demo_data()
        a.loc[1,"SEXO"]=None
        r=analyze(a,b)
        self.assertEqual(r["flow"]["adults_with_missing_or_invalid_egfr"],1)


if __name__=="__main__":
    unittest.main()
