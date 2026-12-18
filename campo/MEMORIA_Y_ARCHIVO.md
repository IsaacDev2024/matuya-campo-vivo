# Memoria, deliberación y recuperación temporal

Las entregas 13 a 15 conectan dos registros. El investigador puede recuperar el estado observado en una fecha. El agente solo consulta experiencias disponibles para él en ese momento. El selector nunca lee las tablas históricas.

## Cómo evaluar una decisión

En [Persona y hogar](https://wps.jairoserrano.dev/estudio.html?view=life) selecciona habitante y fecha. **Memoria autobiográfica y social** presenta los recuerdos del habitante, las experiencias de otros y los ajustes de puntuación. La ficha de emociones eBDI muestra los niveles de prioridad, opciones disponibles, probabilidades y sorteo. El selector de tiempo marca con **Parquet** las escenas archivadas. También se pueden consultar con `/study?uid=C1&tick=N`, `/census?tick=N` y `/frozen?tick=N`. El acceso conserva la autenticación del servidor.

Para una auditoría, compara el corte de las 16:00 con el de las 18:00 y la decisión de la tarde siguiente. Comprueba si el agente tenía una experiencia previa, recibió un relato, cambió de plan y logró dedicar minutos a su objetivo. El registro de las 16:00 precede a muchas deliberaciones porque las solicitudes se escalonan hasta las 17:00. La ausencia de un plan puede significar que el agente estaba atendiendo sus obligaciones. Los cortes anteriores a la actualización carecen de la nueva memoria y no se rellenan retrospectivamente.

## 13. Archivo científico de dos niveles

[archivo.py](archivo.py) trabaja sobre jornadas cerradas. Con CAMPO_PARQUET=1 el proceso normal deja de purgar escenas, diálogos y bloques de actividad detallada por edad. El proceso independiente selecciona días hasta el último día con escena menos CAMPO_HOT_DAYS. La configuración de producción mantiene 30 días recientes. El [temporizador](../ops/matuya-archivo.timer) archiva hasta tres jornadas diez minutos después de terminar el intento anterior; con una sola jornada por pasada el archivo se rezagaba, porque el pueblo avanza unos diez días simulados por hora. Después corre la [copia analítica](ALMACENAMIENTO.md#copia-analítica-con-duckdb), que solo lee el historial. El servicio comparte el bloqueo de archivo /run/lock/matuya-copia.lock con el respaldo y el corte. Si está ocupado omite esa ejecución y reintenta en el próximo ciclo. Mientras el proceso está detenido el detalle se acumula en tablas normales.

Los datos antiguos se convierten en bloques Parquet con Zstandard de nivel 5, uno por día y tipo en la tabla frio. Para favorecer la compresión se recupera el JSON de los bloques gzip y zlib. Los archivos Parquet se almacenan como BLOB dentro de la misma base SQLite, lo que conserva una sola unidad de respaldo y permite transacciones atómicas. Los índices cortes e interlocutores localizan las escenas por paso y las conversaciones por participante. Cada escena usa su propio grupo de filas. Para una consulta personal se filtran los bloques del día por agente y minuto. La cronología individual descarta acciones posteriores al paso solicitado. Los hitos y agregados siguen en sus tablas.

Antes de retirar la versión de consulta rápida, el proceso vuelve a leer el bloque y verifica la igualdad de la tabla Arrow. En una transacción de escritura vuelve a comprobar cantidad y último rowid de cada origen, suponiendo jornadas cerradas sin ediciones de filas existentes. Se guardan datos e índices y se eliminan las filas trasladadas en la misma transacción. Una excepción revierte el lote del día. Cada lectura posterior comprueba SHA-256. Las páginas SQLite liberadas quedan disponibles para reutilización. El archivo físico puede conservar su tamaño. No se recuperan por este mecanismo los días que ya habían sido purgados.

### Operación y recuperación

La imagen incorpora PyArrow. El servicio instalado usa el contenedor matuya-social. Si se utiliza Compose con otro nombre, adapta el nombre en la unidad de servicio y activa CAMPO_PARQUET=1 en el entorno de Compose antes de recrear el servicio. El modo clásico conserva la ventana anterior de CAMPO_TRACE_DAYS. No ejecutar una versión antigua que ignore el catálogo sobre una base migrada.

```bash
sudo install -m 644 ops/matuya-archivo.{timer,service} /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now matuya-archivo.timer
sudo systemctl start matuya-archivo.service
sudo journalctl -u matuya-archivo.service -n 15
sudo docker exec matuya-social python -m campo.archivo /data/history.sqlite --days 3
```

Para detener la migración, detén el temporizador y espera a que termine el lote actual. Conserva CAMPO_PARQUET=1 para evitar el vencimiento de las filas pendientes. Ante un fallo de integridad conserva la base afectada y recupera una [copia verificada](ALMACENAMIENTO.md) en aislamiento. La consulta de escenas permite observar el pasado. No reconstruye el estado privado completo de la máquina virtual Java. Para exportar un bloque estándar desde una copia SQLite basta escribir el valor binario del campo bloque de una fila de frio a un archivo .parquet. La herramienta `python -m ops.observa_metas` combina ambos niveles.

## 14. Deliberación de segunda generación

[ebdi.py](ebdi.py) prepara las alternativas elegibles y [Ebdi.java](Ebdi.java) elige dentro de la guardia BESA. La opción del laboratorio **Memoria y plan alternativo** opera en modos B, C y D. B utiliza experiencia propia. C y D también admiten relatos. A y P conservan su funcionamiento previo. Los escenarios antiguos sin esa opción pueden leerse y los mundos en ejecución reciben el valor predeterminado al inicializarse.

La prioridad 1 no recibe ajustes de memoria. Para las demás opciones, la puntuación antes del filtro de activación es

    máximo(0, base × factor emocional + 0,18 × experiencia + 0,06 × relato)

La experiencia usa el objetivo o la métrica aprendida para comparar situaciones similares. La suma de valores ponderados se divide por uno más la suma de pesos. Cada episodio anterior de hasta 30 días pesa 0,88 elevado a los días transcurridos menos uno. Si el contexto difiere se multiplica por 0,4. Fatiga corresponde a energía inferior a 40. En otro caso se considera tensión desde 60 de estrés y contexto habitual en el resto. La influencia social toma el relato más reciente de la misma meta, con peso 0,85 elevado a los días desde la conversación. Los pesos son hipótesis experimentales.

BESA conserva la segunda opción elegible de mayor puntuación del mismo nivel, excluyendo la elegida. Tras al menos 30 minutos sin progreso, si el turno está disponible y faltan al menos 20 minutos para el cierre, se permite un único cambio. Quedan protegidos objetivos de prioridad 1, contratos de obra y metas con métrica. Las probabilidades corresponden a la elección inicial. El cambio posterior es una regla de ejecución y deja un hito. Las obligaciones y cuidados siguen teniendo prioridad.

## 15. Memoria autobiográfica y aprendizaje social

[biografia.py](biografia.py) guarda a las 18:00 hasta 16 episodios propios por deliberante. El valor de la experiencia se limita al intervalo de −1 a 1. Parte de 0,7 si completó la tarea, −0,35 si avanzó sin terminar o −0,6 sin avance. Se resta el cambio de estrés dividido por 100. Un plan abandonado por cambio de estrategia queda registrado por separado con −0,6. La variación de estrés puede deberse a otros acontecimientos, por lo que no debe interpretarse como efecto causal demostrado.

Un diálogo aceptado entre dos habitantes permite compartir su último episodio propio de hasta siete días. Se conservan hasta ocho relatos, con origen, paso del episodio, clave de diálogo y momento de recepción. Se evita volver a guardar la misma combinación de persona y episodio mientras siga en memoria. Los relatos no se retransmiten como experiencias propias. Los residentes sin deliberación vespertina pueden recibir relatos. La ampliación de puntuaciones solo actúa en agentes que usan esta deliberación. Las biografías generales y los mecanismos de aprendizaje anteriores siguen disponibles.

## Pruebas y límites

[Pruebas de regresión](../test_memoria15.py) cubren lectura de cortes y conversaciones, detección de corrupción, reversión transaccional, conservación de datos, elección Java, alternativa y límites de difusión. Ejecuta `bash ops/pruebas.sh` con Docker.

En una copia del día 262, 7.452 bloques de traza y las escenas y conversaciones del día pasaron de 26.434.702 bytes de contenido a 8.453.651 bytes de Parquet. Se excluyen los índices SQLite. En otro ensayo se avanzó una copia del día 333 desde el minuto 958 durante 123 pasos. Se observaron 43 deliberantes, 27 planes completados y ningún cambio de plan. La respuesta del estudio del cierre coincidió tras la conversión, salvo el indicador del nivel del archivo. El cambio de plan se probó con una situación controlada. Estas pruebas comprueban mecanismos y carecen de valor como calibración poblacional.

### Primera migración en el servidor

El 17 de diciembre de 2026 se archivaron los días 263 a 268 en dos lotes, con 42 escenas y un total de 47.739 filas entre los tres tipos de datos. Se compararon con SHA-256 los campos de cronología, diálogos, hitos, censo, hogar y fecha de la consulta de estudio antes y después. Los tres controles coincidieron.

| Día | Paso | SHA-256 de la selección JSON con claves ordenadas |
| --- | --- | --- |
| 264 | 379320 | f1504dd95b03228cd571dbb89edcdbbe2f5b04daa8fb157f9c9b50626e21b2d1 |
| 265 | 380760 | e002af37188f3ffb7f6efa1aa5979092fa3110c8bd4eb4f9859595f9c2bd7da5 |
| 266 | 382200 | 9e4edbffce6237aeddc8c42cda8a5ad799f187e9cee50e7f1ddc7e9152fa387f |

La comprobación usa la persona predeterminada de cada escena y `json.dumps` de Python con `sort_keys=True` sobre los campos timeline, dialogues, milestones, roster, family, tick, day y minute. Una actualización de presentación o de esquema puede cambiar la huella. El archivo de producción continúa por lotes hasta alcanzar la ventana reciente.

## Incidencia del día simulado 354

Durante la coincidencia del respaldo y el archivado con carga de pruebas, SQLite informó un bloqueo en el paso 508800. Faltan la escena y el agregado horario de las 16:00. Se conservaron 395 registros de traza de ese paso. El agregado de las 17:00 y la escena de las 18:00 volvieron a guardarse. En los análisis trata ese intervalo como dato faltante y evita imputar actividad cero. A partir de la entrega 16 el historial espera hasta 30 segundos por un bloqueo. La exclusión entre tareas y la reducción del lote buscan acortar la contención. El avance del mundo y la persistencia histórica se deben comprobar por separado.
