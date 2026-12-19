# Matuya · El mismo pueblo en dos versiones

**Comparación del 18 de diciembre de 2026** · [Original de Jairo Serrano, `e14f224`](https://github.com/jairoserrano/matuya-campo-vivo/tree/e14f22446fdb1c821894507cfb80b885f69cf1fe) · [Fork de IsaacDev2024, `a6f34e1`](https://github.com/IsaacDev2024/matuya-campo-vivo/tree/a6f34e197fec06a1deb9ee52e4e8a5cdefedf8d4) · [Diferencias de código](https://github.com/IsaacDev2024/matuya-campo-vivo/compare/e14f22446fdb1c821894507cfb80b885f69cf1fe...a6f34e197fec06a1deb9ee52e4e8a5cdefedf8d4)

El fork mejora la fluidez del campo, las proporciones de la calle y la forma de representar los recorridos. En la plaza, por ejemplo, el navegador pasó de enviar **5.358 a 35 órdenes de dibujo por cuadro**. La diferencia más importante para la investigación está en [tres cambios del motor](#9-cambios-del-motor) que pueden modificar la energía, el tiempo de rescate y la contratación.

| Original · Día 583, 13:56 | Fork · Día 583, 13:56 |
| --- | --- |
| ![Barrio original con el ciclista junto a la puerta azul y los vecinos en la esquina](docs/comparacion/barrio-original.jpg) | ![Mismo barrio con el ciclista, los peatones y la ambulancia a la nueva escala](docs/comparacion/barrio-fork.jpg) |

Fíjate en el ciclista junto a la puerta azul y en cuánto espacio queda a su alrededor. Las viviendas conservan su ubicación. En las **16 parejas de capturas** se cargó el mismo estado local en pausa en los dos visores. Desde arriba coinciden posición, orientación y zoom. A pie se conserva el punto del mapa y se mira al mismo lugar, pero la altura de los ojos cambia el encuadre.

[Rendimiento](#1-rendimiento-gráfico) · [Movimiento](#4-recorridos-y-obstáculos) · [Galería](#galería-de-escenas) · [Autoría](#10-aportes-del-proyecto-original) · [Pruebas](#pruebas-y-reproducción)

## 1. Rendimiento gráfico

Se midió el mismo corte del día 604 a las 16:29, con **300 campesinos y 164 hogares**. Cada valor es la mediana de al menos 40 cuadros en una Mac con Chromium y Metal, a 1.800 × 1.332 píxeles. En A pie cada versión utilizó su propia cámara.

| Vista | Órdenes por cuadro en el original | Órdenes por cuadro en el fork | Reducción |
| --- | ---: | ---: | ---: |
| General | 607 | 33 | **94,6 %** |
| Pueblo | 1.281 | 36 | **97,2 %** |
| Cultivos | 669 | 24 | **96,4 %** |
| Plaza | 5.358 | 35 | **99,3 %** |
| A pie | 2.387 | 52 | **97,8 %** |

El visor agrupa parcelas, edificios y personajes antes de enviarlos a la GPU. Reutiliza geometrías y materiales, ajusta el detalle según el tamaño en pantalla y reserva hasta 32 figuras totalmente articuladas para las personas cercanas y la persona seguida. Si la carga se mantiene alta, ajusta la resolución 3D sin reducir la de los textos. En pausa permite mover la cámara. Al ocultar la pestaña suspende el dibujo y las consultas.

**¿Se traduce en más cuadros por segundo?** Con el cargador conectado, ambas versiones rondaron los 60 FPS. La mejora más clara se vio en los cuadros lentos de los cultivos. En la plaza, pese a la reducción de órdenes, la diferencia de tiempo fue pequeña.

<details>
<summary>Ver tiempos entre cuadros, costo de las actualizaciones y tráfico del servidor</summary>

El percentil 99 (P99) indica el tiempo dentro del cual llegó el 99 % de los cuadros medidos en el navegador. Cada celda muestra **original → fork** en milisegundos. Un valor menor indica un intervalo más corto.

| Vista | Con cargador, unos 60 FPS | Con batería baja, unos 30 FPS |
| --- | ---: | ---: |
| General | 22,6 → 18,1 | 39,7 → 40,7 |
| Pueblo | 22,6 → 20,0 | 38,9 → 34,5 |
| Cultivos | 25,4 → 17,6 | 42,4 → 38,0 |
| Plaza | 23,0 → 22,8 | 42,9 → 34,4 |
| A pie | 22,0 → 18,1 | 39,4 → 34,9 |

Para esta [prueba de fluidez](tests/visor/fluidez.py) se usó otra partida con 300 campesinos, 120 hogares y semilla 678. Se alternó el orden de los visores y se reprodujeron los mismos 16 paquetes por vista, uno cada 500 ms, entre los pasos 440 y 504. Se excluyeron el arranque y la red pública. Las dos corridas son breves. Por sí solas no permiten atribuir los tirones a la batería, a la RAM o al servidor.

**Costo en el navegador.** Reconstruir los trayectos requiere trabajo adicional al recibir datos. Con cargador, el P95 del tiempo para aplicar un paquete estuvo entre 5,1 y 6,8 ms en el original y entre 6,9 y 10,6 ms en el fork, según la vista. Con solo 16 entregas, ese percentil es el máximo observado en cada vista.

**Costo en el servidor.** El campo reutiliza la respuesta inicial, evita solicitudes duplicadas y omite datos de laboratorio y vínculos que no muestra. Mantiene la frecuencia de consulta y la respuesta completa para otros clientes. En un ensayo anterior de 80 pares de lecturas de `/live`, la mediana del tamaño comprimido bajó de 511.614 a 260.748 bytes, cerca del **49 %**. La mediana de CPU de Python para atender una lectura pasó de 41,7 a 20,4 ms. El ahorro corresponde a esa consulta. En otro ensayo de 361 pares, registrar los cambios de vehículo añadió un 0,106 % al total de bytes comprimidos.

</details>

## 2. Proporciones y física de la calle

El [diseño original](docs/03_especificacion_auxilio.md) agrandaba a los habitantes para verlos desde el mapa. En una calle de 0,75 unidades, dos visitantes de 0,43 de diámetro necesitaban 0,86 unidades incluso sin dejar espacio entre ellos. En el fork la calle mide 1 unidad y cada visitante ocupa 0,20.

| Original · A pie | Fork · Día 583, 13:56 |
| --- | --- |
| ![Peatón en la vía estrecha entre dos fachadas](docs/comparacion/calle-original.jpg) | ![La nueva altura de los ojos y el espacio libre junto al peatón](docs/comparacion/calle-fork.jpg) |

| Magnitud | Referencia del fork |
| --- | ---: |
| Estatura adulta de referencia | 1,71 m |
| Altura de los ojos del visitante | 1,60 m |
| Diámetro reservado al visitante | 64 cm |
| Calle residencial | 3,20 m |
| Vía principal | 5,25 m |
| Sendero peatonal | 1,35 m |
| Marcha y carrera del visitante en el corte `a6f34e1` | 1,4 y 3,8 m/s |
| Elevación del salto sobre el suelo | 39 cm |

**Ajuste posterior al corte.** En A pie, el visitante ahora camina a 2,4 m/s y corre a 5,6 m/s con Mayús. [La prueba en la misma calle](ESCALA_VISOR.md#velocidad-del-visitante-en-a-pie) muestra cuánto cambia el recorrido. Los habitantes conservan su ritmo.

Los [3,20 metros por unidad de escena](web/medidas.js) son un supuesto visual del fork. Se conserva la referencia regional de 111 metros por unidad para la percepción en auxilio. Las distancias y velocidades de investigación deben calcularse con el historial del motor. Desde lejos cuesta más distinguir a cada persona, por lo que conviene usar **Seguir a…** para observarla.

## 3. Personajes y animaciones

- Las rodillas, tobillos, brazos y torso acompañan la marcha y la carrera. Los pies se apoyan en el camino o el andén. Se añadieron el parpadeo y movimientos suaves de respiración.
- En bicicleta, los pies siguen los pedales y las manos se apoyan en el manillar. En moto, conductor y pasajero adoptan posturas distintas.
- Las manos acompañan la lectura, el trabajo agrícola, el transporte de cajas, el barrido, la atención sanitaria, el juego con balón y el servicio de comida y café.

Los objetos de mano ilustran las actividades registradas. Una taza, un botiquín o una pelota en pantalla no generan ventas, tratamientos ni goles adicionales.

## 4. Recorridos y obstáculos

Los **ocho pasos** del original indican cuántas posiciones recientes podía reconstruir el visor. Si entre dos consultas alguien giraba, estacionaba y seguía a pie, el navegador podía recibir solo el final del viaje y dibujar un salto. El fork conserva las esquinas y asocia el medio de transporte a cada tramo.

Con caminos y evasión activos, el historial se adapta a la velocidad. El visor conserva 8 pasos si el día dura seis minutos, 11 si dura tres minutos y hasta 32 si dura 60 o 30 segundos. La [prueba de estrés](tests/visor/ventanas.py) reprodujo la misma trayectoria a 24 minutos simulados por segundo con 60 intervalos de 16 a 32 pasos. Solo se varió la cantidad de historial disponible en el visor.

| Pasos conservados | Entregas incompletas | Cruces de obstáculos | Saltos peatonales de más de una unidad |
| ---: | ---: | ---: | ---: |
| 8 | 60 | 1.269 | 2.924 |
| 24 | 24 | 9 | 17 |
| 32 | 0 | 0 | 0 |

Se comprueba el recorrido completo frente a fachadas, vallas, obras, puestos y vehículos. Cuando un peatón cede el paso, vuelve de forma progresiva a su trayecto. El servidor conserva el estado confirmado y el navegador dibuja los instantes intermedios.

**Límite observado.** Una interrupción larga o un adelanto del reloj todavía pueden obligar a recolocar una figura. En una reproducción acelerada a 48 minutos por segundo, el desfase al ceder el paso alcanzó 12,93 unidades. Para seguir una interacción de cerca conviene usar **seis minutos por día** o un ritmo más pausado.

## 5. Vehículos y ambulancias

- En el [despacho clásico](campo/TRANSITO.md#despacho-clásico-en-el-fork), la ambulancia usa calzadas con espacio para la carrocería y el giro. El personal puede ir a pie desde el principio o estacionar y completar a pie el último tramo. El paciente permanece visible y se puede abrir su ficha.
- El camión conserva las esquinas al recibir varios pasos juntos. Las ruedas giran según la distancia recorrida. El visor comprueba el espacio que ocupan ruedas y manillar durante los giros y al estacionar.
- Si una persona monta, aparca y vuelve a caminar entre dos entregas, el visor asocia cada vehículo a su tramo. Así evita mostrar una moto en circulación y estacionada a la vez, o un peatón que avanza a velocidad de moto.

En el barrido de tres mapas se comprobaron **201.288 posiciones y orientaciones de la ambulancia** sin detectar contactos. La cifra incluye repeticiones de prueba. El despacho clásico aún no representa el regreso a una base.

## 6. Materiales, paisaje e iluminación

| Original · Día 583, 20:24 | Fork · Día 583, 20:24 |
| --- | --- |
| ![Plaza de noche con la fuente en el centro y las fachadas alrededor](docs/comparacion/plaza-noche-original.jpg) | ![Iluminación cálida de las esquinas, los puestos y las fachadas de la misma plaza](docs/comparacion/plaza-noche-fork.jpg) |

- **Desde arriba** se distinguen cultivos y etapas de crecimiento. Al acercarse aparecen surcos, hojas y plantas. El bosque del horizonte y el río prolongan el paisaje sin añadir parcelas productivas.
- **En la calle** hay diez capas de [texturas generadas en el navegador](web/materiales.js) para la cal, las tejas, el ladrillo, el metal, la madera, los tablones, el vidrio, la hierba y los caminos. Las fachadas, los toldos y las sombras de contacto ayudan a apreciar la distancia al suelo. La fuente tiene chorros y reflejos. La cancha tiene redes y demarcaciones.
- **De noche** un mapa de luz reúne los faroles fijos y dos luces cercanas completan la iluminación. Las ventanas y los negocios conservan los horarios del modelo.

## 7. Tiendas e interacciones

| Original · Tienda de aceite | Fork · Día 583, 13:56 |
| --- | --- |
| ![Mostrador exterior que coincide con el espacio de paso del patio](docs/comparacion/tienda-original.jpg) | ![Botellas y estantes en la fachada con el paso del patio libre](docs/comparacion/tienda-fork.jpg) |

La [regla del comercio familiar](campo/EMPRESAS.md) asigna la tienda a la vivienda del titular. En los casos revisados, lo que ocupaba el patio era el mostrador exterior. La evidencia apunta a un conflicto de representación. El fork integra el mueble en la fachada y distingue aceite, leche y huevos. La adjudicación y las existencias siguen a cargo del motor.

Al pulsar **E** o hacer clic, el visor comprueba si se ve la cabeza o el torso de la persona. Se puede interactuar por encima de un mostrador, mientras que una pared cerrada bloquea la selección. Se [probaron 360 combinaciones](tests/visor/fachadas.py) de producto y vivienda, incluidos el espacio de paso y el cierre del comercio.

## 8. Interfaz y usabilidad

Se conservan las tres cámaras del original, **Estratégica**, **3D libre** y **A pie**.

| Acción | Cambio en el fork |
| --- | --- |
| Acercar o alejar el mapa | Mantén pulsada la tecla ⌘ en Mac o Ctrl y gira la rueda sobre el punto que quieres ver. En Estratégica también puedes arrastrar en vertical con esa tecla. |
| Elegir cámara o habitante | Los selectores tienen espacio, bordes y flechas independientes. Las etiquetas dan prioridad a la persona seguida. |
| Recorrer el pueblo | Saltar e interactuar tienen áreas de pulsación separadas. Se conservan Espacio y E. |
| Identificar un tirón | El panel **Rendimiento** separa los FPS y el mayor intervalo entre cuadros, el avance del reloj y el consumo de CPU y RAM del servidor. |
| Detectar una interrupción | El mensaje **Reloj detenido** permite distinguir un fallo del motor de una pausa voluntaria, incluso si el servidor sigue respondiendo. |

## 9. Cambios del motor

**Estos tres casos merecen revisión antes de comparar resultados de investigación.** Los dos primeros cambian reglas de movimiento. El tercero corrige la pérdida de un dato al cambiar de rol.

| Caso observado | Corrección en el fork | Posible efecto en el experimento |
| --- | --- | --- |
| Un familiar podía apartarse mientras figuraba en pausa o volver a avanzar en el mismo minuto. | [La evasión cuenta una vez](campo/Paths.java). Se aplica el costo existente de 0,012 al caminar o 0,035 al correr. | Pueden cambiar la energía disponible y las decisiones posteriores. En una jornada de prueba, los ocho movimientos etiquetados como pausa y los dos avances excesivos pasaron a cero. |
| El despacho clásico permitía atajos fuera de la calzada. | [La ruta sanitaria](campo/Rescue.java) combina tramos transitables y aproximación a pie. Se mantienen los cinco minutos de atención. | En un accidente del día 583, el cierre de la alerta pasó de **19 a 26 minutos simulados**. Una llegada tardía puede afectar el resultado del rescate. Es un caso individual. |
| Al cumplir 18 años, un familiar podía quedar en el distrito 0 al incorporarse al trabajo. La contratación de las 06:00 podía interrumpir el reloj. | [El registro en BESA](campo/Live.java) conserva el distrito del hogar. La [prueba de regresión](test_lifecourse.py) verifica las incorporaciones de seis distritos. | Se preservan los vínculos locales y se evita el fallo de contratación. Se mantienen los salarios y las prioridades. |

En la partida local se repararon dos registros tras guardar un respaldo. La corrección para nuevas incorporaciones no migra automáticamente archivos antiguos. El aviso de reloj detenido descrito arriba ayuda a diagnosticar fallos y no modifica las decisiones de los agentes.

Para comparar experimentos conviene anotar la revisión, la semilla, el estado inicial, las opciones activas y cualquier reparación de datos. Para estudiar decisiones, energía o distancias, la referencia es el historial del motor. El visor puede apartar temporalmente una figura para evitar un obstáculo.

## 10. Aportes del proyecto original

Jairo Serrano desarrolló la simulación BESA, el modelo social y económico, las cámaras, el seguimiento, Paseo 3D, Repetición y Generaciones. También son aportes del autor las cuentas, la analítica y las funciones experimentales integradas en esta copia.

| Ramas del autor incorporadas en el corte | Aporte |
| --- | --- |
| [`main` y `analitica-duckdb`](https://github.com/jairoserrano/matuya-campo-vivo/tree/e14f22446fdb1c821894507cfb80b885f69cf1fe) | Aplicación principal y análisis del historial con DuckDB y Parquet. |
| [`autenticacion`](https://github.com/jairoserrano/matuya-campo-vivo/tree/dceb004adc4e63c5eaa3b1513a073f25581dff6e) | Cuentas y permisos, ya incorporados en la rama principal. |
| [`auxilio-accidentes`](https://github.com/jairoserrano/matuya-campo-vivo/tree/f5a0f9ab774bca420b21ffa369c69c195e272b6b) | Auxilio experimental, red vial por medio de transporte, gobierno, asambleas y transferencias. |

En el corte comparado, los 59 commits de diferencia se distribuyen en **41 commits propios del fork**, 8 integraciones y 10 commits del autor procedentes de la rama experimental. El recuento incluye documentación y pruebas. Las funciones activas dependen de la configuración de cada partida. El auxilio experimental conserva sus propias reglas.

Las mediciones se realizaron localmente. La página pública puede ejecutar otra revisión y tiene su propio reloj. El repositorio y el servidor del autor permanecieron intactos.

## Pruebas y reproducción

| Comprobación | Resultado en las series ensayadas |
| --- | --- |
| [Pruebas del proyecto](MEJORAS_VISOR.md#cómo-reproducir-la-revisión) | 307 pruebas de Python y 72 de JavaScript aprobadas. |
| [Recorridos](tests/visor/recorrer.py) | 28.144.364 posiciones exteriores en 127.497 cuadros de tres mapas. Sin cruces de los obstáculos comprobados, superposiciones ni saltos peatonales de más de una unidad en esas series. |
| [Tráfico](tests/visor/trafico.py) | 201.288 posiciones y orientaciones de la ambulancia sin contactos detectados. |
| [Animaciones](tests/visor/animacion.py) | 42.552 poses por navegador en Chromium y WebKit. Se revisaron articulaciones, apoyos, pedales y herramientas. |
| [Controles](tests/visor/controles.py) y [tiendas](tests/visor/fachadas.py) | 32 combinaciones de controles por navegador y 360 combinaciones de producto y fachada. |

Los recorridos se reprodujeron a 15, 30, 60 y 120 Hz y con demoras irregulares. Los recuentos incluyen posiciones repetidas y utilizan volúmenes aproximados. La prueba de estrés de la sección 4 recorta deliberadamente el historial y se cuenta aparte.

En una copia del fork con el entorno de la [guía de instalación y pruebas](MEJORAS_VISOR.md#cómo-reproducir-la-revisión), estos comandos comparan el visor de la copia con la base del autor y ensayan las ventanas de movimiento.

```bash
python tests/visor/medir.py --base e14f224
python tests/visor/fluidez.py --base e14f224 --inicio 440 --paquetes 16 --escenas global town plaza field walk
python tests/visor/ventanas.py --rapido
```

Para conservar el código del corte, usa una copia de la revisión `a6f34e1` con historial Git completo. Los comandos generan partidas de prueba. Repetir las cifras exactas de los días 583 y 604 requiere los estados originales, que no se publican. La [nota de escala](ESCALA_VISOR.md) y la [revisión de movilidad](MEJORAS_VISOR.md) documentan los supuestos, los ensayos previos y sus límites.

## Galería de escenas

Además de las cuatro parejas anteriores, se pueden abrir estas doce comparaciones. Las imágenes aparecen siempre en el mismo orden, con el original a la izquierda y el fork a la derecha.

<details>
<summary>Personas, oficios y transporte</summary>

| Original · Los vecinos y el balón · A pie | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Vecinos y balón frente a la casa de madera](docs/comparacion/vecinos-original.jpg) | ![Diferencias de altura entre los vecinos y el balón a escala](docs/comparacion/vecinos-fork.jpg) |

| Original · Parqueo junto a una vivienda | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Motos y bicicletas al lado de la casa](docs/comparacion/parqueo-original.jpg) | ![Vehículos estacionados con espacio para circular por la calle](docs/comparacion/parqueo-fork.jpg) |

| Original · El mototaxi | Fork · Día 583 · 16:16 |
| --- | --- |
| ![Mototaxi y ocupantes en comparación con una fachada](docs/comparacion/mototaxi-original.jpg) | ![Conductor y pasajero a escala de la vía](docs/comparacion/mototaxi-fork.jpg) |

| Original · Puesto de frutas · A pie | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Cajones de fruta a la altura del visitante](docs/comparacion/mercado-original.jpg) | ![Cajones de fruta bajo el toldo con el mostrador de madera a la vista](docs/comparacion/mercado-fork.jpg) |

</details>

<details>
<summary>Del cultivo a la vista general</summary>

| Original · La finca | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Casa rural con árboles y parcela](docs/comparacion/finca-original.jpg) | ![Teja, madera y sombras alrededor del acceso a la finca](docs/comparacion/finca-fork.jpg) |

| Original · Parcelas y cultivos | Fork · Día 604 · 16:29 |
| --- | --- |
| ![Parcelas en distintos estados de crecimiento](docs/comparacion/cultivos-original.jpg) | ![Hojas, surcos y plantas de las mismas parcelas](docs/comparacion/cultivos-fork.jpg) |

| Original · El pueblo visto entre los cultivos | Fork · Día 604 · 16:29 |
| --- | --- |
| ![Casco urbano rodeado de parcelas de color plano](docs/comparacion/pueblo-original.jpg) | ![Detalles visibles en las parcelas alrededor del mismo pueblo](docs/comparacion/pueblo-fork.jpg) |

| Original · La vereda y el río | Fork · Día 604 · 16:29 |
| --- | --- |
| ![Límites del territorio sobre un fondo claro](docs/comparacion/vereda-original.jpg) | ![El río continúa hacia el bosque que rodea el mismo territorio](docs/comparacion/vereda-fork.jpg) |

</details>

<details>
<summary>Espacio público y vida nocturna</summary>

| Original · La cancha | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Cancha y porterías entre viviendas](docs/comparacion/cancha-original.jpg) | ![Redes, líneas de juego y césped de la cancha](docs/comparacion/cancha-fork.jpg) |

| Original · La fuente · A pie | Fork · Día 583 · 13:56 |
| --- | --- |
| ![Vecino frente a la fuente de la plaza](docs/comparacion/fuente-original.jpg) | ![Chorros de la fuente, aceras y peatón vistos a la altura de los ojos](docs/comparacion/fuente-fork.jpg) |

| Original · El barrio de noche | Fork · Día 583 · 20:24 |
| --- | --- |
| ![Faroles en la calle del barrio vista de noche](docs/comparacion/barrio-noche-original.jpg) | ![Luz cálida en entradas y fachadas del mismo barrio](docs/comparacion/barrio-noche-fork.jpg) |

| Original · El café · A pie | Fork · Día 583 · 20:24 |
| --- | --- |
| ![Personal del puesto de café en el turno nocturno](docs/comparacion/cafe-original.jpg) | ![Mostrador y utensilios del café iluminados bajo el toldo](docs/comparacion/cafe-fork.jpg) |

</details>
