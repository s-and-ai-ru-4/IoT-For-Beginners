"""Small, offline image-batch preprocessing contract for R15-T034."""

from collections.abc import Callable, Sequence
from numbers import Real
import math


def normalize_batch(batch: Sequence[Sequence[Sequence[Real]]]) -> list[list[list[float]]]:
    """Validate an N×H×W numeric batch and scale byte pixels to [0, 1]."""
    if not isinstance(batch, (list, tuple)) or not batch:
        raise ValueError("batch must be a non-empty N×H×W sequence")
    height = width = None
    normalized = []
    for image in batch:
        if not isinstance(image, (list, tuple)) or not image:
            raise ValueError("each image must have a non-empty height")
        if height is None:
            height = len(image)
        elif len(image) != height:
            raise ValueError("all images must have the same height")
        rows = []
        for row in image:
            if not isinstance(row, (list, tuple)) or not row:
                raise ValueError("each row must have a non-empty width")
            if width is None:
                width = len(row)
            elif len(row) != width:
                raise ValueError("all rows must have the same width")
            pixels = []
            for pixel in row:
                if isinstance(pixel, bool) or not isinstance(pixel, Real):
                    raise ValueError("pixels must be numeric values from 0 to 255")
                if not math.isfinite(float(pixel)) or not 0 <= pixel <= 255:
                    raise ValueError("pixels must be finite values from 0 to 255")
                pixels.append(float(pixel) / 255.0)
            rows.append(pixels)
        normalized.append(rows)
    return normalized


def offline_adapter(batch: list[list[list[float]]]) -> dict[str, object]:
    """Deterministic local stand-in; it does not call a cloud service or model."""
    return {"shape": (len(batch), len(batch[0]), len(batch[0][0])), "accepted": True}


def preprocess_and_call(batch, service: Callable = offline_adapter):
    """Normalize locally, then pass the same-shaped batch to a callable service."""
    normalized = normalize_batch(batch)
    return normalized, service(normalized)


FIXTURE = [[[0, 255], [128, 64]]]


if __name__ == "__main__":
    normalized, result = preprocess_and_call(FIXTURE)
    print({"normalized": normalized, "service_result": result})
