"""
sjf.py - Algoritmo Shortest Job First (no apropiativo).

Responsable: Xian León (KAN-11)
"""

from __future__ import annotations

import heapq

from core.algorithms.base import BaseScheduler, GanttSegment, SimulationResult
from core.process import Process, ProcessState


class SJFScheduler(BaseScheduler):
    """Selecciona el proceso listo con menor burst_time (no expropiativo)."""

    name: str = "SJF"

    def run(self, processes: list[Process]) -> SimulationResult:
        """Ejecuta la simulación SJF no apropiativa con desempates por llegada y orden."""
        copies = self._prepare(processes)
        pending = sorted(
            enumerate(copies),
            key=lambda item: (item[1].arrival_time, item[0]),
        )

        gantt: list[GanttSegment] = []
        ready: list[tuple[int, int, int, Process]] = []
        current_time = 0
        pending_idx = 0
        total = len(pending)

        while pending_idx < total or ready:
            while (
                pending_idx < total
                and pending[pending_idx][1].arrival_time <= current_time
            ):
                orig_idx, proc = pending[pending_idx]
                proc.state = ProcessState.LISTO
                heapq.heappush(
                    ready, (proc.burst_time, proc.arrival_time, orig_idx, proc)
                )
                pending_idx += 1

            if not ready:
                next_arrival = pending[pending_idx][1].arrival_time
                self._append_gantt(gantt, None, current_time, next_arrival)
                current_time = next_arrival
                continue

            _, _, _, proc = heapq.heappop(ready)
            proc.state = ProcessState.EJECUTANDO
            proc.start_time = current_time
            end_time = current_time + proc.burst_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time = 0
            proc.finish_time = end_time
            proc.state = ProcessState.TERMINADO
            current_time = end_time

        return SimulationResult(algorithm=self.name, processes=copies, gantt=gantt)
