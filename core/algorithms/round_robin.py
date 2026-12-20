"""
round_robin.py - Algoritmo Round Robin con quantum configurable.

Responsable: Xian León (KAN-13)
Nota de riesgo (Cronograma, sección 4): TDD guiado por QA (Alejandro Pérez)
para evitar bucles infinitos o desfasajes en el manejo del quantum.
"""

from __future__ import annotations

from collections import deque

from core.algorithms.base import BaseScheduler, GanttSegment, SimulationResult
from core.process import Process, ProcessState


class RoundRobinScheduler(BaseScheduler):
    """Planificador expropiativo por turnos con quantum entero > 0."""

    name: str = "Round Robin"

    def __init__(self, quantum: int = 2) -> None:
        if not isinstance(quantum, int) or isinstance(quantum, bool) or quantum <= 0:
            raise ValueError("El quantum debe ser un entero positivo (> 0).")
        self.quantum = quantum

    def run(self, processes: list[Process]) -> SimulationResult:
        """Ejecuta Round Robin encolando nuevas llegadas antes del proceso expropiado."""
        copies = self._prepare(processes)
        pending = sorted(
            enumerate(copies),
            key=lambda item: (item[1].arrival_time, item[0]),
        )

        gantt: list[GanttSegment] = []
        ready: deque[Process] = deque()
        current_time = 0
        pending_idx = 0
        total = len(pending)

        while pending_idx < total or ready:
            while (
                pending_idx < total
                and pending[pending_idx][1].arrival_time <= current_time
            ):
                arrived = pending[pending_idx][1]
                arrived.state = ProcessState.LISTO
                ready.append(arrived)
                pending_idx += 1

            if not ready:
                next_arrival = pending[pending_idx][1].arrival_time
                self._append_gantt(gantt, None, current_time, next_arrival)
                current_time = next_arrival
                continue

            proc = ready.popleft()
            proc.state = ProcessState.EJECUTANDO
            if proc.start_time is None:
                proc.start_time = current_time

            slice_time = min(self.quantum, proc.remaining_time)
            end_time = current_time + slice_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time -= slice_time
            current_time = end_time

            while (
                pending_idx < total
                and pending[pending_idx][1].arrival_time <= current_time
            ):
                arrived = pending[pending_idx][1]
                arrived.state = ProcessState.LISTO
                ready.append(arrived)
                pending_idx += 1

            if proc.remaining_time > 0:
                proc.state = ProcessState.LISTO
                ready.append(proc)
            else:
                proc.finish_time = current_time
                proc.state = ProcessState.TERMINADO

        return SimulationResult(
            algorithm=self.name,
            processes=copies,
            gantt=gantt,
            params={"quantum": self.quantum},
        )
