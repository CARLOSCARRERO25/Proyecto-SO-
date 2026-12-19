"""
results_display.py - Tablas y gráficos comparativos de métricas.

Responsable: Carlos Carrero / David Díaz (KAN-18)
"""

from __future__ import annotations

from core.metrics import SimulationMetrics


def build_comparison_figure(metrics_by_algo: dict[str, SimulationMetrics]):
    """Crea gráfico de barras comparando métricas promedio entre algoritmos."""
    # TODO (Carlos Carrero / David Díaz, KAN-18)
    raise NotImplementedError


def format_metrics_table(metrics: SimulationMetrics) -> str:
    """Formatea la tabla de métricas por proceso y promedios del sistema."""
    # TODO (Carlos Carrero / David Díaz, KAN-18)
    raise NotImplementedError
