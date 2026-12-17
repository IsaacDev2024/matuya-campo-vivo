# De la meta de vivienda a la obra familiar

En **Estudio → Contratos y obras → Obras familiares** se puede abrir al titular de cada objetivo. En **Persona y hogar → Plan familiar de vivienda** se muestran el fondo, el inventario, los participantes y los últimos doce registros. Al cambiar la fecha se consulta el estado guardado entonces. Las escenas anteriores a esta versión carecen de este registro. La portada de Campo sigue siendo la misma.

## Un plan compartido

El módulo [obras.py](obras.py) coordina un proyecto por vivienda. La condición se mide entre 0 y 100. Con infraestructura y aprendizaje B, C o D activos, a las 15:59 se elige el objetivo de conservación vigente más alto de los trabajadores presentes que pertenecen al hogar. El resto conserva sus metas individuales. Esta agregación es una regla de planificación familiar, sin votación ni negociación. Se utiliza la identidad del hogar para conservar las existencias aunque cambie el titular.

| Subobjetivo | Requisitos y acciones | Motivo para revisar el plan |
|---|---|---|
| Evaluar la brecha | Se redondea hacia arriba la distancia al objetivo dividida por 0,15 | Desgaste diario, obra pública, mudanza o vencimiento |
| Ahorrar | Los trabajadores presentes aportan en orden de membresía, respetando un mínimo de 5 UM por persona y un máximo conjunto de 1,50 UM por tarde | Si falta saldo se conserva lo reunido y se vuelve a comprobar al día siguiente |
| Comprar | Con comercio activo y sin existencias, el hogar compra a su cooperativa un kit de tres unidades por 1,20 UM | Si cierra el comercio, se conserva el fondo. El material almacenado se puede seguir usando |
| Organizar ayuda | Si faltan más de tres bloques o hay un único trabajador y se dispone del jornal, se invita a una persona adulta de otro hogar | La persona puede estar ocupada, no llegar o preferir otra opción |
| Ejecutar | Cada bloque de diez minutos reales de actividad en destino gasta una unidad y mejora hasta 0,15 puntos | Se comprueban de nuevo la meta, el encargo y las existencias |
| Evaluar | A las 18:00 se verifica la condición del hogar y se registra si debe reponer, ahorrar o reprogramar | Al alcanzar la meta se devuelve el sobrante monetario a los miembros. Los materiales permanecen en la vivienda |

Si no queda un objetivo aplicable, en la próxima planificación se devuelve el fondo en partes iguales con reparto del resto en centavos. En un hogar sin miembros queda en custodia hasta que haya destinatarios. Un cambio de modo bloquea la ejecución de la intención anterior. El hogar sin plan privado conserva las reglas de mantenimiento ordinario. La carpintería municipal mantiene presupuesto y agenda propios. Su efecto sobre la vivienda también puede cerrar la brecha.

## Decisiones y contabilidad

El planificador reserva el dinero antes de la elección individual. La cooperativa recibe el precio del kit. Se modela suministro bajo pedido a precio fijo. No se simula una cadena industrial de producción, inventario del proveedor ni transporte de materiales. El dinero se gestiona en centavos dentro del plan. Los saldos personales, ingresos y caja cooperativa usan UM. Para calcular el patrimonio monetario se debe sumar el fondo familiar, que ya salió del efectivo personal.

Cuando varios hogares necesitan ayuda, se ordenan por bloques pendientes, con desempate rotativo. Se excluyen ausentes, menores de 18, personas con contrato regular, cuidado, tareas domésticas o salidas. La puntuación para invitar es habilidad menos 0,01 por unidad de distancia Manhattan. Cada candidato recibe a lo sumo una oferta. El valor inicial de la alternativa remunerada es 0,55, más 0,15 si tiene menos de 8 UM. Aceptar requiere que [React de BESA](Ebdi.java) elija AlternativeWorkGoal. El campo workHome conserva el destino a través del puente Java. Los trabajadores de la familia pueden elegir su propia meta o una colaboración de mantenimiento sin remuneración.

El encargo aceptado aparta una unidad y un bloque de mejora. Viajar o quedar interrumpido no genera pagos. Al ejecutar se transfieren 0,30 UM del fondo al trabajador y se registra como ingreso para el reparto familiar ordinario. La marca de pago impide liquidarlo dos veces. Si no se completa, el dinero sigue en el fondo hasta la revisión y la reserva de trabajo se libera al replanificar. La ayuda puede dar lugar a una nueva oferta otro día. El indicador de logro individual del [motor adaptativo](MOTOR_ADAPTATIVO.md) sigue siendo distinto de la terminación del plan familiar.

## Contraste experimental

Se repitió la [tarde del día 220](OBSERVACION_METAS.md) en modo C con la misma semilla 381, suministro de 100 kg y siete cierres históricos. Los [resultados agregados](resultados/obras-220-C.jsonl) se obtuvieron con ops/contraste_metas.py. El objeto housing usa centavos en materials, wages y fund. Los hogares con varios colaboradores incluyen tanto trabajadores familiares como contratados.

* Hubo 107 planes, 103 ofertas, 17 aceptaciones y 16 jornales pagados. En 14 viviendas trabajó más de una persona.
* Los kits costaron 123,60 UM. Las 309 unidades compradas se distribuyeron entre 130 bloques ejecutados y 179 unidades restantes. Los jornales sumaron 4,80 UM y quedaron 26,10 UM en fondos familiares.
* Ninguna vivienda alcanzó su objetivo final esa tarde. La condición media terminó en 81,887. Los registros de trabajo no bastan para afirmar que el mantenimiento compense el desgaste a largo plazo.

Los precios, el rendimiento y los umbrales son hipótesis de simulación. Una tarde con esas reglas no valida el comportamiento de una población colombiana. Para evaluar el modelo conviene seguir varias semanas, comparar hogares por liquidez y registrar la brecha diaria, el tiempo en ahorro, las invitaciones, el trabajo ejecutado, la participación municipal y las metas retiradas.

Una [segunda prueba independiente](resultados/obras-223-C.json) partió de la escena archivada del día 223 a las 12:00 y avanzó con el nuevo motor hasta las 18:00. Conservó la memoria de esa escena. Hubo 108 planes, 33 bloques efectivos, seis jornales pagados y ninguna obra completada. Esta prueba no continúa la copia del día 220. Las diferencias entre tardes también reflejan estados iniciales distintos.

## Primer cierre del pueblo activo

El [día 224 a las 18:00](resultados/obras-pueblo-224.json), paso 321720, se registraron 108 planes y 100 invitaciones. Solo tres llegaron a figurar en las opciones de una decisión de tarde. Dos se eligieron, se ejecutaron y se pagaron. Las otras 97 invitaciones sin deliberación no deben interpretarse como rechazos. Conviene estudiar la disponibilidad de los candidatos antes de comprometer más fondos.

Se ejecutaron ocho bloques y quedaron 301 de las 309 unidades compradas. El fondo agregado conservó 29,40 UM, las cooperativas recibieron 123,60 UM y los jornales ascendieron a 0,60 UM. Se reprogramaron 101 planes y siete quedaron en ahorro. Ningún objetivo familiar se completó en ese cierre.

El [lector de cierres](../ops/observa_metas.py) expone housing cuando existe un cierre de obras. Los campos offers, considered, accepted, paid, shared y blocks corresponden a esa tarde. inventory muestra las existencias y el fondo al cierre. cumulative conserva los acumulados en bloques y centavos. En una vivienda, las unidades compradas a partir de los kits deben igualar los bloques acumulados más las unidades restantes.
