# Manual de usuario — Simulador de Algoritmos de Planificación de CPU

**Proyecto:** Sistemas Operativos · UCAB · Ing. Gustavo Lara Jr.  
**Responsable del documento:** Luis Mora (KAN-22).  
**Versión:** 1.1 · 20/12/2026.

---

## 1. ¿Qué hace el simulador?

Toma una lista de procesos con tres datos básicos —cuándo llegan, cuánto tiempo de CPU necesitan y su prioridad— y muestra **quién usa la CPU en cada instante** (diagrama de Gantt) y **qué tan bien rindió cada algoritmo** (tiempos de espera, retorno y respuesta, uso de CPU y rendimiento).

Esto permite comparar FCFS, SJF, Round Robin, Prioridades y SRTF con **los mismos datos**, sin instalar sistemas operativos ni modificar el equipo. Todo corre en modo usuario: es una simulación determinista, no modifica procesos reales.

El simulador ofrece dos formas de uso:

- **Interfaz gráfica (recomendada para la demo):** formulario, carga de archivos, Gantt dibujado y tabla comparativa.
- **Consola (recomendada para QA y reprocesos):** comandos reproducibles con salida en texto.

---

## 2. Preparación (una sola vez)

Necesitas **Windows 11**, **Python 3.10 o superior** y **VS Code**. En PowerShell, dentro de la carpeta del proyecto, ejecuta:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

![Instalación del entorno y dependencias](capturas/01_instalacion.png)

Si el terminal muestra `(venv)` al inicio, el entorno ya está activo. Para comprobarlo:

```powershell
python -c "import customtkinter, matplotlib, psutil; print('entorno listo')"
```

> Si PowerShell bloquea la activación con un error de directivas, ejecuta
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y vuelve a intentarlo.
> Esto solo afecta a la sesión actual.

Para salir del entorno cuando termines, escribe `deactivate`.

---

## 3. Cómo ejecutar

### Opción A — Interfaz gráfica

```powershell
python main.py
```

Se abre la ventana del simulador. El flujo es:

1. Escribe los procesos en el área de texto **o** presiona **Cargar CSV/JSON**.
2. Elige el algoritmo en el selector.
3. Ajusta el **quantum** si seleccionaste Round Robin.
4. Marca **Apropiativa** si quieres Prioridad con desalojo.
5. Presiona **Simular** para ver tabla y Gantt, o **Comparar** para los seis algoritmos.

![Ventana principal de la interfaz gráfica](capturas/09_gui.png)

> La casilla **Apropiativa** activa la variante con desalojo aunque el selector
> diga `Prioridad`. Esto quedó corregido en la fachada `core/scheduler.py`.

### Opción B — Consola

```powershell
python main.py --cli
python main.py --cli --algorithm RR --quantum 3 --input data/conjunto2_variado.csv
python main.py --cli --algorithm RR_Q4 --input data/conjunto2_variado.csv
python main.py --cli --algorithm Prioridad --preemptive
python main.py --cli --compare
```

| Parámetro | Para qué sirve |
| :-- | :-- |
| `--cli` | Fuerza la ejecución por consola. |
| `--algorithm` | `FCFS`, `SJF`, `Round Robin`, `Prioridad (No Apropiativa)`, `Prioridad (Apropiativa)`, `SRTF`, `RR_Q2`, `RR_Q4`. También acepta alias como `rr` o `fifo`. |
| `--quantum` | Duración del turno de Round Robin (por defecto 2, debe ser > 0). |
| `--preemptive` | Activa la versión apropiativa de Prioridad. |
| `--compare` | Ejecuta todos los algoritmos y muestra la tabla comparativa. |
| `--input` | Ruta a tu archivo `.csv` o `.json`. Si no lo das, usa `data/conjunto1_basico.csv`. |

`RR_Q2` y `RR_Q4` fijan el quantum en 2 y 4 respectivamente, sin importar `--quantum`. Se usan en los tests para hacer explícitas las comparaciones.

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

- `pid`: nombre único del proceso (por ejemplo `P1`). No puede repetirse.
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

En la carpeta `data/` ya tienes tres ejemplos listos:

| Archivo | Processes | Para probar |
| :-- | :-- | :-- |
| `conjunto1_basico.csv` | 4 | Orden de llegada simple, sin tiempos ociosos. |
| `conjunto2_variado.csv` | 5 | Llegadas escalonadas y prioridades mezcladas. |
| `conjunto3_personal.csv` | 5 | Empate de llegadas en `t=1` y hueco de CPU ociosa `10..15`. |

