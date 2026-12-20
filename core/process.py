"""
process.py - Bloque de Control de Proceso (PCB) y estados.

Responsable: Xian León (KAN-7: Diseño formal del PCB y ciclo de vida de estados)
Contrato de interfaz acordado en KAN-9. NO cambiar nombres de campos sin
avisar al equipo: las pruebas (tests/), la GUI y las métricas dependen de ellos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProcessState(str, Enum):
    """Estados del ciclo de vida de un proceso (enunciado, sección 3.2)."""

    NUEVO = "Nuevo"
    LISTO = "Listo"
    EJECUTANDO = "Ejecutando"
    TERMINADO = "Terminado"


@dataclass
class Process:
    """
    Representa un proceso simulado.

    Convenciones del contrato:
      - Los tiempos son enteros (unidades de tiempo de CPU).
      - priority: MENOR número = MAYOR prioridad (P2 con prioridad 1 va antes
        que P1 con prioridad 3).
      - Validación en __post_init__ (lanzar ValueError / TypeError):
          * pid: str no vacío
          * arrival_time: int >= 0
          * burst_time:   int > 0
          * priority:     int >= 0
    """

    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0
    state: ProcessState = ProcessState.NUEVO

    # Campos que llena el planificador durante la simulación
    remaining_time: int = field(init=False)
    start_time: Optional[int] = field(default=None, init=False)  # 1ra vez en CPU
    finish_time: Optional[int] = field(default=None, init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.pid, str):
            raise TypeError("pid debe ser una cadena de texto (str).")
        if not self.pid.strip():
            raise ValueError("pid no puede estar vacío.")

        if not isinstance(self.arrival_time, int) or isinstance(
            self.arrival_time, bool
        ):
            raise TypeError("arrival_time debe ser un entero (int).")
        if self.arrival_time < 0:
            raise ValueError("arrival_time debe ser >= 0.")

        if not isinstance(self.burst_time, int) or isinstance(self.burst_time, bool):
            raise TypeError("burst_time debe ser un entero (int).")
        if self.burst_time <= 0:
            raise ValueError("burst_time debe ser > 0.")

        if not isinstance(self.priority, int) or isinstance(self.priority, bool):
            raise TypeError("priority debe ser un entero (int).")
        if self.priority < 0:
            raise ValueError("priority debe ser >= 0.")

        if not isinstance(self.state, ProcessState):
            raise TypeError("state debe ser una instancia de ProcessState.")

        self.remaining_time = self.burst_time

    def reset(self) -> None:
        """Devuelve el proceso a su estado inicial (para re-simular)."""
        self.state = ProcessState.NUEVO
        self.remaining_time = self.burst_time
        self.start_time = None
        self.finish_time = None
