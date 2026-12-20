# Contratos de interfaz y E/S (KAN-9)

**Responsable:** Luis Mora (Administrador de Integración y Entorno), en coordinación con Samuel Mundaray (GUI).  
**Versión:** 1.1 · **Fecha:** 20/12/2026.

Este documento fija la forma en que los módulos se llaman entre sí. Sirve para que el frontend (Samuel/Carlos), el backend (Xian/David) y QA (Alejandro) trabajen sin cambiar firmas.

---

## 1. Mapa de módulos y estado

| Módulo | Responsable | KAN | Estado actual |
| :-- | :-- | :-- | :-- |
| `core/process.py` | Xian León | KAN-7 | Contrato de campos definido; validación y `reset()` pendientes. |
| `core/algorithms/base.py` | Xian León | KAN-8 | `GanttSegment`, `SimulationResult` y `BaseScheduler` definidos; `_prepare()` pendiente. |
| `core/algorithms/*.py` | Xian León | KAN-10…14 | Clases creadas; `run()` pendiente. |
| `core/scheduler.py` | Xian / **Luis** | KAN-8 / **KAN-19** | Fachada `Scheduler` implementada. |
| `core/metrics.py` | David Díaz | KAN-15 | Implementado y probado con mocks. |
| `utils/file_handler.py` | **Luis** / Samuel | **KAN-9** | Implementado. |
| `utils/process_generator.py` | **Luis** / Samuel | **KAN-9** | Implementado. |
| `ui/interface.py` | Samuel Mundaray | KAN-16 | Implementado (formulario, carga, simulación y comparativa). |
| `ui/gantt_chart.py` | Carlos Carrero | KAN-17 | Implementado (Gantt interactivo, temas y texto). |
| `ui/results_display.py` | Carlos / David | KAN-18 | Implementado. |
| `tests/` | Alejandro Pérez | KAN-12/KAN-20 | Implementado. |

> Regla de oro: nadie cambia el nombre de un campo o de una función sin avisar al equipo. Los tests y la GUI dependen de estos nombres.

---

## 2. Contrato del proceso (`core.process.Process`)

```python
Process(pid: str, arrival_time: int, burst_time: int, priority: int = 0)
```

| Campo | Tipo | Regla |
| :-- | :-- | :-- |
| `pid` | `str` | No vacío, único en la simulación. |
| `arrival_time` | `int` | `>= 0`. |
| `burst_time` | `int` | `> 0`. |
| `priority` | `int` | `>= 0`. **Menor número = mayor prioridad.** |
| `state` | `ProcessState` | `NUEVO → LISTO → EJECUTANDO → TERMINADO`. |
| `remaining_time` | `int` | Lo llena el planificador. |
| `start_time` | `int \| None` | Primera vez que entra a CPU. |
| `finish_time` | `int \| None` | Instante en que termina. |

**Importante:** `run()` no debe mutar los procesos recibidos. La fachada `Scheduler` ya los copia con `deepcopy`.

---

## 3. E/S de conjuntos de procesos (`utils`)

### `load_processes(path: str | Path) -> list[Process]`

- Acepta `.csv` y `.json`.
- CSV: cabecera exacta `pid,arrival_time,burst_time,priority` (se tolera BOM y espacios).
- JSON: lista de objetos, u objeto con clave `processes` / `procesos`.
- Errores: `FileNotFoundError`, `ValueError` (formato, campos, rangos, PID duplicado), `TypeError` (tipos inválidos).

### `save_processes(processes: list[Process], path: str | Path) -> None`

- Escribe solo los cuatro campos de entrada.
- Crea el directorio padre si no existe.
- Errores: `ValueError` si la extensión no es `.csv`/`.json`; `TypeError` si un elemento no es `Process`.

### `generate_random_processes(count, max_arrival=20, min_burst=1, max_burst=10, max_priority=5, seed=None) -> list[Process]`

- `seed` reproducible con `random.Random(seed)`.
- IDs `P1…Pn`. Valida todos los rangos.

---

## 4. Fachada de planificación (`core.scheduler.Scheduler`)