---

## 5. Ejemplos prácticos

### Ejemplo 1 — FCFS con el conjunto básico

```powershell
python main.py --cli --algorithm FCFS --input data/conjunto1_basico.csv
```

Salida real:

```text
=== Resultados: FCFS ===
PID      Llegada  Rafaga  Inicio     Fin      Tr      Tw   Tresp
----------------------------------------------------------------
P1             0       8       0       8       8       0       0
P2             1       4       8      12      11       7       7
P3             2       9      12      21      19      10      10
P4             3       5      21      26      23      18      18
----------------------------------------------------------------
Promedio Retorno (Tr)   : 15.25
Promedio Espera (Tw)    : 8.75
Promedio Respuesta      : 8.75
```

![Resultado de FCFS por consola](capturas/02_cli_fcfs.png)

**Lectura:** P1 llega en 0 y ocupa la CPU hasta 8. P2 llegó en 1, pero espera hasta 8: su `Tresp` es `8 - 1 = 7`. El promedio de espera es 8.75 unidades de tiempo.

### Ejemplo 2 — CPU ociosa con el conjunto personal

```powershell
python main.py --cli --algorithm FCFS --input data/conjunto3_personal.csv
```

El Gantt incluye `IDLE (5 ut)` entre 10 y 15 porque P4 no llega hasta `t=15`:

```text
+-----------+-----------+-----------+-------------+-----------+
| P1 (3 ut) | P2 (5 ut) | P3 (2 ut) | IDLE (5 ut) | P4 (4 ut) |
+-----------+-----------+-----------+-------------+-----------+
0           3           8           10            15          19
```

Resumen: `Total=20 ut | CPU=15 ut (75.0%) | IDLE=5 ut`. La utilización baja al 75 % por ese hueco; **no es un error**.

### Ejemplo 3 — Round Robin con quantum 4

```powershell
python main.py --cli --algorithm RR_Q4 --input data/conjunto2_variado.csv
```

![Resultado de Round Robin con quantum 4](capturas/03_cli_rr_q4.png)

P1 tiene ráfaga 10, así que se ejecuta en turnos de 4: `0-4`, luego regresa al final de la cola y termina en `20-24`. Los procesos que llegan mientras tanto entran **antes** que P1 al reencolarse.

![Gantt de Round Robin con quantum 4](capturas/07_gantt_rr.png)

Un quantum muy pequeño aumenta los cambios de contexto; uno muy grande se comporta como FCFS.

### Ejemplo 4 — SRTF con desalojo

```powershell
python main.py --cli --algorithm SRTF --input data/conjunto3_personal.csv
```

SRTF siempre elige quien tiene **menos tiempo restante**. Si en `t=1` llega un proceso más corto que el que se está ejecutando, lo desaloja; el Gantt muestra ambos tramos separados. Solo desaloja si el recién llegado es **estrictamente** mejor (no hay desalojo por empate).

![Gantt de SRTF con llegadas simultáneas y hueco de CPU](capturas/06_gantt_srtf.png)

### Ejemplo 5 — Comparativa de los seis algoritmos

```powershell
python main.py --cli --compare
```

```text
Algoritmo                  Tr prom   Tw prom  Tresp prom   CPU (%)  Throughput
------------------------------------------------------------------------------
FCFS                         15.25      8.75        8.75    100.00      0.1538
SJF                          14.25      7.75        7.75    100.00      0.1538
Round Robin                  19.25     12.75        2.00    100.00      0.1538
Prioridad (No Apropiativa)   14.25      7.75        7.75    100.00      0.1538
Prioridad (Apropiativa) *    13.00      6.50        4.25    100.00      0.1538
SRTF                         13.00      6.50        4.25    100.00      0.1538
* Mejor algoritmo (menor Tw prom.): Prioridad (Apropiativa)
```

![Tabla comparativa por consola](capturas/04_cli_compare.png)

![Gráfico comparativo de métricas promedio](capturas/08_comparativa_grafico.png)

El `*` marca al ganador por menor espera promedio; en empate se comparan retorno, respuesta y uso de CPU.

---

## 6. Cómo leer los resultados

