# Manual técnico — Simulador de Algoritmos de Planificación de CPU

**Proyecto:** Sistemas Operativos · UCAB · Ing. Gustavo Lara Jr.  
**Responsable del documento:** Luis Mora (Administrador de Integración y Entorno · KAN-22).  
**Versión:** 1.1 · 20/12/2026.

---

## 1. Propósito y alcance

El simulador modela la planificación de CPU con seis algoritmos y calcula métricas de rendimiento. Este manual describe la arquitectura, el entorno, los contratos, las invariantes del motor de simulación, el estado real de cada módulo y la verificación. Para el uso operativo, consulta `manual_usuario.md`.

**Alcance incluido:** FCFS, SJF, Round Robin, Prioridad no apropiativa, Prioridad apropiativa y SRTF; carga CSV/JSON; Gantt textual y gráfico; métricas y comparativa; interfaz CustomTkinter y CLI.

**Alcance excluido:** MLQ/MLFQ. La rúbrica lo menciona como tema avanzado, pero no tiene KAN asignado y SRTF ya cubre el nivel de apropiación. Se declara explícitamente para no improvisar en la defensa.

---

## 2. Arquitectura general

```text
main.py                 → punto de entrada (GUI o --cli)
├── ui/                 → interface.py (Samuel), gantt_chart.py (Carlos),
│                         results_display.py (Carlos/David)
├── core/
│   ├── process.py      → PCB y estados (Xian)
│   ├── scheduler.py    → fachada KAN-19 (Luis)
│   ├── metrics.py      → motor analítico (David)
│   └── algorithms/     → base.py + FCFS, SJF, RR, Prioridad, SRTF (Xian)
├── utils/              → file_handler.py, process_generator.py (Luis/Samuel)
├── data/               → tres conjuntos obligatorios en CSV
├── tests/              → suite determinista, de estrés y de métricas (Alejandro)
├── scripts/            → profiling.py (Alejandro/David) y auditoria_pep8.py
├── presentacion/       → slides.pdf y guion.md
├── video/              → guion_video.md y checklist
└── docs/               → contratos, manuales y capturas (Luis)
```

El flujo de datos es unidireccional:

`CSV/JSON → load_processes → Scheduler.run → SimulationResult → calculate_metrics → tablas/gráficos/Gantt`

La capa `core` **no conoce** la interfaz. La GUI y la CLI son clientes intercambiables de la misma fachada; por eso los resultados de ambas coinciden y los tests pueden ejercitar los algoritmos sin levantar ventanas.

---

## 3. Entorno de desarrollo

Según el anteproyecto: **Windows 11 Pro 23H2 (build 22631)**, **Python 3.10+**, **VS Code 1.95+**, **CustomTkinter 5.2+**, **Matplotlib 3.8+**, **pytest 8+**, **psutil 5.9+** y **Black 24+**.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

![Instalación del entorno de desarrollo](capturas/01_instalacion.png)

Extensiones recomendadas en VS Code: Python, Pylance, Black Formatter, GitLens y GitHub Pull Requests and Issues. Ningún script del repositorio hace `commit` ni `push`: el control de versiones se ejecuta manualmente.

---

## 4. Ejecución

### Interfaz gráfica (KAN-16)

```powershell
python main.py
```

La GUI envía `preemptive` desde su casilla “Apropiativa” y pasa el `SimulationResult` al Gantt de Carlos y a la comparativa.

![Interfaz gráfica con el formulario de simulación](capturas/09_gui.png)

### Modo consola (KAN-19)

```powershell
python main.py --cli
python main.py --cli --algorithm RR_Q4 --input data/conjunto2_variado.csv
python main.py --cli --algorithm Prioridad --preemptive
python main.py --cli --compare
```

`main.py` conserva un rescate: si algún módulo vuelve a quedar en `NotImplementedError`, imprime `[PENDIENTE]` con el KAN responsable en vez de mostrar un traceback. En el estado actual ese aviso **no aparece**.

---

