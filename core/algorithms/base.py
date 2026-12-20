"""
base.py - Estructuras de resultado y clase base de los planificadores.

Responsable: Xian León (KAN-8) / contrato definido en KAN-9 (Luis / Samuel).

CONTRATO QUE TODO PLANIFICADOR DEBE CUMPLIR (lo verifican las pruebas de QA):
  1. run(processes) NO modifica la lista ni los objetos recibidos
     (trabaja sobre copias: copy.deepcopy).
  2. Lanza ValueError si la lista está vacía o si hay PIDs repetidos.
  3. Devuelve SimulationResult con:
       - processes: copias en estado TERMINADO, con start_time y finish_time.
       - gantt: segmentos ordenados y contiguos desde t = 0. Si la CPU está
         ociosa se agrega un segmento con pid=None (también antes de la
         primera llegada si esta es > 0).
  4. Desempates: llegada más temprana y luego el orden en la lista de entrada.
  5. Expropiativos (SRTF, Prioridad apropiativa): solo se expropia si el que
     llega es ESTRICTAMENTE mejor que el que se está ejecutando.
  6. Round Robin: cuando vence el quantum en el instante t, los procesos que
     llegaron en t (o antes) entran a la cola ANTES que el proceso expropiado.
  7. Cambio de contexto = 0.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import copy
from dataclasses import dataclass, field
from typing import Optional

from core.process import Process, ProcessState


@dataclass(frozen=True)
class GanttSegment:
    """Tramo del diagrama de Gantt. pid=None significa CPU ociosa."""

    pid: Optional[str]
    start: int
    end: int

    @property
    def duration(self) -> int:
        """Duración del segmento en unidades de tiempo."""
        return self.end - self.start


@dataclass
class SimulationResult:
    """Salida de un planificador; entrada de metrics.calculate_metrics()."""

    algorithm: str
    processes: list[Process]
    gantt: list[GanttSegment]
    params: dict = field(default_factory=dict)

    def get(self, pid: str) -> Process:
        """Busca un proceso terminado por su PID."""
        for p in self.processes:
            if p.pid == pid:
                return p
        raise KeyError(pid)


class BaseScheduler(ABC):
    """Clase base de todos los algoritmos."""

    name: str = "Base"

    @abstractmethod
    def run(self, processes: list[Process]) -> SimulationResult:
        """Ejecuta la simulación completa y devuelve el resultado."""

    def _prepare(self, processes: list[Process]) -> list[Process]:
        """Valida la entrada (vacía / PIDs duplicados) y devuelve copias limpias."""
        if not processes:
            raise ValueError("La lista de procesos no puede estar vacía.")

        seen_pids: set[str] = set()
        for proc in processes:
            if not isinstance(proc, Process):
                raise TypeError(
                    f"Se esperaba un objeto Process, se recibió {type(proc).__name__}."
                )
            if proc.pid in seen_pids:
                raise ValueError(
                    f"PID duplicado en la lista de procesos: {proc.pid!r}."
                )
            seen_pids.add(proc.pid)

        copies = [copy.deepcopy(proc) for proc in processes]
        for proc in copies:
            proc.state = ProcessState.NUEVO
            proc.remaining_time = proc.burst_time
            proc.start_time = None
            proc.finish_time = None
        return copies

    @staticmethod
    def _append_gantt(
        gantt: list[GanttSegment],
        pid: Optional[str],
        start: int,
        end: int,
    ) -> None:
        """Agrega un segmento de Gantt fusionándolo si continúa el mismo PID."""
        if end <= start:
            return
        if gantt and gantt[-1].pid == pid and gantt[-1].end == start:
            gantt[-1] = GanttSegment(pid=pid, start=gantt[-1].start, end=end)
        else:
            gantt.append(GanttSegment(pid=pid, start=start, end=end))
