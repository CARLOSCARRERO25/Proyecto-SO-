"""
scheduler.py - Motor principal de planificación y fachada hacia la GUI.

Responsable: Xian León (KAN-8) / Luis Mora (KAN-19: enlace con la GUI)
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, SimulationResult
from core.process import Process


class Scheduler:
    """
    Orquesta la selección del algoritmo y la ejecución de simulaciones.

    Contrato esperado por QA y GUI:
      - ALGORITHMS: mapeo nombre -> instancia/clase de BaseScheduler
      - run(processes, algorithm, quantum=2, preemptive=False) -> SimulationResult
      - compare_all(processes, quantum=2) -> dict[str, SimulationResult]
    """

    def __init__(self) -> None:
        # TODO (Xian / Luis): registrar FCFS, SJF, RR, Prioridad y SRTF.
        self._algorithms: dict[str, BaseScheduler] = {}

    def run(
        self,
        processes: list[Process],
        algorithm: str,
        quantum: int = 2,
        preemptive: bool = False,
    ) -> SimulationResult:
        """Ejecuta el algoritmo indicado sobre la lista de procesos."""
        # TODO (Xian, KAN-8 / Luis, KAN-19)
        raise NotImplementedError

    def compare_all(
        self,
        processes: list[Process],
        quantum: int = 2,
    ) -> dict[str, SimulationResult]:
        """Ejecuta todos los algoritmos para el panel comparativo."""
        # TODO (Xian / David / Luis)
        raise NotImplementedError