| Columna | Nombre | Cómo se calcula | Qué significa |
| :-- | :-- | :-- | :-- |
| `Tr` | Retorno | `fin - llegada` | Cuánto tardó en terminar desde que llegó. |
| `Tw` | Espera | `Tr - ráfaga` | Cuánto tiempo estuvo listo sin usar CPU. |
| `Tresp` | Respuesta | `inicio - llegada` | Cuánto tardó en entrar a CPU por primera vez. |

Después aparecen los promedios (`Tr`, `Tw`, `Tresp`), el **uso de CPU** en porcentaje, el **throughput** (procesos por unidad de tiempo) y el **tiempo total simulado**.

El Gantt se lee de izquierda a derecha: `P1[0-2] P2[2-4] P1[4-6]` significa que P1 usó la CPU de 0 a 2, luego P2 de 2 a 4 y luego P1 otra vez. `IDLE[10-15]` indica que la CPU estuvo ociosa. Los bloques contiguos del mismo proceso se fusionan para facilitar la lectura.

---

## 7. Qué algoritmo elegir

| Algoritmo | Idea | Mejor cuando |
| :-- | :-- | :-- |
| **FCFS** | Orden de llegada. | Quieres simplicidad y trato uniforme. |
| **SJF** | Primero el de ráfaga más corta (no desaloja). | Buscas baja espera promedio y conoces las ráfagas. |
| **SRTF** | Siempre el que menos tiempo le falta (desaloja). | Quieres la menor espera, aceptando cambios de contexto. |
| **Round Robin** | Turnos de `quantum`. | Buscas equidad y buena respuesta interactiva. |
| **Prioridad** | Atiende primero la prioridad más alta (número menor). | Hay tareas críticas. |
| **Prioridad apropiativa** | Además desaloja si llega una prioridad mejor. | La tarea crítica debe entrar de inmediato. |

---

## 8. Errores frecuentes (troubleshooting)

| Mensaje | Causa | Qué hacer |
| :-- | :-- | :-- |
| `No existe el archivo de procesos` | Ruta incorrecta en `--input`. | Revisa la ruta; usa rutas relativas desde la carpeta del proyecto. |
| `la cabecera debe ser pid,arrival_time,burst_time,priority` | Columnas mal nombradas. | Corrige la primera línea del CSV. |
| `'burst_time' debe ser > 0` | Ráfaga 0 o negativa. | Toda ráfaga debe ser al menos 1. |
| `'arrival_time' debe ser >= 0` | Llegada negativa. | Usa 0 o un entero positivo. |
| `Hay PIDs repetidos en la lista de procesos.` | `pid` duplicado. | Cambia el pid repetido. |
| `El quantum debe ser un entero positivo (> 0).` | `--quantum 0` o negativo. | Usa `--quantum 1` o mayor. |

![Validación de quantum inválido](capturas/05_validacion.png)

| Síntoma | Causa | Qué hacer |
| :-- | :-- | :-- |
| `No module named customtkinter` | Entorno virtual no activado. | Ejecuta `.venv\Scripts\Activate.ps1` y `pip install -r requirements.txt`. |
| La ventana no aparece | Falta sesión gráfica o dependencia. | Usa `python main.py --cli`. |
| `[PENDIENTE] ...` | Un módulo quedó sin implementar. | Los seis algoritmos están implementados; si aparece, revisa `git status`. |
| Los números no coinciden con otro grupo | Distinto conjunto de datos. | Compara siempre con el mismo `--input`. |

---

## 9. Consejos rápidos

- Compara siempre con **los mismos procesos**: cambia solo el algoritmo.
- Un `quantum` muy pequeño aumenta los cambios de contexto; uno muy grande se parece a FCFS.
- Si todos llegan en `t=0`, prueba SJF/SRTF para ver la diferencia frente a FCFS.
- Si aparece `IDLE` en el Gantt, revisa los `arrival_time`: es información, no un fallo.
- `RR_Q2` y `RR_Q4` son alias útiles para reproducir los ejemplos de QA sin escribir `--quantum`.
- Para repetir una demo frente al profesor, usa los comandos de la sección 3: son deterministas.

---

## 10. Checklist antes de la defensa

- [x] Entorno creado y dependencias instaladas.
- [x] Interfaz gráfica abre y carga `data/conjunto1_basico.csv`.
- [x] `python main.py --cli --compare` corre sin avisos `[PENDIENTE]`.
- [x] Gantt muestra `IDLE` en `conjunto3_personal.csv`.
- [x] Casilla **Apropiativa** cambia el resultado de Prioridad.
- [x] `python -m unittest discover -s tests -t .` termina en `OK`.
