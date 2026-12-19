"""
gantt_chart.py - Renderizado del diagrama de Gantt interactivo (Matplotlib).

Responsable: Carlos Carrero (KAN-17)
"""

from __future__ import annotations

from core.algorithms.base import GanttSegment


def build_gantt_figure(segments: list[GanttSegment], title: str = "Diagrama de Gantt"):
    """Genera y devuelve una figura de Matplotlib para incrustar en CustomTkinter."""
    # TODO (Carlos Carrero, KAN-17)
    raise NotImplementedError


def format_gantt_text(segments: list[GanttSegment]) -> str:
    """Versión textual del diagrama de Gantt (útil en consola/respaldo)."""
    # TODO (Carlos Carrero, KAN-17)
    raise NotImplementedError
