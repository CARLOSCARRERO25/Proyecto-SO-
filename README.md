# Simulador de Algoritmos de Planificación de CPU

Proyecto de **Sistemas Operativos** — UCAB (Ing. Gustavo Lara Jr.)  
Entorno definido en el anteproyecto: **Windows 11**, **Python 3.10+**, **VS Code**, **CustomTkinter**, **Matplotlib**, **pytest**, **psutil**, **Black**.

## Estructura de archivos

- `core/` — PCB (`process.py`), fachada (`scheduler.py`), métricas (`metrics.py`) y algoritmos (`algorithms/`).
- `ui/` — Interfaz CustomTkinter (`interface.py`), diagrama de Gantt (`gantt_chart.py`) y comparativa (`results_display.py`).
- `utils/` — Carga/guardado CSV/JSON (`file_handler.py`) y generador de procesos (`process_generator.py`).
- `data/` — Conjuntos de prueba obligatorios (`conjunto1_basico.csv`, `conjunto2_variado.csv`, `conjunto3_personal.csv`).
- `tests/` — Suite de QA determinista y pruebas de estrés (Alejandro Pérez).
- `scripts/` — Perfilado `cProfile`/`psutil` y auditoría PEP 8 con Black.
- `docs/` — Contratos de interfaz, manual técnico y manual de usuario (Luis Mora, KAN-22).

## Instalación rápida (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Ejecución

### Interfaz gráfica (KAN-16, implementada; requiere dependencias)

```powershell
python main.py
```

### Modo consola de respaldo (KAN-19, disponible)

```powershell
python main.py --cli
python main.py --cli --algorithm RR --quantum 3 --input data/conjunto2_variado.csv
python main.py --cli --algorithm RR_Q4
python main.py --cli --algorithm Prioridad --preemptive
python main.py --cli --compare
```

`RR_Q2` y `RR_Q4` fijan el quantum en 2 y 4 respectivamente. `--preemptive` activa la prioridad apropiativa incluso con `--algorithm Prioridad`.

Si un módulo ajeno sigue en stub, el programa muestra un aviso `[PENDIENTE]` con el KAN correspondiente en vez de un traceback. En el estado actual ese aviso no aparece.

## Pruebas y auditoría (QA)

```powershell
pytest
python -m unittest discover -s tests -t .   # alternativa sin pytest
python scripts/profiling.py
python scripts/auditoria_pep8.py             # solo lectura; usar --fix solo con autorización
```

Resultado real: `Ran 19 tests ... OK`.

## Documentación

- [`docs/contratos_interfaz.md`](docs/contratos_interfaz.md) — firmas, formatos y reglas que debe respetar todo el equipo (KAN-9).
- [`docs/manual_tecnico.md`](docs/manual_tecnico.md) — arquitectura, entorno, GitFlow, QA y estado por responsable (KAN-22).
- [`docs/manual_usuario.md`](docs/manual_usuario.md) — paso a paso para cargar procesos, ejecutar y leer resultados (KAN-22).
- Los manuales también se entregan en PDF dentro de `docs/`, con capturas en `docs/capturas/`.
- `presentacion/` — `slides.pdf` (13 diapositivas) y `guion.md` (defensa y preguntas).
- `video/` — `guion_video.md`, `checklist.md`, `AVISO.md` y `Presentacion_Demo.mp4` de apoyo.

## Estado actual (20/12/2026)

| Módulo | Estado |
| :-- | :-- |
| `core/metrics.py`, `ui/results_display.py` | Implementados y probados (David Díaz, KAN-15/KAN-18). |
| `core/scheduler.py`, `utils/*.py`, `main.py`, `docs/*` | Implementados por Luis Mora (KAN-9, KAN-19, KAN-22); correcciones de `preemptive` y `RR_Q2/Q4`. |
| `core/algorithms/*.py`, `core/process.py` | Implementados y probados por Xian León (KAN-7, KAN-8, KAN-10–14). |
| `ui/interface.py`, `ui/gantt_chart.py` | Implementados y verificados por Samuel Mundaray (KAN-16) y Carlos Carrero (KAN-17). |
| `tests/` | Listos y pasando en verde (19 tests OK); casos borde y estrés con 50/100/200 procesos. |

> No se hacen commits ni pushes desde estos scripts. El control de versiones se gestiona manualmente siguiendo GitFlow. Actualmente solo existe la rama `main`; `develop`, `feature/*`, `release/*` y `hotfix/*` forman parte del workflow previsto, no del historial real.

## Entregable final (.zip)

El paquete de entrega debe contener:

```
Proyecto-SO-<apellidos>/
├── código fuente del repositorio (sin .venv ni __pycache__)
├── docs/            manuales .md y .pdf, capturas
├── presentacion/    slides.pdf y guion.md
├── video/           Presentacion_Demo.mp4, guion_video.md, checklist.md y AVISO.md
├── requirements.txt
└── README_ENTREGABLE.md
```

El MP4 incluido es material de apoyo y debe sustituirse por la grabación con los seis integrantes antes de entregar.
