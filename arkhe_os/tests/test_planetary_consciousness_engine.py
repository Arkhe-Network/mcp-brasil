import unittest
import asyncio
from arkhe_os.planetary_consciousness_engine import run_validation_suite

class TestPlanetaryConsciousnessEngineFull(unittest.TestCase):
    def test_run_validation_suite(self):
        success, results = run_validation_suite()
        self.assertTrue(success, "Not all validation tests passed.")
        for name, passed in results:
            self.assertTrue(passed, f"Validation test '{name}' failed.")

if __name__ == '__main__':
    unittest.main()