```python
scheduler = Scheduler()

scheduler.available_algorithms() -> list[str]
scheduler.normalize_name("rr") -> "Round Robin"

resultado = scheduler.run(
    processes: list[Process],
    algorithm: str,
    quantum: int = 2,
    preemptive: bool = False,
) -> SimulationResult

comparativa = scheduler.compare_all(processes, quantum=2) -> dict[str, SimulationResult]
```

**Nombres canónicos devueltos por `available_algorithms()`:**

1. `FCFS`
2. `SJF`
3. `Round Robin`
4. `Prioridad (No Apropiativa)`
5. `Prioridad (Apropiativa)`
6. `SRTF`

**Alias aceptados:** `FIFO`, `RR`, `RR_Q2`, `RR_Q4`, `Prioridad`, `Prioridad NP/P`, `Priority`, `Priority NP/P`, `SJF no apropiativo`, `SJF apropiativo` (este último equivale a SRTF).

- `RR_Q2` y `RR_Q4` fijan el quantum en **2** y **4** respectivamente, sin depender de `--quantum`. Esto coincide con la convención de `tests/resultados_esperados.py`.
- El parámetro `preemptive=True` activa la variante apropiativa aunque se seleccione el alias `Prioridad`. La GUI (Samuel, KAN-16) envía este indicador desde su casilla “Apropiativa”.

**Validaciones de la fachada:**

- Lista vacía → `ValueError`.
- PIDs repetidos → `ValueError`.
- Elemento que no sea `Process` → `TypeError`.
- `quantum` inválado para Round Robin → `ValueError`.
- `preemptive` no booleano → `TypeError`.
- Algoritmo desconocido → `ValueError` con la lista de disponibles.

---

## 5. Resultado y métricas

```python
SimulationResult(algorithm, processes, gantt, params)
GanttSegment(pid: str | None, start: int, end: int)
```

- `pid=None` significa **CPU ociosa**; debe existir segmento incluso antes de la primera llegada.
- Los segmentos deben ser **contiguos desde t = 0**, sin huecos ni solapes.
- Cambio de contexto = 0.

```python
from core.metrics import calculate_metrics, pick_best_algorithm

metricas = calculate_metrics(resultado)
# SimulationMetrics(algorithm, per_process, avg_turnaround, avg_waiting,
#                   avg_response, cpu_utilization, throughput, total_time)

mejor = pick_best_algorithm(comparativa_de_metricas)  # menor Tw; desempates Tr, Tresp, CPU
```

**Fórmulas:** `Tr = finish - arrival`, `Tw = Tr - burst`, `Tresp = start - arrival`, `CPU% = busy / total_time * 100`.

---

## 6. Flujo de integración (KAN-19)

```text
CSV/JSON  →  load_processes  →  Scheduler.run  →  SimulationResult
                                      │                  │
                                      │                  ├→ calculate_metrics → tablas/gráficos
                                      │                  └→ GanttSegment[] → Gantt (Carlos)
                                      └→ GUI (Samuel): selector + parámetros + procesos
```

La GUI debe llamar **exactamente** a `Scheduler.run(...)` y pasar el `SimulationResult` a `calculate_metrics` y al renderizador de Gantt. `main.py` implementa el mismo flujo por consola (`python main.py --cli`) como respaldo mientras la GUI no esté lista.

---

## 7. Checklist antes de integrar

- [x] `Process.__post_init__` valida campos y `reset()` restaura estado (Xian, KAN-7).
- [x] `BaseScheduler._prepare()` valida vacío/PIDs y devuelve copias (Xian, KAN-8).
- [x] Los cinco `run()` de algoritmos devuelven Gantt contiguo (Xian, KAN-10…14).
- [x] `SimulatorApp` construye el formulario y llama a `Scheduler.run` (Samuel, KAN-16).
- [x] `format_gantt_text` / `build_gantt_figure` implementados (Carlos, KAN-17).
- [x] `pytest` verde (Alejandro, KAN-12/KAN-20): 19 pruebas, `OK` en 0.79 s.

**Estado al cierre:** todos los puntos del checklist están completados. `python main.py --cli --compare` corre sin avisos `[PENDIENTE]`. El mensaje de rescate sigue existiendo en `main.py` para el caso de que un futuro cambio deje algún módulo sin implementar.
