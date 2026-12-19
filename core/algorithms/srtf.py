"""
srtf.py - Algoritmo Shortest Remaining Time First (opcional / bonificación).

Responsable: Xian León (KAN-14)
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class SRTFScheduler(BaseScheduler):
    """Versión apropiativa de SJF: ejecuta siempre el menor tiempo restante."""

    name: str = "SRTF"

    def run(self, processes: list[Process]) -> SimulationResult:
        # TODO (Xian León, KAN-14)
        raise NotImplementedError
