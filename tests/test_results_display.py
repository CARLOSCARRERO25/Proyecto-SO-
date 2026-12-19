"""
test_results_display.py - Pruebas unitarias para visualización comparativa (KAN-18).

Verifica build_comparison_figure, format_metrics_table y
format_comparison_table usando SimulationMetrics generados con datos simulados.
"""

from __future__ import annotations

import io
import unittest

from matplotlib.figure import Figure

from core.metrics import SimulationMetrics, calculate_metrics
from tests.resultados_esperados import CONJUNTOS, ESPERADOS
from tests.test_metrics import _build_mock_result
from ui.results_display import (
    build_comparison_figure,
    format_comparison_table,
    format_metrics_table,
)


def _mock_conjunto1_metrics() -> dict[str, SimulationMetrics]:
    """Genera métricas simuladas para todos los algoritmos del Conjunto 1."""
    datos = CONJUNTOS["conjunto1"]
    return {
        algo: calculate_metrics(_build_mock_result(algo, datos, esperado))
        for algo, esperado in ESPERADOS["conjunto1"].items()
    }


class TestResultsDisplay(unittest.TestCase):
    """Pruebas del panel comparativo de métricas y tablas formateadas."""

    def test_build_comparison_figure_claro_y_oscuro(self) -> None:
        """Genera figura válida con dos ejes y exporta a PNG en ambos temas."""
        metrics_by_algo = _mock_conjunto1_metrics()
        for dark_mode in (False, True):
            with self.subTest(dark_mode=dark_mode):
                fig = build_comparison_figure(metrics_by_algo, dark_mode=dark_mode)
                self.assertIsInstance(fig, Figure)
                self.assertEqual(len(fig.axes), 2)

                buf = io.BytesIO()
                fig.savefig(buf, format="png")
                self.assertGreater(buf.tell(), 0)

    def test_build_comparison_figure_vacio_lanza_error(self) -> None:
        """Lanza ValueError cuando no se reciben métricas para graficar."""
        with self.assertRaises(ValueError):
            build_comparison_figure({})

    def test_format_metrics_table_contiene_procesos_y_promedios(self) -> None:
        """Incluye cada PID y los promedios del sistema en la tabla."""
        fcfs_metrics = _mock_conjunto1_metrics()["FCFS"]
        tabla = format_metrics_table(fcfs_metrics)

        self.assertIn("FCFS", tabla)
        for pid in ("P1", "P2", "P3", "P4"):
            self.assertIn(pid, tabla)
        self.assertIn("15.25", tabla)
        self.assertIn("8.75", tabla)
        self.assertIn("100.00%", tabla)

    def test_format_comparison_table_marca_mejor_algoritmo(self) -> None:
        """Incluye todos los algoritmos y señala al mejor según Tw promedio."""
        metrics_by_algo = _mock_conjunto1_metrics()
        tabla = format_comparison_table(metrics_by_algo)

        for algo in metrics_by_algo:
            self.assertIn(algo, tabla)
        self.assertIn("Mejor algoritmo", tabla)

        with self.assertRaises(ValueError):
            format_comparison_table({})


if __name__ == "__main__":
    unittest.main()
