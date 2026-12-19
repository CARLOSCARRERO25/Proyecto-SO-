"""
metrics.py - Motor analítico de métricas de rendimiento.

Responsable: David Díaz (KAN-15: Tw, Tr, Tresp, CPU)

Fórmulas oficiales (enunciado, FAQ #5):
  - Turnaround Time (Retorno)   = finish_time - arrival_time
  - Waiting Time (Espera)       = turnaround_time - burst_time
  - Response Time (Respuesta)   = start_time - arrival_time
  - Promedios                   = suma(tiempos) / número de procesos
  - CPU Utilization (%)         = (tiempo_CPU_ocupada / tiempo_total) * 100
  - Throughput (opcional)       = número de procesos / tiempo_total
"""

from __future__ import annotations

from dataclasses import dataclass

from core.algorithms.base import SimulationResult


@dataclass(frozen=True)
class ProcessMetrics:
    """Métricas individuales para un proceso."""

    pid: str
    arrival_time: int
    burst_time: int
    start_time: int
    finish_time: int
    turnaround_time: int
    waiting_time: int
    response_time: int


@dataclass(frozen=True)
class SimulationMetrics:
    """Resumen de métricas por proceso y del sistema."""

    algorithm: str
    per_process: dict[str, ProcessMetrics]
    avg_turnaround: float
    avg_waiting: float
    avg_response: float
    cpu_utilization: float
    throughput: float
    total_time: int


def calculate_metrics(result: SimulationResult) -> SimulationMetrics:
    """Calcula todas las métricas obligatorias a partir de un SimulationResult."""
    # TODO (David Díaz, KAN-15)
    raise NotImplementedError


def pick_best_algorithm(
    metrics_by_algo: dict[str, SimulationMetrics],
) -> str:
    """Determina el mejor algoritmo según el criterio acordado (ej. menor avg_waiting)."""
    # TODO (David Díaz, KAN-15 / Carlos Carrero, KAN-18)
    raise NotImplementedError
