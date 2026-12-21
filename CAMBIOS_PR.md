# Matuya · Segunda entrega del visor y la simulación

**Antes** corresponde a [`dd2c71f` del 20 de diciembre](https://github.com/jairoserrano/matuya-campo-vivo/tree/dd2c71f2754bf28d284aa31e2149ae884d0c57f1). Es la versión que actualizamos en la Mac tras la [primera PR](https://github.com/jairoserrano/matuya-campo-vivo/pull/1). Ya tenía la primera optimización gráfica, las proporciones de calle, la movilidad, el auxilio y los diez cambios posteriores del profesor hasta el reinicio de los grados-día.

**Después** muestra la línea principal del fork con los cambios de esta entrega y las incorporaciones del profesor hasta [`3bf107d`](https://github.com/jairoserrano/matuya-campo-vivo/tree/3bf107dbc8ef5be507b360d19149414cc9c28e34). Para aislar el aporte de esta PR frente a la rama de destino se puede ejecutar `git diff --stat 3bf107d...HEAD`.

[Galería](#comparaciones-visuales) · [Cambios del visor](#qué-cambia-al-recorrer-el-campo) · [Efectos en la simulación](#cambios-del-motor-que-conviene-revisar) · [Integración](#integración-del-trabajo-del-profesor) · [Rendimiento](#rendimiento-y-límites) · [Pruebas](#cómo-revisar-la-entrega)

La decisión más importante para el modelo es separar los cambios de representación de los que afectan una partida. Texturas, cámara, poses y distancia de detalle se calculan en el navegador. Las reservas, la preparación, los accesos y las entregas sí pueden alterar los resultados. Las capturas y las medidas proceden de copias locales. No se incluyen partidas, cuentas ni historiales.

## Comparaciones visuales

Las **32 parejas** permiten ampliar cada imagen al pulsarla. Cada fila usa **el mismo corte de la simulación y la misma cámara** en ambos visores. La prueba pausa el reloj, oculta los controles y verifica la matriz de cámara y la proyección en cada pareja. Las fotos son del visor 3D. El número de plantas dibujadas es una muestra gráfica y no representa kilos de cosecha.

Las escenas diurnas se tomaron el día 1015 a las 13:00, los animales y los talleres a las 07:00 y la plaza nocturna a las 19:00. Las dos vistas de la panadería corresponden al día 1028 a la 01:31. Los tres estados del maíz son parcelas distintas de la misma jornada. En la panadería, ambos visores leen el estado generado por el motor actualizado, por lo que las fotos comparan la representación. La prueba de cobros se hizo por separado.

### El trabajo de la tierra

| Escena | Antes · dd2c71f | Después · fork |
| --- | --- | --- |
| **Preparación con azadón**<br>La tarea indica preparación. Se ve el suelo trabajado y la herramienta en vez de un cultivo adelantado. | ![Preparación con azadón antes](docs/comparacion/caribe/personas-tierra-antes.jpg) | ![Preparación con azadón después](docs/comparacion/caribe/personas-tierra-despues.jpg) |
| **Maíz en germinación · P37**<br>2,5 % de desarrollo. Los brotes todavía son pequeños a esta distancia. | ![Maíz en germinación · P37 antes](docs/comparacion/caribe/campo-maiz-inicio-antes.jpg) | ![Maíz en germinación · P37 después](docs/comparacion/caribe/campo-maiz-inicio-despues.jpg) |
| **Maíz en desarrollo · P42**<br>40,8 %. Cambian el porte, la altura y la separación entre hileras. | ![Maíz en desarrollo · P42 antes](docs/comparacion/caribe/campo-maiz-medio-antes.jpg) | ![Maíz en desarrollo · P42 después](docs/comparacion/caribe/campo-maiz-medio-despues.jpg) |
| **Maíz en maduración · P76**<br>99,2 %. La parcela conserva el mismo contorno y deja ver la densidad de los surcos. | ![Maíz en maduración · P76 antes](docs/comparacion/caribe/campo-maiz-alto-antes.jpg) | ![Maíz en maduración · P76 después](docs/comparacion/caribe/campo-maiz-alto-despues.jpg) |
| **Maíz a pie · P76**<br>Hojas curvadas, mazorcas y espigas. El estado de cada planta representa la fase de la parcela. | ![Maíz a pie · P76 antes](docs/comparacion/caribe/personas-espigas-antes.jpg) | ![Maíz a pie · P76 después](docs/comparacion/caribe/personas-espigas-despues.jpg) |
| **Arroz · P124**<br>Tallos finos y panículas que cambian de color en maduración. | ![Arroz · P124 antes](docs/comparacion/caribe/campo-arroz-pie-antes.jpg) | ![Arroz · P124 después](docs/comparacion/caribe/campo-arroz-pie-despues.jpg) |
| **Plátano · P211**<br>Pseudotallos, hojas anchas, pliegues y racimos. | ![Plátano · P211 antes](docs/comparacion/caribe/campo-platano-pie-antes.jpg) | ![Plátano · P211 después](docs/comparacion/caribe/campo-platano-pie-despues.jpg) |
| **Fríjol · P170**<br>Hojas y altura de mata acordes con un cultivo bajo. | ![Fríjol · P170 antes](docs/comparacion/caribe/campo-frijol-pie-antes.jpg) | ![Fríjol · P170 después](docs/comparacion/caribe/campo-frijol-pie-despues.jpg) |
| **Ñame · P10**<br>Guías verticales, enredaderas y hojas distribuidas a lo largo del tutor. | ![Ñame · P10 antes](docs/comparacion/caribe/campo-name-pie-antes.jpg) | ![Ñame · P10 después](docs/comparacion/caribe/campo-name-pie-despues.jpg) |
| **Suelo y caminos**<br>Humedad, huellas de los surcos y cambios de textura entre el camino y la parcela. | ![Suelo y caminos antes](docs/comparacion/caribe/campo-terreno-antes.jpg) | ![Suelo y caminos después](docs/comparacion/caribe/campo-terreno-despues.jpg) |
| **Borde de la selva**<br>Troncos, ramas, hojas y madera en el suelo. Se conserva el límite del bosque. | ![Borde de la selva antes](docs/comparacion/caribe/personas-selva-antes.jpg) | ![Borde de la selva después](docs/comparacion/caribe/personas-selva-despues.jpg) |

### Animales, casas rurales y producción

| Escena | Antes · dd2c71f | Después · fork |
| --- | --- | --- |
| **Gallinas en el patio**<br>Crestas, picos, plumajes y patas articuladas. La distribución evita el tronco y la vivienda. | ![Gallinas en el patio antes](docs/comparacion/caribe/patio-gallinero-antes.jpg) | ![Gallinas en el patio después](docs/comparacion/caribe/patio-gallinero-despues.jpg) |
| **Vacas de cerca**<br>El cuello, el lomo, las patas y la ubre tienen formas propias. Se distinguen las capas del pelaje. | ![Vacas de cerca antes](docs/comparacion/caribe/patio-vacas-pie-antes.jpg) | ![Vacas de cerca después](docs/comparacion/caribe/patio-vacas-pie-despues.jpg) |
| **Potrero desde arriba**<br>Las dos reses se mantienen dentro del cerco. Se ve el pasto y el espacio para el ordeño. | ![Potrero desde arriba antes](docs/comparacion/caribe/ganado-ganado-antes.jpg) | ![Potrero desde arriba después](docs/comparacion/caribe/ganado-ganado-despues.jpg) |
| **Molino**<br>Entrada despejada, placa, tolva y sacos del lado del mostrador. | ![Molino antes](docs/comparacion/caribe/ganado-molino-antes.jpg) | ![Molino después](docs/comparacion/caribe/ganado-molino-despues.jpg) |
| **Quesera**<br>Los surcos dejan libre el taller y el acceso al puesto de trabajo. | ![Quesera antes](docs/comparacion/caribe/ganado-quesera-antes.jpg) | ![Quesera después](docs/comparacion/caribe/ganado-quesera-despues.jpg) |
| **Trapiche y ganado**<br>El taller comparte el predio con las reses. El equipo y el acceso se ajustan a la fachada. | ![Trapiche y ganado antes](docs/comparacion/caribe/ganado-trapiche-antes.jpg) | ![Trapiche y ganado después](docs/comparacion/caribe/ganado-trapiche-despues.jpg) |

### Personas y vida en el pueblo

| Escena | Antes · dd2c71f | Después · fork |
| --- | --- | --- |
| **Habitantes**<br>Proporciones, cara, vestuario, calzado y apoyos para distintas edades. | ![Habitantes antes](docs/comparacion/caribe/personas-cara-antes.jpg) | ![Habitantes después](docs/comparacion/caribe/personas-cara-despues.jpg) |
| **Moto y conductor**<br>Postura, casco, manillar y ruedas. La posición del viaje procede del mismo estado del motor. | ![Moto y conductor antes](docs/comparacion/caribe/personas-moto-pie-antes.jpg) | ![Moto y conductor después](docs/comparacion/caribe/personas-moto-pie-despues.jpg) |
| **Calle a pie**<br>Fachadas, rejas, aleros, piso, cielo y vegetación al fondo. | ![Calle a pie antes](docs/comparacion/caribe/pueblo-calle-antes.jpg) | ![Calle a pie después](docs/comparacion/caribe/pueblo-calle-despues.jpg) |
| **Cancha**<br>La demarcación y el terreno siguen la superficie de juego. El desgaste de los caminos no atraviesa la cancha. | ![Cancha antes](docs/comparacion/caribe/pueblo-cancha-antes.jpg) | ![Cancha después](docs/comparacion/caribe/pueblo-cancha-despues.jpg) |
| **Mercado y aseo**<br>Puestos, rótulos, balanza y papelera. El producto disponible depende del inventario. | ![Mercado y aseo antes](docs/comparacion/caribe/pueblo-mesa-antes.jpg) | ![Mercado y aseo después](docs/comparacion/caribe/pueblo-mesa-despues.jpg) |
| **Panadería de madrugada**<br>El horno tiene un lugar propio y el puesto separa al panadero de los compradores. | ![Panadería de madrugada antes](docs/comparacion/caribe/pan-horno-antes.jpg) | ![Panadería de madrugada después](docs/comparacion/caribe/pan-horno-despues.jpg) |
| **Entrega de pan**<br>La fila, el mostrador y los gestos de entrega sustituyen el grupo de conversación. | ![Entrega de pan antes](docs/comparacion/caribe/pan-pan-antes.jpg) | ![Entrega de pan después](docs/comparacion/caribe/pan-pan-despues.jpg) |
| **Fuente de día**<br>Piedra, borde de mosaico, chorros y ondulaciones del agua. | ![Fuente de día antes](docs/comparacion/caribe/pueblo-fuente-antes.jpg) | ![Fuente de día después](docs/comparacion/caribe/pueblo-fuente-despues.jpg) |
| **Flores a ras del jardín**<br>Cayenas rojas y coral, flores pequeñas de cinco pétalos y hojas arqueadas al mirar en cuclillas. | ![Flores a ras del jardín antes](docs/comparacion/caribe/pueblo-flores-antes.jpg) | ![Flores a ras del jardín después](docs/comparacion/caribe/pueblo-flores-despues.jpg) |
| **Bancos y jardines**<br>Las ocho jardineras ocupan los espacios de los macizos anteriores y dejan paso a los bancos. | ![Bancos y jardines antes](docs/comparacion/caribe/pueblo-jardin-antes.jpg) | ![Bancos y jardines después](docs/comparacion/caribe/pueblo-jardin-despues.jpg) |
| **Jardineras y fuente**<br>El borde de piedra de 22 cm repite la cenefa de la fuente. Los tallos parten del lecho de tierra. | ![Jardineras y fuente antes](docs/comparacion/caribe/pueblo-jardineras-antes.jpg) | ![Jardineras y fuente después](docs/comparacion/caribe/pueblo-jardineras-despues.jpg) |
| **Jardineras al anochecer**<br>El mismo ángulo hacia la fuente con luz de los faroles. El mosaico conserva su tono bajo la luz cálida. | ![Jardineras al anochecer antes](docs/comparacion/caribe/noche-jardineras-antes.jpg) | ![Jardineras al anochecer después](docs/comparacion/caribe/noche-jardineras-despues.jpg) |
| **Fuente al anochecer**<br>Se distinguen el agua y las luces de la plaza. | ![Fuente al anochecer antes](docs/comparacion/caribe/noche-fuente-antes.jpg) | ![Fuente al anochecer después](docs/comparacion/caribe/noche-fuente-despues.jpg) |
| **Plaza al anochecer**<br>Luz cálida en los puestos y el pavimento. | ![Plaza al anochecer antes](docs/comparacion/caribe/noche-plaza-antes.jpg) | ![Plaza al anochecer después](docs/comparacion/caribe/noche-plaza-despues.jpg) |
| **Vista general**<br>Cobertura vegetal, cultivos, asentamiento y textura del terreno a distancia. | ![Vista general antes](docs/comparacion/caribe/pueblo-vereda-antes.jpg) | ![Vista general después](docs/comparacion/caribe/pueblo-vereda-despues.jpg) |

## Qué cambia al recorrer el campo

| Área | Comportamiento anterior | Cambio en esta entrega |
| --- | --- | --- |
| Visor y cámara | La renovación del mapa podía perder el punto de observación. Había saltos de detalle al acercarse. | Se reparte la carga inicial en etapas y se preparan los materiales de calle antes de entrar a pie. Se recuperan la cámara y la parcela al actualizar desde el aviso. Se priorizan los elementos visibles, se reutilizan mallas y se ajusta el detalle a la distancia y al coste de dibujar. |
| A pie | Una sola altura de observación. | **C** alterna entre agacharse y levantarse. **Mayús** acelera también agachado. Las velocidades del visitante son 1,18 y 2,12 m/s agachado, 2,4 y 5,6 m/s de pie. Los vecinos conservan su propio ritmo. |
| Habitantes | Las uniones, manos y ropa se veían rígidas de cerca. Varias acciones compartían la pose de conversación. | Cambian la silueta, las facciones, la ropa, el calzado, las manos y la sujeción de herramientas. Hay gestos distintos para oficios, intercambios, cuidados, descanso, labores y juego. |
| Parcelas | Se podía trabajar inmóvil en un punto. El crecimiento y el estado del suelo eran difíciles de leer. | Recorridos entre hileras durante las labores que requieren desplazamiento, pausas para trabajar y separación de otros actores. La especie, la fase, el agua, la sequedad y las plagas influyen en el dibujo. Una parcela en preparación o sin semilla no muestra una planta crecida. |
| Animales y paisaje | Vegetación de formas repetidas y diferencias de detalle muy visibles. | Árboles con ramas y follaje, cobertura de fondo, materiales de suelo, patios y potreros con animales vinculados a los datos del hogar. Las mallas se comparten por especie, etapa y distancia. |
| Casas y calles | Algunas cubiertas, paredes y adornos se superponían al mover la cámara. | Ajustes de hastiales, encuentros de cubierta, fachadas, mostradores, texturas, accesos, cotas y apoyos en escalones. Se conserva la iluminación cálida nocturna. |
| Movilidad | Las ruedas, los pasajeros y los objetos aparcados podían verse desalineados. | Bicicletas, motos y mototaxis con apoyos y articulaciones revisados. Se ajustan el estacionamiento, el acceso a los edificios y el transporte asistido. |
| Mercado | Comprar y hornear podían parecer una conversación lejos del puesto. | Horno, panes, utensilios, mostrador, posiciones de trabajo y de espera. Quien atiende y quien compra se orientan a la entrega. Se distinguen preparación, espera y recepción. |
| Aseo | Aparecían residuos sin explicación y era difícil distinguir la recogida. | En **Vida → Aseo del pueblo → Origen de los residuos** se muestra su procedencia agregada. Hay papeleras, residuos sueltos, bolsas, barrido y retirada. La cantidad dibujada se limita a 32 piezas por lugar. |
| Plaza y cancha | Flores hechas con poliedros, agua uniforme y pausas al hacer dominadas. | Fuente de piedra con chorros parabólicos, gotas, espuma y superficie animada. Las jardineras tienen un contorno físico y comparten la cenefa de la fuente. Las flores cambian de detalle según el tamaño en pantalla. En las dominadas el balón cambia de pie al avanzar y se conserva el ritmo al detenerse. La cancha y el terreno comparten las alturas de apoyo. |
| Navegación | Cada página disponía sus enlaces y acciones de forma diferente. | Cabecera común, accesos por contexto, cuenta, Parámetros, Administración según el rol, **Más** y **Acciones** en ventanas estrechas. Se conservan los controles del laboratorio, las descargas, la repetición y el acceso por teclado. |

## Cambios del motor que conviene revisar

| Caso | Regla aplicada | Posible efecto |
| --- | --- | --- |
| Cambio de cultivo | Se identifica la reserva por cultivo y versión de siembra. Cada entrega parcial suma al inventario. Si se cambia de especie, la reserva aprovechable queda en la parcela para esa especie. Una reserva antigua sin origen conocido se separa. | Impide convertir una reserva en semilla de otro cultivo o perder lo ya recibido. Puede variar la fecha de siembra, el gasto y la cosecha. |
| Preparación y siembra | Se valida que la tarea corresponda a la siembra vigente. Con `metasTesis` la compra en tienda sigue dependiendo de la decisión de BESA. Se comparte la contabilidad de entregas entre esa decisión y la búsqueda diaria. | Una orden antigua deja de completar un cultivo diferente. El editor tampoco crea una cosecha para financiar la siembra. |
| Terreno y circulación | Se revisan drenaje, cierres viales, fachadas reservadas, pasos de trabajo, estacionamientos y cruces con lotes de selva. | Cambian los lugares disponibles y los recorridos posibles. Conviene comparar llegadas y tiempos cuando un acceso está ocupado. |
| Panadería | Se lleva harina al horno, se registran tandas y se atiende por orden de llegada. La entrega exige la presencia de ambas partes en el puesto durante tres minutos simulados. | La compra puede tardar o no completarse si alguien se retira. Conviene revisar existencias, dinero, hora y destinatario de cada recibo. |
| Residuos | Se registran por separado el aporte por afluencia y el componente aleatorio preexistente. Se conservan las extracciones aleatorias y las reglas de limpieza. | Añade información de diagnóstico. Un residuo no demuestra que una persona concreta lo haya tirado. |

El modelo de aseo evalúa cinco lugares cada quince minutos entre las 06:00 y las 19:45. Además de la afluencia, hay una probabilidad por evaluación del 50 % en el mercado y del 20 % en los demás lugares. Por eso puede aparecer basura incluso en un sitio vacío. En la reconstrucción del día 1032 entre las 05:30 y las 15:40 hubo 202 unidades nuevas, 142 por afluencia y 60 por azar. Se retiraron 140. En una segunda prueba controlada de 610 minutos, 169 estados coincidieron al excluir los nuevos datos de diagnóstico.

## Integración del trabajo del profesor

| Procedencia | Contenido |
| --- | --- |
| Base del 20 de diciembre | La primera PR y las incorporaciones hasta `dd2c71f` ya forman parte de las dos columnas. Entre ellas están la selva, el trabajo en los predios, los potreros, el clima regional, la preparación y el seguimiento térmico de los cultivos. |
| Cambios posteriores del profesor | Baldíos y adjudicación, reserva comunal, consulta del historial, corrección de despensas, parámetros, emociones, productividad, índices, recursos, metas de BESA, perturbaciones, capacitación, población, clima, biomasa y yuca. La revisión `3bf107d` añade abasto, consignación, pedidos pagados, rótulos de objetos y acceso a las fábricas. Se mantienen las opciones del laboratorio. |
| Adaptaciones del fork | Se conserva el panel de Parámetros en la cuenta y se añade a Investigación para que también esté disponible en la partida local sin inicio de sesión. Las decisiones BESA usan la reserva de la siembra vigente. El editor reconoce la yuca cuando se habilita y el visor representa su tallo y sus hojas palmeadas. Desde lejos usa la celda de textura del ñame. La cantidad de producto en cada taller se representa por niveles dentro de la fachada y el rótulo permite consultar la cifra. Explorar sigue una fábrica que cambia de sitio y elimina su destino cuando deja de estar disponible. |

El [inventario de acciones](docs/GESTOS.md) incluye los encargos de abasto y las metas opcionales. Al pedir insumos, el habitante señala su lista. Al recoger un encargo, presenta un vale. La carretilla cargada aparece en la vuelta. Solo el motor registra los pagos y las entregas.

Los supuestos del profesor se pueden consultar en [La tesis dentro de Matuya](campo/TESIS.md), [Abastecimiento](campo/SIN_MAGIA.md) y [Lector del historial](docs/LECTOR.md).

## Rendimiento y límites

Las pruebas se ejecutaron en un Mac M5 Pro de 24 GB con Chromium y una pantalla de prueba de 60 Hz. Las cifras de CPU y memoria de la cabecera corresponden al equipo que aloja la simulación. Para medir la fluidez se cronometró el navegador. Las jornadas, la cámara, el dispositivo y la carga de otras pestañas pueden cambiar los resultados.

### Recorrer el pueblo

Se compararon la base ya actualizada del 20 de diciembre y esta entrega con el mismo corte del día 1015 a las 07:00, 309 campesinos y 139 familiares. Cada ruta tuvo tres rondas de 120 intervalos por versión, tras 900 ms de preparación. El búfer fue de 1920 × 1257 píxeles. En las vistas a pie se fijó la altura en 1,84 m para que ambos visores trazaran la misma trayectoria.

Cada celda sigue el orden **antes → después**. Se tomó la mediana de las tres rondas. CPU p95 mide el tiempo de preparación y envío por debajo del cual terminó el 95 % de los cuadros. GPU p50 mide el tiempo mediano de dibujo en la tarjeta gráfica. Ambos trabajos se pueden solapar. Las llamadas son órdenes de dibujo por cuadro.

| Lugar | CPU p95, ms | GPU p50, ms | Llamadas | Triángulos | FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vista general | 6,5 → 2,3 | 2,96 → 3,7 | 4.491 → 65 | 330.486 → 332.750 | 60 → 60,01 |
| Camino | 6,3 → 2,9 | 2,96 → 4,41 | 3.855 → 82 | 509.260 → 561.406 | 60 → 59,99 |
| Mercado | 3,8 → 2,9 | 4,45 → 2,83 | 1.091 → 101 | 384.116 → 378.987 | 60,01 → 60 |
| Plaza | 4 → 2,8 | 3,12 → 3,3 | 1.247 → 108 | 394.882 → 388.099 | 60 → 60,01 |

Las dos versiones mantuvieron unos 60 FPS. El mayor intervalo fue de 16,8 ms en las 1.440 muestras por versión. El tiempo de CPU bajó en las cuatro rutas. El tiempo de GPU subió en la vista general, la plaza y el camino y bajó en el mercado. Esta prueba mide la escena ya cargada y excluye la red.

Para aislar las jardineras se repitió la ruta junto a las flores con y sin el cambio, desde `e8b1b42`, con la cámara a 1,41 m sobre la cota cero y el mismo estado del paso 1.499.616. Los pétalos y las hojas se agrupan por zona visible. El borde usa el material y la orden de dibujo de la fuente. El conjunto pasó de 154 a 156 llamadas por cuadro y de 3,13 a 3,57 ms de GPU. Las dos versiones mantuvieron unos 60 FPS. Las jardineras ocupan los ocho macizos originales, con un borde sólido de 22 cm que el visor tiene en cuenta al caminar y al trazar los pasos.

### Apertura, recargas y primera entrada a pie

El visor construía de una vez el terreno, las casas y los habitantes. El primer dibujo tenía que preparar 41 programas de WebGL. Al bajar a la calle se sumaban otros 15. Además, al recuperar el panel de sociedad se repetía la actualización de los habitantes.

Ahora el navegador puede atender la interfaz entre etapas. Cuando dispone de `KHR_parallel_shader_compile`, prepara en paralelo las luces, sombras y variantes de materiales antes de dibujar. Si la extensión falta o falla, el visor conserva la carga convencional. Al recuperar el panel se procesa una vez el estado y el sondeo de datos empieza después del primer dibujo.

Se alternaron las revisiones en cinco rondas de Chromium por versión con el mismo corte del paso 1.499.616, sin sondeo de red, ventana de 1440 × 900 y densidad 2. La altura del mapa varía dos píxeles por la cabecera. Cada cifra es una mediana. La pausa mide el mayor intervalo entre cuadros de animación durante cada fase. El tiempo hasta terminar el primer dibujo incluye la preparación desde que se recibe el estado.

| Revisión | Hasta el primer dibujo | Pausa de apertura | Pausa al entrar a pie | Programas añadidos al entrar a pie |
| --- | ---: | ---: | ---: | ---: |
| Base tras la primera PR y cambios del profesor · `dd2c71f` | 270 ms | 266,7 ms | 16,8 ms | 5 |
| Segunda entrega antes de corregir los tirones · `373f81b` | 430,4 ms | 433,3 ms | 83,3 ms | 15 |
| Segunda entrega con las jardineras · `fa4044c` | 445,5 ms | 33,3 ms | 16,8 ms | 0 |

La primera imagen tarda 15,1 ms más que en `373f81b`, pero la pausa de apertura se redujo un 92 %. La primera llamada de dibujo pasó de 193,4 a 10,6 ms. Al recorrer 14 momentos del pueblo en vista general y a pie se mantuvieron los 62 programas ya preparados. En tres rondas de WebKit la mediana de la pausa fue de 74 ms al abrir y 52 ms al entrar a pie.

En Brave con la partida activa, la caminata recibió 25 actualizaciones y la plaza otras 10. El intervalo máximo durante esos dos tramos fue de 16,8 ms. Las mediciones dependen de la carga del equipo y de la frecuencia que conceda el navegador.

Cuando cambia el trazado del pueblo, seguir mostrando estados nuevos sobre edificios viejos daría posiciones erróneas. Se avisa antes de recargar, se conserva el último mapa compatible y se detienen sus consultas y ediciones. La simulación sigue en el servidor. Si se aplaza, **Actualizar mapa** recupera la posición, la orientación, la postura a pie y la parcela seleccionada. Una versión nueva del servidor sin cambios de trazado permite seguir recibiendo estados compatibles.

### Otras comprobaciones

Las siguientes cifras provienen de ensayos independientes durante el desarrollo y usan como referencia la versión inmediatamente anterior a cada ajuste.

- En el recorrido de distancia, con el mismo encuadre, el cuerpo articulado más lejano observado pasó de 20,3 a 28,0 m en la cancha y de 12,2 a 30,3 m en el mercado. La muestra se mantuvo en torno a 60 cuadros/s. Son máximos observados, no distancias garantizadas.
- La prueba de la fuente registró 540 cuadros frontales sin intervalos superiores a 25 ms. En vista general, la mediana de tiempo de GPU pasó de 3,57 a 3,82 ms al introducir el agua y la piedra. El reflejo del cielo es aproximado.
- La prueba de panadería siguió 14 entregas sin duplicados y 7.333 cuadros, con un intervalo p95 de 17,5 ms. El p95 es el tiempo que no superó el 95 % de los cuadros.

## Cómo revisar la entrega

1. Guardar una copia del mundo y del historial antes de probar cambios de motor. Usar una instancia local y una copia independiente para cada versión. Una respuesta de `/live` sirve para comparar el dibujo, pero no sustituye un respaldo de la simulación.
2. Ejecutar las pruebas en el entorno del proyecto. Para el recorrido, usar el mismo corte autorizado y la misma resolución en ambas versiones.

```sh
python -m unittest discover
node --test tests/visor/*.test.mjs
python tests/visor/acciones.py --detalle
python tests/visor/cabecera.py --roles admin lector --anchos 320 390 800 1024 1440 1920
python tests/visor/actualizacion.py
python tests/visor/actualizacion.py --webkit
python tests/visor/arranque.py corte.gz --base dd2c71f --base 373f81b --rondas 5 --salida arranque.json
python tests/visor/recorrido.py corte.gz --base e8b1b42 --rondas 3 --cuadros 120 --calentar 900 --altura 1.41 --rutas jardines plaza --salida jardines.json
python tests/visor/recorrido.py manana.gz --base dd2c71f --rondas 3 --cuadros 120 --calentar 900 --altura 1.84 --rutas mercado plaza global camino --salida recorrido.json
```

3. Revisar A pie con **C** y **Mayús**, las alturas en la cancha, las dominadas, los gestos de trabajo y las plantas en varias fases. Comprobar la plaza de día y de noche.
4. En una partida de prueba, interrumpir una reserva parcial y volver al cultivo anterior. Revisar el saldo por especie. En la panadería, retirar a una de las partes antes de terminar y comprobar que no quede un cobro sin entrega.
5. Abrir Parámetros, el laboratorio, las descargas y las repeticiones con usuario lector y administrador. Verificar que cada rol conserve sus permisos y que los controles sean accesibles también con teclado y en móvil.

### Regenerar las fotografías

`tests/visor/comparacion.py` carga el visor de `dd2c71f` desde Git y el código local desde el directorio de trabajo. Se necesita el historial de Git y un corte autorizado en formato `/live` comprimido en gzip por cada momento. El programa comprueba ambas matrices de cámara y el tamaño de imagen. El argumento opcional `--profesor` permite inspeccionar también la revisión posterior `3bf107d`. Esa tercera columna queda fuera de esta galería.

```sh
python tests/visor/comparacion.py manana.gz --salida fotos --escenas gallinero vacas-pie ganado molino quesera trapiche
python tests/visor/comparacion.py tarde.gz --salida fotos --escenas tierra maiz-inicio maiz-medio maiz-alto espigas arroz-pie platano-pie frijol-pie name-pie terreno selva
python tests/visor/comparacion.py tarde.gz --salida fotos --escenas cara moto-pie calle cancha mesa fuente flores jardin jardineras vereda
python tests/visor/comparacion.py noche.gz --salida fotos-noche --escenas fuente jardineras plaza
python tests/visor/comparacion.py pan.gz --salida fotos --escenas horno pan
```

## Detalles técnicos

[Habitantes](docs/HABITANTES_DIGITALES.md) · [Gestos](docs/GESTOS.md) · [Agricultura](docs/AGRICULTURA_CARIBE.md) · [Arquitectura](docs/ARQUITECTURA_CARIBE.md) · [Vehículos](docs/VEHICULOS_CARIBE.md) · [Recursos y licencias](THIRD_PARTY.md)
