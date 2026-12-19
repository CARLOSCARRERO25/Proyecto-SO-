"""
file_handler.py - Carga y guardado de conjuntos de procesos (CSV / JSON).

Responsable: Luis Mora / Samuel Mundaray (KAN-9: Contratos de interfaz y E/S)
Formato CSV esperado: pid,arrival_time,burst_time,priority
"""

from __future__ import annotations

from pathlib import Path

from core.process import Process


def load_processes(path: str | Path) -> list[Process]:
    """Carga procesos desde un archivo CSV o JSON validando cada fila."""
    # TODO (Luis Mora / Samuel Mundaray, KAN-9)
    raise NotImplementedError


def save_processes(processes: list[Process], path: str | Path) -> None:
    """Guarda una lista de procesos en CSV o JSON."""
    # TODO (Luis Mora / Samuel Mundaray, KAN-9)
    raise NotImplementedError
