from __future__ import annotations
import unittest
from core.algorithms.fcfs import FCFSScheduler
from core.algorithms.priority import PriorityScheduler
from core.algorithms.round_robin import RoundRobinScheduler
from core.algorithms.sjf import SJFScheduler
from core.algorithms.srtf import SRTFScheduler
from core.metrics import calculate_metrics
from core.process import Process, ProcessState
from tests.resultados_esperados import CONJUNTOS, ESPERADOS
def _crear_procesos(tuplas: list[tuple[str, int, int, int]]) -> list[Process]:
    return [Process(pid=p, arrival_time=a, burst_time=b, priority=pr) for p, a, b, pr in tuplas]
def _construir_planificadores() -> dict[str, object]:
    return {
        "FCFS": FCFSScheduler(),
        "SJF": SJFScheduler(),
        "RR_Q2": RoundRobinScheduler(quantum=2),
        "RR_Q4": RoundRobinScheduler(quantum=4),
        "PRIORIDAD_NP": PriorityScheduler(preemptive=False),
        "PRIORIDAD_P": PriorityScheduler(preemptive=True),
        "SRTF": SRTFScheduler(),
    }
class TestDeterministas(unittest.TestCase):
    """Verifica resultados exactos para Conjuntos 1, 2 y 3 en todos los algoritmos."""
    def test_conjuntos_obligatorios_y_personal(self) -> None:
        schedulers = _construir_planificadores()
        for nombre_conj, datos in CONJUNTOS.items():
            for clave_algo, scheduler in schedulers.items():
                esperado = ESPERADOS[nombre_conj][clave_algo]
                with self.subTest(conjunto=nombre_conj, algoritmo=clave_algo):
                    entrada = _crear_procesos(datos)
                    estado_previo = [(p.pid, p.state, p.start_time, p.finish_time) for p in entrada]
                    resultado = scheduler.run(entrada)
                    metricas = calculate_metrics(resultado)
                    # 1. No mutación de la entrada
                    estado_posterior = [(p.pid, p.state, p.start_time, p.finish_time) for p in entrada]
                    self.assertEqual(estado_previo, estado_posterior, "run() mutó la entrada")
                    # 2. Diagrama de Gantt exacto
                    gantt_obtenido = [(s.pid, s.start, s.end) for s in resultado.gantt]
                    self.assertEqual(gantt_obtenido, esperado["gantt"])
                    # 3. Estado TERMINADO y métricas por proceso
                    for pid, (fin, tat, wt, rt) in esperado["procesos"].items():
                        proc = resultado.get(pid)
                        self.assertEqual(proc.state, ProcessState.TERMINADO)
                        self.assertEqual(proc.finish_time, fin)
                        pm = metricas.per_process[pid]
                        self.assertEqual(pm.finish_time, fin)
                        self.assertEqual(pm.turnaround_time, tat)
                        self.assertEqual(pm.waiting_time, wt)
                        self.assertEqual(pm.response_time, rt)
                    # 4. Promedios y utilización de CPU
                    self.assertAlmostEqual(metricas.avg_turnaround, esperado["prom_retorno"], places=4)
                    self.assertAlmostEqual(metricas.avg_waiting, esperado["prom_espera"], places=4)
                    self.assertAlmostEqual(metricas.avg_response, esperado["prom_respuesta"], places=4)
                    self.assertAlmostEqual(metricas.cpu_utilization, esperado["uso_cpu"], places=4)
class TestCasosBordeYValidacion(unittest.TestCase):
    """Pruebas de validación de entradas y casos límite (incluye TDD de Round Robin)."""
    def test_lista_vacia_lanza_error(self) -> None:
        for scheduler in _construir_planificadores().values():
            with self.subTest(algo=scheduler.name):
                with self.assertRaises(ValueError):
                    scheduler.run([])
    def test_pids_duplicados_lanza_error(self) -> None:
        duplicados = [Process("P1", 0, 4, 1), Process("P1", 1, 2, 2)]
        for scheduler in _construir_planificadores().values():
            with self.subTest(algo=scheduler.name):
                with self.assertRaises(ValueError):
                    scheduler.run(duplicados)
    def test_quantum_invalido_round_robin(self) -> None:
        for q_invalido in (0, -1, -5, 1.5, "2", True):
            with self.subTest(quantum=q_invalido):
                with self.assertRaises((ValueError, TypeError)):
                    RoundRobinScheduler(quantum=q_invalido)  # type: ignore[arg-type]
    def test_validacion_atributos_proceso(self) -> None:
        casos_invalidos = [
            ("", 0, 5, 1),      # PID vacío
            ("P1", -1, 5, 1),   # arrival_time negativo
            ("P1", 0, 0, 1),    # burst_time cero
            ("P1", 0, -3, 1),   # burst_time negativo
            ("P1", 0, 5, -1),   # priority negativa
        ]
        for pid, arr, burst, prio in casos_invalidos:
            with self.subTest(pid=pid, arr=arr, burst=burst, prio=prio):
                with self.assertRaises((ValueError, TypeError)):
                    Process(pid=pid, arrival_time=arr, burst_time=burst, priority=prio)
    def test_llegada_tardia_incluye_cpu_ociosa_inicial(self) -> None:
        procs = [Process("P1", 5, 3, 1)]
        for clave, scheduler in _construir_planificadores().items():
            with self.subTest(algo=clave):
                res = scheduler.run(procs)
                met = calculate_metrics(res)
                self.assertEqual([(s.pid, s.start, s.end) for s in res.gantt], [(None, 0, 5), ("P1", 5, 8)])
                self.assertAlmostEqual(met.cpu_utilization, (3 / 8) * 100, places=4)
    def test_round_robin_quantum_mayor_a_rafagas_equivale_a_fcfs(self) -> None:
        datos = CONJUNTOS["conjunto1"]
        res_fcfs = FCFSScheduler().run(_crear_procesos(datos))
        res_rr = RoundRobinScheduler(quantum=100).run(_crear_procesos(datos))
        self.assertEqual(
            [(s.pid, s.start, s.end) for s in res_fcfs.gantt],
            [(s.pid, s.start, s.end) for s in res_rr.gantt],
        )
    def test_round_robin_quantum_1_sin_bucle_infinito(self) -> None:
        res = RoundRobinScheduler(quantum=1).run(_crear_procesos(CONJUNTOS["conjunto2"]))
        total_cpu = sum(s.duration for s in res.gantt if s.pid is not None)
        self.assertEqual(total_cpu, sum(b for _, _, b, _ in CONJUNTOS["conjunto2"]))
if __name__ == "__main__":
    unittest.main()