## 5. Contratos entre módulos

Detalle completo en `docs/contratos_interfaz.md`. Resumen:

```python
Scheduler.run(processes, algorithm, quantum=2, preemptive=False) -> SimulationResult
Scheduler.compare_all(processes, quantum=2) -> dict[str, SimulationResult]
calculate_metrics(result) -> SimulationMetrics
GanttSegment(pid: str | None, start: int, end: int)
Process(pid, arrival_time, burst_time, priority)
```

- `pid` único, `arrival_time >= 0`, `burst_time > 0`, `priority >= 0`. **Menor número = mayor prioridad**.
- `pid=None` en el Gantt significa CPU ociosa; debe existir tramo incluso antes de la primera llegada.
- Los segmentos son contiguos desde `t=0`, sin huecos ni solapes; se fusionan los contiguos del mismo PID.
- Cambio de contexto = 0.
- Ningún `run()` muta la lista ni los objetos de entrada: `BaseScheduler._prepare()` trabaja con `copy.deepcopy`.

### Correcciones aplicadas en la fachada

- `Priority` con `preemptive=True` construye la variante apropiativa. Antes el flag se ignoraba.
- `RR_Q2` y `RR_Q4` fijan el quantum en 2 y 4. Antes ambos caían en 2, mientras QA usaba 4.

---

## 6. Motor de simulación e invariantes

`core/algorithms/base.py` concentra `_prepare()` y `_simular()`, de modo que los cinco algoritmos solo aportan su criterio de selección. Las reglas que garantizan los resultados esperados son:

1. **No mutación:** copias profundas de la entrada.
2. **Validación:** lista vacía o PIDs repetidos → `ValueError`; elemento que no sea `Process` → `TypeError`.
3. **Desempate:** llegada más temprana y luego orden de aparición en la lista.
4. **Gantt contiguo:** si no hay procesos listos, se emite `IDLE` hasta la siguiente llegada.
5. **Apropiación estricta:** SRTF y Prioridad P solo desalojan si el recién llegado es **estrictamente mejor**; un empate conserva al proceso en ejecución.
6. **Round Robin:** al vencer el quantum en `t`, los procesos que llegaron en `t` entran a la cola **antes** que el proceso reencolado.
7. **Sin sobrecarga:** el cambio de contexto no consume tiempo.

| Algoritmo | Criterio | Apropiativo | Complejidad por decisión |
| :-- | :-- | :-- | :-- |
| FCFS | Orden de llegada | No | O(1) |
| SJF | Menor ráfaga total | No | O(n) |
| SRTF | Menor tiempo restante | Sí | O(n) |
| Round Robin | Cola circular, quantum fijo | Por quantum | O(1) |
| Prioridad NP | Menor número de prioridad | No | O(n) |
| Prioridad P | Menor número de prioridad | Sí | O(n) |

Con 200 procesos la suite de estrés termina en menos de 2 segundos por caso.

---

## 7. Métricas

`core/metrics.py` calcula, para cada proceso: `Tr = fin - llegada`, `Tw = Tr - ráfaga`, `Tresp = inicio - llegada`. Los promedios se obtienen dividiendo entre el número de procesos y `CPU% = tiempo_ocupado / tiempo_total * 100`. `pick_best_algorithm` elige menor `Tw`, con desempates de `Tr`, `Tresp` y CPU.

![Gráfico comparativo generado por ui/results_display.py](capturas/08_comparativa_grafico.png)

---

## 8. QA y verificación

```powershell
pytest
python -m unittest discover -s tests -t .
python scripts/auditoria_pep8.py
python scripts/profiling.py --n 150 --top 12
```

Resultado real al cierre:

```text
Ran 19 tests in 0.789s
OK
```

Cobertura: `test_deterministas.py` compara Gantt y tiempos contra `resultados_esperados.py` en tres conjuntos; `test_estres.py` verifica invariantes con 50, 100 y 200 procesos; `test_metrics.py` y `test_results_display.py` cubren el motor analítico y el panel comparativo.

