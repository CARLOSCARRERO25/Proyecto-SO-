"""
process_generator.py - Generador de procesos para pruebas y demostraciones.

Responsable: Luis Mora / Samuel Mundaray (KAN-9)
"""

from __future__ import annotations

import random

from core.process import Process


def generate_random_processes(
    count: int,
    max_arrival: int = 20,
    min_burst: int = 1,
    max_burst: int = 10,
    max_priority: int = 5,
    seed: int | None = None,
) -> list[Process]:
    """Genera `count` procesos aleatorios con semilla reproducible."""
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count debe ser un entero >= 0.")
    if isinstance(max_arrival, bool) or not isinstance(max_arrival, int) or max_arrival < 0:
        raise ValueError("max_arrival debe ser un entero >= 0.")
    if isinstance(min_burst, bool) or not isinstance(min_burst, int) or min_burst < 1:
        raise ValueError("min_burst debe ser un entero >= 1.")
    if isinstance(max_burst, bool) or not isinstance(max_burst, int) or max_burst < min_burst:
        raise ValueError("max_burst debe ser un entero >= min_burst.")
    if (
        isinstance(max_priority, bool)
        or not isinstance(max_priority, int)
        or max_priority < 0
    ):
        raise ValueError("max_priority debe ser un entero >= 0.")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise ValueError("seed debe ser un entero o None.")

    rng = random.Random(seed)
    return [
        Process(
            pid=f"P{i}",
            arrival_time=rng.randint(0, max_arrival),
            burst_time=rng.randint(min_burst, max_burst),
            priority=rng.randint(0, max_priority),
        )
        for i in range(1, count + 1)
    ]
