# Cómo funciona la sociedad de Matuya

[Estudio social](https://wps.jairoserrano.dev/estudio.html) · [Contratos, infraestructura, memoria y guía de auditoría](ESTUDIO.md)

[Movilidad BESA y seguimiento de personas](MOVILIDAD.md) · [Paseo diurno en 3D](https://wps.jairoserrano.dev/paseo.html)

[Habitantes 3D y recorrido en primera persona](RECORRIDO_3D.md) · Modelos, controles, interacción y límites.

[Vínculos, memoria y acuerdos BESA](VINCULOS.md) · Desarrollo infantil, círculos, vocaciones, especialidades y formación de hogares.

Esta guía describe la partida única de [Campo](https://wps.jairoserrano.dev/campo.html). Para reproducir una observación, identifica la instancia, el día, el minuto, el paso, la semilla, los módulos activos y la versión del código.

## Decisión de arquitectura

**Cada persona del mundo tiene un agente BESA durante toda su vida.** La edad, el sexo, la capacidad de actuar, la ocupación y la tenencia son atributos distintos. Ser bebé, estudiante, trabajador, cuidador, comerciante, representante comunitario o jubilado determina qué puede percibir y hacer una persona. Un cambio de rol debe conservar su identidad, relaciones y memoria.

Esta regla se aplica al laboratorio social desde la migración a BESA universal. Las partidas clásicas y sus cortes históricos conservan su modelo anterior.

## Registro de población y migración

Antes de la migración, en el día 169, minuto 368, el [censo](https://wps.jairoserrano.dev/generaciones.html) contenía 451 personas en 120 hogares. De ellas, 299 tenían un agente y 152 figuraban como familiares sin agente propio, entre ellos 122 menores y 30 adultos. Estas cifras son un corte de la partida, no parámetros fijos.

| Concepto | Implementación actual | Consecuencia para interpretar los datos |
| --- | --- | --- |
| Habitante | Unión de farmers y homes[].relatives en [chronicle.py](chronicle.py) | [humans.py](humans.py) forma un registro único por uid y verifica su igualdad con las identidades activas de Java. |
| Identidad | uid persistente en [lifecourse.py](lifecourse.py) y un id numérico para cada entrada de farmers | R identifica un origen como familiar. Una persona con ese código puede adquirir también un id C. Se cuenta una vez por uid. |
| Agente BESA | [Live.java](Live.java) mantiene un Human por uid. El puente de [live.py](live.py) distingue percepciones domésticas y laborales. | Los familiares tienen decisiones y mensajes propios. No reciben la lista de parcelas. |
| Alta y salida | [dynamics.py](dynamics.py) habilita capacidades adultas al cumplir 18 con demografía activa. El alta manual de trabajadores sigue limitada por World. | Ni el nacimiento ni el paso a la adultez requieren una vacante laboral. El límite manual de 300 pertenece al editor. |
| Instituciones | Reglas de Python administran presupuesto, cupos, agua, inventario, pagos y votaciones. | La conducta de una persona que representa a una institución debe distinguirse del resultado contable de la institución. |

## Un minuto en el pueblo

El orden lo define World.advance en [live.py](live.py). Un paso avanza un minuto simulado. La velocidad modifica cuántos pasos se intentan procesar por segundo real.

1. El motor prepara el nuevo minuto. Al cambiar de día actualiza cultivos y clima, cierra el cuidado anterior, procesa cumpleaños y, con demografía activa, evalúa las transiciones de población.
2. Las instituciones y los hogares preparan necesidades, turnos, citas, oportunidades, información y restricciones. [lab.py](lab.py) coordina los módulos activos. La planificación semanal se calcula en Python.
3. BESA ejecuta las guardas Domestic y Contact para las necesidades del hogar y la guarda React para las decisiones de la población laboral. Cada paso espera las respuestas de los destinatarios y las confirmaciones de cuidado. Las reservas de parcela se actualizan después de cada respuesta. El orden puede afectar las opciones disponibles para quien decide después.
4. Python contabiliza las acciones efectivas, aplica inspecciones, agua y cosechas, y realiza los cierres que correspondan. Una intención, un trayecto y un trabajo terminado son observaciones distintas.
5. Se actualizan memoria, diario y archivo. El cliente 3D representa el estado recibido. Un personaje visible en el mapa no demuestra que haya ejecutado una decisión autónoma.

### Momentos para auditar

| Hora simulada | Qué revisar | Código |
| --- | --- | --- |
| 00:00 | Demografía, bienestar doméstico, crecimiento y cambio de día | [families.py](families.py), [dynamics.py](dynamics.py), [agro.py](agro.py) |
| 05:30 | Aspiraciones, selección de planes y proyectos, cuando estén habilitados | [initiatives.py](initiatives.py), [lifecourse.py](lifecourse.py) |
| 05:55 y 06:00 | Liquidación de inversiones, contratación agrícola y turnos de talleres | [estates.py](estates.py), [land.py](land.py), [initiatives.py](initiatives.py) |
| 07:00 | Cupos escolares en días lectivos, asistencia y aprendizaje | [community.py](community.py), [lifecourse.py](lifecourse.py) |
| 14:00 a 16:00 | Avance del plan semanal sujeto a cuidado, salud y otras prioridades | [lifecourse.py](lifecourse.py), [Live.java](Live.java) |
| 17:00 | Autoconsumo, faltantes, intercambios, compras, ventas y distribución | [rural.py](rural.py), [trading.py](trading.py), [livelihoods.py](livelihoods.py) |
| 18:00 | Fondo familiar, patrimonio, movilidad y cortes comparables | [families.py](families.py), [history.py](history.py), [dynamics.py](dynamics.py) |

## Cómo estudiar un mecanismo de lo individual a lo colectivo

**Ejemplo de investigación sobre cuidado y empleo.** Selecciona un hogar con un bebé. Consulta su demanda de cuidado y quién recibió el turno. En la Red de vida verifica si hubo desplazamiento y minutos de cuidado efectivos. Revisa por separado si hubo un contrato, si se trabajó y si se pagó. Contrasta después el saldo familiar del cierre con hogares de composición similar. Para estudiar causalidad, compara copias del mismo estado inicial con distinta política de cuidado y repite con varias semillas. Una caída de ingresos el mismo día no demuestra que el cuidado la causara.

| Pregunta | Guía de referencia |
| --- | --- |
| ¿Cómo se nace, aprende, envejece y hereda? | [Generaciones](GENERACIONES.md), [Familias](FAMILIAS.md) |
| ¿Qué sabía la persona y por qué actuó? | [Red de vida](RED-DE-VIDA.md), [Observación](OBSERVACION.md) |
| ¿Cómo circulan información, confianza y recursos? | [Dinámica social](DINAMICA.md), [Sociedad](SOCIEDAD.md), [Patrimonio](PATRIMONIO.md) |
| ¿Cómo se representa el territorio y se opera la instancia? | [Regiones](REGIONES.md), [Docker](DOCKER.md) |
| ¿Qué indicadores se pueden comparar y con qué límites? | [Observatorio](OBSERVATORIO.md), [Fuentes](FUENTES.md), [Realismo](REALISMO.md) |

## Agentes, capacidades y continuidad

El registro de Java usa la misma clase Human y un comportamiento Vida con tres guardas. La identidad es el uid. Las listas farmers y relatives son vistas funcionales excluyentes para mantener la compatibilidad con el resto de la simulación. El alias numérico C permite participar en los módulos laborales y patrimoniales. En el arranque, tras cambios manuales y en cada paso se sincronizan las identidades. La comparación de conjuntos descubre una omisión incluso si la cantidad total no cambia. Si hay dos personas con el mismo uid, se rechaza el paso.

| Guarda | Entradas | Decisión y salida |
| --- | --- | --- |
| Domestic | Edad, hora, energía, hambre, conexión, cupo, interés y turno disponible | Sueño, alimentación, contacto, escuela, juego, formación, compañía y solicitud de cuidado |
| Contact | Solicitud dirigida o contestación con emisor, destinatario y paso | Entrega la petición al cuidador. El solicitante registra el resultado y solo acredita atención confirmada. |
| React | Percepción del trabajo, necesidades, compromisos y petición recibida | Comprueba ausencia, salud y emergencia. Puede desplazarse, atender, aplazar o seguir otra actividad. |

Cada nacimiento crea una identidad. Al pasar al registro laboral se conserva la misma instancia Java y se activan las capacidades de trabajo. El cambio conserva cumpleaños, sexo, parentesco conocido, escolaridad, habilidad, hambre, energía y conexión. Un fallecimiento retira la instancia del registro y mantiene sus hitos en SQLite. Al reiniciar, Java reconstruye las instancias a partir del estado persistido. Un agente doméstico no recibe caja, salario, voto, título ni participación en cosechas por existir.

### Protocolo de cuidado

1. En los horarios ordinarios se propone un cuidador por hogar. El destinatario elegible con menor fracción de su meta cubierta tiene prioridad. En empate prevalece el hambre más alta. Se excluye a quienes tienen clase en curso. El hogar no solicita otro turno si ya alcanzó su meta.
2. Entre las 18:00 y las 19:00, un bebé con necesidad pendiente puede iniciar una solicitud adicional si su hambre alcanza 45 o su conexión baja de 35. En este caso se propone al primer adulto presente y disponible según el registro del hogar. Es una ventana experimental, sin asistencia nocturna de guardia.
3. El solicitante envía directamente un evento BESA al cuidador. El cuidador devuelve **en camino**, **aplazado** o **atendido**. Una solicitud espontánea necesita energía de al menos 18 y ausencia de otras asignaciones, salidas y tareas domésticas. Una urgencia agrícola puede desplazar la atención.
4. Solo **atendido** incrementa un minuto en el receptor. Python verifica que el conjunto de cuidadores confirmados coincide exactamente con quienes ejecutaron Cuidando. [families.count](families.py) contabiliza una sola vez el tiempo para el hogar, el cuidador y el pueblo. El subsidio preexistente, si está habilitado, sigue liquidándose por bloques de 60 minutos y sujeto al presupuesto.
5. La clave de un intercambio combina el uid y el paso inicial. Se mantiene mientras continúa el mismo cuidador en pasos consecutivos. Ambos historiales guardan inicio, cambios de respuesta y cumplimiento de meta. No se inserta una nueva relación por cada minuto de una petición continua.

Al migrar durante una jornada, los minutos familiares previos se conservan. La cuenta individual recibida empieza al activar el módulo, pues el registro previo carecía de destinatario. No se puede atribuir retrospectivamente la diferencia.

### Necesidades y límites

Los índices de energía, hambre y conexión van de 0 a 100. Son valores sintéticos. En Domestic la energía sube 0,16 por minuto de descanso y cae 0,07 en clase o 0,055 en otras actividades. El hambre aumenta 0,015 al dormir y 0,075 en vigilia. En las comidas baja 0,9 por minuto desde los dos años. Un minuto confirmado reduce el hambre de un bebé en 0,32 y eleva su conexión en 0,35. El cálculo del hambre no comprueba una ración concreta del inventario. Los cupos y el presupuesto siguen siendo restricciones institucionales en Python. La posición de familiares en el mapa es ilustrativa. El modelo todavía no simula sus trayectos individuales. Los demás encuentros, avisos agrícolas y elecciones mantienen sus mecanismos anteriores.

### Cómo comprobar una persona y su hogar

En [Generaciones](https://wps.jairoserrano.dev/generaciones.html?uid=R1) busca R1, consulta su actividad, motivo, cuidado recibido y mensajes. Pulsa el código del cuidador y busca la misma clave en su historia. La escena histórica conserva los indicadores al corte. Los cortes previos a la migración no muestran confirmaciones nuevas. El Observatorio y los promedios monetarios de Red de vida utilizan el registro laboral. El denominador del censo incluye a toda la población.

Las rutas census y healthz exponen registry con agents, workers, tick, requests y confirmed. Las dos últimas cifras corresponden al último minuto ejecutado. Los cambios de actividad doméstica se archivan en hitos. La interfaz consulta los 120 hitos más recientes hasta el instante elegido.

### Pruebas y dimensionamiento

Las pruebas de [test_humans.py](../test_humans.py) verifican la correspondencia de identidades, el nacimiento, el fallecimiento, el reinicio, la escuela, el sueño, la solicitud espontánea, el rechazo por energía insuficiente, el desplazamiento sin crédito, el enlace bilateral y el pago único. [test_lifecourse.py](../test_lifecourse.py) verifica el paso a la adultez con 300 registros laborales ya presentes. [test_dynamics.py](../test_dynamics.py) comprueba el balance demográfico a cinco años sin ejecutar todas las jornadas.

Comparación con [medir_humanos.py](../ops/medir_humanos.py) en Docker sobre una copia común del día 171. Se ajustó el reloj a las 05:29 sin reiniciar los acumulados del día, se calentó el motor 30 pasos y se midieron 120 pasos sin autoguardado de world.json. El historial SQLite estaba habilitado en un directorio temporal. Se usó la misma máquina con el servicio anterior en ejecución.

| Medida | 299 agentes | 451 agentes |
| --- | ---: | ---: |
| Pasos por segundo real | 8,23 | 7,45 |
| Mediana por paso | 114,80 ms | 124,34 ms |
| Percentil 95 | 163,81 ms | 189,94 ms |
| Núcleos de CPU medios | 1,12 | 1,11 |
| Pico de memoria del contenedor | 307,6 MiB | 367,3 MiB |
| SQLite y auxiliares al terminar | 2567 KiB | 6312 KiB |

Es una medición corta, con una sola ejecución de cada versión. Incluye una escena archivada en la nueva versión al iniciar. No permite extrapolar la ocupación diaria, la latencia máxima ni la capacidad de operación continua. Los cortes y la bitácora detallada tienen ventana configurable, pero los hitos no se purgan automáticamente.

## Mantenimiento de la documentación

Para cada mecanismo nuevo o modificado, actualizar esta guía y su ficha temática con la pregunta que modela, población elegible, entradas y unidades, responsable de la decisión, orden temporal, reglas y parámetros, efectos contables, información registrada, pruebas, fuentes y limitaciones. Identificar expresamente los supuestos experimentales y la versión desde la que se observan. Separar los cambios de implementación de los resultados obtenidos en una partida.

## Caso de control tras la migración

El primer corte con registro universal se guardó el día 172 a la 01:50, paso 245870. La versión anterior tenía 299 agentes laborales. Tras la actualización se verificaron 451 identidades BESA, 299 en el registro laboral y 152 con actividades domésticas. La comprobación previa sin avanzar el reloj conservó identidades, edades, hogares, saldos, títulos, deudas, cuentas por cobrar, despensas, arrendamientos, existencias comerciales y presupuesto estatal.

El día 172 a las 06:00, paso 246120, R1 envió una petición de turno a C1 en el hogar H1. Los dos historiales guardaron la clave R1-246120 y el primer minuto atendido de una meta de 300. Fue un turno ordinario propuesto por el hogar. El caso de iniciativa propia por hambre se comprobó en la prueba aislada test_initiative. En el minuto 06:01 el servidor registró 120 peticiones y 120 confirmaciones en todo el pueblo. Son mensajes de un minuto, no 120 vínculos nuevos ni el acumulado diario.

Para verificar el ejemplo, abre [el registro de C1 a las 06:01](https://wps.jairoserrano.dev/vida-red.html?id=1&day=172&minute=361) o consulta milestones con uid=R1 y uid=C1 usando tick=246121 en ambas consultas. El historial detallado está sujeto a su ventana de conservación. La versión desplegada pasó las 63 pruebas de la batería del laboratorio. Esto comprueba propiedades de implementación y no implica que el comportamiento esté validado en campo.
