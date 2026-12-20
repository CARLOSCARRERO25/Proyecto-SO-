# Checklist de grabación y edición del video

**Archivo final requerido:** `video/Presentacion_Demo.mp4` · MP4 · 16:9 · 1080p · 9–11 minutos.  
**Participantes obligatorios:** Xian León, David Díaz, Samuel Mundaray, Carlos Carrero, Alejandro Pérez y Luis Mora.

## Antes de grabar

- [x] Dependencias instaladas y entorno activo (`pip install -r requirements.txt`).
- [x] `python -m unittest discover -s tests -t .` → `OK` (19 pruebas).
- [x] `python main.py --cli --compare` sin avisos `[PENDIENTE]`.
- [x] GUI abre y carga `data/conjunto1_basico.csv`.
- [x] `slides.pdf` (13 páginas) y manuales PDF (6 y 8 páginas) listos.
- [x] Guion por integrante y tiempos definidos en `guion_video.md`.
- [ ] Micrófono y cámara probados; los 6 integrantes conectados.
- [ ] Terminal con fuente ≥ 14 pt y ventana maximizada.
- [ ] Grabar en 1080p, 30 fps.

## Durante la grabación

- [ ] Cada integrante se identifica al empezar su bloque (“Por mi parte…”).
- [ ] Se explican conceptos, no solo comandos: quantum, desalojo, retorno, espera, `IDLE`.
- [ ] Se muestra la arquitectura por capas y el flujo unidireccional de datos.
- [ ] Se muestran los seis algoritmos y la comparativa con el mismo conjunto.
- [ ] Se muestran los casos borde: `IDLE`, empate en `t=1`, quantum 1 y quantum > ráfaga.
- [ ] Se enseña el flag Apropiativa en la GUI y su efecto en el Gantt.
- [ ] Se ejecuta la suite en vivo y se lee `Ran 19 tests ... OK`.
- [ ] Cada integrante explica su aporte real y una decisión técnica propia.

## Después de grabar

- [ ] Recortar silencios > 3 s; mantener grabación continua por bloque.
- [ ] Añadir títulos de capítulo con nombre del integrante y slide correspondiente.
- [ ] Verificar audio de los 6 integrantes en la reproducción final.
- [ ] Comprobar que el archivo se llama `Presentacion_Demo.mp4` y sustituye al borrador automático.
- [ ] Confirmar que el MP4 está dentro del `.zip` final.
- [ ] Repasar `presentacion/guion.md` para la sesión de preguntas.
