"""
srtf.py - Algoritmo Shortest Remaining Time First (opcional / bonificación).

Responsable: Xian León (KAN-14)
"""

from __future__ import annotations

import heapq
from typing import Optional

from core.algorithms.base import BaseScheduler, GanttSegment, SimulationResult
from core.process import Process, ProcessState


class SRTFScheduler(BaseScheduler):
    """Versión apropiativa de SJF: ejecuta siempre el menor tiempo restante."""

    name: str = "SRTF"

    def run(self, processes: list[Process]) -> SimulationResult:
        """Ejecuta SRTF con expropiación estricta por menor tiempo restante."""
        copies = self._prepare(processes)
        pending = sorted(
            enumerate(copies),
            key=lambda item: (item[1].arrival_time, item[0]),
        )

        gantt: list[GanttSegment] = []
        ready: list[tuple[int, int, int, Process]] = []
        running: Optional[tuple[int, Process]] = None
        current_time = 0
        pending_idx = 0
        total = len(pending)

        while pending_idx < total or ready or running is not None:
            while (
                pending_idx < total
                and pending[pending_idx][1].arrival_time <= current_time
            ):
                orig_idx, proc = pending[pending_idx]
                proc.state = ProcessState.LISTO
                heapq.heappush(
                    ready,
                    (proc.remaining_time, proc.arrival_time, orig_idx, proc),
                )
                pending_idx += 1

            if running is not None:
                run_idx, run_proc = running
                if ready and ready[0][0] < run_proc.remaining_time:
                    run_proc.state = ProcessState.LISTO
                    heapq.heappush(
                        ready,
                        (
                            run_proc.remaining_time,
                            run_proc.arrival_time,
                            run_idx,
                            run_proc,
                        ),
                    )
                    _, _, next_idx, next_proc = heapq.heappop(ready)
                    running = (next_idx, next_proc)
            else:
                if ready:
                    _, _, next_idx, next_proc = heapq.heappop(ready)
                    running = (next_idx, next_proc)
                else:
                    next_arrival = pending[pending_idx][1].arrival_time
                    self._append_gantt(gantt, None, current_time, next_arrival)
                    current_time = next_arrival
                    continue

            _, run_proc = running
            run_proc.state = ProcessState.EJECUTANDO
            if run_proc.start_time is None:
                run_proc.start_time = current_time

            finish_event = current_time + run_proc.remaining_time
            if pending_idx < total:
                next_event = min(finish_event, pending[pending_idx][1].arrival_time)
            else:
                next_event = finish_event

            delta = next_event - current_time
            self._append_gantt(gantt, run_proc.pid, current_time, next_event)
            run_proc.remaining_time -= delta
            current_time = next_event

            if run_proc.remaining_time == 0:
                run_proc.finish_time = current_time
                run_proc.state = ProcessState.TERMINADO
                running = None

        return SimulationResult(algorithm=self.name, processes=copies, gantt=gantt)
