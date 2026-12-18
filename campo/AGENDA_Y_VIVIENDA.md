# Agenda de jornales, parque inmobiliario y desgaste

## Cómo auditar una jornada

En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work), seleccionar la fecha y revisar **Agenda de jornales**. El horario corresponde al día del trabajo. Seleccionar al trabajador abre su ficha, con la fiabilidad y las transiciones propias y de su hogar. Las escenas anteriores al cambio no contienen reservas. La reserva se formaliza un minuto después del cierre de la tarde. En el histórico conviene consultar la escena de las 21:00 o de la mañana siguiente.

El panel de vivienda distingue hogares, inmuebles municipales disponibles, obras ocupadas en terminación y hogares con condición por debajo de 60. Las viviendas libres no se cuentan como familias ni consumen raciones. En la ficha familiar se separan deterioro acumulado, restauración, daño pendiente y valor estimado.

## De la oferta a la liquidación

El [módulo de agenda](agenda.py) prolonga el [plan de vivienda](OBRAS_FAMILIARES.md). Los encargos de la mañana y los de la tarde se liquidan por separado. Las constantes de esta versión son hipótesis experimentales. No se estimaron con una muestra de trabajadores colombianos.

| Hora simulada | Proceso |
|---|---|
| 15:59–18:00 | Se conserva el presupuesto, la compra de materiales y la deliberación del plan de la tarde. |
| 18:01 | Se examinan metas vigentes con materiales y trabajo pendiente. Se invita como máximo a un adulto de otro hogar por obra y se limita cada trabajador a un encargo de mañana. |
| 08:30–09:00 | Puede comenzar el viaje. El trabajo solo suma minutos desde las 09:00. |
| 09:00–10:00 | Se comprueban las obligaciones y la presencia física. Cada encargo requiere diez minutos efectivos, aunque haya interrupciones. |
| 10:00–11:00 | Se ofrece una segunda franja a los retrasados. Se conservan los minutos efectivos. A las 11:00 vence el encargo no completado. |

Se priorizan brechas grandes. Para ordenar candidatos se suma habilidad y fiabilidad y se resta 0,02 por unidad de distancia Manhattan entre viviendas. Se excluyen menores de edad, ausentes y titulares de contratos regulares. La familia ofrece 30 centavos de UM. La guardia React de [Live.java](Live.java) devuelve una cotización individual o declina si el trabajador está ausente, tiene energía inferior a 18 o estrés de al menos 85.

El suplemento es el techo de la distancia dividida entre cinco, más cinco centavos si la energía es inferior a 40, menos tres si el saldo es inferior a ocho UM y menos dos si la responsabilidad supera 0,65. Se acota a cero por debajo. El hogar acepta hasta 35 centavos, o 45 si la brecha supera 0,45 puntos. Hay una ronda de contraoferta. El fondo puede recibir un aporte adicional en la negociación, respetando el mínimo personal de cinco UM. No se crea crédito. Los materiales y el saldo quedan en el plan familiar hasta la ejecución. No hay otra disposición del fondo antes del siguiente turno de tarde.

Si desaparece el objetivo, cambia el modo, el titular se muda, se pierde disponibilidad o la vivienda ya fue reparada, se cancela sin pagar ni sancionar. La rutina de cuidado, las obligaciones domésticas, salud, emergencias y otros compromisos prioritarios pueden interrumpir el trabajo. Cuando la guardia confirma diez minutos en destino, se consume una unidad, se restauran hasta 0,15 puntos y se transfiere el precio acordado al trabajador. El mismo encargo no se liquida dos veces.

La fiabilidad inicial es 0,5. Tras un pago o vencimiento, la nueva estimación conserva 80 % de la anterior y añade 20 % del resultado. Una llegada antes o a las 09:15 con pago vale 1, otro pago vale 0,7 y el vencimiento vale 0. Una interrupción prolongada puede causar vencimiento sin culpa del trabajador. Este indicador mide cumplimiento operativo y no debe usarse como medida moral. Se guardan las últimas 250 transiciones del pueblo, además de las escenas históricas.

## Construcción y ocupación

El [inventario](inmuebles.py) conserva el solar al pasar de obra a vivienda vacía y después a hogar. El plan municipal atiende primero las casas pendientes de terminación. La reserva objetivo suma un inmueble por cada cinco hogares de cinco personas o más, redondeando hacia arriba, y uno por cada siete hogares con potencial de emancipación, redondeando hacia abajo. Estos últimos tienen al menos dos trabajadores y uno presente de 18 a 45 años sin pareja registrada. El máximo es tres casas de reserva y se respeta la disponibilidad de los 44 solares de expansión. El sitio heredado de la versión anterior se incorpora una sola vez.

