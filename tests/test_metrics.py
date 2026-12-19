"""
test_metrics.py - Pruebas unitarias aisladas para el motor de métricas (KAN-15).

Permite verificar core/metrics.py de forma asíncrona construyendo objetos
SimulationResult sintéticos a partir de tests/resultados_esperados.py,
sin depender de que los planificadores estén implementados.
"""

from __future__ import annotations

import unittest

from core.algorithms.base import GanttSegment, SimulationResult
from core.metrics import (
    ProcessMetrics,
    SimulationMetrics,
    calculate_metrics,
    pick_best_algorithm,
)
from core.process import Process, ProcessState
from tests.resultados_esperados import CONJUNTOS, ESPERADOS


def _build_mock_result(
    algo_name: str,
    datos: list[tuple[str, int, int, int]],
    esperado: dict,
) -> SimulationResult:
    """Construye un SimulationResult sintético usando los datos esperados."""
    gantt = [GanttSegment(pid=p, start=s, end=e) for p, s, e in esperado["gantt"]]

    first_start: dict[str, int] = {}
    for seg in gantt:
        if seg.pid is not None and seg.pid not in first_start:
            first_start[seg.pid] = seg.start

    processes: list[Process] = []
    for pid, arrival, burst, priority in datos:
        finish_time = esperado["procesos"][pid][0]
        proc = Process(
            pid=pid,
            arrival_time=arrival,
            burst_time=burst,
            priority=priority,
            state=ProcessState.TERMINADO,
        )
        proc.remaining_time = 0
        proc.start_time = first_start[pid]
        proc.finish_time = finish_time
        processes.append(proc)

    return SimulationResult(algorithm=algo_name, processes=processes, gantt=gantt)


def _make_summary(
    algorithm: str,
    avg_waiting: float,
    avg_turnaround: float = 10.0,
    avg_response: float = 5.0,
    cpu_utilization: float = 100.0,
) -> SimulationMetrics:
    """Crea un SimulationMetrics mínimo para probar pick_best_algorithm."""
    dummy = ProcessMetrics("P1", 0, 1, 0, 1, 1, 0, 0)
    return SimulationMetrics(
        algorithm=algorithm,
        per_process={"P1": dummy},
        avg_turnaround=avg_turnaround,
        avg_waiting=avg_waiting,
        avg_response=avg_response,
        cpu_utilization=cpu_utilization,
        throughput=0.1,
        total_time=10,
    )


class TestMetricsEngine(unittest.TestCase):
    """Valida calculate_metrics y pick_best_algorithm con resultados simulados."""

    def test_conjuntos_esperados_sin_planificadores(self) -> None:
        """Verifica métricas exactas en Conjuntos 1, 2 y 3 para los 7 casos."""
        for nombre_conj, datos in CONJUNTOS.items():
            for clave_algo, esperado in ESPERADOS[nombre_conj].items():
                with self.subTest(conjunto=nombre_conj, algoritmo=clave_algo):
                    sim_result = _build_mock_result(clave_algo, datos, esperado)
                    metricas = calculate_metrics(sim_result)

                    self.assertEqual(metricas.algorithm, clave_algo)
                    for pid, (fin, tat, wt, rt) in esperado["procesos"].items():
                        pm = metricas.per_process[pid]
                        self.assertEqual(pm.finish_time, fin)
                        self.assertEqual(pm.turnaround_time, tat)
                        self.assertEqual(pm.waiting_time, wt)
                        self.assertEqual(pm.response_time, rt)

                    self.assertAlmostEqual(
                        metricas.avg_turnaround, esperado["prom_retorno"], places=4
                    )
                    self.assertAlmostEqual(
                        metricas.avg_waiting, esperado["prom_espera"], places=4
                    )
                    self.assertAlmostEqual(
                        metricas.avg_response, esperado["prom_respuesta"], places=4
                    )
                    self.assertAlmostEqual(
                        metricas.cpu_utilization, esperado["uso_cpu"], places=4
                    )

                    total_esperado = esperado["gantt"][-1][2]
                    self.assertEqual(metricas.total_time, total_esperado)
                    self.assertAlmostEqual(
                        metricas.throughput, len(datos) / total_esperado, places=4
                    )

    def test_llegada_tardia_y_cpu_ociosa(self) -> None:
        """Comprueba uso de CPU y throughput con tramo ocioso inicial."""
        proc = Process("P1", arrival_time=5, burst_time=3, priority=1)
        proc.state = ProcessState.TERMINADO
        proc.remaining_time = 0
        proc.start_time = 5
        proc.finish_time = 8

        result = SimulationResult(
            algorithm="FCFS",
            processes=[proc],
            gantt=[GanttSegment(None, 0, 5), GanttSegment("P1", 5, 8)],
        )
        metricas = calculate_metrics(result)

        self.assertEqual(metricas.total_time, 8)
        self.assertAlmostEqual(metricas.cpu_utilization, 37.5, places=4)
        self.assertAlmostEqual(metricas.throughput, 1 / 8, places=4)

    def test_respaldo_si_gantt_esta_vacio(self) -> None:
        """Si gantt viene vacío, calcula total_time y uso desde los procesos."""
        proc = Process("P1", arrival_time=0, burst_time=4, priority=0)
        proc.state = ProcessState.TERMINADO
        proc.start_time = 0
        proc.finish_time = 4

        result = SimulationResult(algorithm="FCFS", processes=[proc], gantt=[])
        metricas = calculate_metrics(result)

        self.assertEqual(metricas.total_time, 4)
        self.assertAlmostEqual(metricas.cpu_utilization, 100.0, places=4)

    def test_errores_de_validacion(self) -> None:
        """Lanza ValueError ante entradas incompletas o inconsistentes."""
        with self.assertRaises(ValueError):
            calculate_metrics(SimulationResult(algorithm="FCFS", processes=[], gantt=[]))

        incompleto = Process("P1", 0, 4, 1)
        with self.assertRaises(ValueError):
            calculate_metrics(
                SimulationResult(algorithm="FCFS", processes=[incompleto], gantt=[])
            )

        p1 = Process("P1", 0, 2, 1)
        p1.start_time, p1.finish_time = 0, 2
        p1_dup = Process("P1", 1, 3, 1)
        p1_dup.start_time, p1_dup.finish_time = 2, 5
        with self.assertRaises(ValueError):
            calculate_metrics(
                SimulationResult(algorithm="FCFS", processes=[p1, p1_dup], gantt=[])
            )

        with self.assertRaises(ValueError):
            calculate_metrics(
                SimulationResult(
                    algorithm="FCFS",
                    processes=[p1],
                    gantt=[GanttSegment("P1", 5, 2)],
                )
            )

    def test_pick_best_algorithm(self) -> None:
        """Selecciona el algoritmo con menor espera y resuelve empates."""
        with self.assertRaises(ValueError):
            pick_best_algorithm({})

        comparativa = {
            "FCFS": _make_summary("FCFS", avg_waiting=8.75, avg_turnaround=15.25),
            "SJF": _make_summary("SJF", avg_waiting=7.75, avg_turnaround=14.25),
            "SRTF": _make_summary("SRTF", avg_waiting=6.5, avg_turnaround=13.0),
        }
        self.assertEqual(pick_best_algorithm(comparativa), "SRTF")

        empate = {
            "A": _make_summary("A", avg_waiting=5.0, avg_turnaround=11.0, avg_response=4.0),
            "B": _make_summary("B", avg_waiting=5.0, avg_turnaround=10.0, avg_response=4.0),
        }
        self.assertEqual(pick_best_algorithm(empate), "B")


if __name__ == "__main__":
    unittest.main()
