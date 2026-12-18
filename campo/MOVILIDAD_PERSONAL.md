# Entrega 18 · Bicicletas, motos y transporte escolar

![Vista de los modelos generados por el visor 3D](Movilidad18.png)

Esta lámina muestra los modelos en una escena de prueba. El [mapa de producción](https://wps.jairoserrano.dev/campo.html) los muestra cuando hay viajes. En **Sociedad → Mercado → Movilidad** se puede centrar la cámara en el colectivo o en una persona que está montando bicicleta o moto. El botón centra la vista en ese instante. Acércate a los agentes para ver el vehículo. El apartado se oculta si no hay viajes activos.

En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work) consulta **Movilidad y transporte escolar**. Los identificadores enlazan con la ficha de vida. **Mis desplazamientos** filtra viajes, propiedad y operaciones de la persona. Las cifras de distancia corresponden a unidades del mapa. La tabla de trayectos conserva los últimos 30 despachos y el registro económico, 120 movimientos. Para observar periodos más largos usa los cortes históricos. No sumes las ventanas solapadas de varias escenas.

## Responsabilidades

- [movilidad.py](movilidad.py) coordina la oferta, el cupo, la propiedad y los pagos. El inventario se persiste en lab.socialBook.mobility y el colectivo activo en bus. La opción de laboratorio **Movilidad personal y escolar** es independiente de los [camiones de carga](RUTAS_Y_CONFIANZA.md). La desactivación conserva el patrimonio y permite terminar el viaje en curso.
- [Live.java](Live.java) procesa ofertas en cada agente BESA. React decide la compra, la disponibilidad para conducir, el uso de vehículo propio y la aceptación de pasajes de adultos. Domestic evalúa el cupo escolar. [humans.py](humans.py) entrega las percepciones y recupera las respuestas.
- [Paths.java](Paths.java) conserva las reservas peatonales para cada paso de un trayecto individual. Los pasajeros viajan juntos y salen temporalmente de la malla de peatones. [El visor](../web/movilidad.js) representa el vehículo en 3D. Las colisiones del observador se actualizan con el colectivo. Los vehículos particulares usan la colisión de su ocupante.
- [dynamics.py](dynamics.py) incorpora el valor residual al patrimonio y transfiere la propiedad al heredero. Si ya tenía vehículo se vende la unidad heredada al proveedor a su valor residual.

## Decisiones y costos privados

A las 05:50 participan adultos presentes. Se permite una compra por hogar sin vehículo y un máximo de seis compras diarias, dando prioridad a mayor distancia residencial al centro y luego al identificador. Con estrés inferior a 80 y distancia de al menos 8 se considera una bicicleta por 18 UM si hay al menos 32 UM. Con distancia de al menos 18, destreza de 0,45 o más y 90 UM disponibles se prefiere moto por 72 UM. Es una obligación de caja personal y se registra como pago al proveedor externo. El límite por hogar se aplica al comprar. Las mudanzas y herencias pueden cambiar la composición posterior.

Con caminos habilitados, una bicicleta permite hasta dos pasos por minuto desde 1,5 unidades de distancia al destino y con energía superior a 25. La moto permite hasta tres pasos desde 3 unidades y con al menos 0,05 de combustible. Se camina cuando no se cumplen las condiciones, hay una tarea de cuidado o el estado mecánico es menor que 25. La bicicleta consume 0,025 de energía adicional por unidad. El cálculo de distancia limita cada paso a la diagonal de una celda para excluir grandes correcciones de posición.

El estado disminuye 0,012 puntos por unidad de recorrido. El valor residual es precio por estado dividido entre 100. La moto incluye cuatro unidades de combustible y consume 0,02 por unidad de mapa. A las 05:50 se llena el depósito si queda menos de una unidad y hay al menos 10 UM, a 0,50 UM por unidad. En ese mismo corte el titular del contrato de Mecánica puede atender hasta tres vehículos por debajo de 70 puntos, en orden de mayor daño. Cada reparación aumenta hasta 35 puntos por 2 UM, con 1,50 para el mecánico y 0,50 para repuestos externos. Es un servicio contable de capacidad limitada, sin desplazamiento al taller ni turno físico de reparación. El modelo tampoco sigue el estacionamiento individual.

