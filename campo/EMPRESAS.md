# Entrega 16 · Tiendas familiares y competencia minorista

## Cómo observarlas

En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work) abre **Tiendas familiares**. La primera tabla corresponde al último cierre. La segunda muestra quién está a cargo de cada establecimiento y su caja e inventario actuales. Para auditar un contrato, pulsa el identificador del titular o del encargado. La sección **Participación comercial** de la ficha cruza sus negocios, empleo y compras del hogar. En el [mapa](https://wps.jairoserrano.dev/campo.html) un toldo naranja indica huevos, azul indica leche y verde indica aceite. Los toldos identifican la sede del negocio. Son elementos visuales, sin colisiones adicionales.

El recibo de cada familia suma lo adquirido en tiendas y en la plaza. El desglose privado indica tienda, cantidad e importe. El panel de la plaza y las tablas históricas mercado, caja y transacciones corresponden a la plaza. Para analizar las tiendas consulta el campo businesses de la respuesta autenticada de estudio. Cada escena conserva los últimos 30 cierres y hasta 180 movimientos. Para series largas usa un corte posterior a las 17:00 por día y deduplica por día y tienda. Los cortes anteriores al despliegue carecen de tiendas.

## Decisiones y tiempos simulados

| Hora | Regla |
| --- | --- |
| 06:02 | [BESA](Live.java) decide entre postularse para abrir, ofrecer trabajo, gestionar un negocio existente o descansar. [El mercado](empresas.py) asigna las plazas y contrata. |
| 13:00 a 15:00 | El encargado se desplaza hasta la sede. Solo cuenta la acción de atender con la asignación correspondiente, hasta 60 minutos por turno. Las ausencias, los cuidados y las demás tareas tienen prioridad. |
| 15:00 | Se paga el jornal proporcional a los minutos atendidos. El titular que se encarga de su propio local recibe el rendimiento empresarial sin jornal adicional. |
| 17:00 | [La plaza y las tiendas](trading.py) calculan mermas, comparten un viaje, reciben mercancía y venden a los hogares. Se liquidan gastos, impuestos y dividendos. |
| 18:00 | [El balance patrimonial](dynamics.py) incluye caja empresarial e inventario a costo en el hogar del propietario. La sucesión conserva la identidad del establecimiento. |

Las opciones **Compradores** y **Tiendas familiares** del laboratorio deben estar activas. Para comparar escenarios toma dos copias del mismo estado anterior al primer contrato y cambia solo Tiendas familiares. Es preferible aplicar cambios al cierre para que el turno y la venta pertenezcan al mismo régimen.

## Deliberación y capital

La puntuación de emprendimiento es 0,55 × aspiración + 0,45 × tolerancia al riesgo − 0,002 × estrés. La postulación requiere al menos 0,62, estrés inferior a 80 y 32 UM disponibles. Participan adultos presentes, sin contrato registrado ni enfermedad activa. Se excluyen titulares de talleres. El desempate usa el identificador del agente. Una postulación expresa intención y puede perder por cupo.

Se admiten seis locales y una apertura por sede. El sector se elige por menor número de tiendas y se desempata por rotación según el identificador. El agente transfiere 24 UM de su bolsillo a una caja separada y conserva al menos 8 UM. El establecimiento permanece en la vivienda de apertura si el titular se muda. La capacidad y los umbrales son parámetros experimentales.

BESA calcula el margen inicial como 6 % más hasta 7 puntos según riesgo. En días siguientes aumenta 1,2 puntos si vendió y agotó existencias, o baja 2,5 puntos en otro caso, dentro del intervalo 5–25 %. El jornal pedido por hora es 0,60 + 0,35 × destreza + 0,22 × aspiración. El máximo ofrecido es 0,80 + 0,35 × riesgo. Se elige entre postulantes de otros hogares. Primero se considera a personas sin empleador agrícola, parcelas propias o arrendadas. Se priorizan las viviendas cercanas en bandas de ocho unidades del mapa. Dentro de cada banda se prioriza menor efectivo y se desempata por distancia e identificador. Se retira al contratado de la lista de candidatos. La distancia residencial aproxima el desplazamiento y puede diferir de la ruta real desde la actividad anterior. Se reserva capacidad de pago antes de contratar. Los contratos de tienda son diarios.

## Cadena de suministro y balances

La reposición descuenta las existencias disponibles de la plaza y las tiendas. La capacidad diaria del camión conserva los efectos de lluvia, incidentes, carreteras y cierres. Hasta el 45 % de la carga de cada complemento se reparte entre sus tiendas con atención efectiva. El cupo individual se multiplica por la fracción del turno trabajada y se limita por la caja y por 18 kg de capacidad. La plaza puede comprar el resto con su caja. El proveedor externo cobra el costo con flete. La cantidad asignada a tiendas sale de la misma carga del camión.

El hogar ordena los proveedores según precio × (1 + mínimo de 0,12 y 0,002 × distancia). La distancia representa conveniencia y no se cobra. Se consume el cupo familiar proporcional a la disponibilidad y se cambia de proveedor cuando se agotan las existencias. La compra se descuenta de los saldos familiares en proporción al efectivo de sus integrantes. Las tiendas no generan demanda ficticia. Los kg son equivalentes de la canasta de Matuya.

El inventario pierde por día 1 % de huevos, 8 % de leche y 0,1 % de aceite. Se reduce su valor contable en la misma proporción. Las ventas descargan costo medio. El gasto de operación es hasta 0,12 UM por día, transferido a la cooperativa de la sede. Con gobierno habilitado la utilidad positiva paga 10 % hasta donde alcance la caja. El dividendo es la menor cantidad entre la mitad del resultado positivo después de impuestos y la caja por encima de 24 UM.

    Inventario final = apertura + compras − merma − ventas
    Caja final = apertura + ventas − compras − jornal − operación − impuesto − dividendo
    Resultado neto = cambio en caja e inventario a costo + dividendo

Después de tres cierres consecutivos con pérdida y patrimonio menor de 2 UM se declara quiebra. También se liquida un negocio tras 14 jornadas sin ventas o si deja de existir el titular sin sucesión. La plaza recibe las existencias remanentes como entrada familiar sin pago. La caja vuelve al propietario o, en su ausencia, a la cooperativa. El antiguo propietario espera 14 días antes de volver a postularse.

## Pruebas y alcance

Ejecuta `bash ops/pruebas.sh` para las pruebas Docker y `python ops/verificar_obras.py` para el visor en Chrome. [Las pruebas comerciales](../test_empresas.py) cubren el pago parcial, la carretera cerrada sin carga, la competencia entre dos precios, la conservación de caja y cantidades, la quiebra y la herencia.

Con una copia privada de medianoche y el entorno BESA, ejecuta `python -m ops.ensayo_empresas /ruta/escena.json`. Con `--opening` empieza a las 05:58 y simula cada minuto hasta las 17:00. La opción `--quick` adelanta el reloj a las 05:58 y desde las 06:02 a las 12:59. Este modo verifica los mecanismos y omite obligaciones y movimientos intermedios. El ensayo compara los recibos de todos los hogares con ventas e inventario. El original queda intacto.

Es una primera economía empresarial de distribución minorista. No incluye fabricación, crédito comercial, locales independientes ni contratos laborales permanentes. Las reglas de costos, distancia, tasas, cupos y conducta son hipótesis del modelo. Se requiere contrastarlas con evidencia local antes de interpretarlas como resultados de comercios colombianos.

En el [ensayo rápido del día 333](resultados/empresas-333-rapido.jsonl) con semilla 381 y la política anterior de contratación por liquidez se abrieron seis establecimientos. Los 133 minutos de atención generaron 1,69 UM de jornales. Compraron 44 familias, con ventas de 28,30258 kg equivalentes y 48,8965 UM. Los comercios obtuvieron en conjunto 2,69525 UM de resultado neto y el municipio recibió 0,34 UM. Se trata de una comprobación mecánica de saldos sin la jornada intermedia completa.

En el [ensayo desde la apertura](resultados/empresas-333.jsonl) con la misma escena y semilla, la versión desplegada simuló cada minuto desde las 05:58 hasta el cierre. Dos de las seis tiendas recibieron atención, una durante 60 minutos y otra durante 9. Los 35 hogares compradores adquirieron 12,9375 kg equivalentes por 18,303863 UM. Se pagaron 1,05 UM en jornales y 0,07 UM en impuestos. El resultado neto conjunto fue 0,162613 UM. Cuadraron los recibos, las necesidades alimentarias, el inventario y la caja con tolerancia de 0,000001 antes del redondeo.

La cobertura efectiva fue de 69 de 360 minutos posibles. La cercanía de la vivienda deja sin resolver las incompatibilidades con la agenda real. La prueba rápida cambia tanto la política de contratación como el tiempo simulado. No se puede atribuir la diferencia de ventas a un cambio aislado. Para el siguiente ensayo conviene registrar los motivos de ausencia por minuto y comparar la reasignación de turnos en varias jornadas y semillas, manteniendo el resto de las reglas constantes.
