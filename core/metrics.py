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
    if not result.processes:
        raise ValueError("SimulationResult no contiene procesos para calcular métricas.")

    per_process: dict[str, ProcessMetrics] = {}
    total_turnaround = 0
    total_waiting = 0
    total_response = 0

    for proc in result.processes:
        if proc.pid in per_process:
            raise ValueError(f"PID duplicado en SimulationResult: {proc.pid!r}")
        if proc.start_time is None or proc.finish_time is None:
            raise ValueError(
                f"El proceso {proc.pid!r} no tiene start_time o finish_time asignado."
            )

        turnaround = proc.finish_time - proc.arrival_time
        waiting = turnaround - proc.burst_time
        response = proc.start_time - proc.arrival_time

        per_process[proc.pid] = ProcessMetrics(
            pid=proc.pid,
            arrival_time=proc.arrival_time,
            burst_time=proc.burst_time,
            start_time=proc.start_time,
            finish_time=proc.finish_time,
            turnaround_time=turnaround,
            waiting_time=waiting,
            response_time=response,
        )
        total_turnaround += turnaround
        total_waiting += waiting
        total_response += response

    n_procs = len(per_process)
    if result.gantt:
        for seg in result.gantt:
            if seg.end < seg.start:
                raise ValueError(
                    f"Segmento de Gantt inválido ({seg.start}..{seg.end})."
                )
        total_time = max(seg.end for seg in result.gantt)
        busy_time = sum(seg.duration for seg in result.gantt if seg.pid is not None)
    else:
        total_time = max(pm.finish_time for pm in per_process.values())
        busy_time = sum(pm.burst_time for pm in per_process.values())

    if total_time > 0:
        cpu_utilization = (busy_time / total_time) * 100.0
        throughput = n_procs / total_time
    else:
        cpu_utilization = 0.0
        throughput = 0.0

    return SimulationMetrics(
        algorithm=result.algorithm,
        per_process=per_process,
        avg_turnaround=total_turnaround / n_procs,
        avg_waiting=total_waiting / n_procs,
        avg_response=total_response / n_procs,
        cpu_utilization=cpu_utilization,
        throughput=throughput,
        total_time=total_time,
    )


def pick_best_algorithm(
    metrics_by_algo: dict[str, SimulationMetrics],
) -> str:
    """
    Determina el mejor algoritmo según menor promedio de espera.

    Desempates: menor avg_turnaround, menor avg_response y mayor cpu_utilization.
    """
    # NOTA (David Díaz -> Carlos Carrero, KAN-18 / Luis Mora, KAN-19):
    # Si en la GUI desean permitir elegir otro criterio de comparación
    # (ej. menor avg_turnaround o mayor throughput), se puede agregar un
    # parámetro opcional `criterion: str = "avg_waiting"` sin romper el contrato.
    if not metrics_by_algo:
        raise ValueError("Se requiere al menos un algoritmo para comparar.")

    best_name, _ = min(
        metrics_by_algo.items(),
        key=lambda item: (
            item[1].avg_waiting,
            item[1].avg_turnaround,
            item[1].avg_response,
            -item[1].cpu_utilization,
        ),
    )
    return best_name
