# Guion de video — Demostración del simulador de planificación de CPU

**Formato:** MP4, 16:9, 1080p, 9–11 minutos.  
**Requisito de rúbrica:** participan los **6 integrantes**, con material de apoyo, lenguaje técnico preciso, explicación de conceptos y arquitectura, aporte real por rol y demostración de **todos los flujos**, incluidos casos borde.

**Material de apoyo en pantalla:** `presentacion/slides.pdf`, `docs/capturas/`, `docs/manual_usuario.pdf`, terminal con los comandos y la GUI abierta.

---

## Estructura de grabación

| Tiempo | Integrante | Pantalla | Contenido |
| :-- | :-- | :-- | :-- |
| 00:00–00:35 | Luis | Slide 1 + slide 2 | Presentación del equipo y del problema: decidir qué proceso usa la CPU y cuándo; objetivo y alcance. |
| 00:35–01:15 | Luis | Slide 3 | Arquitectura por capas y flujo unidireccional; GUI y CLI como clientes de la misma fachada. |
| 01:15–02:00 | Xian | Slide 4 + `core/process.py` | PCB, campos, validación, prioridad menor = mayor, ciclo de estados y `reset()`. |
| 02:00–03:10 | Xian | Slide 5 + `core/algorithms/base.py` | Las siete invariantes: copias, PIDs, Gantt contiguo, desempate, desalojo estricto y regla de reencolado. |
| 03:10–03:55 | Xian | Slide 6 + terminal | Los cinco algoritmos y los alias `RR_Q2`/`RR_Q4`; ejecuta FCFS. |
| 03:55–04:40 | David | Slide 7 + salida CLI | Fórmulas de Tr, Tw, Tresp, CPU% y throughput; `pick_best_algorithm` y desempate real en el conjunto1. |
| 04:40–05:25 | Samuel | Slide 8 + GUI | Formulario, carga de CSV, quantum, casilla Apropiativa, barra de estado y resultado en pantalla. |
| 05:25–06:10 | Carlos | Slide 9 + Gantt | Gantt con tema, bloques fusionados e `IDLE`; gráfico comparativo de barras. |
| 06:10–07:00 | Alejandro | Slide 10 + terminal | Suite de 19 pruebas en verde; resultados esperados y estrés con 50/100/200 procesos. |
| 07:00–07:40 | Luis | Slide 11 + repo | Correcciones de fachada, manuales de 6 y 8 páginas, higiene `.pyc` y estado Git real. |
| 07:40–09:00 | Todos | Slide 12 + terminal + GUI | Demo completa de flujos: FCFS, RR_Q4, `--compare`, GUI y casos borde. |
| 09:00–09:40 | Luis | Slide 13 | Conclusión, aprendizaje sobre invariantes y cierre. |

---

## Guion literal por bloque

### 1. Apertura — Luis

> “Buenas tardes. Somos los seis integrantes del proyecto de Sistemas Operativos y vamos a demostrar el simulador de algoritmos de planificación de CPU. Partimos de una pregunta concreta: con varios procesos listos, ¿quién usa la CPU y en qué instante? El simulador responde esa pregunta para seis políticas distintas con los mismos datos y mide qué tan bien se comporta cada una.”

### 2. Arquitectura — Luis

> “La arquitectura separa datos, lógica y presentación. `main.py` elige entre interfaz gráfica y consola. `core` contiene el proceso, la fachada, los algoritmos y el motor; no depende de la interfaz. `utils` carga CSV o JSON. El resultado viaja desde `Scheduler.run` hasta las métricas y luego al Gantt y a las tablas. Como GUI y CLI comparten la fachada, los números coinciden siempre.”

### 3. PCB — Xian

> “Mi aporte es el bloque de control de proceso. Cada proceso guarda `pid`, llegada, ráfaga, prioridad, estado y tiempo restante. Validamos que el `pid` sea único, que la ráfaga sea mayor que cero y que la prioridad sea no negativa. Usamos la convención de que menor número significa mayor prioridad. El estado pasa de Nuevo a Listo, Ejecutando y Terminado; `reset()` deja el proceso como al inicio para volver a simularlo.”

### 4. Invariantes — Xian

> “El motor concentra siete reglas. No muta la entrada porque trabaja con copias. El Gantt parte de cero y rellena con `IDLE` los huecos. Los desempates son por llegada y por orden de entrada. En SRTF y Prioridad apropiativa solo desaloja quien es estrictamente mejor. Y en Round Robin, al vencer el quantum, los recién llegados entran antes que el proceso que se reencola. Esas reglas son las que validan los resultados esperados.”

### 5. Algoritmos — Xian

> “Sobre ese motor implementé FCFS, SJF, Round Robin, Prioridad en sus dos variantes y SRTF. Cada uno aporta solo su criterio de selección. Los alias `RR_Q2` y `RR_Q4` fijan el quantum en 2 y 4 para que la comparación sea reproducible. Ahora ejecutamos FCFS sobre el conjunto básico: P1 ocupa la CPU de 0 a 8; P2 llegó en 1 y entra en 8, así que su tiempo de respuesta es 7.”

### 6. Métricas — David

