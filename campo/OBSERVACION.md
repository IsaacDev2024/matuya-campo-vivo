# Observar el mundo y comparar políticas

## Vida cotidiana

El día 1 es lunes. Desde **Vida** se pueden ajustar cupos escolares, citas y preferencias dominicales. **Explorar** lleva a la escuela, el puesto de salud, la cancha y el templo. La casa comunal recibe el encuentro vecinal. El calendario usa minutos de simulación. La posición de cada agente, su energía, las urgencias y las tareas de su hogar condicionan su participación.

- De lunes a viernes hay clase de 07:00 a 12:00 para toda la población de 5 a 17 años. La opción **Todos** adapta los cupos al censo. Al actualizar una partida antigua, el valor inicial de 12 pasa a Todos una sola vez. Los límites manuales de 0, 6, 12 o 20 permiten simular escasez y dan prioridad a ausencias previas. Para que las salidas y la matrícula coincidan, configura los cupos antes de las 06:30.
- A las 06:30 el hogar recibe una hora de salida entre 06:30 y 06:45. Sus escolares emprenden el camino juntos en el horario asignado. A las 07:00 el modelo resuelve el resto del trayecto de forma abstracta, registra la asistencia y retira a los alumnos del tránsito exterior. La etiqueta de la escuela indica cuántos hay en clase. A las 12:00 salen por espacios libres cerca del colegio. No se simulan interiores, tardanzas ni vacaciones.
- Entre semana hay citas desde las 08:30. Los cupos sin asignar vuelven a ofrecerse a las 09:30. La ventana cierra a las 11:30. Se cuenta la consulta al completar 30 minutos de atención. El modelo mide acceso y espera. No contiene diagnósticos.
- De 14:00 a 17:00 se organizan turnos de cancha, formación para adultos el sábado y encuentros opcionales el domingo. Una emergencia o necesidad de cuidado puede interrumpirlos. El tiempo de camino no se suma a las horas de participación.
- El tablero muestra sueño medio registrado a las 05:00, déficit alimentario del último cierre y cuidado pendiente en el día. La primera noche puede ser parcial. Una necesidad pendiente a media mañana no equivale a un déficit definitivo.
- En **Vereda** cambia los turnos de riego y el canal de venta. **Sociedad** permite contrastar el resultado con el saldo, las horas de trabajo y la alimentación de cada familia.

## Datos persistentes

Docker guarda el estado operativo en `/data/world.json` y el historial en `/data/history.sqlite`. Son archivos distintos. El registro comienza con la instalación del módulo. No reconstruye minutos anteriores. Cada arranque genera un identificador de sesión. La hora UTC es el instante real en segundos Unix y el minuto simulado va de 0 a 1439. El registro incluye paso, día y minuto para enlazar series.

En **Vereda → Historial en CSV** descarga las siguientes tablas.

| Archivo | Frecuencia | Lectura |
| --- | --- | --- |
| horas | Inicio y cada hora simulada | Cosecha, ventas privadas, jornales, trabajo doméstico, cuidado, pérdidas y costos acumulados. Agua, clima, plagas, presupuesto y faltantes son estados. |
| personas | 18:00 | Saldo, titularidad, energía, hambre, visitas, sueño, cuidado y trabajo doméstico diario. Formación, contactos y consultas son acumulados individuales. |
| hogares | 18:00 | Composición del hogar, saldo conjunto tras el reparto, cobertura de cuidados, huerta y alimentación. |
| veredas | 18:00 | Última votación y canal vigente por vereda. Ventas netas, costos, entregas y merma son acumulados. |
| vida | 18:00 | Asistencias y ausencias escolares, consultas y minutos acumulados por actividad. Espera es el número pendiente al corte. |
| eventos | Arranque, ediciones aceptadas y cierre ordenado | Tipo y argumentos relevantes. Sin credenciales ni identidad del operador. La orden de avance se registra al terminar. |

La API autenticada acepta por ejemplo `/history/horas.csv?desde=2&hasta=8`. Incluye ambos extremos. Por defecto exporta 30 días y acepta hasta 366 días por solicitud. Pueden existir cortes repetidos tras un reinicio o restauración. Conserva la sesión para distinguirlos. Para obtener flujos diarios calcula diferencias de acumulados entre cortes consecutivos de una misma trayectoria. El registro no permite reproducir cada movimiento ni todas las decisiones internas de BESA.

El servidor almacena una respuesta de estado por versión y reutiliza tanto el JSON como su representación gzip. El cliente envía X-Matuya-Version y recibe 204 si nada cambió. Las pestañas ocultas suspenden las consultas periódicas. El renderizado continúa en el navegador. SQLite usa WAL y escribe cada corte en una transacción. La API transmite el CSV por bloques. Consulta `historyError` en /healthz y el espacio libre del disco. No se purgan datos automáticamente.

La tarea horaria de Ubuntu conserva una copia consistente del historial en `/var/backups/matuya/history.sqlite` mediante la API de copia de SQLite. Reemplaza la copia anterior. El estado tiene copias horarias separadas. No hay copia externa ni transacción común entre ambos archivos.

## Experimento sugerido

Compara dos réplicas aisladas del mismo estado, sin cambiar la partida principal. Mantén clima, censo, velocidad y reglas fijas. Cambia únicamente los cupos escolares de 6 a 12 y observa al menos cinco días lectivos completos. Contrasta las ausencias acumuladas con las edades elegibles. En otra prueba modifica solo el límite de riego y contrasta reservas con cosecha y faltantes durante un ciclo de cultivo. La comparación demuestra el comportamiento del modelo, no un efecto causal en hogares reales.

