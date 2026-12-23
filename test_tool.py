import unittest
from decimal import Decimal
from tool import analyze


class Tests(unittest.TestCase):
    def p(self):
        return {"schedules":[{"name":"s","charges":[{"label":"fee","mode":"bps","rate":10}]}],
                "fills":[{"id":"a","currency":"USD","schedule":"s","side":"BUY","quantity":10,"price":100}]}
    def test_bps(self):
        r=analyze(self.p())["fills"][0];self.assertEqual(r["cost"],Decimal(1));self.assertEqual(r["net_cash"],Decimal(-1001))
    def test_cap(self):
        p=self.p();p["schedules"][0]["charges"][0]["cap"]="0.5"
        self.assertEqual(analyze(p)["fills"][0]["cost"],Decimal(".5"))
    def test_min(self):
        p=self.p();p["schedules"][0]["charges"][0]["minimum"]=2
        self.assertEqual(analyze(p)["fills"][0]["cost"],Decimal(2))
    def test_sell_only(self):
        p=self.p();p["schedules"][0]["charges"][0]["side"]="SELL"
        self.assertEqual(analyze(p)["fills"][0]["cost"],Decimal(0))
    def test_per_unit(self):
        p=self.p();p["schedules"][0]["charges"][0].update(mode="per_unit",rate="0.2")
        self.assertEqual(analyze(p)["fills"][0]["cost"],Decimal(2))
    def test_cross_currency(self):
        p=self.p();p["fills"].append(dict(p["fills"][0],id="b",currency="INR"))
        self.assertEqual(len(analyze(p)["totals_by_currency"]),2)
    def test_bad_fee(self):
        p=self.p();p["schedules"][0]["charges"][0]["rate"]=-1
        with self.assertRaises(ValueError): analyze(p)
