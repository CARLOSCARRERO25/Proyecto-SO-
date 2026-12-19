"""
round_robin.py - Algoritmo Round Robin con quantum configurable.

Responsable: Xian León (KAN-13)
Nota de riesgo (Cronograma, sección 4): TDD guiado por QA (Alejandro Pérez)
para evitar bucles infinitos o desfasajes en el manejo del quantum.
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class RoundRobinScheduler(BaseScheduler):
    """Planificador expropiativo por turnos con quantum entero > 0."""

    name: str = "Round Robin"

    def __init__(self, quantum: int = 2) -> None:
        if not isinstance(quantum, int) or isinstance(quantum, bool) or quantum <= 0:
            raise ValueError("El quantum debe ser un entero positivo (> 0).")
        self.quantum = quantum

    def run(self, processes: list[Process]) -> SimulationResult:
        # TODO (Xian León, KAN-13)
        raise NotImplementedError
