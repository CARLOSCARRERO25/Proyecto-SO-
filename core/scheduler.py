"""
scheduler.py - Motor principal de planificación y fachada hacia la GUI.

Responsable: Xian León (KAN-8) / Luis Mora (KAN-19: enlace con la GUI)
"""

from __future__ import annotations

import re
from copy import deepcopy

from core.algorithms.base import BaseScheduler, SimulationResult
from core.algorithms.fcfs import FCFSScheduler
from core.algorithms.priority import PriorityScheduler
from core.algorithms.round_robin import RoundRobinScheduler
from core.algorithms.sjf import SJFScheduler
from core.algorithms.srtf import SRTFScheduler
from core.process import Process


class Scheduler:
    """
    Orquesta la selección del algoritmo y la ejecución de simulaciones.

    Contrato esperado por QA y GUI:
      - ALGORITHMS: mapeo nombre -> clase de BaseScheduler
      - run(processes, algorithm, quantum=2, preemptive=False) -> SimulationResult
      - compare_all(processes, quantum=2) -> dict[str, SimulationResult]
    """

    ALGORITHMS: dict[str, type[BaseScheduler]] = {
        "FCFS": FCFSScheduler,
        "SJF": SJFScheduler,
        "Round Robin": RoundRobinScheduler,
        "Prioridad (No Apropiativa)": PriorityScheduler,
        "Prioridad (Apropiativa)": PriorityScheduler,
        "SRTF": SRTFScheduler,
    }

    _ALIASES: dict[str, str] = {
        "fifo": "FCFS",
        "sjfnoapropiativo": "SJF",
        "sjfapropiativo": "SRTF",
        "roundrobin": "Round Robin",
        "rr": "Round Robin",
        "rrq2": "Round Robin",
        "rrq4": "Round Robin",
        "prioridad": "Prioridad (No Apropiativa)",
        "prioridadnp": "Prioridad (No Apropiativa)",
        "priority": "Prioridad (No Apropiativa)",
        "prioritynp": "Prioridad (No Apropiativa)",
        "prioridadapropiativa": "Prioridad (Apropiativa)",
        "prioridadp": "Prioridad (Apropiativa)",
        "priorityp": "Prioridad (Apropiativa)",
        "prioritypreemptive": "Prioridad (Apropiativa)",
    }

    def __init__(self) -> None:
        # Alias privado conservado por el contrato documentado en KAN-8/KAN-19.
        self._algorithms: dict[str, type[BaseScheduler]] = dict(self.ALGORITHMS)

    @staticmethod
    def _clave(nombre: str) -> str:
        return re.sub(r"[^a-z0-9]", "", str(nombre).lower())

    @classmethod
    def normalize_name(cls, algorithm: str) -> str:
        """Devuelve el nombre canónico o lanza ValueError si no existe."""
        if not isinstance(algorithm, str) or not algorithm.strip():
            raise ValueError("algorithm debe ser un nombre de algoritmo no vacío.")

        clave = cls._clave(algorithm)
        for canonico in cls.ALGORITHMS:
            if cls._clave(canonico) == clave:
                return canonico
        if clave in cls._ALIASES:
            return cls._ALIASES[clave]

        disponibles = ", ".join(cls.ALGORITHMS)
        raise ValueError(
            f"Algoritmo desconocido {algorithm!r}. Disponibles: {disponibles}."
        )

    @classmethod
    def available_algorithms(cls) -> list[str]:
        """Nombres canónicos para poblar el selector de la GUI."""
        return list(cls.ALGORITHMS)

    @staticmethod
    def _validar_entrada(processes: object) -> list[Process]:
        if not isinstance(processes, (list, tuple)):
            raise TypeError("processes debe ser una lista de Process.")
        lista = list(processes)
        if not lista:
            raise ValueError("La lista de procesos está vacía.")
        if any(not isinstance(proceso, Process) for proceso in lista):
            raise TypeError("Todos los elementos deben ser instancias de Process.")
        pids = [proceso.pid for proceso in lista]
        if len(pids) != len(set(pids)):
            raise ValueError("Hay PIDs repetidos en la lista de procesos.")
        return lista

    def build_algorithm(
        self,
        algorithm: str,
        quantum: int = 2,
        preemptive: bool = False,
    ) -> BaseScheduler:
        """Construye el planificador pedido con sus parámetros validados."""
        canonico = self.normalize_name(algorithm)

        if canonico == "Round Robin":
            if isinstance(quantum, bool) or not isinstance(quantum, int) or quantum <= 0:
                raise ValueError("El quantum debe ser un entero positivo (> 0).")
            return self.ALGORITHMS[canonico](quantum=quantum)

        if canonico.startswith("Prioridad"):
            if not isinstance(preemptive, bool):
                raise TypeError("preemptive debe ser un valor booleano.")
            return self.ALGORITHMS[canonico](
                preemptive=canonico == "Prioridad (Apropiativa)"
            )

        return self.ALGORITHMS[canonico]()

    def run(
        self,
        processes: list[Process],
        algorithm: str,
        quantum: int = 2,
        preemptive: bool = False,
    ) -> SimulationResult:
        """Ejecuta el algoritmo indicado sobre la lista de procesos."""
        lista = self._validar_entrada(processes)
        planificador = self.build_algorithm(algorithm, quantum, preemptive)
        # La fachada garantiza que la entrada nunca es mutada por la GUI.
        return planificador.run(deepcopy(lista))

    def compare_all(
        self,
        processes: list[Process],
        quantum: int = 2,
    ) -> dict[str, SimulationResult]:
        """Ejecuta todos los algoritmos para el panel comparativo."""
        lista = self._validar_entrada(processes)
        resultados: dict[str, SimulationResult] = {}
        for nombre in self.ALGORITHMS:
            planificador = self.build_algorithm(nombre, quantum=quantum)
            resultados[nombre] = planificador.run(deepcopy(lista))
        return resultados
