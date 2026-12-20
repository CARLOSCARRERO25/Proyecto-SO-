"""
file_handler.py - Carga y guardado de conjuntos de procesos (CSV / JSON).

Responsable: Luis Mora / Samuel Mundaray (KAN-9: Contratos de interfaz y E/S)
Formato CSV esperado: pid,arrival_time,burst_time,priority
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from core.process import Process

CAMPOS = ("pid", "arrival_time", "burst_time", "priority")


def _normalizar_clave(clave: Any) -> str:
    """Quita espacios y el BOM de una cabecera de CSV/JSON."""
    return str(clave).strip().lstrip("\ufeff")


def _entero(valor: Any, campo: str, origen: str) -> int:
    """Convierte un valor a entero o lanza ValueError con contexto."""
    if isinstance(valor, bool):
        raise ValueError(f"{origen}: '{campo}' debe ser entero, no booleano.")
    if isinstance(valor, int):
        return valor
    if isinstance(valor, str) and valor.strip():
        try:
            return int(valor.strip())
        except ValueError as exc:
            raise ValueError(
                f"{origen}: '{campo}' no es un entero válido ({valor!r})."
            ) from exc
    raise ValueError(f"{origen}: '{campo}' es obligatorio y debe ser entero.")


def _procesar_fila(fila: dict[str, Any], origen: str) -> Process:
    """Valida una fila y devuelve un Process con el contrato de core.process."""
    if not isinstance(fila, dict):
        raise ValueError(f"{origen}: se espera un objeto con los campos {CAMPOS}.")

    limpia = {_normalizar_clave(k): v for k, v in fila.items() if k is not None}
    faltantes = [campo for campo in CAMPOS if campo not in limpia]
    if faltantes:
        raise ValueError(f"{origen}: faltan campos {', '.join(faltantes)}.")
    desconocidos = sorted(set(limpia) - set(CAMPOS))
    if desconocidos:
        raise ValueError(f"{origen}: campos no reconocidos {', '.join(desconocidos)}.")

    pid = limpia["pid"]
    if not isinstance(pid, str) or not pid.strip():
        raise ValueError(f"{origen}: 'pid' debe ser una cadena no vacía.")

    arrival_time = _entero(limpia["arrival_time"], "arrival_time", origen)
    burst_time = _entero(limpia["burst_time"], "burst_time", origen)
    priority = _entero(limpia["priority"], "priority", origen)

    if arrival_time < 0:
        raise ValueError(f"{origen}: 'arrival_time' debe ser >= 0.")
    if burst_time <= 0:
        raise ValueError(f"{origen}: 'burst_time' debe ser > 0.")
    if priority < 0:
        raise ValueError(f"{origen}: 'priority' debe ser >= 0.")

    return Process(
        pid=pid.strip(),
        arrival_time=arrival_time,
        burst_time=burst_time,
        priority=priority,
    )


def load_processes(path: str | Path) -> list[Process]:
    """
    Carga procesos desde un archivo CSV o JSON validando cada fila.

    El JSON puede ser una lista de objetos o un objeto con la clave
    ``processes`` (también acepta ``procesos``).
    """
    ruta = Path(path)
    if not ruta.is_file():
        raise FileNotFoundError(f"No existe el archivo de procesos: {ruta}")

    extension = ruta.suffix.lower()
    filas: list[tuple[str, dict[str, Any]]]

    if extension == ".csv":
        with ruta.open("r", encoding="utf-8-sig", newline="") as archivo:
            lector = csv.DictReader(archivo)
            if lector.fieldnames is None:
                raise ValueError(f"El CSV está vacío: {ruta}")
            cabecera = [_normalizar_clave(nombre) for nombre in lector.fieldnames]
            if set(cabecera) != set(CAMPOS):
                raise ValueError(
                    f"{ruta}: la cabecera debe ser {','.join(CAMPOS)}; "
                    f"se recibió {','.join(cabecera)}."
                )
            filas = [
                (f"fila {numero}", fila)
                for numero, fila in enumerate(lector, start=2)
            ]
    elif extension == ".json":
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON inválido en {ruta}: {exc.msg}") from exc
        if isinstance(datos, dict):
            datos = datos.get("processes", datos.get("procesos"))
        if not isinstance(datos, list):
            raise ValueError(f"{ruta}: se espera una lista de procesos.")
        filas = [
            (f"entrada {numero}", fila)
            for numero, fila in enumerate(datos, start=1)
        ]
    else:
        raise ValueError(
            f"Formato no soportado {extension!r}. Usa un archivo .csv o .json."
        )

    procesos: list[Process] = []
    pids_vistos: set[str] = set()
    for origen, fila in filas:
        proceso = _procesar_fila(fila, origen)
        if proceso.pid in pids_vistos:
            raise ValueError(f"PID duplicado {proceso.pid!r} en {origen}.")
        pids_vistos.add(proceso.pid)
        procesos.append(proceso)

    return procesos


def save_processes(processes: list[Process], path: str | Path) -> None:
    """Guarda una lista de procesos en CSV o JSON (solo los campos de entrada)."""
    if not isinstance(processes, (list, tuple)):
        raise TypeError("processes debe ser una lista de Process.")
    if any(not isinstance(proceso, Process) for proceso in processes):
        raise TypeError("Todos los elementos deben ser instancias de Process.")

    ruta = Path(path)
    extension = ruta.suffix.lower()
    if extension not in (".csv", ".json"):
        raise ValueError(
            f"Formato no soportado {extension!r}. Usa un archivo .csv o .json."
        )

    ruta.parent.mkdir(parents=True, exist_ok=True)

    if extension == ".csv":
        with ruta.open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(CAMPOS)
            for proceso in processes:
                escritor.writerow(
                    [
                        proceso.pid,
                        proceso.arrival_time,
                        proceso.burst_time,
                        proceso.priority,
                    ]
                )
    else:
        datos = [
            {
                "pid": proceso.pid,
                "arrival_time": proceso.arrival_time,
                "burst_time": proceso.burst_time,
                "priority": proceso.priority,
            }
            for proceso in processes
        ]
        ruta.write_text(
            json.dumps(datos, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
