# Matuya a escala de calle

En el fork se puede caminar junto a otras personas, cruzarse con una bicicleta y mirar por encima del mostrador. El pueblo ocupa las mismas coordenadas. Se conservaron las tres cámaras de Campo vivo. Esta revisión se puede contrastar con `ef807df`, la última versión del fork antes del cambio de escala. Las correcciones anteriores del motor, la partida y el protocolo se explican en [Mejoras del visor](MEJORAS_VISOR.md).

## Por qué antes apenas cabía una persona

La [especificación de auxilio, sección 3.1](docs/03_especificacion_auxilio.md) describe una decisión deliberada de diseño. Los habitantes se agrandaban para leerlos en un mapa ilustrado. En la versión de partida, la calle local medía 0,75 unidades y el cuerpo del visitante tenía 0,43 de diámetro. Dos visitantes necesitaban 0,86, incluso sin espacio entre ellos. El problema se apreciaba sobre todo en la cámara A pie.

La referencia regional de 111 metros por unidad se usa para la percepción en auxilio. Procede de dividir unos 80 m/min por 0,72 unidades/min. Hay una salvedad para quien calibra ese modelo. En [Live.walk](campo/Live.java) el paso 0,72 se usa cuando no hay red de caminos. Con caminos, un paso de la rejilla de [Paths](campo/Paths.java) suele mover 0,5 unidades en línea recta o unas 0,707 en diagonal. Conviene validar las distancias con trayectos registrados si se va a interpretar la velocidad en metros reales. No se cambió ese parámetro de investigación.

## Supuestos que se pueden revisar

Para las fachadas y las figuras elegí **3,2 metros por unidad de escena**. Así una fachada de 1,90 unidades mide visualmente 6,08 m. Es una convención del dibujo cercano. Los metros de calle no se aplican a los viajes, al alcance de la vista de los agentes, a la energía ni a la contabilidad. En particular, acelerar el día comprime el tiempo de los trayectos. El recorrido del visitante usa segundos de reloj real.

| Magnitud de referencia | Valor en la escena |
| --- | ---: |
| Sendero peatonal | 1,35 m |
| Acceso a finca | 2,90 m |
| Vía rural | 3,84 m |
| Calle local | 3,20 m |
| Vía principal | 5,25 m |
| Altura de referencia del cuerpo articulado adulto | 1,71 m |
| Visitante a pie, altura y diámetro | 1,76 m y 0,64 m |
| Altura de los ojos | 1,60 m |
| Velocidades del visitante al caminar y al correr | 2,4 y 5,6 m/s |
| Elevación del salto sobre el apoyo | 0,39 m |

Las dimensiones se reúnen en [medidas.js](web/medidas.js). La calle local deja margen para una moto y dos peatones en paralelo. Es un ensayo de cabida geométrica sin mobiliario. La anchura útil depende del lugar, de la orientación y del resto del tráfico.

