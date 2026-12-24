"""
Audit Test Runner: Directly executes audit test classes with explicit progress reporting.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
backend_path = ROOT / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def run():
    print("=" * 70, flush=True)
    print("AUDIT TEST RUNNER: PHASE F (Weather, Region, and Agronomic KB)", flush=True)
    print("=" * 70, flush=True)

    from tests.audit.test_phase_f_weather_data import TestPhaseFWeatherAndData
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPhaseFWeatherAndData)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print("\nResult:", "PASS" if result.wasSuccessful() else "FAIL", flush=True)
    print(f"Tests run: {result.testsRun}, Errors: {len(result.errors)}, Failures: {len(result.failures)}", flush=True)

if __name__ == "__main__":
    run()

