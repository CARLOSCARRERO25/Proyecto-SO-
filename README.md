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

## Instalación rápida (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Ejecución

```powershell
python main.py
```

## Pruebas y auditoría (QA)

```powershell
pytest
python scripts/profiling.py
python scripts/auditoria_pep8.py
```
