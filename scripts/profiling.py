from __future__ import annotations
# NOTA (David Díaz -> Alejandro Pérez, KAN-21):
# Base de profiling revisada; calculate_metrics (KAN-15) ya está implementado y
# verificado con mocks. Queda pendiente correr este benchmark completo apenas
# Xian integre los planificadores (KAN-10 a KAN-14) para analizar cuellos de
# botella reales con cProfile y psutil.
import argparse
import cProfile
import io
import pstats
import random
import sys
import time
import tracemalloc
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
try:
    import psutil
except ImportError:
    psutil = None
from core.algorithms.fcfs import FCFSScheduler
from core.algorithms.priority import PriorityScheduler
from core.algorithms.round_robin import RoundRobinScheduler
from core.algorithms.sjf import SJFScheduler
from core.algorithms.srtf import SRTFScheduler
from core.metrics import calculate_metrics
from core.process import Process
def generar_procesos(cantidad: int, semilla: int = 2026) -> list[Process]:
    rng = random.Random(semilla)
    return [
        Process(
            pid=f"P{i}",
            arrival_time=rng.randint(0, max(10, cantidad // 2)),
            burst_time=rng.randint(1, 20),
            priority=rng.randint(0, 5),
        )
        for i in range(1, cantidad + 1)
    ]
def ejecutar_perfilado(cantidad: int, top: int) -> None:
    procesos = generar_procesos(cantidad)
    schedulers = [
        ("FCFS", FCFSScheduler()),
        ("SJF", SJFScheduler()),
        ("RR (q=2)", RoundRobinScheduler(quantum=2)),
        ("Prioridad NP", PriorityScheduler(preemptive=False)),
        ("Prioridad P", PriorityScheduler(preemptive=True)),
        ("SRTF", SRTFScheduler()),
    ]
    proc_os = psutil.Process() if psutil is not None else None
    if proc_os is not None:
        proc_os.cpu_percent(interval=None)
        rss_inicial_mb = proc_os.memory_info().rss / (1024 * 1024)
        print(f"[psutil] RSS inicial: {rss_inicial_mb:.2f} MB | Núcleos lógicos: {psutil.cpu_count()}")
    else:
        print("[aviso] psutil no está instalado; ejecuta: pip install psutil")
    print(f"\n=== Benchmark con {cantidad} procesos ===")
    print(f"{'Algoritmo':<16} {'Tiempo (ms)':>12} {'Pico Mem (KB)':>15} {'CPU Uso (%)':>12}")
    print("-" * 59)
    profiler = cProfile.Profile()
    for nombre, scheduler in schedulers:
        tracemalloc.start()
        t0 = time.perf_counter()
        profiler.enable()
        try:
            resultado = scheduler.run(procesos)
            metricas = calculate_metrics(resultado)
        finally:
            profiler.disable()
            dt_ms = (time.perf_counter() - t0) * 1000
            _, pico_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        print(f"{nombre:<16} {dt_ms:>12.2f} {pico_bytes / 1024:>15.2f} {metricas.cpu_utilization:>12.2f}")
    if proc_os is not None:
        rss_final_mb = proc_os.memory_info().rss / (1024 * 1024)
        cpu_pct = proc_os.cpu_percent(interval=None)
        print(f"\n[psutil] RSS final: {rss_final_mb:.2f} MB | Delta: {rss_final_mb - rss_inicial_mb:+.2f} MB | CPU: {cpu_pct:.1f}%")
    buffer = io.StringIO()
    stats = pstats.Stats(profiler, stream=buffer).sort_stats("cumtime")
    stats.print_stats(top)
    print(f"\n=== Top {top} funciones (cProfile por cumtime) ===")
    print(buffer.getvalue())
def main() -> None:
    parser = argparse.ArgumentParser(description="Perfilado del simulador de planificación de CPU.")
    parser.add_argument("--n", type=int, default=150, help="Cantidad de procesos a simular (default: 150).")
    parser.add_argument("--top", type=int, default=12, help="Funciones a mostrar en cProfile (default: 12).")
    args = parser.parse_args()
    ejecutar_perfilado(args.n, args.top)
if __name__ == "__main__":
    main()