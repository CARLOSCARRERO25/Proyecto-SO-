"""
fcfs.py - Algoritmo First-Come, First-Served (no apropiativo).

Responsable: Xian León (KAN-10)
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class FCFSScheduler(BaseScheduler):
    """Planificador FIFO: atiende los procesos por orden de llegada."""

    name: str = "FCFS"

    def run(self, processes: list[Process]) -> SimulationResult:
        # TODO (Xian León, KAN-10)
        raise NotImplementedError
