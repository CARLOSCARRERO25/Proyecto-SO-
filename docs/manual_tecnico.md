# Manual técnico — Simulador de Algoritmos de Planificación de CPU

**Proyecto:** Sistemas Operativos · UCAB · Ing. Gustavo Lara Jr.  
**Responsable del documento:** Luis Mora (Administrador de Integración y Entorno · KAN-22).  
**Versión:** 1.0 · 20/12/2026.

---

## 1. Propósito y alcance

El simulador modela la planificación de CPU con seis algoritmos y calcula métricas de rendimiento. Este manual describe la arquitectura, el entorno, los comandos y el estado real de cada módulo. Para el uso desde el punto de vista de la persona que opera el programa, consulta `manual_usuario.md`.

---

## 2. Arquitectura general

```text
main.py                 → punto de entrada (GUI o --cli)
├── ui/                 → interface.py (Samuel), gantt_chart.py (Carlos),
│                         results_display.py (Carlos/David)
├── core/
│   ├── process.py      → PCB y estados (Xian)
│   ├── scheduler.py    → fachada KAN-19 (Xian/Luis)
│   ├── metrics.py      → motor analítico (David)
│   └── algorithms/     → base.py + FCFS, SJF, RR, Prioridad, SRTF (Xian)
├── utils/              → file_handler.py, process_generator.py (Luis/Samuel)
├── data/               → tres conjuntos obligatorios en CSV
├── tests/              → suite determinista y de estrés (Alejandro)
├── scripts/            → profiling.py (Alejandro/David) y auditoria_pep8.py
└── docs/               → contratos y manuales (Luis)
```

El flujo de datos es unidireccional:

`CSV/JSON → load_processes → Scheduler.run → SimulationResult → calculate_metrics → tablas/gráficos/Gantt`.

---

## 3. Entorno de desarrollo

Según el anteproyecto: **Windows 11 Pro 23H2 (build 22631)**, **Python 3.10+**, **VS Code 1.95+**, **CustomTkinter 5.2+**, **Matplotlib 3.8+**, **pytest 8+**, **psutil 5.9+** y **Black 24+**.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Extensiones recomendadas en VS Code: Python, Pylance, Black Formatter, GitLens y GitHub Pull Requests and Issues.

---

## 4. Ejecución

### Interfaz gráfica (cuando KAN-16 esté terminada)

```powershell
python main.py
```

### Modo consola de respaldo (KAN-19, disponible ya)

```powershell
python main.py --cli
python main.py --cli --algorithm RR --quantum 3 --input data/conjunto2_variado.csv
python main.py --cli --compare --quantum 2
```

Si los algoritmos siguen en stub, el programa imprime un aviso `[PENDIENTE]` indicando el KAN responsable, en vez de terminar con un traceback confuso.

---

## 5. Contratos que debe respetar el equipo

Resumen rápido (detalle completo en `docs/contratos_interfaz.md`):

- `Scheduler.run(processes, algorithm, quantum=2, preemptive=False)` devuelve `SimulationResult`.
- `compare_all(processes, quantum=2)` devuelve `dict[str, SimulationResult]` con los seis algoritmos.
- `calculate_metrics(result)` devuelve `SimulationMetrics` con promedios, CPU y throughput.
- `GanttSegment(pid, start, end)`; `pid=None` = CPU ociosa; segmentos contiguos desde `t=0`.
- `Process`: `pid` único, `arrival_time >= 0`, `burst_time > 0`, `priority >= 0` (menor número = mayor prioridad).
- Ningún `run()` debe mutar la lista ni los objetos de entrada.

---

## 6. Control de versiones (GitFlow)

Ramas definidas para el equipo:

| Rama | Origen → destino | Uso |
| :-- | :-- | :-- |
| `main` | Producción | Único historial estable; nunca se rompe. |
| `develop` | Integración | Convergen las features terminadas. |
| `feature/<nombre>` | `develop` → `develop` | Una tarea KAN por rama (KAN-9, KAN-19…). |
| `release/<versión>` | `develop` → `main` y `develop` | QA final y pulido. |
| `hotfix/<error>` | `main` → `main` y `develop` | Corrección crítica en producción. |

Convención de commits: `[ADD]`, `[FIX]`, `[REF]`, `[DEL]`, seguido de una descripción corta. Antes de hacer `push`: `git pull --rebase`, ejecutar QA y revisar el diff. **No se hace commit ni push automático desde los scripts de este repositorio.**

---

## 7. QA y verificación

```powershell
pytest                              # requiere pytest instalado
python -m unittest discover -s tests -t .   # alternativa sin pytest
python scripts/auditoria_pep8.py            # solo lectura; --fix reformatea
python scripts/profiling.py --n 150 --top 12
```

Auditoría de estado al 20/12/2026:

- `test_metrics.py` y `test_results_display.py`: OK.
- `test_deterministas.py` y `test_estres.py`: en rojo mientras KAN-10…14 estén en stub (`NotImplementedError`).
- No se usa `--fix` de Black sin autorización del equipo para no reformatear código ajeno.

---

## 8. Estado de entrega por responsable

| Integrante | Rol | Entregables | Estado |
| :-- | :-- | :-- | :-- |
| Xian León | Arquitecto de Lógica | PCB, algoritmos, Gantt de datos | Contratos listos; `run()` pendiente. |
| David Díaz | Métricas | `core/metrics.py` | Listo. |
| Samuel Mundaray | GUI | `ui/interface.py` | Pendiente. |
| Carlos Carrero | Visualización | Gantt y panel comparativo | Comparativo listo; Gantt pendiente. |
| Alejandro Pérez | QA | Tests, perfilado | Listo (en espera de algoritmos). |
| **Luis Mora** | **Integración y Entorno** | **KAN-9, KAN-19, KAN-22, repo y docs** | **Entregado en este repositorio.** |

---

## 9. Cómo agregar un algoritmo nuevo (sin romper contratos)

1. Crear `core/algorithms/<nombre>.py` con una subclase de `BaseScheduler` y `name` propio.
2. Cumplir las siete reglas del contrato en `core/algorithms/base.py`.
3. Registrar la clase en `Scheduler.ALGORITHMS` (KAN-19, Luis) y un alias en `_ALIASES` si hace falta.
4. Agregar los resultados esperados en `tests/resultados_esperados.py` (Alejandro).
5. Correr QA y actualizar `docs/contratos_interfaz.md`.

---

## 10. Solución de problemas

| Síntoma | Causa probable | Acción |
| :-- | :-- | :-- |
| `No module named pytest` | No se activó el entorno virtual. | Activar `.venv` y `pip install -r requirements.txt`. |
| `No module named matplotlib` | Falta dependencia gráfica. | Instalar `requirements.txt`; el modo `--cli` usa tabla de respaldo. |
| `[PENDIENTE] planificadores…` | KAN-10…14 aún en stub. | Esperar a Xian; la fachada ya está lista. |
| `[PENDIENTE] interfaz gráfica…` | KAN-16 en stub. | Usar `python main.py --cli`. |
| `El quantum debe ser un entero positivo` | `--quantum 0` o negativo. | Pasar `--quantum 1` o mayor. |
| `Hay PIDs repetidos` | CSV/JSON con `pid` duplicado. | Corregir el archivo de entrada. |

Los archivos de esta carpeta se entregan como Markdown editable y como PDF para el entregable final.
