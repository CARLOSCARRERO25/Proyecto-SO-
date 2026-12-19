"""
process_generator.py - Generador de procesos para pruebas y demostraciones.

Responsable: Luis Mora / Samuel Mundaray (KAN-9)
"""

from __future__ import annotations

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
    # TODO (Luis Mora / Samuel Mundaray, KAN-9)
    raise NotImplementedError
