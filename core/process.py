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
        # TODO (Xian, KAN-7): validar los campos según el contrato de arriba.
        self.remaining_time = self.burst_time

    def reset(self) -> None:
        """Devuelve el proceso a su estado inicial (para re-simular)."""
        # TODO (Xian, KAN-7)
        raise NotImplementedError
