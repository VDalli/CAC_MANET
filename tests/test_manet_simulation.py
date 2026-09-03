import math
import unittest

from simulation.manet_simulation import as_table_rows, run_experiment


class TestManetSimulation(unittest.TestCase):
    def test_experiment_matrix_size(self) -> None:
        results = run_experiment(seed=123)
        self.assertEqual(len(results), 18)

    def test_metrics_ranges(self) -> None:
        rows = as_table_rows(run_experiment(seed=321))
        for row in rows:
            self.assertGreaterEqual(row["delivery_ratio"], 0.0)
            self.assertLessEqual(row["delivery_ratio"], 1.0)
            self.assertGreaterEqual(row["avg_delay_hops"], 0.0)
            self.assertGreaterEqual(row["overhead"], 0.0)
            self.assertGreaterEqual(row["context_relevance"], 0.0)
            self.assertLessEqual(row["context_relevance"], 1.0)
            self.assertTrue(row["energy_proxy"] >= 0.0 or math.isinf(row["energy_proxy"]))


if __name__ == "__main__":
    unittest.main()

