# Entrega 19 · Tráfico, transporte público y emergencias

![Modelos de bus, mototaxi y ambulancia en una escena de prueba del visor](Transito19.png)

La imagen reúne los modelos del visor en una escena de prueba. En [Campo](https://wps.jairoserrano.dev/campo.html), abre **Sociedad → Mercado → Movilidad** durante un viaje. Cada botón centra la cámara en un vehículo o incidente activo. Las tres zonas de estacionamiento se señalan con una P azul. El bus verde es el servicio público, independiente del [colectivo escolar amarillo](MOVILIDAD_PERSONAL.md).

En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work), **Tráfico y emergencias** muestra vehículos en servicio, estacionamiento, espera acumulada, personas involucradas y atención efectiva. Los identificadores llevan a **Mi actividad vial**. La sección de cada persona incluye su participación como conductor, pasajero, paciente o integrante del personal sanitario. El historial vial conserva 120 eventos por corte. La espera acumulada se expresa en minutos por vehículo desde la activación. No se deben sumar esos totales entre escenas.

## Decisiones, turnos y tarifas

[transito.py](transito.py) ofrece servicios a los agentes laborales adultos dentro de siete unidades de la parada más cercana. Las paradas están en la calle y = 6,5, en el occidente (x = −22), la plaza (−6) y el oriente (17). No se ofrecen viajes a quien está ausente, tiene una asignación, presta cuidados, tiene una salida programada o ya está ocupado por otro servicio vial. Un cierre de vía impide despachos nuevos. Apagar **Tráfico y emergencias viales** o **Movilidad personal y escolar** en el laboratorio deja terminar los servicios pendientes y detiene las nuevas ofertas.

[La guarda React de BESA](Live.java) evalúa la oferta en cada agente. Para conducir se requiere energía de al menos 28, estrés menor de 80, ausencia de cuidados y disponibilidad doméstica o sentido del deber de al menos 0,35. Se admiten personas sin contrato y titulares de Transporte. Entre voluntarios se prefiere a los de Transporte, luego a quienes no solicitaron pasaje y por último al identificador menor.

Se ofrece pasaje a personas sin moto disponible cuando la parada final las acerca a su zona residencial o para una visita diaria a la plaza. BESA considera la vuelta a casa, la energía inferior a 80 o la curiosidad superior a 0,45. Exige conservar 8 UM después del pago. Si hay una labor doméstica en curso, solo se acepta un pasaje de retorno. Se priorizan solicitantes con menos energía. No hay viaje sin pasajeros y conductor. La asignación separa a estos agentes de los peatones mientras permanecen en el vehículo.

| Servicio | Condiciones | Liquidación al salir |
| --- | --- | --- |
| Bus | Hasta diez pasajeros. Gobierno activo con 0,84 UM disponibles. | Cada pasajero paga 0,12 UM. El municipio recibe los pasajes, paga 0,60 UM al conductor y 0,24 UM por combustible externo. |
| Mototaxi | Un pasajero. El conductor debe disponer de moto a siete unidades o menos de la parada, con al menos 0,5 unidades de combustible y estado de 35 o más. | El pasajero transfiere 0,38 UM al conductor. Se consumen 0,02 unidades de combustible y 0,012 puntos de estado por unidad recorrida. |

| Horas simuladas de oferta del bus | Recorrido |
| --- | --- |
| 08:00 y 14:30 | Occidente a plaza |
| 09:00 y 16:30 | Oriente a plaza |
| 10:30 y 19:00 | Plaza a oriente |
| 13:00 y 18:00 | Plaza a occidente |

El mototaxi se ofrece cada quince minutos entre las 07:30 y las 19:30, excepto durante las ofertas del bus y a las 12:00 y 12:15. Las ofertas desde los extremos van a la plaza. Desde la plaza se agrupan personas que coinciden con la dirección residencial del conductor. Son encuentros por zona. No se simula el acceso individual desde la puerta del hogar hasta la parada.

## Circulación y estacionamiento

El bus recorre como máximo 1,2 unidades por minuto y el mototaxi 1,55. Con lluvia mayor de 10 se multiplica la velocidad por 0,7. Hay tres cruces en x = −9,5, 0 y 9,5. La fase roja comprende los tres primeros minutos de cada ciclo de ocho pasos del mundo. El servicio cede ante otro vehículo que lo precede a menos de 2,5 unidades de la próxima posición o ante un incidente cercano al corredor. No se despachan servicios enfrentados al mismo tiempo. La espera también se conserva en el evento de llegada. La línea pública y los mototaxis comparten un corredor fijo. No hay planificación de rutas alternativas para esos servicios.

