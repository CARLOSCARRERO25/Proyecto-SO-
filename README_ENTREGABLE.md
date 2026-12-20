# Proyecto SO — Entregable final

**Curso:** Sistemas Operativos · UCAB · Ing. Gustavo Lara Jr.  
**Fecha de corte:** 20/12/2026, 23:59.  
**Integrantes:** Xian León, David Díaz, Samuel Mundaray, Carlos Carrero, Alejandro Pérez, Luis Mora.

---

## Contenido del paquete

```text
Proyecto-SO-<apellidos>/
├── main.py                  punto de entrada (GUI / --cli)
├── core/                    PCB, fachada, algoritmos, motor y métricas
├── ui/                      interfaz, Gantt y panel comparativo
├── utils/                   carga CSV/JSON y generador de procesos
├── data/                    tres conjuntos obligatorios
├── tests/                   suite determinista, de estrés y de métricas
├── scripts/                 auditoría PEP 8 y perfilado
├── docs/
│   ├── contratos_interfaz.md
│   ├── manual_tecnico.md / Manual_Tecnico.pdf   (6 páginas)
│   ├── manual_usuario.md  / Manual_Usuario.pdf  (8 páginas)
│   └── capturas/           instalación, CLI, Gantt, GUI y comparativa
├── presentacion/
│   ├── slides.pdf          13 diapositivas
│   └── guion.md            guion de defensa y preguntas probables
├── video/
│   ├── Presentacion_Demo.mp4   video de apoyo (ver AVISO.md)
│   ├── guion_video.md      guion con los 6 integrantes y tiempos
│   ├── checklist.md        checklist de grabación y edición
│   └── AVISO.md            estado del archivo MP4
├── requirements.txt
├── README.md
└── README_ENTREGABLE.md     este archivo
```

> El paquete **no incluye** `.venv`, `__pycache__` ni archivos `.pyc`.

---

## Ejecución rápida

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py                      # interfaz gráfica
python main.py --cli                # consola
python main.py --cli --compare      # los seis algoritmos con el mismo conjunto
```

Verificación:

```powershell
python -m unittest discover -s tests -t .
```

Resultado esperado: `Ran 19 tests ... OK`.

---

## Estado funcional

- Los seis algoritmos están implementados y validados contra `tests/resultados_esperados.py`.
- La suite termina en verde: 19 pruebas en 0.789 s.
- GUI, Gantt, comparativa y CLI comparten la misma fachada `Scheduler.run`.
- Casos borde cubiertos: CPU ociosa (`IDLE`), empates en `t=1`, quantum 1 y quantum mayor que la ráfaga.
- `RR_Q2`/`RR_Q4` fijan quantum 2 y 4; el flag `--preemptive` activa Prioridad apropiativa también desde la GUI.

---

## Video

`video/Presentacion_Demo.mp4` es un **borrador automático** generado con las diapositivas y capturas del proyecto. No sustituye a la grabación con los seis integrantes que pide la rúbrica: antes de entregar, debe reemplazarse por la grabación real siguiendo `video/guion_video.md` y `video/checklist.md`, con intervenciones de Xian, David, Samuel, Carlos, Alejandro y Luis.

Si no se sustituye, el material de apoyo, el guion y la checklist permiten producir la versión definitiva sin rehacer el análisis.

---

## Alcance declarado

Se implementan FCFS, SJF, SRTF, Round Robin, Prioridad no apropiativa y Prioridad apropiativa. **MLQ/MLFQ queda fuera de alcance**: no tiene KAN asignado y SRTF cubre el nivel de apropiación exigido. Se declara explícitamente para evitar ambigüedad en la defensa.

El historial Git real contiene una sola rama `main`; `develop`, `feature/*`, `release/*` y `hotfix/*` forman parte del GitFlow documentado en `docs/manual_tecnico.md`, no del historial.
