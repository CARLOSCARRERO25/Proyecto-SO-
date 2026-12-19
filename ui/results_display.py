"""
results_display.py - Tablas y gráficos comparativos de métricas.

Responsable: Carlos Carrero / David Díaz (KAN-18)

NOTA DE COORDINACIÓN (David Díaz -> Carlos Carrero / Samuel Mundaray / Luis Mora):
  - Este módulo ya implementa la lógica base de gráficos y tablas probada con
    datos simulados (ver tests/test_results_display.py).
  - Para cerrar KAN-18 / KAN-19 hace falta revisar con Carlos el estilo visual
    (paleta _LIGHT_THEME/_DARK_THEME, tamaño figsize) para que coincida con
    ui/gantt_chart.py, y confirmar con Samuel/Luis cómo se incrustará en
    ui/interface.py (FigureCanvasTkAgg + Textbox o Treeview).
"""

from __future__ import annotations

from matplotlib.figure import Figure

from core.metrics import SimulationMetrics, pick_best_algorithm

_LIGHT_THEME = {
    "fig_bg": "#FFFFFF",
    "ax_bg": "#F8FAFC",
    "text": "#0F172A",
    "grid": "#CBD5E1",
    "colors": ("#2563EB", "#F59E0B", "#10B981", "#6366F1"),
}

_DARK_THEME = {
    "fig_bg": "#1E1E2E",
    "ax_bg": "#2A2A3C",
    "text": "#F1F5F9",
    "grid": "#475569",
    "colors": ("#60A5FA", "#FBBF24", "#34D399", "#A78BFA"),
}


def _annotate_bars(ax, bars, fmt: str, text_color: str) -> None:
    """Agrega etiquetas numéricas sobre cada barra del gráfico."""
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            fmt.format(height),
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            color=text_color,
        )