[Paths.java](Paths.java) ocupa las celdas de los vehículos públicos, escolares y camiones en circulación antes de resolver los desplazamientos individuales con evasión activa. Las motos y bicicletas particulares siguen la red A*. Al terminar el desplazamiento conservan su última posición. Si hay un espacio libre a una distancia de hasta 1,3 unidades se asigna una de cuatro plazas en cada parada. Fuera de esas doce plazas se puede estacionar en el punto de llegada. El agente puede volver a recoger el vehículo si el desvío es menor del 60 % de la distancia al destino. Si está a más de 1,4 unidades y el desvío no compensa, continúa a pie. La recogida para servicio de mototaxi se abstrae dentro de la zona de la parada.

[El visor 3D](../web/transito.js) agrupa las piezas de los vehículos estacionados en mallas instanciadas y actualiza sus colisiones con el visitante. Los vehículos estacionados fuera de las plazas pueden superponerse con decoraciones. No se resuelven choques entre cuerpos rígidos. El resultado puede variar con la densidad de peatones y la resolución de la malla.

## Accidentes y atención

En cada minuto con recorrido individual en moto o bicicleta se obtiene un sorteo reproducible por semilla, identidad y paso. Para distancia recorrida d y estado mecánico e, la probabilidad experimental es el mínimo entre 0,05 y el siguiente producto.

    0,00008 × d × (1 + (100 − e) / 100)
    × (1,8 si lluvia > 10, en otro caso 1)
    × (1 + máximo(0, 80 − estado de vía norte) / 80)
    × (1,4 para moto, 1 para bicicleta)

La vía norte es una aproximación común al estado vial. Esta versión modela incidentes individuales. No sortea accidentes de pasajeros del bus o del mototaxi. Se guardan probabilidad, sorteo, posición e identidad. Un accidente reduce 12 puntos el estado del vehículo y 10 la energía, y aumenta 12 el estrés dentro de sus límites.

Se solicita al titular disponible más cercano entre Medicina, Enfermería y Auxiliar de cuidado. La emergencia tiene prioridad sobre su agenda ordinaria. El vehículo de auxilio parte de la posición del agente. Usa hasta tres pasos de la red por minuto y el personal debe completar cinco minutos de atención a 1,5 unidades o menos. La persona atendida recupera cinco puntos de energía. Si pasan 90 minutos sin completar la atención, se registra el fallo y se extiende la indisponibilidad por enfermedad al menos hasta el día del incidente más dos. Esta versión no modela hospitalización ni costos adicionales de ambulancia. Los umbrales son hipótesis del simulador, sin calibración epidemiológica ni vial para Colombia.

## Evidencia y reproducción

Ejecuta `bash ops/pruebas.sh` en un servidor Docker de pruebas. [test_transito.py](../test_transito.py) verifica tarifas, cierre de vía, semáforo, estacionamiento, descarga de combustible, atención y falta de personal. [verificar_recorrido.py](../ops/verificar_recorrido.py) comprueba en Chrome la presencia y retirada de las colisiones. Para los ensayos usa BESA y una copia privada de la mañana del día 366 anterior a las 05:48.

    python -m ops.ensayo_transito /ruta/copia.json
    python -m ops.ensayo_transito /ruta/copia.json --exercise

El [registro agregado](resultados/transito-366.jsonl) distingue ambas condiciones con el campo controlled. La primera adelanta la hora a las 05:48 y avanza hasta las 15:04. Hubo dos servicios de bus, dos llegadas y dos minutos de espera, sin mototaxis ni incidentes. La segunda empieza a las 12:29, prepara dos adultos junto a una parada, una moto para ofrecer el viaje y un incidente independiente cerca del personal sanitario. Se completaron el servicio de mototaxi y la atención. Este segundo escenario comprueba el funcionamiento de los mecanismos. No permite estimar la frecuencia espontánea de accidentes.

En la partida de producción del día 376 se registraron un bus a las 16:30 y dos mototaxis a las 17:15 y 17:30. El primero de esos mototaxis llegó a las 17:35 tras cinco minutos de espera. La intervención de prueba nunca se aplicó al mundo activo.
