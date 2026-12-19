from __future__ import annotations
import random
import time
import unittest
from core.algorithms.fcfs import FCFSScheduler
from core.algorithms.priority import PriorityScheduler
from core.algorithms.round_robin import RoundRobinScheduler
from core.algorithms.sjf import SJFScheduler
from core.algorithms.srtf import SRTFScheduler
from core.metrics import calculate_metrics
from core.process import Process, ProcessState
def _generar_lote(cantidad: int, semilla: int = 42) -> list[Process]:
    rng = random.Random(semilla)
    procesos: list[Process] = []
    for i in range(1, cantidad + 1):
        procesos.append(
            Process(
                pid=f"P{i}",
                arrival_time=rng.randint(0, max(10, cantidad // 2)),
                burst_time=rng.randint(1, 15),
                priority=rng.randint(0, 5),
            )
        )
    return procesos
class TestEstres(unittest.TestCase):
    """Verifica estabilidad, invariantes y rendimiento con 50, 100 y 200 procesos."""
    LIMITE_SEGUNDOS = 2.0
    def _verificar_invariantes(self, entrada: list[Process], scheduler: object) -> None:
        inicio = time.perf_counter()
        resultado = scheduler.run(entrada)
        duracion = time.perf_counter() - inicio
        metricas = calculate_metrics(resultado)
        self.assertLess(duracion, self.LIMITE_SEGUNDOS, f"{scheduler.name} tardó demasiado: {duracion:.3f}s")
        self.assertEqual(len(resultado.processes), len(entrada))
        # Contiguidad y orden del Gantt desde t = 0
        self.assertGreater(len(resultado.gantt), 0)
        self.assertEqual(resultado.gantt[0].start, 0)
        for seg in resultado.gantt:
            self.assertGreater(seg.end, seg.start)
        for ant, sig in zip(resultado.gantt, resultado.gantt[1:]):
            self.assertEqual(ant.end, sig.start, "Hueco o solapamiento en Gantt")
        # Conservación del tiempo de CPU por proceso
        tiempo_por_pid: dict[str, int] = {}
        for seg in resultado.gantt:
            if seg.pid is not None:
                tiempo_por_pid[seg.pid] = tiempo_por_pid.get(seg.pid, 0) + seg.duration
        for p_orig in entrada:
            p_fin = resultado.get(p_orig.pid)
            self.assertEqual(p_fin.state, ProcessState.TERMINADO)
            self.assertEqual(tiempo_por_pid.get(p_orig.pid, 0), p_orig.burst_time)
            self.assertIsNotNone(p_fin.start_time)
            self.assertIsNotNone(p_fin.finish_time)
            self.assertGreaterEqual(p_fin.start_time, p_orig.arrival_time)
            self.assertGreaterEqual(p_fin.finish_time, p_fin.start_time + p_orig.burst_time)
            pm = metricas.per_process[p_orig.pid]
            self.assertEqual(pm.turnaround_time, p_fin.finish_time - p_orig.arrival_time)
            self.assertEqual(pm.waiting_time, pm.turnaround_time - p_orig.burst_time)
            self.assertEqual(pm.response_time, p_fin.start_time - p_orig.arrival_time)
            self.assertGreaterEqual(pm.waiting_time, 0)
            self.assertGreaterEqual(pm.response_time, 0)
        # Rango válido de utilización de CPU
        self.assertGreater(metricas.cpu_utilization, 0.0)
        self.assertLessEqual(metricas.cpu_utilization, 100.0)
    def test_lotes_grandes_todos_los_algoritmos(self) -> None:
        schedulers = [
            FCFSScheduler(),
            SJFScheduler(),
            RoundRobinScheduler(quantum=1),
            RoundRobinScheduler(quantum=3),
            PriorityScheduler(preemptive=False),
            PriorityScheduler(preemptive=True),
            SRTFScheduler(),
        ]
        for tamano in (50, 100, 200):
            lote = _generar_lote(tamano, semilla=100 + tamano)
            for scheduler in schedulers:
                with self.subTest(procesos=tamano, algoritmo=scheduler.name):
                    self._verificar_invariantes(lote, scheduler)
    def test_todos_llegan_en_t0_y_rafaga_minima(self) -> None:
        lote = [Process(f"P{i}", 0, 1, i % 4) for i in range(60)]
        self._verificar_invariantes(lote, RoundRobinScheduler(quantum=1))
        self._verificar_invariantes(lote, SRTFScheduler())
if __name__ == "__main__":
    unittest.main()