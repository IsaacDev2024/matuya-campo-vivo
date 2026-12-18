# Entrega 33 · Decisiones individuales y resultados colectivos

En [Campo](https://wps.jairoserrano.dev/campo.html) se observa el desplazamiento. En [Comunidad](https://wps.jairoserrano.dev/estudio.html?view=community) se consulta la última convocatoria y la serie diaria. La ficha de bienestar muestra la última estimación individual. Una persona puede apoyar una causa y después faltar por distancia, cuidados, energía o trabajo.

## Cómo reproducir la observación

1. En el laboratorio, anotar semilla, versión, fecha, velocidad, estado de partida e interruptores. Conservar una copia del mundo antes del ensayo. Una semilla sola no reconstruye una sociedad ya evolucionada.
2. Desde las 15:30 observar votos, equipos y convocados. A las 15:45 seguir a un participante en el mapa. Esperar hasta las 17:30 para ver asistencia efectiva.
3. A las 17:45 abrir Comunidad. Los enlaces recientes abren la [repetición](REPETICION.md) si el servidor aún conserva los cuadros. Un enlace no garantiza que exista una grabación histórica. La repetición reproduce observaciones y no vuelve a ejecutar BESA.
4. Repetir desde copias idénticas cambiando una opción por vez y luego con distintas semillas. Comparar asistencia sobre invitados, déficit, distribución del patrimonio y modularidad por día. Reportar denominadores y variabilidad. Las comparaciones no establecen causalidad fuera del modelo.

## A · Memoria individual y elección

El módulo reemplazable `campo/emergencia.py` se conecta por `pueblo.prepare` y el cierre de cada cuarto de hora de `pueblo`. La respuesta se recibe en `signals` desde Java. La memoria está en `lab.socialBook.pueblo.people[uid].socialMind`. Los adultos del registro laboral presentes son elegibles. Los demás habitantes siguen sus rutinas anteriores.

Con `mindSocial`, cada transferencia vecinal guarda kg recibidos menos entregados por contraparte, limitados a ±5. Se conservan 12 contrapartes y 12 episodios recientes. El donante que antes recibió del solicitante gana prioridad. Se minimiza distancia menos cuatro veces fuerza del vínculo menos tres veces saldo. Desactivar la memoria neutraliza su efecto en la solidaridad, gratitud y aprendizaje de la convocatoria y en la priorización de donantes.

Cada día se estima el deterioro de acueducto y red eléctrica y la falta de semillas aproximada por una despensa con menos de 1 kg. Se combina 0,55 por carencia, 0,25 por fracción de contactos que apoyó la causa y ruido uniforme entre −0,15 y 0,15 con flujo por persona y día. La despensa es una aproximación imperfecta de necesidad agrícola.

BESA evalúa la causa de mayor puntuación. La disposición suma 0,52 por solidaridad, 0,21 por asistencia previa de contactos, 0,12 por aprendizaje, 0,11 por gratitud positiva limitada a uno y 0,2 por desconexión normalizada. Resta 0,002 por carga y 0,001 por hambre. Se apoya por encima de 0,30. La regla complementa el plan diario. El aprendizaje actualiza una recompensa escalar, sin inventar nuevas clases de meta.

## B · Minga

`collective` agrupa por causa y componentes conexas de al menos tres personas. Se escoge la mayor y se invita hasta a 24 por grado interno, con desempate por identificador. La primera coordina. El lugar y la hora son fijos. La causa, la composición y la asistencia dependen de decisiones y vínculos.

Dos cortes de quince minutos realizando la acción cuentan como asistencia. Estar en camino no cuenta. Tres asistentes hacen quórum. Cada uno aporta 0,12 puntos de condición a la infraestructura elegida, hasta 100, o gana 0,015 de habilidad en semillas, hasta uno. Si está activa la vida social se refuerzan vínculos en anillo. Cada invitado conserva 80 % del aprendizaje y añade 20 % del resultado, +1 por asistir con éxito o −0,25 en los demás casos.

## C · Intercambio

`localMarket` habilita trueque y préstamos a las 16:45 con comercio activo. Dos hogares del mismo sector pueden intercambiar sus principales excedentes si tienen más de dos necesidades diarias más una unidad y al otro hogar le falta el bien. Se iguala el valor con precios de tienda, una operación por hogar y día. El orden de búsqueda puede sesgar el emparejamiento.

Un adulto con menos de 3 UM y reputación mínima de 0,35 puede pedir 2 UM a un contacto de otro hogar con al menos 25 UM y fuerza mínima de 0,3. Se permite una operación pendiente por persona. A tres días se cobra hasta el saldo disponible por encima de 2 UM. El impago parcial cuenta como incumplimiento y reduce reputación en 0,05. No hay intereses ni cobro posterior. Deshabilitar el mecanismo suspende también la liquidación. Las ofertas empresariales incorporan solicitudes vecinales insatisfechas por hogar, con pesos 0,14 en puntuación y 0,09 en oferta.

## D · Territorio

`landscape` muestrea cada cuarto de hora posiciones exteriores en celdas de dos unidades. Solo cuenta cruces entre celdas contiguas por lado. Cada medianoche atenúa el uso al 85 % y retira los tramos con uso previo de uno o menos. Cada hora muestra hasta 96 tramos con intensidad mínima de cuatro. Son huellas visuales, sin modificar aún el coste de las rutas. Tras tres medianoches vacía, una parcela recupera 0,3 puntos de fertilidad por día hasta 100. La pérdida por cultivo sigue en agro.py.

## E · Observatorio

`networkStudy` conserva 90 cortes diarios en `networkDays`. El panel resume la última medición y 14 cortes. En el registro se incluyen los siguientes indicadores.

- Entropía de Shannon en bits sobre acciones del registro laboral. Describe variedad en ese instante. No mide desorden físico.
- Densidad, grado máximo y modularidad de la red laboral simple sin dirección, por comunidad preexistente. Una variación absoluta de modularidad superior a 0,05 deja un evento.
- Apoyos sobre población laboral y diversidad de causas como uno menos la suma de proporciones al cuadrado. Diversidad no demuestra polarización.
- Gini de patrimonio de hogares truncado a cero, Moran global con vecindad binaria a cinco unidades y movilidad entre quintiles para hogares emparejados. Sin variación o vecinos, Moran es nulo.
- Concentración de empleo por suma de cuotas al cuadrado. Coincidencia de causa en pares con filiación y voto observable. Una muestra vacía impide inferir transmisión.
- Fracción de hogares con faltantes. La recuperación se mide desde más de 25 % hasta 10 % o menos. Es una definición experimental de resiliencia alimentaria.

## Evidencia y límites

La [Encuesta Nacional Agropecuaria del DANE](https://www.dane.gov.co/files/operaciones/ENA/bol-ENA-2023.pdf#page=39) ofrece contexto para contrastar producción. La [conferencia de Elinor Ostrom](https://www.nobelprize.org/uploads/2018/06/ostrom_lecture.pdf) orienta el diseño de cooperación local. La [definición de modularidad de NetworkX](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.quality.modularity.html) sirve como referencia matemática. Los coeficientes son hipótesis de simulación pendientes de calibración colombiana.

En una copia aislada del servidor con el reloj situado a las 15:28 se observaron 60 apoyos, 10 asistentes y 9 préstamos pendientes. Es una prueba de integración de una tarde alterada. No estima frecuencias del pueblo ni valida el comportamiento humano. Ejecutar `ops/pruebas.sh` en un entorno Docker de pruebas. Los casos de `test_emergencia.py` cubren memoria acotada, quórum, devolución, conservación de productos y senderos.

Quedan para validación y desarrollo posterior la creación autónoma de causas, protestas y festividades, negociación bilateral de precios, conversión de senderos en vías, contaminación espacial y contraste estadístico con muestras externas.

## Puntos de extensión

| Fase | Base existente | Punto de intervención para otro modelo |
| --- | --- | --- |
| A | [Motor adaptativo](MOTOR_ADAPTATIVO.md) y [metas](METAS_EMERGENTES.md) | Sustituir la percepción en `offer` o la utilidad de `Signals` en Live.java. Conservar la respuesta elegida y su puntuación. |
| B | [Vínculos](VINCULOS.md) y [costumbres](REPETICION.md) | Sustituir `convene` conservando causa, líder, invitados, visitas y fecha. El cierre en `settle` usa la acción física observada. |
| C | [Empresas](EMPRESAS.md) y [patrimonio](PATRIMONIO.md) | Sustituir `market` y `barter`. Registrar ambas partes de cada transferencia y probar conservación de saldos y productos. |
| D | [Obras familiares](OBRAS_FAMILIARES.md) y [tránsito](TRANSITO.md) | Sustituir `terrain`. El cliente consume segmentos con dos extremos XY e intensidad. |
| E | [Red de vida](RED-DE-VIDA.md) y [validación territorial](VALIDACION_TERRITORIAL.md) | Extender `measure` e `indicators`. Mantener día, minuto y tick para relacionar decisiones y escenas. |

La batería también verifica el caso sin grupo, desactivación de favores, barbecho y un ejemplo de red completa con dos hogares de patrimonio desigual. En otra copia temporal, avanzar desde las 23:57 hizo pasar por el cierre de medianoche las 270 parcelas del mundo de prueba.