## Ampliaciones aplazadas por recursos

| Idea | Recurso y condición para retomarla |
| --- | --- |
| Más de 50 agentes y menores con decisiones autónomas | Medir CPU, heap y latencia de BESA a 100 y 250 personas en un servidor de pruebas. El grafo completo crece cuadráticamente. |
| Caminos reales con puentes, inundaciones y rutas de transporte | Incorporar cartografía validada y medir el costo de recalcular trayectorias. Hoy el movimiento usa distancia recta. |
| Cientos de réplicas con incertidumbre de parámetros | Ejecutar lotes por semillas en trabajadores separados con límites de CPU y almacenamiento. |
| Reproducción 3D minuto a minuto | Medir el crecimiento diario de trazas comprimidas y provisionar archivo externo antes de conservarlas. |
| Agentes que aprenden políticas y modelos de lenguaje | Evaluar costo por decisión y reproducibilidad fuera del servidor permanente. No hay GPU dedicada ni inferencia en el ciclo actual. |
| Tolerancia a fallos y archivo histórico remoto | Añadir almacenamiento externo, restauraciones de prueba y monitorización independiente antes de aumentar la velocidad permanente. |

## Versión 9 · Mercado y capacidad

Desde **Explorar → Mercado** se consultan la caja, las entradas y salidas y los precios minoristas. En **Sociedad → Familias y cuidados → Despensa y recibo familiar** se ve quién compra y quién vende. Los detalles de cálculo y el significado de los cuatro CSV están en [Fuentes y supuestos](FUENTES.md). La hora de corte es 17:00. Los movimientos anteriores a la migración no se reconstruyen.

### Prueba de crecimiento del mundo

Se ejecutó un contenedor temporal por tamaño, sin red, navegador ni volumen de producción. Cada escenario usa 1.440 pasos, con el primero de calentamiento fuera del cronómetro. El script genera hogares y lotes adicionales por desplazamiento de coordenadas. Es una prueba del motor y del registro SQLite, no un mapa 3D ampliado para producción.

| Versión | BESA | Hogares | Parcelas | Vínculos | Segundos por jornada | Pico MiB | Estado KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 50 | 20 | 45 | 1.225 | 13,24 | 161 | 169 |
| 8 | 75 | 30 | 68 | 2.775 | 19,05 | 171 | 322 |
| 8 | 100 | 40 | 90 | 4.950 | 30,87 | 180 | 519 |
| 8 | 150 | 60 | 135 | 11.175 | 66,98 | 198 | 1.058 |
| 9 | 100 | 40 | 90 | 4.950 | 31,50 | 183 | 540 |
| 9 | 150 | 60 | 135 | 11.175 | 60,05 | 197 | 1.089 |

Una corrida por escenario en el servidor compartido de 4 CPU. El pico incluye los procesos y la caché del contenedor. Estado indica el tamaño JSON sin comprimir del simulador, que difiere de la respuesta HTTP. En las dos pruebas con mercado el percentil 95 del tiempo por paso fue 26,9 y 51,4 ms. Todos completaron al menos una visita. No se deduce causalidad entre las versiones porque la carga concurrente varió.

Para repetir desde el proyecto desplegado, con la imagen de producción ya construida, usa un tamaño probado.

```sh
sudo docker run --rm --network none --read-only --tmpfs /tmp -i matuya-campo python - 100 < ops/capacity.py
```

La partida sigue limitada a 50 agentes y 45 parcelas. El ensayo genera poblaciones adicionales en memoria fuera del editor. Antes de habilitar 100 en la partida se debe ampliar la malla y el minimapa, asignar viviendas y comprobar los tiempos del navegador, la concurrencia de clientes y el comportamiento sostenido. Una siguiente optimización es separar del estado frecuente el grafo social y enviar sus cambios solo cuando se necesiten.

## Variación y entropía

En **Vida → Diversidad de actividades**, el navegador calcula H = −Σ p log₂(p) en bits para el pueblo y para residentes de 5 a 17 años. Cada p es la fracción de personas con una misma acción BESA en la instantánea. Se excluyen acciones vacías. Todos con una acción dan 0 bits. Dos acciones al 50 % dan 1 bit. Compara horas, grupos y catálogos de acciones equivalentes. Esta medida describe diversidad simultánea, sin medir por sí sola el realismo, el bienestar ni la incertidumbre de una decisión individual.

Para simular variación, separa las restricciones del sistema de las decisiones aleatorias. La salida escolar usa una distribución uniforme discreta de 16 minutos y la función stream de evidence.py con semilla del experimento, nombre schoolDeparture, día y hogar. No depende del orden de los agentes ni de los fotogramas. Es una hipótesis de simulación sin calibración empírica. La hora queda en departure en los familiares de /live hasta medianoche.

Para estudiar sensibilidad, repite el mismo escenario inicial en copias aisladas con varias semillas, registra versión, configuración, estado inicial y eventos externos, y compara asistencia, esperas y diversidad por hora. Para contrastar dos políticas usa pares con igual semilla. Una semilla compartida reproduce el sorteo, pero no garantiza por sí sola la reproducción exacta de toda la ejecución concurrente.
