"""Synthetic N x H x W image batch validation and [0, 1] normalization."""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple, Union

Number = Union[int, float]


def _is_valid_number(value: object) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_and_normalize_batch(
    batch: Sequence[Sequence[Sequence[Number]]],
) -> List[List[List[float]]]:
    """Validate an N x H x W numeric batch in [0, 255] and normalize to [0.0, 1.0].

    Boundary policy: inclusive [0, 255]. Values < 0 or > 255 are rejected.
    Preserves the exact (N, H, W) shape of the input batch.
    """
    if not isinstance(batch, (list, tuple)) or len(batch) == 0:
        raise ValueError("Batch must be a non-empty 3D sequence (N x H x W).")

    expected_h = None
    expected_w = None
    normalized: List[List[List[float]]] = []

    for n_idx, image in enumerate(batch):
        if not isinstance(image, (list, tuple)) or len(image) == 0:
            raise ValueError(f"Image at index {n_idx} must be a non-empty 2D sequence.")
        if expected_h is None:
            expected_h = len(image)
        elif len(image) != expected_h:
            raise ValueError(
                f"Inconsistent height at batch index {n_idx}: "
                f"expected {expected_h}, got {len(image)}."
            )

        norm_image: List[List[float]] = []
        for h_idx, row in enumerate(image):
            if not isinstance(row, (list, tuple)) or len(row) == 0:
                raise ValueError(
                    f"Row at ({n_idx}, {h_idx}) must be a non-empty 1D sequence."
                )
            if expected_w is None:
                expected_w = len(row)
            elif len(row) != expected_w:
                raise ValueError(
                    f"Inconsistent width at ({n_idx}, {h_idx}): "
                    f"expected {expected_w}, got {len(row)}."
                )

            norm_row: List[float] = []
            for w_idx, pixel in enumerate(row):
                if not _is_valid_number(pixel):
                    raise ValueError(
                        f"Pixel at ({n_idx}, {h_idx}, {w_idx}) must be int or float, "
                        f"got {type(pixel).__name__}."
                    )
                if pixel < 0 or pixel > 255:
                    raise ValueError(
                        f"Pixel at ({n_idx}, {h_idx}, {w_idx}) out of inclusive "
                        f"range [0, 255]: {pixel}."
                    )
                norm_row.append(float(pixel) / 255.0)
            norm_image.append(norm_row)
        normalized.append(norm_image)

    return normalized


def batch_shape(batch: Sequence[Sequence[Sequence[Number]]]) -> Tuple[int, int, int]:
    """Return the (N, H, W) shape of a non-empty 3D batch."""
    n = len(batch)
    h = len(batch[0])
    w = len(batch[0][0])
    return (n, h, w)


if __name__ == "__main__":
    sample_batch = [[[0, 255], [128, 64]]]
    result = validate_and_normalize_batch(sample_batch)
    print("Input shape:", batch_shape(sample_batch))
    print("Output shape:", batch_shape(result))
    print("Normalized:", result)
