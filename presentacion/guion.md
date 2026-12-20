# Guion de defensa — Simulador de Algoritmos de Planificación de CPU

**Duración objetivo:** 12–14 minutos de exposición + 5–8 minutos de preguntas.  
**Material de apoyo:** `slides.pdf` (13 diapositivas), `docs/manual_usuario.pdf`, `docs/manual_tecnico.pdf` y la demo en vivo.

> Regla para la mesa: quien habla de un módulo es su responsable. Si preguntan por otro módulo, ese integrante responde y el resto se limita a completar con evidencia concreta (comando, prueba o métrica).

---

## Slide 1 — Portada (Luis, 0:30)

> “Buenas tardes. Presentamos el simulador de algoritmos de planificación de CPU desarrollado para Sistemas Operativos. Somos seis integrantes, cada uno responsable de un módulo, y hoy mostraremos la arquitectura, la demostración de los seis algoritmos y la verificación automática. Nuestra entrega incluye código, manuales con capturas y el video de la demostración.”

---

## Slide 2 — Problema y objetivo (Luis, 1:00)

> “El problema que atacamos es que la planificación de CPU es abstracta si solo se ve en teoría. Necesitábamos observar quién usa la CPU en cada instante y comparar políticas con los mismos datos. El objetivo fue construir un simulador determinista en Python que permita elegir algoritmo, cargar procesos y obtener métricas, tanto por interfaz gráfica como por consola. El cambio de contexto se modela como cero para aislar el comportamiento del algoritmo.”

Conceptos a subrayar: **planificar = decidir qué proceso ejecuta y cuándo**; **métricas = retorno, espera, respuesta, utilización y throughput**.

---

## Slide 3 — Arquitectura (Luis, 1:00)

> “La arquitectura está dividida en capas. `main.py` es el punto de entrada y decide entre GUI y CLI. La carpeta `ui` contiene el formulario y los visualizadores. La carpeta `core` concentra el bloque de control de procesos, la fachada, los algoritmos y el motor de simulación. `utils` se encarga de la carga de archivos y la generación de datos. El flujo es unidireccional: archivo → carga → fachada → resultado → métricas → tablas y gráficos. Lo importante es que `core` no conoce la interfaz: la GUI y la CLI son clientes intercambiables, por eso ambos producen los mismos números.”

---

## Slide 4 — PCB (Xian, 1:00)

> “Por mi parte diseñé el bloque de control de proceso. Cada proceso tiene un `pid` único, tiempo de llegada, ráfaga y prioridad, además de su estado y su tiempo restante. El contrato KAN-9 fija que menor número de prioridad significa mayor prioridad; por eso P2 con prioridad 1 pasa antes que P1 con prioridad 3. La validación rechaza pid vacío o duplicado, llegadas negativas, ráfaga cero y prioridad negativa. El ciclo de estados va de Nuevo a Listo, Ejecutando y Terminado, y `reset()` permite volver a simular el mismo conjunto.”

---

## Slide 5 — Motor de simulación (Xian, 1:15)

> “El motor está en `base.py` y concentra las invariantes que hacen que los resultados sean correctos. Primero, `_prepare` valida y copia los datos: ningún algoritmo muta la entrada. Segundo, el Gantt es contiguo desde cero: si no hay procesos listos se emite un bloque `IDLE`, inclusive antes de la primera llegada. Tercero, los desempates se resuelven por llegada más temprana y luego por orden de entrada. Cuarto, en los algoritmos apropiativos solo desaloja quien es estrictamente mejor, nunca por empate. Quinto, en Round Robin, cuando vence el quantum, los procesos que llegaron en ese instante entran a la cola antes que el proceso reencolado. Estas siete reglas están documentadas y son las que validan los tests.”

---

## Slide 6 — Algoritmos (Xian, 1:00)

> “Implementé los cinco planificadores sobre el motor compartido. FCFS atiende por llegada; SJF elige la ráfaga más corta sin desalojar; SRTF elige el menor tiempo restante y sí desaloja; Round Robin usa turnos de quantum; y Prioridad atiende el menor número, con variante no apropiativa y apropiativa. Además dejé los alias `RR_Q2` y `RR_Q4`, que fijan el quantum en 2 y 4 para reproducir los casos de QA sin depender de un parámetro externo.”

---

## Slide 7 — Métricas (David, 1:00)

> “Mi módulo calcula las métricas a partir del resultado de la simulación. Retorno es fin menos llegada; espera es retorno menos ráfaga; respuesta es inicio menos llegada. Los promedios se calculan sobre el número de procesos y la utilización de CPU es tiempo ocupado entre tiempo total. La función `pick_best_algorithm` selecciona menor espera promedio y desempata con retorno, respuesta y CPU. En el conjunto uno, Prioridad apropiativa y SRTF empatan con espera 6,50; el desempate por retorno y respuesta decide a favor de Prioridad apropiativa. También dejé la base de perfilado con `cProfile`, `tracemalloc` y `psutil`.”

---

## Slide 8 — Interfaz gráfica (Samuel, 1:00)

