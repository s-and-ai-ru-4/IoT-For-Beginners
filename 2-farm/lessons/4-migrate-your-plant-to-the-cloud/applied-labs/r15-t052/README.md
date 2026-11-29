# R15-T052: Tensor-Shape Contract & Boundary-Case Extension

## How this example illustrates the lesson
In [4-migrate-your-plant-to-the-cloud](../../README.md), an IoT device sends telemetry to a cloud service rather than a local/public broker. Before any payload—such as a camera frame or sensor matrix—is forwarded to a cloud endpoint or downstream ML pipeline, edge preprocessing must enforce a strict input contract (shape, type, and value range). This lab models that local preprocessing gate using a synthetic `N × H × W` image batch.

## Boundary policy
- **Inclusive `[0, 255]`**: pixel values `0` and `255` are valid and normalize to `0.0` and `1.0` respectively (`float(pixel) / 255.0`).
- Values strictly `< 0` (e.g. `-1`, `-0.001`) or strictly `> 255` (e.g. `256`, `255.001`) are rejected with `ValueError`.
- Smallest valid case: `[[[0]]]` with shape `(1, 1, 1)`.
- Invalid structures (empty dimensions, jagged rows/heights, strings, booleans) are rejected with `ValueError`.

## Where simplifications stop
- **Local synthetic preprocessing only**: operates on in-memory Python lists with no real camera hardware, no Azure IoT Hub connection, and no cloud inference service.
- **Verifies preprocessing, not model quality**: passing these checks proves only that shape `(N, H, W)` is preserved and values are scaled into `[0.0, 1.0]`; it makes no claims about model accuracy, cloud latency, or hardware reliability.

## Run
```sh
python3 -m unittest discover -s 2-farm/lessons/4-migrate-your-plant-to-the-cloud/applied-labs/r15-t052 -p "test_*.py"
```
