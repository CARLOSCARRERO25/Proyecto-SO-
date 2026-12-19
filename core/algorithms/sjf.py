"""
sjf.py - Algoritmo Shortest Job First (no apropiativo).

Responsable: Xian León (KAN-11)
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class SJFScheduler(BaseScheduler):
    """Selecciona el proceso listo con menor burst_time (no expropiativo)."""

    name: str = "SJF"

    def run(self, processes: list[Process]) -> SimulationResult:
        # TODO (Xian León, KAN-11)
        raise NotImplementedError
