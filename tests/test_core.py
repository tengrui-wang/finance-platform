import math
import unittest

from finance_platform.core.bond import bond_price, yield_to_maturity
from finance_platform.core.cashflow import irr, npv
from finance_platform.core.financial import future_value, payment, present_value
from finance_platform.core.options import OptionInputs, black_scholes_greeks, black_scholes_price, implied_volatility


class CoreCalculationTests(unittest.TestCase):
    def test_bsm_option_price(self):
        price = black_scholes_price(OptionInputs(100, 100, 1, 0.05, 0.2, 0.0, "call"))
        self.assertAlmostEqual(price, 10.4506, places=4)

    def test_greeks(self):
        greeks = black_scholes_greeks(OptionInputs(100, 100, 1, 0.05, 0.2, 0.0, "call"))
        self.assertAlmostEqual(greeks.delta, 0.6368, places=4)
        self.assertAlmostEqual(greeks.gamma, 0.0188, places=4)
        self.assertAlmostEqual(greeks.vega, 37.5240, places=3)

    def test_iv(self):
        iv = implied_volatility(10.450583572185565, 100, 100, 1, 0.05, 0, "call")
        self.assertAlmostEqual(iv, 0.2, places=5)

    def test_pv_fv_pmt(self):
        self.assertAlmostEqual(future_value(1000, 0.05, 2), 1102.5, places=6)
        self.assertAlmostEqual(present_value(1102.5, 0.05, 2), 1000.0, places=6)
        self.assertAlmostEqual(payment(100000, 0, 0.01, 12), -8884.878867834166, places=6)

    def test_npv_irr(self):
        flows = [-1000, 300, 420, 680]
        self.assertAlmostEqual(npv(0.10, flows), 130.72877535687428, places=6)
        self.assertAlmostEqual(irr(flows), 0.1634, places=4)

    def test_bond_price_ytm(self):
        price = bond_price(1000, 0.05, 0.04, 5, 2)
        self.assertAlmostEqual(price, 1044.9129250312107, places=6)
        ytm = yield_to_maturity(price, 1000, 0.05, 5, 2)
        self.assertTrue(math.isclose(ytm, 0.04, rel_tol=1e-7, abs_tol=1e-7))


if __name__ == "__main__":
    unittest.main()