`python scripts/auditoria_pep8.py` es solo lectura e informa de formato pendiente (14 archivos). **No se usa `--fix`** sin autorización del equipo para no reformatear código ajeno.

---

## 9. Control de versiones (GitFlow)

Ramas definidas para el equipo:

| Rama | Origen → destino | Uso |
| :-- | :-- | :-- |
| `main` | Producción | Historial estable. |
| `develop` | Integración | Convergen las features terminadas. |
| `feature/<nombre>` | `develop` → `develop` | Una tarea KAN por rama. |
| `release/<versión>` | `develop` → `main` y `develop` | QA final y pulido. |
| `hotfix/<error>` | `main` → `main` y `develop` | Corrección crítica. |

Convención de commits: `[ADD]`, `[FIX]`, `[REF]`, `[DEL]` + descripción corta. Antes de `push`: `git pull --rebase`, ejecutar QA y revisar el diff.

**Estado real:** solo existe `main`. `develop`, `feature/*`, `release/*` y `hotfix/*` forman parte del workflow documentado, no del historial. Se reporta con transparencia en la defensa. Los archivos `.pyc` que se habían versionado por error se retiraron del índice; `.gitignore` los ignora.

---

## 10. Estado de entrega por responsable

| Integrante | Rol | Entregables | Estado |
| :-- | :-- | :-- | :-- |
| Xian León | Arquitecto de Lógica | PCB, algoritmos, motor base | Implementado; suite en verde. |
| David Díaz | Métricas | `core/metrics.py`, perfilado | Implementado y validado. |
| Samuel Mundaray | GUI | `ui/interface.py` | Implementado y verificado con dependencias. |
| Carlos Carrero | Visualización | Gantt y panel comparativo | Implementado y verificado. |
| Alejandro Pérez | QA | Tests, resultados esperados, perfilado | Suite completa en verde. |
| **Luis Mora** | **Integración y Entorno** | **KAN-9, KAN-19, KAN-22, docs y empaquetado** | **Entregado en este repositorio.** |

---

## 11. Cómo agregar un algoritmo nuevo (sin romper contratos)

1. Crear `core/algorithms/<nombre>.py` con una subclase de `BaseScheduler` y `name` propio.
2. Llamar a `self._simular()` con el criterio de selección; no reimplementar el motor.
3. Registrar la clase en `Scheduler.ALGORITHMS` (KAN-19) y un alias en `_ALIASES` si hace falta.
4. Agregar los resultados esperados en `tests/resultados_esperados.py` (Alejandro).
5. Correr QA, actualizar `docs/contratos_interfaz.md` y regenerar los PDF.

---

## 12. Solución de problemas

| Síntoma | Causa probable | Acción |
| :-- | :-- | :-- |
| `No module named pytest` | Entorno no activado. | Activar `.venv` y `pip install -r requirements.txt`. |
| `No module named matplotlib` | Falta dependencia gráfica. | Instalar `requirements.txt`; el modo `--cli` usa tabla de respaldo. |
| `[PENDIENTE] planificadores…` | Algún `run()` volvió a stub. | Revisar `git status` y `core/algorithms/`. |
| `El quantum debe ser un entero positivo` | `--quantum 0` o negativo. | Pasar `--quantum 1` o mayor. |
| `Hay PIDs repetidos` | CSV/JSON con `pid` duplicado. | Corregir el archivo de entrada. |
| Difieren los resultados | Distinto conjunto de datos o quantum. | Fijar `--input` y `--quantum`. |

---

## 13. Entregable final

El `.zip` de entrega contiene código fuente (sin `.venv` ni `__pycache__`), manuales `.md` y `.pdf` con sus capturas, `presentacion/slides.pdf` y `guion.md`, `video/guion_video.md` y `checklist`, `requirements.txt` y `README_ENTREGABLE.md`. El MP4 con los seis integrantes se graba aparte; el repositorio deja listo el guion, las diapositivas y la checklist de verificación.
