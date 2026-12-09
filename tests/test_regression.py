"""Regression checks: the visual refresh must preserve predictions and finance rules."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model_utils import CITIES, MARKET, localities, emi, estimate, verdict
from streamlit.testing.v1 import AppTest

class CalculationTests(unittest.TestCase):
    def test_pune_coverage(self):
        self.assertIn('Pune', CITIES)
        self.assertIn('Kharadi', localities('Pune'))
        self.assertEqual(next(c for c in MARKET['cities'] if c['city'] == 'Pune')['listings'], 27089)
        small = estimate('Pune', 'Kharadi', 600, 2, False, [])
        large = estimate('Pune', 'Kharadi', 1400, 2, False, [])
        self.assertGreater(large['price'], small['price'])
        self.assertLess(small['low'], small['price'])
        self.assertGreater(small['high'], small['price'])

    def test_pune_dashboard_flow(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
        app.selectbox[0].set_value('Pune').run()
        app.selectbox[1].set_value('Kharadi').run()
        app.number_input[1].set_value(1.0).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn('Great deal', app.success[0].value)
        app.sidebar.radio[0].set_value('Market explorer').run()
        app.selectbox[0].set_value('Pune').run()
        self.assertEqual(app.metric[0].value, '27,089')
        app.sidebar.radio[0].set_value('Model insights').run()
        app.selectbox[0].set_value('Pune').run()
        self.assertEqual(app.metric[1].value, '15%')
        self.assertEqual(len(app.exception), 0)

    def test_original_mumbai_prediction(self):
        result = estimate('Mumbai', 'Kharghar', 1000, 2, False, ['CarParking', 'LiftAvailable', '24X7Security'])
        self.assertAlmostEqual(result['price'], 8057839.286940717, places=5)
        self.assertAlmostEqual(result['low'], 5792971.90356187, places=5)
        self.assertAlmostEqual(result['high'], 11208197.632417852, places=5)

    def test_original_emi(self):
        self.assertAlmostEqual(emi(5000000, 8.5, 20), 43391.1616682767, places=5)

    def test_deal_thresholds(self):
        self.assertEqual(verdict(890000, 1000000)[0], 'Great deal')
        self.assertEqual(verdict(900000, 1000000)[0], 'Fair price')
        self.assertEqual(verdict(1150000, 1000000)[0], 'Fair price')
        self.assertEqual(verdict(1160000, 1000000)[0], 'Overpriced')

    def test_all_pages_and_real_inputs(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
        self.assertEqual(len(app.exception), 0)
        app.selectbox[0].set_value('Mumbai').run()
        app.selectbox[1].set_value('Kharghar').run()
        app.number_input[0].set_value(1000).run()
        app.number_input[1].set_value(60.0).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn('Great deal', app.success[0].value)
        for page in ['Market explorer', 'Affordability planner', 'Model insights']:
            app.sidebar.radio[0].set_value(page).run(timeout=30)
            self.assertEqual(len(app.exception), 0, page)
        app.sidebar.radio[0].set_value('Affordability planner').run()
        app.number_input[0].set_value(200000).run()
        self.assertEqual(app.metric[0].value, '₹80,000')

if __name__ == '__main__':
    unittest.main()
