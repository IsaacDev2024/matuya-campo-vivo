# Motor adaptativo de Matuya

[Campo](https://wps.jairoserrano.dev/campo.html) · [Estudio social](https://wps.jairoserrano.dev/estudio.html?view=town) · [Diseño de investigación](APRENDIZAJE.md) · [Motor de referencia](MOTOR.md)

Esta entrega implementa una primera versión acotada de aprendizaje. Mantiene un Human BESA por residente, el catálogo de 41 metas de referencia y las prioridades de las guardias. Los trabajadores pueden formular objetivos numéricos a partir de experiencias. La generación se limita a tres indicadores y a planes previamente autorizados. Los menores mantienen su comportamiento doméstico y escolar. No se ha implementado la invención de nuevas acciones ni la transmisión automática a descendientes.

## Recorrido de uso

1. En **Campo → Laboratorio**, con la perspectiva de investigador, abrir **Aprendizaje de metas**. Es necesario que esté activo **Metas y emociones eBDI**. El control es independiente de los modos de percepción A/B/C del laboratorio.
2. En **Estudio social → Indicadores** consultar **Aprendizaje y difusión**. Un identificador G representa un objetivo individual. Abrir su procedencia y pulsar el UID del titular o el transmisor. El corte elegido se conserva.
3. En **Persona y hogar → Aprendizaje personal** revisar muestras, preferencias y episodios. En **Emociones y metas eBDI** contrastar el puntaje y las alternativas. La realización de los bloques previstos en destino y el cumplimiento del objetivo medido al cierre son observaciones diferentes.
4. A las 18:00 se evalúan los resultados y se buscan necesidades repetidas. Una partida recién migrada carece de muestras previas. Una nueva meta propia requiere al menos dos cierres con evidencia y podrá competir en una tarde posterior. La aparición de metas no está garantizada.
5. El panel de coste se calcula sobre hasta 120 pasos del proceso actual. Los cortes históricos omiten estas métricas operativas para no presentar mediciones futuras como datos del pasado.

| Tratamiento | Qué activa |
|---|---|
| A · Catálogo fijo | Suspende la extensión. Permanecen activos el modelo social, las guardias y las metas de referencia. |
| P · Preferencias | Actualiza el valor de las alternativas de referencia a partir del estrés observado. |
| B · Individual | Añade descubrimiento, elección y evaluación de objetivos propios. |
| C · Social | Añade transmisión por diálogos BESA aceptados. Es el valor inicial para mundos nuevos y para partidas anteriores sin configuración. |
| D · Social y junta | Puede convocar la junta de agua si se cumplen las condiciones y también están activos Liderazgo y Canales. |

Cambiar el modo afecta al pueblo compartido. Se conserva la memoria y las consecuencias ya aplicadas. El modo A suspende las propuestas aprendidas y su actualización. La memoria puede incluir objetivos de un modo anterior. Un cambio de tratamiento durante una intención aprendida impide seguir acreditándola en un modo distinto. Para comparar grupos usar copias independientes anteriores al aprendizaje. El cuerpo de un cambio autenticado por POST a /live sería el siguiente.

```json
{"op":"lab","key":"learningMode","value":"B"}
```

## Del episodio a la meta

[aprendizaje.py](aprendizaje.py) guarda un registro por UID en lab.socialBook.learning. Se actualiza al recibir una transmisión, resolver una junta o cerrar el día. Se reutiliza la referencia en pasos sin escritura y se copia antes de editar en otro paso. El estado viaja con la partida y las escenas históricas. El canal /live omite el libro social. El estudio consulta el detalle bajo demanda.

Al cierre se conservan hasta siete muestras del hogar actual por trabajador presente. Para una meta de referencia terminada, el resultado de preferencia vale uno si el estrés de cierre no superó al observado al elegir. La estimación parte de 0,5 y se actualiza como 0,8 × anterior + 0,2 × resultado. En la siguiente elección la base de las alternativas por encima del nivel de deber se multiplica por 0,8 + 0,4 × estimación. Es una asociación descriptiva con el estrés y puede reflejar hechos posteriores a la actividad.

| Indicador | Señal repetida en siete días | Objetivo construido | Plan y comprobación |
|---|---|---|---|
| Energía | Dos o más cierres bajo el umbral personal de energía | Media de esos valores redondeada hacia arriba más 2, máximo 50 | Pausa en casa si la energía es menor que el objetivo más 12. Se contrasta con la energía de las 18:00. |
| Cobertura | Dos o más señales de escasez de básicos | Entre 2 y 5 días según faltante, margen personal y reserva comercial | Organizar la despensa antes del mercado. Comparar kg en despensa divididos por demanda diaria del hogar con el objetivo. |
| Vivienda | Dos o más cierres con infraestructura activa y condición bajo el umbral personal | Mejor condición de esos cierres más 0,1 puntos, máximo 100 | Conservación preventiva en el hogar. Por cada bloque de diez minutos efectivos se suman 0,15 puntos hasta 100, con un máximo de tres bloques por tarde y se observa la condición al cierre. |

Cada titular mantiene como máximo un objetivo de cada indicador. Dos hogares que llegan al mismo umbral por su cuenta tienen orígenes distintos. El número de orígenes no representa el número de ideas únicas. No se ofrece un plan con la misma acción que una opción de referencia ya presente. Los objetivos de vivienda y alimentación requieren los módulos correspondientes. La reserva se propone con existencias y demanda conocidas hasta las 16:50.

La condición de cobertura mide un estado, además de utilizar la política de reserva existente. Si la acción termina antes de las 17:00, [livelihoods.py](livelihoods.py) y [trading.py](trading.py) aplican como mínimo de inventario protegido para las ventas de ese día el mayor entre la regla de referencia y el objetivo por demanda. No se modifica el autoconsumo ni el intercambio solidario previo. Dos miembros del mismo hogar no suman dos reservas. No se genera alimento. El producto disponible puede ser insuficiente y una venta evitada puede reducir los ingresos. La cobertura se evalúa en días de demanda equivalente y no mide suficiencia nutricional ni predice una tormenta.

## Percepción, proyectos y planes de varias sesiones

La [planificación familiar de vivienda](OBRAS_FAMILIARES.md) coordina presupuesto y materiales antes de la agenda individual. En un plan privado activo, cada bloque de conservación requiere una unidad y respeta la reserva para un encargo aceptado.

La política sustituible [criterios.py](criterios.py) interpreta risk como tolerancia al riesgo r entre 0 y 1. Usa responsabilidad d (duty) y resiliencia v (resilience) existentes. Si falta un rasgo se usa 0,5. Los coeficientes son hipótesis experimentales sin calibración empírica. No se introduce un sorteo adicional ni se atribuyen conductas por sexo o edad.

| Magnitud | Regla por persona |
|---|---|
| Umbral de energía | 40 + 8 × (0,5 − v) + 4 × (0,5 − r) |
| Umbral de vivienda | 90 + 8 × (d − 0,5) + 4 × (0,5 − r) |
| Fracción mínima de faltante básico | 0,01 + 0,08 × r |
| Margen de reserva en días | 1,5 − r |

Se resta del faltante total la parte no adquirida de huevos, leche y aceite según el recibo del día. Sin recibo se descuenta conservadoramente el total previsto de complementos. Solo hay señal si faltan más de 0,000001 kg de básicos y se alcanza la fracción mínima respecto a demanda total o la cobertura es inferior al margen personal. La falta de complementos sigue registrada en los recibos. Este plan protege cosechas ante ventas y no resuelve el suministro externo.

Se calcula el piso minorista F en días multiplicando reserveDays por la proporción de básicos (0,9). Con F ≥ 5 se omite la nueva meta. El objetivo es el máximo de 2, el techo de F más el margen y uno más el techo de la suma de las fracciones básicas faltantes, limitado a 5. Solo se ofrece si objetivo y existencias superan F en el momento de decidir. El stock y la política familiar pueden cambiar antes de vender. No se garantiza una venta evitada.

En B, C y D, la afinidad se añade a la base después de aplicar la preferencia. A y P conservan sus reglas. La prioridad de los deberes de nivel 1 queda intacta.

| Proyecto semanal vigente y pendiente | Opciones con +0,08 |
|---|---|
| Formación práctica | Capacitación |
| Descanso voluntario | Ocio o pausa aprendida |
| Faena habitual | Precios o noticias del clima |
| Visita vecinal | Ninguna opción equivalente de tarde. Conserva su programación propia |

La aspiración de aprender un oficio aporta 0,04 a capacitación, asegurar ingresos a precios y sostener la producción a noticias del clima. La afinidad puede sumar 0,12. No concede minutos al proyecto semanal de 120 minutos. La guardia React de BESA sigue seleccionando entre las alternativas disponibles. La ficha personal permite revisar por día la señal, umbrales, proyecto pendiente, afinidad y descuento por riesgo. Los cierres anteriores conservan sus mediciones, sin inferir un faltante básico retrospectivo ni eliminar metas ya aprendidas.

Para conservación aprendida se estima al elegir el número de bloques como el techo de la distancia al objetivo dividida por 0,15. Se limita a tres y al tiempo disponible hasta las 18:00. El viaje y las interrupciones no suman trabajo. Cada bloque completo registra su mejora, incluso si se interrumpe el resto. Se revisa el estado compartido al terminar cada bloque para evitar otra reparación cuando alguien ya alcanzó el objetivo. El mantenimiento de catálogo conserva un bloque. El plan puede terminar sin alcanzar el objetivo. Solo se aprende de planes terminados y se reconoce éxito según el estado de cierre. La agenda de otra tarde puede volver a elegir la meta mientras esté vigente.

## Cómo elige BESA

[ebdi.py](ebdi.py) prepara las opciones. El generador adjunta el indicador, el valor observado, la meta y los términos de la puntuación. [Ebdi.java](Ebdi.java) realiza la selección dentro de React. La base experimental de una alternativa aprendida es la siguiente.

```text
base = 0,22 + 0,95 × P − coste − riesgo + incentivo social + afinidad
coste = mínimo(0,18, 0,002 × distancia Manhattan al hogar)
riesgo = 0,08 × (1,5 − tolerancia) / (1 + pruebas evaluables)
incentivo social = 0,04 solo para la primera prueba de una meta recibida
```

P comienza en 0,5 y sigue la misma actualización exponencial con éxito definido por el indicador y su umbral. La emoción se aplica mediante el multiplicador existente, sin añadirla dos veces. Estas alternativas se ofrecen como estratégicas y requieren 0,45 puntos ajustados. La pausa aprendida usa factor neutro. La de vivienda y la de despensa usan el productivo. Los compromisos de cuidado, comida, emergencias y tareas ya iniciadas siguen teniendo precedencia. Una interrupción sin resultado medible queda sin desenlace y no se cuenta como fracaso.

La evaluación de cada trabajador utiliza su propio UID y el hogar de la elección. En objetivos compartidos, una mejora puede deberse a otro miembro del hogar. El resultado es evidencia local de cumplimiento y no prueba causal de la eficacia del titular. Se retira la meta al vencer el plazo de 14 días, cambiar de hogar o acumular tres pruebas sin ningún éxito. Tras una retirada registrada se esperan siete días para generar otra de ese tipo.

## De una conversación a una junta

[bonds.py](bonds.py) recibe el resultado de Converse. Solo un diálogo aceptado entre trabajadores presentes de hogares distintos puede transmitir una práctica. El emisor necesita un éxito propio. Se considera como máximo una propuesta por dirección del diálogo. El receptor usa su confianza en el emisor o su rasgo inicial si falta una relación específica. El umbral de aceptación es 0,45. Se registran la clave del diálogo, la confianza, el progenitor de la meta, la raíz y los UID recorridos. Se evita volver a una persona de la cadena, se limitan los saltos a cinco y se recuerdan raíces escuchadas durante 90 días.

Recibir crea una versión local con estimación inicial independiente. Se registra adopción cuando el hogar tiene una meta recibida con al menos una prueba evaluable, incluso si falla. No se permite retransmitir sin éxito local. La diversidad diaria de Shannon usa la distribución de los tres indicadores en memoria. Los registros conservan hasta 30 cierres, 20 episodios por trabajador, 500 entradas recientes del pueblo y 10 convocatorias. El estudio entrega las 80 entradas globales más recientes. No hay una genealogía histórica ilimitada.

En D, tres hogares distintos con metas de cobertura recibidas, éxito local y falta de agua pueden convocar la junta existente. Se exige al menos una semana entre estas convocatorias y que no haya otra abierta. [commons.py](commons.py) elige el tramo más deteriorado. La junta requiere 12 asistentes, más votos afirmativos que negativos y 18 UM disponibles con gobierno habilitado. La obra transfiere el pago del presupuesto al grupo correspondiente. Se registra el resultado, incluido un rechazo por falta de quórum. Es una vía experimental hacia una institución existente. No implementa la creación libre de cooperativas, normas ni depósitos colectivos.

## Coste del motor y compatibilidad

[Live.java](Live.java) reconstruye un índice por paso de distrito, propiedad, arrendamiento y hogar. Para cada trabajador toma la unión de su distrito, títulos, empleador, hogar y permisos. Mantiene el orden de índices de parcela, las comprobaciones finales de acceso y la reserva secuencial de cupos. El índice puede incluir candidatos adicionales para evitar perder excepciones. La inversión diaria conserva su recorrido completo.

[Bridge.dispatch](live.py) envía primero todos los campos de parcela consumidos por Java. Los mensajes siguientes incluyen solo parcelas modificadas y la secuencia de referencia. Si falta la base, se solicita una copia completa antes de procesar el turno. Un reinicio vuelve a crear la caché. Los residentes todavía se envían por lote cada minuto. Se filtran agendas incompatibles con energía, trabajo doméstico o cuidado presencial programado. Continúan las comprobaciones por minuto y la entrega ordenada de eventos. La migración a una cola general de invalidaciones y la ejecución paralela de trabajadores quedan abiertas.

La ventana en /study informa latencia mediana y p95, CPU del proceso Python, tiempo transcurrido del puente, bytes del mensaje de entrada, agendas, elecciones y tiempo acumulado dentro de la función Java de elección. Los tiempos se solapan. Los bytes corresponden al último mensaje principal de cada paso, sin respuestas ni conversaciones. La ventana se descarta al reiniciar el proceso.

### Verificación y experimentos

- [Pruebas de aprendizaje](../test_aprendizaje.py) comprueban equivalencia del índice con el recorrido completo, resincronización, guardia Java, protección de reservas, modos, aprendizaje, retransmisión, recarga JSON y junta sin quórum.
- [Ensayo de mundos](../ops/ensayo_aprendizaje.py) acepta una copia previa al aprendizaje. Ejecuta días completos sin conectarse al servicio web, en tratamientos independientes y con una semilla del laboratorio por réplica. La población ya generada en la copia es común. El cierre se escribe en JSON por línea. Con D, activar previamente Liderazgo y Canales en la copia.
- La comparación inicial del índice y del puente sobre una copia con 298 trabajadores alternó recorrido completo, reducido, reducido y completo. En 60 pasos de tarde con el servidor compartido, el tiempo medio de intercambio pasó de 3,92 a 3,43 segundos. El ciclo completo pasó de 10,22 a 9,86 segundos. Esta prueba intermedia precedió al filtro final de cuidados y al nuevo medidor. Dos corridas por condición no permiten garantizar una mejora general.
- La prueba de integración de la imagen c14846ca5c66 forzó dos cierres con condición 84 y faltantes en una copia del pueblo. Se formaron 596 objetivos individuales de dos tipos. Durante la tarde de prueba se observaron 172 decisiones, 153 de ellas aprendidas, y 51 éxitos de objetivos aprendidos al cierre. No se observaron adopciones entre hogares en esa ventana. El mecanismo de transmisión se probó además con diálogos controlados. Son datos sintéticos y no representan una trayectoria natural del pueblo.

Desde la raíz del repositorio, con una copia de investigación en copia/world.json, se puede ejecutar lo siguiente.

```sh
docker build -t matuya-ensayo .
docker run --rm -i --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$PWD/copia:/snapshot:ro" matuya-ensayo python - --modes A B C --days 4 --seeds 381 382 \
  < ops/ensayo_aprendizaje.py > resultados.jsonl
```

El generador no realiza una simulación contrafactual en línea antes de cada prueba. El ensayo pareado es una herramienta externa para comparar políticas. No se han calibrado los umbrales, tasas ni beneficios con datos de población colombiana.

Una verificación adicional comparó el estado completo serializado con claves ordenadas después de cada uno de 32 pasos desde una misma copia a las 15:59. Coincidieron los 32 hashes SHA-256 entre Bridge.exhaustive y el índice con envío incremental. Se enviaron 21.266.227 y 17.289.938 bytes respectivamente, una reducción del 18,7 % en mensajes principales de entrada. En ambas corridas hubo 99 propuestas y 95 elecciones. Esta comprobación acotada no cubre todas las trayectorias posibles.