> “La interfaz tiene un formulario con selector de algoritmo, campo de quantum, casilla de apropiación y carga de archivos. Valida la entrada antes de simular y muestra errores en la barra de estado. Llama exactamente a `Scheduler.run` y entrega el resultado al Gantt y a la comparativa. Un detalle importante: la casilla Apropiativa envía el flag `preemptive` a la fachada; antes ese flag se ignoraba y ya quedó corregido, así que el checkbox cambia realmente el resultado de Prioridad.”

---

## Slide 9 — Visualización (Carlos, 1:00)

> “Yo implementé el Gantt y el panel comparativo. El Gantt se genera con Matplotlib, soporta tema claro y oscuro, fusiona bloques contiguos del mismo proceso y representa la CPU ociosa como un bloque `IDLE`. `format_gantt_text` da la versión de consola para la demo rápida. `results_display.py` genera el gráfico de barras con retorno, espera y respuesta por algoritmo, resaltando el ganador. En el conjunto personal se ve claramente el `IDLE` entre 10 y 15: la utilización baja a 75 por ciento y eso es información, no un error.”

---

## Slide 10 — QA (Alejandro, 1:15)

> “La suite de pruebas tiene tres frentes. Los resultados esperados guardan Gantt y tiempos exactos para tres conjuntos. Los tests deterministas ejecutan los seis algoritmos contra esa especificación. Los tests de estrés verifican invariantes con 50, 100 y 200 procesos y miden tiempo de ejecución. También cubrimos casos borde: llegadas simultáneas en tiempo uno, CPU ociosa, quantum uno y quantum mayor que la ráfaga. El resultado actual es 19 pruebas, todas en verde, en menos de un segundo.”

---

## Slide 11 — Integración (Luis, 1:00)

> “Mis entregables fueron los contratos, la fachada y la CLI, y la documentación. Durante la integración corregí dos comportamientos: el flag `preemptive` se ignoraba al construir Prioridad, y los alias `RR_Q2` y `RR_Q4` devolvían quantum 2 en lugar de 2 y 4. Actualicé el README, los contratos y los manuales; el técnico tiene 6 páginas y el de usuario 8, con capturas reales de instalación, consola, Gantt y GUI. También retiramos del índice los archivos compilados `.pyc` que se habían versionado por error. En Git, el historial real tiene una sola rama `main`; GitFlow está documentado como workflow previsto, y lo decimos con transparencia.”

---

## Slide 12 — Demo en vivo (todos, 2:30)

Secuencia sugerida, ejecutada por Luis con comentarios de cada responsable:

```powershell
python main.py --cli --algorithm FCFS --input data/conjunto1_basico.csv
python main.py --cli --algorithm RR_Q4 --input data/conjunto2_variado.csv
python main.py --cli --compare
python main.py
```

> “Primero FCFS con el conjunto básico: observen que P2 llegó en uno y entró en ocho, su respuesta es siete. Segundo, Round Robin con quantum cuatro: P1 se divide en turnos y los recién llegados se adelantan en la cola. Tercero, la comparativa de los seis algoritmos con el mismo conjunto: la estrella marca la menor espera. Cuarto, abrimos la interfaz, cargamos el conjunto personal y mostramos el hueco `IDLE` y la casilla Apropiativa.”

---

## Slide 13 — Cierre (Luis, 0:30)

> “Como conclusión: seis algoritmos funcionales, contratos verificados por 19 pruebas, arquitectura desacoplada y material de apoyo completo. El aprendizaje principal fue que la corrección no depende solo del algoritmo, sino de las invariantes: desempate, huecos `IDLE` y expropiación estricta. Gracias. Quedamos abiertos a preguntas; cada integrante responderá por su módulo.”

---

## Preguntas probables y respuesta dueña

| Pregunta | Responde | Respuesta corta |
| :-- | :-- | :-- |
| ¿Por qué `IDLE` antes de la primera llegada? | Xian | Porque el Gantt debe ser contiguo desde `t=0`; si el primer proceso llega en 3, los primeros 3 son CPU ociosa. |
| ¿Round Robin desaloja por llegada? | Xian | No desaloja por prioridad; solo corta por quantum y reencola. Los recién llegados entran antes que el reencolado. |
| ¿Qué pasa si dos procesos tienen la misma prioridad? | Xian | Desempata el que llegó primero y, si llegaron igual, el orden de entrada. No hay desalojo por empate. |
| ¿Cómo se calcula la utilización con huecos? | David | Tiempo ocupado entre tiempo total, incluido el `IDLE`; por eso el conjunto personal da 75 %. |
| ¿La GUI y la CLI pueden dar resultados distintos? | Luis | No: ambas llaman a la misma fachada `Scheduler.run`. |
| ¿Por qué no hay rama `develop`? | Luis | El workflow está documentado, pero el historial real quedó en `main`; se reporta tal cual. |
| ¿Se probó con muchos procesos? | Alejandro | Sí: 50, 100 y 200 procesos, con límite de 2 segundos por caso; la suite completa tarda 0.789 s. |
| ¿Qué es SRTF frente a SJF? | Xian | SJF decide por ráfaga total al seleccionar y no desaloja; SRTF decide por tiempo restante y desaloja en cada llegada. |