La anchura del visitante toma como referencia la envolvente de una persona descrita en el [capítulo 2 de la FHWA](https://www.fhwa.dot.gov/publications/research/safety/04091/02.cfm). El salto usa la [gravedad convencional de NIST](https://physics.nist.gov/cgi-bin/cuu/Value?gn=) y un impulso inicial de √(2gh). Los anchos de las calles, las velocidades de exploración y la elevación del salto son supuestos de diseño del fork.

### Velocidad del visitante en A pie

La marcha inicial de 1,4 m/s tomaba como referencia el [estudio de Bohannon](https://pubmed.ncbi.nlm.nih.gov/9143432/). Para recorrer el pueblo con más agilidad se aceleró solo el desplazamiento del visitante. En una calle libre de 8 metros de escena, con el mismo estado en pausa, se midieron estos tiempos en Chromium y WebKit.

| Teclas | Antes (`4218bd7`) | Ahora |
| --- | ---: | ---: |
| W | 1,4 m/s · 5,7 s | 2,4 m/s · 3,3 s |
| Mayús + W | 3,8 m/s · 2,1 s | 5,6 m/s · 1,4 s |

El [vaivén de la cámara](web/navigation.js) sigue la distancia recorrida y equivale a dos pasos por segundo al caminar y tres al correr a velocidad plena. El cambio conserva la altura del salto y las colisiones. Los habitantes mantienen sus velocidades, animaciones y gasto de energía. El reloj de la partida sigue siendo independiente del tiempo que tarda el visitante en cruzar la calle.

## Cómo mirar los cambios

1. En la vista general, acerca el mapa hacia el mercado con `⌘` y la rueda en macOS o `Ctrl` y la rueda. Las parcelas conservan su etapa de cultivo. Las formas de las personas y los materiales ganan detalle con la distancia de lectura.
2. En **A pie**, recorre una calle lateral. La suela se apoya en la altura del camino o del andén. Prueba el salto desde el borde. Su altura ya no depende del redondeo de la cota de partida. Acércate a una vivienda con tienda y usa `E` para consultar la ficha.
3. En **Seguir a…**, sigue a alguien que viaja en bicicleta. Las manos se apoyan en el manillar y cada pie sigue su pedal. En la moto se apoyan en los estribos. Al caminar, la animación usa el desplazamiento después de ceder el paso.
4. En la plaza por la noche, mira las luces de los puestos y las manos de quien sirve. El café y el comedor usan la posición y el personal del turno. Los accesorios acompañan la acción declarada. La taza, el libro, el botiquín o la pelota son recursos de animación y no registran ventas, tratamientos o goles adicionales.
5. En **Paseo 3D** y **Repetición** se conserva el encuadre de seguimiento y la escala del campo. El archivo solo permite representar lo que incluyó cada corte. La pausa congela las animaciones y permite seguir usando la cámara.

## Qué se calcula en la Mac

[materiales.js](web/materiales.js) crea diez capas repetibles de 256 × 256, con un byte por muestra de luminancia. Incluye cal, teja, ladrillo, metal, madera, caminos, hierba, tablones y vidrio. Ocupan 640 KiB antes de los niveles reducidos y de los recursos del controlador gráfico. El color procede de la construcción. Las capas se filtran por distancia. No se descargan imágenes por vivienda.

[escala.js](web/escala.js) decide qué sectores y detalles se ven. [multitud.js](web/multitud.js) agrupa geometría y da prioridad a la persona seguida y a las figuras cercanas, con hasta 32 esqueletos completos. [pisada.js](web/pisada.js) resuelve rodillas, tobillos y brazos. [oficios.js](web/oficios.js) y [gestos.js](web/gestos.js) sincronizan herramientas y manos. [rodaje.js](web/rodaje.js) y [movilidad.js](web/movilidad.js) relacionan la rotación de las ruedas con la distancia. La cadencia de pasos y pedales se limita cuando se acelera mucho el tiempo.

Las sombras de contacto ayudan a distinguir pies, ruedas y objetos del piso. Las luces cálidas usan un mapa de contribuciones fijas y dos fuentes puntuales próximas. La fuente, los árboles, las plantas, las telas y el alumbrado se animan en el navegador. La cámara y el detalle gráfico no envían órdenes al motor.

## Mediciones de la revisión gráfica

Se comparó el código del autor en `b88a012`, el fork antes de la nueva escala en `ef807df` y el cambio gráfico en `2180448`. El [ensayo de dibujo](tests/visor/medir.py) usó el mismo corte local del día 604, paso 868829, 300 campesinos y 164 hogares. Se midió la mediana de al menos 40 cuadros en Chromium, con un búfer de 1.800 × 1.332 píxeles. Las primeras cuatro proyecciones coinciden. En A pie se usó la cámara propia de cada versión. Cambian la altura de los ojos y el encuadre.

| Vista | Envíos del autor | Antes de la escala | Ahora | Triángulos del autor | Triángulos ahora |
| --- | ---: | ---: | ---: | ---: | ---: |
| General | 607 | 41 | 33 | 324.300 | 176.000 |
| Pueblo | 1.281 | 44 | 36 | 576.126 | 217.316 |
| Cultivos | 669 | 53 | 24 | 1.978.618 | 456.620 |
| Plaza | 5.355 | 94 | 35 | 3.225.834 | 391.888 |
| A pie | 2.387 | 59 | 52 | 2.144.996 | 252.592 |

El contador registra las llamadas de dibujo que WebGL recibe por cuadro. El número de cuadros que realmente se presentan se midió aparte con [fluidez.py](tests/visor/fluidez.py). Se alternó el orden por escena, con 16 entregas locales cada 500 ms, semilla 678, pasos 440 a 504, 300 campesinos y 120 hogares. No intervino la red pública. Las tres versiones rondaron los 60 cuadros por segundo en esta Mac. Los resultados varían con el equipo, las pestañas abiertas y la velocidad del reloj.

| Vista | P99 del autor | P99 del fork anterior | P99 del cambio gráfico |
| --- | ---: | ---: | ---: |
| General | 22,8 ms | 17,5 ms | 17,8 ms |
| Pueblo | 25,6 ms | 22,5 ms | 17,6 ms |
| Plaza | 23,0 ms | 22,2 ms | 17,8 ms |
| Cultivos | 21,9 ms | 17,5 ms | 17,7 ms |
| A pie | 23,6 ms | 17,6 ms | 17,5 ms |

P99 es el intervalo dentro del cual llegó el 99 % de los cuadros observados. Las décimas de milisegundo entre corridas cortas se interpretan con cautela. Al aplicar cada nuevo paquete también hay trabajo de trayectorias. En el cambio gráfico ese costo de CPU en el percentil 95 fue de 7,2 a 7,6 ms, y en la versión del autor de 4,9 a 6,7 ms. Estos resultados no permiten atribuir tirones concretos a falta de RAM.

## Qué cambia en el movimiento al recibir datos en bloques

Un mismo bloque puede contener una salida a pie, una parte en moto y otra a pie. En una reproducción del día 583, C214 llegó en moto al entorno de (−18,5, −22,5), estacionó y siguió andando. Cuando el visor aplicaba a toda la trayectoria el medio de transporte de la última muestra, se podía ver a alguien «caminar» a velocidad de moto o aparecer con un vehículo antes de recogerlo.

El [registro temporal](campo/live.py) conserva el medio de transporte de cada tramo y, cuando corresponde, la plaza de cada bajada. En la [respuesta de lectura](deploy.py) la propiedad opcional `mounts` contiene entradas de la forma `[minuto, conductores, paradas]`. Una entrada describe el paso que llega a ese minuto. Solo aparece al cambiar el conjunto o al comenzar la ventana disponible. Si una moto hace dos paradas entre consultas, el primer aparcamiento no se sustituye por el último.

El visor utiliza la marca antes de dibujar la posición y de separar a las personas. Conserva los giros y las paradas pendientes aunque llegue otro bloque. La toma de contacto con la plaza admite una espera breve para que la figura alcance la zona si se tuvo que apartar. El radio de referencia de 1,4 unidades viene de la recogida en `Live.walk`. El [aparcamiento](web/colisiones.js) sigue buscando un lugar libre a un máximo de 1,3 unidades de la plaza registrada. El motor conserva los valores originales.

Solo el cliente que pide `X-Matuya-Visor: campo-v1` recibe esas marcas opcionales. Se mantiene la respuesta general de ocho pasos, la caché con respuestas 204 y la frecuencia de lectura. Las marcas no se escriben en el mundo ni en el historial. Con los caminos o la evasión desactivados se vacía la ventana. Las grabaciones sin estas marcas solo tienen las posiciones y el modo conocido de cada corte.

En 361 pares de respuestas comprimidas de una jornada, los contenidos coincidieron al retirar la propiedad nueva. La diferencia mediana fue de 190 bytes, con 742 bytes como máximo y un aumento de 0,106 % en los bytes totales. La partida activa se respaldó antes de reanudar el servicio. No se publican los estados usados para medir.

En otra comparación de `2180448` con `9defebd`, se alternó el orden de las pruebas en las cinco vistas. Se reprodujeron 16 entregas por vista cada 500 ms desde el paso 838400 del día 583, con 299 campesinos, 164 hogares y 11 muestras por entrega. Ambas revisiones rondaron los 60 cuadros por segundo durante los ocho segundos de cada prueba. No se observaron intervalos mayores de 33,3 ms. En A pie, el percentil 95 del tiempo dedicado a aplicar los datos pasó de 12 a 12,6 ms. Es una medida del trabajo del navegador al recibir un bloque. Los cuadros intermedios se miden por separado. Se repitió la comparación con el panel cerrado en la revisión `62a47fe`. Se mantuvieron los 60 cuadros por segundo aproximados en las cinco vistas. En esta segunda prueba, el percentil 95 en A pie fue de 11,5 ms en `2180448` y 12,4 ms en `62a47fe`.

## Cómo localizar un tirón

El botón del pulso en Campo vivo abre **Rendimiento**. Se conservaron las tres cámaras. Al abrir el panel se pueden comparar estas lecturas.

- **Este navegador** cuenta las veces que el visor terminó de pedir un dibujo a WebGL por segundo. Muestra los píxeles del búfer y el mayor intervalo entre dos dibujos en una ventana de unos dos segundos. Una pausa larga puede quedar disimulada en un promedio de FPS. El intervalo máximo ayuda a detectarla. El contador se reinicia al cerrar el panel o cambiar de pestaña. En pausa indica reposo. No mide directamente la presentación de cada cuadro por la pantalla.
- **Reloj simulado** compara los minutos que avanzó el motor por segundo real con la velocidad elegida. Con un día de seis minutos el objetivo es 4 min/s. Si los FPS siguen estables y solo salta un personaje, conviene revisar su trayectoria y las entregas recibidas. Si todos se frenan y el reloj queda por debajo del objetivo varias muestras seguidas, conviene revisar el proceso del motor.
- **Simulación** mide el trabajo del servidor de la partida. Las cifras del equipo incluyen otras aplicaciones. Una sola lectura de uso de RAM no identifica la causa de un tirón.

El [monitor del servidor](campo/metrics.py) conserva el muestreo compartido cada cinco segundos y las doce últimas lecturas de CPU. En Linux se mantiene la lectura del contenedor. En macOS nativo se puede instalar `uv pip install psutil==7.2.2` en el entorno de Python del servidor antes de arrancarlo. En ese caso se suman los tiempos de CPU de Python y Java y se dividen por la capacidad conjunta de los procesadores lógicos. La suma de las memorias residentes puede contar páginas compartidas dos veces. Para el equipo se muestra la memoria total menos la disponible. El [contador del navegador](web/resolucion.js) utiliza el mismo ciclo de dibujo del campo y no envía datos ni consultas adicionales al servidor.

## Cómo interpretar las pruebas

- [Trayectorias](tests/visor/recorrer.py). Se usaron tres series de 361 estados. Las dos semillas de prueba fueron 381 y 678. La tercera serie partió de una copia del día 583. Cada una se reprodujo a 15, 30, 60 y 120 Hz y con demoras irregulares de hasta 226 ms. Se contaron 28.144.364 posiciones exteriores en 127.497 cuadros, incluidas 186.329 sobre ruedas y 3.171 transiciones entre circular y caminar. La misma posición puede contarse varias veces.
- En esas series no hubo intersecciones detectadas con los obstáculos comprobados, solapamientos según los cuerpos de prueba, saltos peatonales de más de una unidad, bloqueos prolongados según el criterio de la prueba ni una moto o bicicleta a la vez en marcha y estacionada. El desfase máximo entre el centro interpolado y el cuerpo que lo sigue fue de 2,36 unidades. Esta medida no representa la distancia al último estado completo del servidor.
- [Tráfico](tests/visor/trafico.py). El barrido geométrico comprobó 201.288 posiciones y orientaciones de la ambulancia en la red de los tres mapas. Se repitió el ensayo con 7, 10, 27 y 54 cuadros por entrega. Se verificaron las vías, la flota y el estacionamiento. No se detectaron contactos. Las comprobaciones usan aproximaciones de la carrocería y los edificios.
- [Animación](tests/visor/animacion.py). En cada navegador se ensayaron 42.552 poses de figuras articuladas. Se comprobaron pies y manos, codos, rodillas, manillar y pedales, alturas de andén y puntos de sujeción de utensilios. Se verificaron también la pausa y los seis fragmentos de [Paseo 3D](tests/visor/archivos.py).
- [Ventanas de movimiento](tests/visor/ventanas.py). Se recortó la misma serie a 8, 24 y 32 pasos. Con 24 minutos simulados por segundo y 60 intervalos de 16, 20, 24, 28 o 32 minutos se observó lo siguiente.

| Pasos disponibles | Entregas incompletas | Cruces de obstáculos | Saltos peatonales mayores de 1 unidad |
| ---: | ---: | ---: | ---: |
| 8 | 60 | 1.269 | 2.924 |
| 24 | 24 | 9 | 17 |
| 32 | 0 | 0 | 0 |

Es una prueba de estrés. A 4 minutos por segundo la ventana de ocho cubre dos segundos de simulación en pantalla. A 8 se conservan once muestras y a 24 o 48, hasta 32. Si se pierde una entrega completa, se suspende la pestaña, se adelanta el reloj o se reciben más de 32 pasos entre lecturas, puede ser necesario recolocar al personaje.

Al duplicar el ritmo de reproducción de la serie de 24 para ensayar **48 minutos por segundo**, el desfase máximo al ceder el paso alcanzó 12,93 unidades. La corrección lateral máxima en esa secuencia antes de tratar los viajes por tramo había sido de 45,69. El ensayo vuelve a usar la trayectoria grabada, sin ejecutar el servidor a 48. En los días de 30 o 60 segundos puede haber avances grandes sobre ruedas. Una moto puede recorrer tres diagonales de media unidad en un solo minuto del motor, unas 2,12 unidades. Una bicicleta puede recorrer dos, unas 1,41. El visor limita el avance acelerado y comprueba el paso. Las posiciones interpoladas y los instantes visuales de subida o bajada pueden discrepar del registro.

Para examinar una interacción desde cerca conviene usar seis minutos por día o un ritmo más pausado. Para analizar distancias, energía y decisiones conviene trabajar con el registro del motor. Los comandos de la [guía de reproducción](MEJORAS_VISOR.md#cómo-reproducir-la-revisión) generan estados de prueba locales y no consultan el servidor público.
