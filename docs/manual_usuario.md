# Manual de usuario — Simulador de Algoritmos de Planificación de CPU

**Proyecto:** Sistemas Operativos · UCAB.  
**Responsable del documento:** Luis Mora (KAN-22).  
**Versión:** 1.0 · 20/12/2026.

---

## 1. ¿Qué hace el simulador?

Toma una lista de procesos con tres datos básicos —cuándo llegan, cuánto tiempo de CPU necesitan y su prioridad— y muestra **quién usa la CPU en cada instante** (diagrama de Gantt) y **qué tan bien rindió cada algoritmo** (tiempos de espera, retorno y respuesta, uso de CPU y rendimiento).

Esto permite comparar FCFS, SJF, Round Robin, Prioridades y SRTF con los mismos datos.

---

## 2. Preparación (una sola vez)

Necesitas Windows 11, Python 3.10 o superior y VS Code. En PowerShell, dentro de la carpeta del proyecto:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si más adelante el terminal muestra `(venv)` al inicio, el entorno ya está activo.

---

## 3. Cómo ejecutar

### Opción A — Interfaz gráfica (cuando esté lista)

```powershell
python main.py
```

Allí podrás elegir el algoritmo, el quantum, si la prioridad es apropiativa, cargar un CSV y presionar **Simular** / **Comparar**. El botón de comparativa ejecuta los seis algoritmos con los mismos procesos.

> Mientras el módulo de la interfaz siga en construcción, el programa mostrará un aviso `[PENDIENTE]`. Usa la Opción B.

### Opción B — Consola (disponible desde ahora)

```powershell
python main.py --cli
python main.py --cli --algorithm RR --quantum 3 --input data/conjunto2_variado.csv
python main.py --cli --algorithm "Prioridad (Apropiativa)"
python main.py --cli --compare
```

| Parámetro | Para qué sirve |
| :-- | :-- |
| `--cli` | Fuerza la ejecución por consola. |
| `--algorithm` | `FCFS`, `SJF`, `Round Robin`, `Prioridad (No Apropiativa)`, `Prioridad (Apropiativa)`, `SRTF`. También acepta alias como `rr`. |
| `--quantum` | Duración del turno de Round Robin (por defecto 2, debe ser > 0). |
| `--preemptive` | Activa la versión apropiativa de Prioridad. |
| `--compare` | Ejecuta todos los algoritmos y muestra la tabla comparativa. |
| `--input` | Ruta a tu archivo `.csv` o `.json`. Si no lo das, usa `data/conjunto1_basico.csv`. |

---

## 4. Preparar tus propios procesos

Crea un archivo `.csv` con esta cabecera exacta:

```csv
pid,arrival_time,burst_time,priority
P1,0,8,3
P2,1,4,1
P3,2,9,4
P4,3,5,2
```

- `pid`: nombre único del proceso (por ejemplo `P1`).
- `arrival_time`: instante en que llega (entero `>= 0`).
- `burst_time`: tiempo de CPU que necesita (entero `> 0`).
- `priority`: entero `>= 0`; **el número más pequeño significa mayor prioridad**.

También puedes usar JSON:

```json
[
  {"pid": "P1", "arrival_time": 0, "burst_time": 8, "priority": 3},
  {"pid": "P2", "arrival_time": 1, "burst_time": 4, "priority": 1}
]
```

En la carpeta `data/` ya tienes tres ejemplos listos: `conjunto1_basico.csv`, `conjunto2_variado.csv` y `conjunto3_personal.csv`.

---

## 5. Cómo leer los resultados

La tabla por proceso muestra:

| Columna | Nombre | Cómo se calcula | Qué significa |
| :-- | :-- | :-- | :-- |
| `Tr` | Retorno | `fin - llegada` | Cuánto tardó en terminar desde que llegó. |
| `Tw` | Espera | `Tr - ráfaga` | Cuánto tiempo estuvo listo sin usar CPU. |
| `Tresp` | Respuesta | `inicio - llegada` | Cuánto tardó en entrar a CPU por primera vez. |

Después aparecen los promedios (`Tr`, `Tw`, `Tresp`), el **uso de CPU** en porcentaje, el **throughput** (procesos por unidad de tiempo) y el **tiempo total**.

El diagrama de Gantt se lee de izquierda a derecha: `P1[0-2] P2[2-4] P1[4-6]` significa que P1 usó la CPU de 0 a 2, luego P2 de 2 a 4, y luego P1 otra vez. `IDLE[10-15]` significa que la CPU estuvo ociosa porque aún no había llegado ningún proceso.

---

## 6. Qué algoritmo elegir

| Algoritmo | Idea | Mejor cuando |
| :-- | :-- | :-- |
| **FCFS** | Orden de llegada. | Quieres simplicidad y trato uniforme. |
| **SJF** | Primero el de ráfaga más corta (no desaloja). | Buscas baja espera promedio. |
| **SRTF** | Siempre el que menos tiempo le falta (desaloja). | Quieres la menor espera, aceptando cambios de contexto. |
| **Round Robin** | Turnos de `quantum`. | Buscas equidad y buena respuesta interactiva. |
| **Prioridad** | Atiende primero la prioridad más alta (número menor). | Hay tareas críticas. |
| **Prioridad apropiativa** | Además desaloja si llega una prioridad mejor. | La tarea crítica debe entrar de inmediato. |

El modo `--compare` marca con `*` al algoritmo con menor espera promedio; en empates se mira retorno, respuesta y uso de CPU.

---

## 7. Errores frecuentes

| Mensaje | Qué hacer |
| :-- | :-- |
| `No existe el archivo de procesos` | Revisa la ruta de `--input`. |
| `la cabecera debe ser pid,arrival_time,burst_time,priority` | Corrige los nombres de columnas del CSV. |
| `'burst_time' debe ser > 0` | Ningún proceso puede tener ráfaga 0 o negativa. |
| `PID duplicado` | Cambia el `pid` repetido. |
| `El quantum debe ser un entero positivo` | Usa `--quantum 1` o mayor. |
| `[PENDIENTE] La interfaz gráfica…` | Ejecuta con `--cli`; la GUI está en construcción. |
| `[PENDIENTE] Los planificadores…` | Los algoritmos aún están en construcción; vuelve más tarde. |

---

## 8. Consejos rápidos

- Compara siempre con **los mismos procesos**: cambia solo el algoritmo.
- Un `quantum` muy pequeño aumenta los cambios de contexto; uno muy grande se parece a FCFS.
- Si todos llegan en `t=0`, elige SJF/SRTF para ver la diferencia frente a FCFS.
- Si hay una pausa larga en el Gantt (`IDLE`), revisa los `arrival_time`: no es un error, significa que la CPU estaba libre.