> “Mi módulo transforma el resultado en indicadores. Retorno es fin menos llegada; espera es retorno menos ráfaga; respuesta es inicio menos llegada. El promedio se divide entre el número de procesos y la utilización incluye el tiempo ocioso. `pick_best_algorithm` elige la menor espera y desempata con retorno, respuesta y CPU. En este conjunto Prioridad apropiativa y SRTF empatan en espera, y el desempate decide a favor de Prioridad apropiativa.”

### 7. GUI — Samuel

> “La interfaz expone el formulario: algoritmo, quantum, casilla Apropiativa y carga de archivos. Antes de simular valida los datos y muestra cualquier error en la barra de estado. Llama a `Scheduler.run` y pasa el resultado al Gantt y a la comparativa. Vamos a cargar el conjunto personal y marcar Apropiativa: el cambio se nota en el Gantt porque el flag llega realmente a la fachada.”

### 8. Gantt — Carlos

> “Mi módulo dibuja el Gantt con Matplotlib. Respeta el tema claro u oscuro, fusiona los bloques contiguos del mismo proceso y muestra la CPU ociosa como `IDLE`. En el conjunto personal aparece un hueco entre 10 y 15: la utilización baja a 75 por ciento, y eso es información correcta, no un fallo. El panel comparativo genera las barras de retorno, espera y respuesta por algoritmo.”

### 9. QA — Alejandro

> “La verificación automática tiene 19 pruebas. Los resultados esperados guardan Gantt y tiempos exactos para tres conjuntos. Los tests deterministas comparan los seis algoritmos contra esa especificación y los de estrés repiten invariantes con 50, 100 y 200 procesos. Cubrimos también los casos borde: llegadas simultáneas en tiempo uno, `IDLE`, quantum uno y quantum mayor que la ráfaga. La suite completa termina en verde en menos de un segundo.”

### 10. Integración — Luis

> “Durante la integración corregí dos fallos de la fachada: el indicador `preemptive` se ignoraba y los alias de Round Robin devolvían el quantum equivocado. Actualicé los contratos, el README y los manuales, que ahora tienen 6 y 8 páginas con capturas reales. Retiramos los `.pyc` del índice. En Git el historial real tiene una sola rama `main`; el GitFlow está documentado como workflow previsto y lo decimos con transparencia.”

### 11. Demo conjunta — todos

> **Luis:** “Ejecutamos primero FCFS con el conjunto básico para ver el orden de llegada y los tiempos por proceso.”
>
> **Xian:** “Ahora RR con quantum cuatro: fíjense en que P1 se parte en turnos y que los procesos que llegan durante el turno se adelantan en la cola.”
>
> **David:** “Con `--compare` vemos los seis algoritmos con el mismo conjunto; la estrella marca la menor espera promedio y el desempate está implementado.”
>
> **Samuel:** “Abrimos la GUI y cargamos el conjunto personal; el formulario refleja el algoritmo y el quantum elegidos.”
>
> **Carlos:** “Aquí aparece el bloque `IDLE` entre 10 y 15 y el gráfico comparativo actualizado.”
>
> **Alejandro:** “Y esa misma ejecución es la que cubren las pruebas deterministas; si cambiáramos una invariante, la suite se pondría en rojo.”

### 12. Cierre — Luis

> “Como conclusión: los seis algoritmos funcionan, los contratos están verificados por 19 pruebas y el material de apoyo está completo. El aprendizaje más importante es que la corrección depende de invariantes precisas: desempate, huecos `IDLE` y desalojo estricto. Gracias por su atención.”

---

## Checklist de grabación y edición

**Antes de grabar**

- [x] Dependencias instaladas y entorno activo (`pip install -r requirements.txt`).
- [x] `python -m unittest discover -s tests -t .` → `OK` (19 pruebas).
- [x] `python main.py --cli --compare` sin avisos `[PENDIENTE]`.
- [x] GUI abre y carga `data/conjunto1_basico.csv`.
- [x] Slides (`slides.pdf`, 13 páginas) y manuales PDF (6 y 8 páginas) listos.
- [ ] Micrófono y cámara probados; los 6 integrantes conectados.
- [ ] Terminal con fuente ≥ 14 pt y ventana maximizada.
- [ ] Grabar en 1080p, 30 fps, con `Presentacion_Demo.mp4` como nombre final.

**Durante la grabación**

- [ ] Cada integrante se identifica al empezar su bloque (“Por mi parte…”).
- [ ] Se mencionan conceptos, no solo comandos: quantum, desalojo, retorno, espera, `IDLE`.
- [ ] Se muestran los seis algoritmos y la comparativa.
- [ ] Se muestran los casos borde: `IDLE`, empate en `t=1`, quantum 1 y quantum > ráfaga.
- [ ] Se enseña el flag Apropiativa en la GUI y su efecto.
- [ ] Se ejecuta la suite en vivo y se lee `Ran 19 tests ... OK`.

**Después de grabar**

- [ ] Recortar silencios > 3 s; mantener la grabación continua por bloque.
- [ ] Añadir títulos de capítulo con nombre del integrante y slide correspondiente.
- [ ] Verificar audio de los 6 integrantes en la reproducción final.
- [ ] Comprobar que el archivo se llama `Presentacion_Demo.mp4` y está dentro del `.zip`.
- [ ] Repasar `presentacion/guion.md` para la sesión de preguntas.