Se mantiene una obra municipal simultánea. La tesorería transfiere 12 UM por materiales a la cooperativa al comenzar. El avance requiere al trabajador de construcción en destino, con un objetivo de 360 unidades de trabajo ajustadas por recuperación e incidentes institucionales. Si a las 09:00 o 14:00 no hay minutos registrados del oficio, se busca un relevo disponible por habilidad y proximidad. El registro del jornal se asigna al trabajador que presta el servicio. El mapa distingue cimientos, muros, cubierta y acabados al 0 %, 20 %, 65 % y 90 % del avance. Las casas libres y las obras no ocupadas se incorporan a la navegación de agentes y a las colisiones a pie.

Una nueva unión consume la vivienda del solar correspondiente. Si la obra sigue activa se conserva el trabajo y se vincula al nuevo hogar. Si no había obra se representa un alojamiento inicial de condición 65, pendiente de terminación. No hay compraventa privada de solares, alquileres residenciales ni simulación estructural de colapso en esta versión.

## Daño y valor

A medianoche se acumula el desgaste efectivo. En una vivienda ocupada, el desgaste base es 0,08 más 0,035 por residente y 0,005 por unidad de lluvia. Se multiplica por el control de desgaste dividido entre 0,3 y por un factor de deterioro de 1 más la fracción perdida por debajo de 70 respecto a 70. Para las viviendas vacías se aplica la parte base y meteorológica sin el recargo. La condición se mantiene entre 0 y 100. El daño pendiente equivale a 100 menos la condición. Los acumulados se registran desde la activación y no reconstruyen la historia anterior.

El valor residencial es (12 + 25 × niveles adicionales) × condición / 100, en UM. Es una estimación contable, sin transacción. El patrimonio incorpora el valor del terreno productivo y sus cercas, la valoración residencial, el fondo familiar y el saldo neto. El capital histórico conserva su definición de parcelas, cercas y mejoras nominales para mantener la comparabilidad. No se vuelve a sumar ese capital al patrimonio.

## Repetición y límites

Para repetir una mañana se necesita una escena privada guardada exactamente a las 18:00 con el estado completo de la simulación. El siguiente comando ejecuta únicamente el ensayo aislado. IMAGE identifica la imagen construida con el repositorio y SNAPSHOT es la ruta absoluta del JSON de la escena, legible por el usuario del contenedor.

```sh
docker run --rm -i --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$SNAPSHOT":/original:ro "$IMAGE" python - < ops/ensayo_agenda.py
```

El ensayo simula 1.020 pasos desde la negociación hasta las 11:00 del día siguiente. El [lector de cierres](../ops/observa_metas.py) expone los resultados de la mañana en housing.morning. En sus datos, paidCents es el pago de los encargos de mañana. Los acumulados de bloques, caja y jornales de las viviendas incluyen ambos turnos. Las tasas de consideración del turno de tarde siguen su definición anterior.

La asignación de nuevas viviendas sigue ligada a la formación de hogares por unión. La demanda potencial no equivale a solicitudes reales de emancipación. El precio de reserva familiar y la fórmula de oferta individual son reglas de decisión, sin subasta abierta. El modelo permite cancelar y mover un compromiso a la segunda franja de la mañana. No hay una agenda general de citas a varios meses.

### Ensayo sobre el cierre 224

Se compararon [dos copias de la misma escena](resultados/agenda-225.json), semilla 381, paso 321720. La primera inició viajes a las 09:00. La versión desplegada permite salir desde las 08:30, comprueba la vigencia del objetivo al emitir la invitación e incorpora el relevo de obra y la demanda de emancipación. Son cambios conjuntos. El contraste no identifica el efecto causal aislado de cada uno.

| Medición hasta las 11:00 del día 225 | Primera copia | Versión desplegada |
|---|---:|---:|
| Acuerdos | 101 | 101 |
| Contraofertas | 69 | 69 |
| Encargos pagados | 56 | 61 |
| Pagados en segunda franja | 41 | 14 |
| Llegadas puntuales con pago | 0 | 15 |
| Vencimientos | 45 | 40 |
| Jornales (UM) | 17,58 | 19,12 |
| Trabajo municipal en la vivienda 19 | 0 | 114 |

Faltan repeticiones con otras semillas. Hubo pocas llegadas puntuales y no hubo rechazos de precio en esta muestra. Las pruebas unitarias cubren rechazo, interrupciones, cancelación, pago único, relevo, inventario previo, ocupación de obras y deterioro. Las mediciones corresponden a simulaciones, no a datos de campo.
