"""Measure a synthetic optical signal with a two-channel lock-in."""

from math import cos, fsum, hypot, isclose, pi, sin

SAMPLE_RATE = 20_000  # samples per second
REFERENCE = 1_000  # Hz


def measure(window_ms, *, phase=0.0, offset=0.0, interferer=None):
    """Return in-phase and quadrature readings in millivolts peak."""
    sample_count = SAMPLE_RATE * window_ms // 1_000
    in_phase = []
    quadrature = []

    for sample in range(sample_count):
        time = sample / SAMPLE_RATE
        angle = 2 * pi * REFERENCE * time
        voltage = offset + cos(angle - phase)
        if interferer is not None:
            frequency, amplitude = interferer
            voltage += amplitude * cos(2 * pi * frequency * time)
        in_phase.append(voltage * cos(angle))
        quadrature.append(voltage * sin(angle))

    scale = 2 / sample_count
    return scale * fsum(in_phase), scale * fsum(quadrature)


def main():
    near_tone = (1_030, 8.0)
    clean = measure(100)
    delayed = measure(100, phase=pi / 2)
    short = measure(25, offset=20.0, interferer=near_tone)
    long = measure(100, offset=20.0, interferer=near_tone)
    same_frequency = measure(100, offset=20.0, interferer=(REFERENCE, 8.0))

    for label, pair in (
        ("Clean, 100 ms", clean),
        ("Quarter-cycle delay, 100 ms", delayed),
        ("Nearby tone, 25 ms", short),
        ("Nearby tone, 100 ms", long),
        ("Same-frequency tone, 100 ms", same_frequency),
    ):
        x, y = pair
        print(f"{label:29} X = {x:z5.2f}, Y = {y:z5.2f}, R = {hypot(x, y):z5.2f} mV")

    for measured, expected in (
        (clean, (1.0, 0.0)),
        (delayed, (0.0, 1.0)),
        (long, (1.0, 0.0)),
        (same_frequency, (9.0, 0.0)),
    ):
        for reading, target in zip(measured, expected):
            if not isclose(reading, target, abs_tol=1e-9):
                raise AssertionError(f"Expected {expected}, measured {measured}")


if __name__ == "__main__":
    main()