def build_comparison_figure(
    metrics_by_algo: dict[str, SimulationMetrics],
    dark_mode: bool = False,
    figsize: tuple[float, float] = (10.0, 4.8),
) -> Figure:
    """Crea gráfico de barras comparando métricas promedio entre algoritmos."""
    if not metrics_by_algo:
        raise ValueError("metrics_by_algo no puede estar vacío.")

    theme = _DARK_THEME if dark_mode else _LIGHT_THEME
    algos = list(metrics_by_algo.keys())
    best_algo = pick_best_algorithm(metrics_by_algo)

    avg_tr = [metrics_by_algo[a].avg_turnaround for a in algos]
    avg_tw = [metrics_by_algo[a].avg_waiting for a in algos]
    avg_resp = [metrics_by_algo[a].avg_response for a in algos]
    cpu_use = [metrics_by_algo[a].cpu_utilization for a in algos]

    fig = Figure(figsize=figsize, dpi=100, facecolor=theme["fig_bg"])
    ax_times, ax_cpu = fig.subplots(
        1, 2, gridspec_kw={"width_ratios": [2.2, 1.0]}
    )

    x_positions = list(range(len(algos)))
    width = 0.25

    for ax in (ax_times, ax_cpu):
        ax.set_facecolor(theme["ax_bg"])
        ax.tick_params(colors=theme["text"], labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.5, color=theme["grid"])
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_color(theme["grid"])

    bars_tr = ax_times.bar(
        [x - width for x in x_positions],
        avg_tr,
        width=width,
        label="Retorno prom. (Tr)",
        color=theme["colors"][0],
    )
    bars_tw = ax_times.bar(
        x_positions,
        avg_tw,
        width=width,
        label="Espera prom. (Tw)",
        color=theme["colors"][1],
    )
    bars_resp = ax_times.bar(
        [x + width for x in x_positions],
        avg_resp,
        width=width,
        label="Respuesta prom. (Tresp)",
        color=theme["colors"][2],
    )

    _annotate_bars(ax_times, bars_tr, "{:.2f}", theme["text"])
    _annotate_bars(ax_times, bars_tw, "{:.2f}", theme["text"])
    _annotate_bars(ax_times, bars_resp, "{:.2f}", theme["text"])

    ax_times.set_title(
        "Tiempos Promedio por Algoritmo", color=theme["text"], fontsize=10
    )
    ax_times.set_ylabel("Unidades de tiempo", color=theme["text"], fontsize=9)
    ax_times.set_xticks(x_positions)
    ax_times.set_xticklabels(algos, rotation=15, ha="right")
    max_time_val = max(avg_tr + avg_tw + avg_resp + [1.0])
    ax_times.set_ylim(0, max_time_val * 1.18)
    legend = ax_times.legend(fontsize=8, frameon=False)
    for text in legend.get_texts():
        text.set_color(theme["text"])

    bars_cpu = ax_cpu.bar(
        x_positions,
        cpu_use,
        width=0.5,
        color=theme["colors"][3],
    )
    _annotate_bars(ax_cpu, bars_cpu, "{:.1f}%", theme["text"])
    ax_cpu.set_title("Uso de CPU (%)", color=theme["text"], fontsize=10)
    ax_cpu.set_ylabel("Porcentaje (%)", color=theme["text"], fontsize=9)
    ax_cpu.set_xticks(x_positions)
    ax_cpu.set_xticklabels(algos, rotation=15, ha="right")
    ax_cpu.set_ylim(0, 115)

    fig.suptitle(
        f"Comparativa Multialgoritmo (Mejor espera prom.: {best_algo})",
        color=theme["text"],
        fontsize=11,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    return fig


def format_metrics_table(metrics: SimulationMetrics) -> str:
    """Formatea la tabla de métricas por proceso y promedios del sistema."""
    header = (
        f"{'PID':<8} {'Llegada':>7} {'Ráfaga':>7} {'Inicio':>7} "
        f"{'Fin':>7} {'Tr':>7} {'Tw':>7} {'Tresp':>7}"
    )
    sep = "-" * len(header)
    lines = [
        f"=== Resultados: {metrics.algorithm} ===",
        header,
        sep,
    ]

    for pm in metrics.per_process.values():
        lines.append(
            f"{pm.pid:<8} {pm.arrival_time:>7} {pm.burst_time:>7} "
            f"{pm.start_time:>7} {pm.finish_time:>7} {pm.turnaround_time:>7} "
            f"{pm.waiting_time:>7} {pm.response_time:>7}"
        )

    lines.extend(
        [
            sep,
            f"Promedio Retorno (Tr)   : {metrics.avg_turnaround:.2f}",
            f"Promedio Espera (Tw)    : {metrics.avg_waiting:.2f}",
            f"Promedio Respuesta      : {metrics.avg_response:.2f}",
            f"Utilización de CPU      : {metrics.cpu_utilization:.2f}%",
            f"Throughput              : {metrics.throughput:.4f} proc/ut",
            f"Tiempo total simulado   : {metrics.total_time} ut",
        ]
    )
    return "\n".join(lines)


def format_comparison_table(
    metrics_by_algo: dict[str, SimulationMetrics],
) -> str:
    """Formatea un resumen comparativo entre varios algoritmos."""
    if not metrics_by_algo:
        raise ValueError("metrics_by_algo no puede estar vacío.")

    best_algo = pick_best_algorithm(metrics_by_algo)
    header = (
        f"{'Algoritmo':<16} {'Tr prom':>9} {'Tw prom':>9} "
        f"{'Tresp prom':>11} {'CPU (%)':>9} {'Throughput':>11}"
    )
    sep = "-" * len(header)
    lines = [
        "=== Comparativa Multialgoritmo ===",
        header,
        sep,
    ]

    for nombre, met in metrics_by_algo.items():
        marca = " *" if nombre == best_algo else ""
        etiqueta = f"{nombre}{marca}"
        lines.append(
            f"{etiqueta:<16} {met.avg_turnaround:>9.2f} {met.avg_waiting:>9.2f} "
            f"{met.avg_response:>11.2f} {met.cpu_utilization:>9.2f} "
            f"{met.throughput:>11.4f}"
        )

    lines.extend([sep, f"* Mejor algoritmo (menor Tw prom.): {best_algo}"])
    return "\n".join(lines)