## Ruta escolar y plazas para adultos

De lunes a viernes se ofrecen 12 plazas desde el sector occidental (−22, 6,5) hasta el colegio (17, 6,5). A las 06:30 se consideran los escolares con salida programada y vivienda dentro de siete unidades del origen. Los hogares se recorren en orden de registro. Se viaja entre las 06:31 y las 06:59. A las 12:00 se consulta el regreso a quienes viajaron de ida y tienen asistencia escolar. El regreso ocurre de 12:01 a 12:29. Cada trayecto se adjudica por separado. Mientras el colectivo circula, sus ocupantes comparten posición. El acercamiento a la parada se abstrae dentro del radio de captación. Se conserva la política previa de asistencia entre las 07:00 y las 12:00. La asistencia asignada no prueba una llegada física. Si no hay servicio continúa el desplazamiento ordinario.

Se buscan adultos presentes a siete unidades o menos de la salida, sin otra asignación, cuidado activo ni salida programada. Pueden conducir quienes carecen de contrato o tienen el de Transporte, con energía de al menos 28 y estrés inferior a 80. Si hay tarea doméstica se requiere un sentido del deber de al menos 0,35 para aplazarla. Se prefiere el contrato de Transporte, luego la distancia y el identificador. El compromiso de viaje ocupa a conductor y pasajeros durante todo el trayecto. Una obligación de cuidado surgida después del embarque puede quedar sin cubrir.

Los escolares tienen prioridad. Las plazas restantes se ofrecen a adultos próximos que van hacia su sector residencial, tienen energía menor de 85, no tienen tarea doméstica ni de cuidado y conservan al menos 8 UM después de pagar. El servicio exige demanda escolar, conductor y gobierno activo con al menos 0,84 UM en caja. No existe una línea independiente de adultos. Las tarifas son hipótesis experimentales.

| Concepto por trayecto | UM |
| --- | ---: |
| Remuneración del conductor | 0,60 |
| Combustible externo | 0,24 |
| Pasaje individual de adulto | 0,12 |
| Aporte por escolar | 0,04 |

El integrante con más efectivo del hogar paga el aporte escolar si puede conservar 8 UM. En otro caso queda exento. El aporte municipal neto es 0,84 menos lo recaudado. Si la recaudación supera el costo, el excedente queda en el presupuesto. Los pagos se liquidan al adjudicar y el estado guardado conserva la ruta. Las compras, los pagos al proveedor, el combustible y los repuestos quedan diferenciados de las transferencias internas.

## Validación

Ejecuta `bash ops/pruebas.sh` en un entorno Docker de prueba. [test_movilidad.py](../test_movilidad.py) cubre cupos, falta de presupuesto y conductor, pago adulto, repetición del despacho, combustible, mantenimiento y sucesión. [test_humans.py](../test_humans.py) comprueba el horario de clase, las coordenadas del colectivo y la salida del colegio. [verificar_recorrido.py](../ops/verificar_recorrido.py) comprueba en Chrome que el colectivo ocupa y libera el espacio.

Para reproducir el [ensayo del día 333](resultados/movilidad-333.jsonl) usa `python -m ops.ensayo_movilidad /ruta/escena.json` con una copia privada de medianoche y BESA. Se adelanta el reloj a las 05:48 y se simula minuto a minuto hasta las 12:35. El ensayo verifica conductor, ocupantes, cupos y cierre del costo por trayecto. La salida solo contiene agregados. Las reglas son parámetros de simulación sin calibración empírica para una localidad colombiana.

En la copia del día 333 con semilla 381 se compraron tres bicicletas y tres motos. La flota acumuló 504,3564 unidades de recorrido. Cinco escolares hicieron ambos trayectos. Los hogares aportaron 0,32 UM y el municipio 1,36 UM. Se pagaron 1,20 UM a conductores y 0,48 UM a combustible. No hubo pasajeros adultos de pago en esos dos trayectos. El cobro adulto se comprobó en la prueba unitaria. Esta muestra de una mañana no permite estimar el uso habitual del servicio.
