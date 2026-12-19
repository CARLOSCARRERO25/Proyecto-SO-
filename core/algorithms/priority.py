"""
priority.py - Planificación por Prioridades (no apropiativa / apropiativa).

Responsable: Xian León (KAN-14)
Convención: menor número = mayor prioridad.
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class PriorityScheduler(BaseScheduler):
    """Planificador por prioridad configurable con o sin desalojo."""

    def __init__(self, preemptive: bool = False) -> None:
        self.preemptive = preemptive
        self.name = "Prioridad (Apropiativa)" if preemptive else "Prioridad (No Apropiativa)"

    def run(self, processes: list[Process]) -> SimulationResult:
        # TODO (Xian León, KAN-14)
        raise NotImplementedError
