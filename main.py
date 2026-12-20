"""
main.py - Punto de entrada del Simulador de Algoritmos de Planificación de CPU.

Responsable: Luis Mora (KAN-19: integración backend lógica con GUI)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_INPUT = ROOT / "data" / "conjunto1_basico.csv"


def _tabla_fallback(metricas: object) -> str:
    """Tabla mínima si ui.results_display no está disponible."""
    lineas = [
        f"=== Resultados: {metricas.algorithm} ===",
        f"Promedio Retorno (Tr) : {metricas.avg_turnaround:.2f}",
        f"Promedio Espera (Tw)  : {metricas.avg_waiting:.2f}",
        f"Promedio Respuesta    : {metricas.avg_response:.2f}",
        f"Utilización de CPU    : {metricas.cpu_utilization:.2f}%",
        f"Throughput            : {metricas.throughput:.4f} proc/ut",
        f"Tiempo total          : {metricas.total_time} ut",
    ]
    for pid, pm in metricas.per_process.items():
        lineas.append(
            f"  {pid:<6} Tr={pm.turnaround_time:>3} "
            f"Tw={pm.waiting_time:>3} Tresp={pm.response_time:>3}"
        )
    return "\n".join(lineas)


def _formatear_tabla(metricas: object) -> str:
    try:
        from ui.results_display import format_metrics_table
    except ImportError:
        return _tabla_fallback(metricas)
    return format_metrics_table(metricas)


def _gantt_texto(segments: list[object]) -> str:
    try:
        from ui.gantt_chart import format_gantt_text

        texto = format_gantt_text(segments)
        if texto:
            return texto
    except (ImportError, NotImplementedError):
        pass
    return "  ".join(
        f"{segment.pid or 'IDLE'}[{segment.start}-{segment.end}]"
        for segment in segments
    )


def _ejecutar_cli(args: argparse.Namespace) -> int:
    from core.metrics import calculate_metrics
    from core.scheduler import Scheduler
    from utils.file_handler import load_processes

    ruta = Path(args.input) if args.input else DEFAULT_INPUT
    try:
        procesos = load_processes(ruta)
    except (OSError, TypeError, ValueError) as exc:
        print(f"[ERROR] No se pudieron cargar los procesos: {exc}", file=sys.stderr)
        return 2

    planificador = Scheduler()
    try:
        if args.compare:
            resultados = planificador.compare_all(procesos, quantum=args.quantum)
            metricas_por_algo = {
                nombre: calculate_metrics(resultado)
                for nombre, resultado in resultados.items()
            }
            try:
                from ui.results_display import format_comparison_table
            except ImportError:
                for nombre, metricas in metricas_por_algo.items():
                    print(
                        f"{nombre:<26} Tw={metricas.avg_waiting:>6.2f} "
                        f"Tr={metricas.avg_turnaround:>6.2f} "
                        f"CPU={metricas.cpu_utilization:>6.2f}%"
                    )
            else:
                print(format_comparison_table(metricas_por_algo))
            return 0

        resultado = planificador.run(
            procesos,
            args.algorithm,
            quantum=args.quantum,
            preemptive=args.preemptive,
        )
    except NotImplementedError as exc:
        print(
            "[PENDIENTE] Los planificadores (KAN-10 a KAN-14) aún no están "
            "implementados por el Arquitecto de Lógica.",
            file=sys.stderr,
        )
        print(f"Detalle técnico: {exc!r}", file=sys.stderr)
        return 3
    except (TypeError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    metricas = calculate_metrics(resultado)
    print(_formatear_tabla(metricas))
    print("\n=== Diagrama de Gantt ===")
    print(_gantt_texto(resultado.gantt))
    return 0


def _ejecutar_gui() -> int:
    try:
        from ui.interface import SimulatorApp
    except ImportError as exc:
        print(
            f"[ERROR] No se pudo importar la GUI (¿CustomTkinter instalado?): {exc}",
            file=sys.stderr,
        )
        return 2

    try:
        aplicacion = SimulatorApp()
        aplicacion.run()
    except NotImplementedError as exc:
        print(
            "[PENDIENTE] La interfaz gráfica (KAN-16) aún no está implementada. "
            "Mientras tanto puedes usar: python main.py --cli",
            file=sys.stderr,
        )
        print(f"Detalle técnico: {exc!r}", file=sys.stderr)
        return 3
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Inicia la GUI o, con --cli, la integración backend por consola."""
    parser = argparse.ArgumentParser(
        description="Simulador de Algoritmos de Planificación de CPU (UCAB - SO)."
    )
    parser.add_argument(
        "--cli", action="store_true", help="Ejecuta la integración backend por consola."
    )
    parser.add_argument(
        "--algorithm", default="FCFS", help="Algoritmo: FCFS, SJF, SRTF, RR o Prioridad."
    )
    parser.add_argument("--quantum", type=int, default=2, help="Quantum para Round Robin.")
    parser.add_argument(
        "--preemptive", action="store_true", help="Prioridad apropiativa."
    )
    parser.add_argument(
        "--compare", action="store_true", help="Compara todos los algoritmos."
    )
    parser.add_argument(
        "--input", type=Path, help="Archivo CSV/JSON de procesos (por defecto, conjunto1)."
    )
    args = parser.parse_args(argv)

    uso_cli = (
        args.cli
        or args.compare
        or args.input is not None
        or args.algorithm != "FCFS"
        or args.preemptive
    )
    return _ejecutar_cli(args) if uso_cli else _ejecutar_gui()


if __name__ == "__main__":
    raise SystemExit(main())
