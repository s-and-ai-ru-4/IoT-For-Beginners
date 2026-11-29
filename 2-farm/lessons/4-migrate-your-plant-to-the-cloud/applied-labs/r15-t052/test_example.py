"""Unit tests for R15-T052 synthetic image batch validation and normalization."""

import unittest

from example import batch_shape, validate_and_normalize_batch


class TestBatchNormalization(unittest.TestCase):
    def test_contract_fixture_preserves_shape_and_maps_endpoints(self):
        fixture = [[[0, 255], [128, 64]]]
        out = validate_and_normalize_batch(fixture)
        self.assertEqual(batch_shape(fixture), (1, 2, 2))
        self.assertEqual(batch_shape(out), (1, 2, 2))
        self.assertEqual(out[0][0][0], 0.0)
        self.assertEqual(out[0][0][1], 1.0)
        self.assertAlmostEqual(out[0][1][0], 128.0 / 255.0)
        self.assertAlmostEqual(out[0][1][1], 64.0 / 255.0)

    def test_smallest_valid_case_1x1x1(self):
        smallest_zero = [[[0]]]
        smallest_max = [[[255]]]
        self.assertEqual(batch_shape(validate_and_normalize_batch(smallest_zero)), (1, 1, 1))
        self.assertEqual(validate_and_normalize_batch(smallest_zero), [[[0.0]]])
        self.assertEqual(validate_and_normalize_batch(smallest_max), [[[1.0]]])

    def test_inclusive_boundaries_and_just_outside(self):
        # Inclusive boundaries 0 and 255 succeed
        valid = [[[0, 255]]]
        self.assertEqual(validate_and_normalize_batch(valid), [[[0.0, 1.0]]])

        # Just outside inclusive [0, 255] are rejected
        for bad_pixel in (-1, -0.001, 256, 255.001):
            with self.subTest(bad_pixel=bad_pixel):
                with self.assertRaises(ValueError):
                    validate_and_normalize_batch([[[bad_pixel]]])

    def test_invalid_shapes_and_types_rejected(self):
        invalid_inputs = [
            [],                          # empty batch
            [[]],                        # empty image
            [[[]]],                      # empty row
            [[[0, 1], [2]]],             # jagged width
            [[[0]], [[0], [1]]],         # jagged height
            [[["128"]]],                 # non-numeric string
            [[[True]]],                  # bool rejected
        ]
        for bad in invalid_inputs:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_and_normalize_batch(bad)


if __name__ == "__main__":
    unittest.main()
