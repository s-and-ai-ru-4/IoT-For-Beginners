"""Unit tests for R15-T054 state trace and invariants."""

import unittest

from example import process_with_trace


class TestGeofenceTraceInvariants(unittest.TestCase):
    def test_contract_classifications(self):
        fixture = [(15, 75), (10, 70), (21, 75), (100, 75)]
        classifications, _, summary = process_with_trace(fixture)
        self.assertEqual(classifications, ["inside", "inside", "outside", "rejected"])
        self.assertEqual(summary, {"inside": 2, "outside": 1, "rejected": 1})

    def test_trace_and_output_invariants(self):
        fixture = [(15, 75), (10, 70), (21, 75), (100, 75)]
        classifications, trace, summary = process_with_trace(fixture)

        # Invariant 1: every record appears once in order in the trace
        self.assertEqual(len(trace), len(fixture))
        self.assertEqual([entry["record"] for entry in trace], fixture)
        self.assertEqual([entry["step"] for entry in trace], list(range(len(fixture))))

        # Invariant 2: running counts equal step + 1 at every step
        for idx, entry in enumerate(trace):
            step_counts = entry["counts"]
            self.assertEqual(sum(step_counts.values()), idx + 1)

        # Invariant 3: final classification & summary match trace
        self.assertEqual(classifications, [entry["status"] for entry in trace])
        self.assertEqual(summary, trace[-1]["counts"])
        self.assertEqual(sum(summary.values()), len(fixture))

    def test_empty_input_invariant(self):
        classifications, trace, summary = process_with_trace([])
        self.assertEqual(classifications, [])
        self.assertEqual(trace, [])
        self.assertEqual(summary, {"inside": 0, "outside": 0, "rejected": 0})


if __name__ == "__main__":
    unittest.main()
