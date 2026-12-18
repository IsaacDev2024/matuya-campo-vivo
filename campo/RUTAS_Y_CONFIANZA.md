# Entrega 17 · Transporte, relevos y confianza laboral

## Observar el mundo

En [Campo](https://wps.jairoserrano.dev/campo.html) abre **Sociedad → Mercado → Ver camión**. El botón centra la cámara en la posición actual, muestra la fase del recorrido, el estado mecánico y el cupo o la cantidad descargada. En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work) busca **Tiendas familiares**. Allí aparecen el transporte actual y la coordinación del último cierre comercial. Pulsa un identificador para revisar la participación de una persona. Cada jornada comercial se publica a las 17:00. Los cortes anteriores a esta entrega carecen de los nuevos campos.

En Laboratorio se pueden desactivar por separado **Vehículos de carga** y **Relevos y confianza laboral**. Con vehículos desactivados se conserva el cupo abstracto original. Con coordinación desactivada se conserva el turno de las [tiendas de la entrega 16](EMPRESAS.md) sin anticipación, reputación ni relevos nuevos. Para comparar políticas cambia las opciones antes de las 06:02 en copias del mismo mundo y conserva la semilla. Cambiar opciones durante el turno mezcla las reglas de las dos políticas.

## Transporte de mercancías

[transporte.py](transporte.py) mantiene la flota en shop.fleet y el historial mecánico por vehículo en shop.motors. La simulación mueve los vehículos aunque no haya espectadores. El proveedor externo opera los camiones. No se descuenta un conductor de la plantilla local. La ruta sigue las calles desde el acceso occidental, pasa por la avenida central y gira en x = −9,5 hacia los puestos del mercado. La posición se calcula por distancia recorrida sobre esa línea y por minuto simulado. El visor [carga.js](../web/carga.js) interpola las posiciones. Las cajas son un indicador de viaje de entrada, su número no mide kilogramos. El volumen de colisión se mueve con el modelo para el visitante a pie. La planificación peatonal BESA aún no reserva las celdas de la flota. No se simulan accidentes, tráfico privado ni desvíos vehiculares.

| Hora local simulada | Operación |
| --- | --- |
| 15:00 | Se fija el despacho. El primer camión sale con un cupo de hasta 100 kg. |
| 15:10 | Si el cupo supera 100 kg, sale un segundo camión por el excedente. |
| 16:50 | Llegada de ambos al mercado. |
| 17:00 | [El intercambio](trading.py) liquida importaciones y registra la descarga efectiva por vehículo. |
| 17:30 y 17:40 | Regreso del segundo y del primer vehículo respectivamente. Cada viaje de vuelta dura 100 minutos. |

Los cupos de 0, 25, 100 y 250 kg producen respectivamente cero, uno, uno y dos vehículos. Un aumento posterior a las 15:00 se aplica al siguiente despacho. Un recorte limita la compra actual. El cupo de cada vehículo presente se multiplica por el mínimo entre 1 y estado / 75. Sobre la capacidad conjunta siguen operando vías, cierres, condiciones ambientales, mercado y lluvia. El cierre calcula las compras efectivas de tiendas y plaza según disponibilidad de caja e inventario. La suma de los kilogramos descargados coincide con las importaciones de ambos canales. La exportación conserva su comprador mayorista independiente.

Cada viaje resta 0,4 puntos de estado más la fracción de carga utilizada y 0,6 adicionales si la lluvia supera 10. Un turno de Transporte de al menos 60 minutos recupera un punto. El proveedor recupera otros 20 cada 14 viajes como mantenimiento incluido en el flete. El estado se limita al intervalo de 40 a 100. El contador aumenta al descargar, incluso con un viaje vacío. La liquidación del día es única y se conserva al reiniciar.

## Coordinación laboral

[Live.java](Live.java) decide si cada adulto abre, administra, ofrece su trabajo o descansa. [empresas.py](empresas.py) conserva las ofertas de trabajo sin asignar como reservas del día. [turnos.py](turnos.py) usa las identidades persistentes de las personas para combinar memoria y disponibilidad. No se crean trabajadores adicionales.

1. A las 06:02 la selección conserva el filtro salarial, la prioridad de quienes no tienen obligaciones agrícolas y las bandas de ocho unidades de distancia. Dentro de la banda se considera primero la puntuación social y después el efectivo, la distancia y el identificador.
2. Desde las 12:35 los encargados disponibles pueden desplazarse. El tiempo pagado comienza a las 13:00 y tiene un máximo de 60 minutos efectivos antes de las 15:00. Las prioridades domésticas, la energía y los demás compromisos siguen vigentes.
3. A las 13:25 y 14:05 se revisan los locales sin atención. Si el encargado está disponible y a menos de cinco unidades se conserva su turno. En otro caso se consideran reservas disponibles a doce unidades o menos, de otro hogar, dentro del presupuesto y sin otra tienda. Para reemplazar a un encargado disponible el candidato debe estar más de tres unidades más cerca. Se minimiza distancia actual menos cuatro veces la puntuación social. Se permite un relevo por local. No se reemplaza a quien ya trabajó minutos remunerables.
4. A las 15:00 se paga por minutos efectivos y se evalúa la relación entre titular y encargado externo. Los motivos de demora pertenecen al local y pueden incluir minutos de ambos encargados. Se deja de contar al completar el turno. Los minutos de trayecto son tiempo observado en camino, sin inferir la intención del agente.

La puntuación de selección vale 0,45 × reputación en tiendas + 0,20 × reputación en reparaciones concertadas + 0,25 × confianza del titular hacia el candidato + 0,10 × fuerza del vínculo. Las reputaciones y la confianza desconocidas empiezan en 0,5 y la fuerza desconocida en cero. La red usa los mismos vínculos y límites de [bonds.py](bonds.py), con hasta doce contactos y vencimiento por inactividad.

La cooperación refuerza la confianza en ambas direcciones y la reputación del trabajador. Para un valor previo r, el nuevo valor es (1 − α) × r + α × resultado. Con trabajo efectivo, resultado vale 1 y α vale 0,2 × minutos / 60. Si la confianza previa era inferior a 0,5 se registra reconciliación. Sin minutos, ante cuidados, tareas domésticas, contrato, energía insuficiente, salida, otra asignación o urgencia observada, la evaluación es neutral. Las demás inasistencias producen un conflicto con resultado 0 y α de 0,2. Es una clasificación experimental que puede confundir un trayecto fallido con una ausencia evitable. La evaluación guarda una memoria para ambos. Un relevo no atribuye los minutos al trabajador sustituido.

## Evidencia y límites

Ejecuta `bash ops/pruebas.sh` en un entorno Docker de pruebas. [test_rutas.py](../test_rutas.py) verifica ruta, descarga compartida, lluvia, desgaste, activación, protección de cuidados, relevo, reputación y reconciliación. [verificar_recorrido.py](../ops/verificar_recorrido.py) comprueba presencia, descarga y retirada de la colisión en Chrome. Para el ensayo con copia privada de medianoche y BESA usa `python -m ops.ensayo_empresas /ruta/escena.json --opening`. El reloj salta a las 05:58 y todos los minutos siguientes se simulan hasta el cierre. Solo se publican agregados.

| Día 333, semilla 381 | [Entrega 16](resultados/empresas-333.jsonl) | [Entrega 17](resultados/rutas-333.jsonl) |
| --- | ---: | ---: |
| Atención de 360 minutos posibles | 69 | 159 |
| Hogares compradores en tiendas | 35 | 50 |
| Kg equivalentes vendidos en tiendas | 12,9375 | 21,525 |
| Ventas en UM | 18,303863 | 40,198005 |
| Jornales en UM | 1,05 | 2,20 |
| Resultado neto en UM | 0,162613 | 1,361255 |

En la segunda corrida hubo dos relevos. Las seis tiendas registraron 1, 9, 29, 28, 60 y 32 minutos respectivamente. Solo una completó el turno. El camión descargó 100 kg entre ambos canales. Las ventas de las tiendas son un subconjunto de la actividad del mercado. Los ensayos verifican balances de caja, inventario y recibos. Una jornada con varias reglas modificadas no permite atribuir la diferencia a un mecanismo aislado. Las rutas, tasas de desgaste, intervalos y ponderaciones son hipótesis de diseño sin calibración empírica para un municipio colombiano.
