"""
fcfs.py - Algoritmo First-Come, First-Served (no apropiativo).

Responsable: Xian León (KAN-10)
"""

from __future__ import annotations

from core.algorithms.base import BaseScheduler, GanttSegment, SimulationResult
from core.process import Process, ProcessState


class FCFSScheduler(BaseScheduler):
    """Planificador FIFO: atiende los procesos por orden de llegada."""

    name: str = "FCFS"

    def run(self, processes: list[Process]) -> SimulationResult:
        """Ejecuta la simulación FCFS (no apropiativa) respetando orden de entrada."""
        copies = self._prepare(processes)
        ordered = sorted(
            enumerate(copies),
            key=lambda item: (item[1].arrival_time, item[0]),
        )

        gantt: list[GanttSegment] = []
        current_time = 0

        for _, proc in ordered:
            if proc.arrival_time > current_time:
                self._append_gantt(gantt, None, current_time, proc.arrival_time)
                current_time = proc.arrival_time

            proc.state = ProcessState.EJECUTANDO
            proc.start_time = current_time
            end_time = current_time + proc.burst_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time = 0
            proc.finish_time = end_time
            proc.state = ProcessState.TERMINADO
            current_time = end_time

        return SimulationResult(algorithm=self.name, processes=copies, gantt=gantt)
