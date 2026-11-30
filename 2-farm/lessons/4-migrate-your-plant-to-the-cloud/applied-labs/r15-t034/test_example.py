import unittest

from example import FIXTURE, normalize_batch, offline_adapter, preprocess_and_call


class NormalizeBatchTests(unittest.TestCase):
    def test_contract_and_shape(self):
        normalized = normalize_batch(FIXTURE)
        self.assertEqual((len(normalized), len(normalized[0]), len(normalized[0][0])), (1, 2, 2))
        self.assertEqual(normalized[0][0][0], 0.0)
        self.assertEqual(normalized[0][0][1], 1.0)
        self.assertAlmostEqual(normalized[0][1][0], 128 / 255)

    def test_boundaries_and_invalid_pixels(self):
        for value in (-0.01, 255.01, float("nan"), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_batch([[[value]]])

    def test_ragged_shape_fails(self):
        with self.assertRaises(ValueError):
            normalize_batch([[[1], [2, 3]]])

    def test_callable_adapter_receives_normalized_batch(self):
        seen = []
        normalized, result = preprocess_and_call(FIXTURE, lambda value: seen.append(value) or "ok")
        self.assertEqual(seen, [normalized])
        self.assertEqual(result, "ok")
        self.assertEqual(offline_adapter(normalized), {"shape": (1, 2, 2), "accepted": True})


if __name__ == "__main__":
    unittest.main()
