"""
interface.py - Interfaz gráfica principal (CustomTkinter).

Responsable: Samuel Mundaray (KAN-16: Formulario GUI de entrada y configuración)
Integración backend <-> GUI: Luis Mora (KAN-19)
"""

from __future__ import annotations


class SimulatorApp:
    """
    Ventana principal del simulador.

    Componentes obligatorios (enunciado, sección 3.4):
      - Selección de algoritmo (FCFS, SJF, Round Robin, Prioridades, SRTF).
      - Configuración de parámetros (quantum, prioridad apropiativa/no).
      - Creación/edición/eliminación manual de procesos y carga desde archivo.
      - Botón para ejecutar simulación y ejecutar comparativa completa.
    """

    def __init__(self) -> None:
        # TODO (Samuel Mundaray, KAN-16): construir layout con CustomTkinter.
        raise NotImplementedError

    def run(self) -> None:
        # TODO (Samuel Mundaray, KAN-16): iniciar el mainloop de la GUI.
        raise NotImplementedError
