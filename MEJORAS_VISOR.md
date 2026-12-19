# Matuya · Revisión del visor 3D

La revisión del visor desarrollada en el [fork de Matuya](https://github.com/IsaacDev2024/matuya-campo-vivo) conserva las tres cámaras existentes. La [primera revisión gráfica](https://github.com/IsaacDev2024/matuya-campo-vivo/compare/ad9ab3e...682205e) se hizo sobre `ad9ab3e`. Esta actualización integra las ramas del autor hasta `e14f224` (principal y análisis del historial), `f5a0f9a` (auxilio) y `dceb004` (cuentas).

Hay dos cambios en las reglas de movimiento que pueden afectar un experimento. Un paso de evasión de un familiar cuenta para la marcha y la energía. Una ambulancia del despacho clásico usa la calzada y el personal termina a pie. Además se corrigió la pérdida del distrito al cumplir 18 años, que podía interrumpir la contratación. Al comparar resultados se debe registrar la revisión, la semilla, el estado inicial, cualquier reparación de datos y las opciones activas. Se mantienen las reglas de selección del personal, salud, salarios y adjudicación de comercios.

## Qué se ve en vivo

El reloj del mundo corre en el servidor. La ficha refleja el último estado confirmado. Para dibujar los instantes intermedios el navegador conserva los giros, suaviza pequeñas demoras y busca un paso libre alrededor de los obstáculos. La posición que se ve puede diferir temporalmente del dato del motor. Para análisis de trayectorias se debe consultar el estado o el historial del modelo.

En [`World.record_steps`](campo/live.py), con caminos y evasión activos, la respuesta general de `/live` conserva los ocho pasos anteriores, incluidos los pasajeros. El campo solicita una respuesta propia con `X-Matuya-Visor: campo-v1`. A velocidad 4 guarda ocho muestras, a 8 guarda once y a 24 guarda 32. La ventana es efímera. Se excluye a quien viaja en el colectivo escolar o en la ambulancia para no dibujar además un peatón. [El servidor](deploy.py) separa las versiones de caché, conserva el código 204 y omite para el visor las matrices de vínculos y los datos de laboratorio que no muestra. La frecuencia de consulta se mantiene. El campo también recibe los cambios de vehículo y, cuando hay una bajada, el aparcamiento de ese instante. Esa información se descarta al guardar la partida.

La repetición y los cortes históricos muestran instantes guardados. Una partida local tiene sus propios habitantes, reloj y archivos. El [panel de rendimiento](ESCALA_VISOR.md#cómo-localizar-un-tirón) separa los cuadros que dibuja el navegador de los recursos de la máquina que sirve la partida. La RAM de la instancia remota no permite diagnosticar la memoria del equipo que muestra el mapa.

La [revisión de escala, materiales y animación](ESCALA_VISOR.md) explica las proporciones, las nuevas pruebas de movimiento y el costo medido en la versión actual del fork.

## Cambios que se pueden probar

- **Campo y ciudad.** Las parcelas comparten geometría y texturas. El visor elige cuánto detalle necesita cada grupo de objetos según su tamaño en pantalla. Conserva el cultivo y su etapa desde lejos. Al acercarse aparecen surcos, hojas y figuras articuladas. El horizonte, la luz, las sombras, los chorros de la fuente y la altura del suelo se calculan en el navegador.
- **Noche.** Un mapa de luz de 256 × 256 acumula la contribución de los faroles fijos. En la partida revisada hay 13. Dos luces dinámicas cercanas y los halos complementan ese mapa. Las entradas reciben luz cálida en función de las ventanas encendidas y los horarios existentes. El reloj del modelo sigue determinando la hora del día.
- **Cámaras y accesibilidad.** Se mantienen Estratégica, 3D libre y A pie. Sobre el mapa, `⌘` en Mac o `Ctrl` con la rueda acerca o aleja alrededor del puntero. En Estratégica se puede mantener la misma tecla y arrastrar en vertical con el botón principal. Los paneles conservan el desplazamiento normal. En A pie se puede usar `E` o pulsar el botón de interacción.
- **Controles.** Cámara y seguimiento tienen contornos y espacios independientes, igual que Explorar y Vista general. Las flechas tienen 11 px de margen lateral en escritorio y 8 px en pantallas pequeñas. Se conserva el selector nativo para el teclado y el modo de contraste forzado. Saltar e interactuar tienen áreas de pulsación separadas. Los rótulos se reparten el espacio y dan prioridad a la persona seguida.
- **Movimiento.** El visor aprovecha las muestras recientes, conserva giros pendientes y separa los tramos cuando se indica que alguien está dentro de una construcción. Comprueba el segmento completo frente a obstáculos, usa un rodeo local acotado cuando hace falta y vuelve de forma progresiva al recorrido tras ceder el paso. La figura de un vehículo y su volumen de colisión se actualizan juntos.
- **Carga.** Se agrupan piezas repetidas para enviarlas a la GPU juntas. El búfer 3D ajusta su resolución tras carga sostenida, sin cambiar el tamaño de los textos. La cámara y los paneles siguen disponibles en pausa. Una pestaña oculta deja de consultar el estado y de dibujar el mundo.
- **Red.** Se reutiliza la respuesta inicial y su versión. Las lecturas se serializan, admiten el `204` existente y se espacian al fallar. En un ensayo local sin cambios, el contenido comprimido de `/live` en el arranque pasó de 268.798 a 134.399 bytes. Se comprobó la recuperación tras un `503` simulado. El ahorro de ese arranque no se puede aplicar a todo el tráfico de una sesión.

## Comparación histórica de `6a7b12c` con la rama de análisis del autor

Se compararon `b88a012` y `6a7b12c` con Chromium y Metal en una Mac, semilla 381, paso 80, 300 campesinos y 120 hogares. [El ensayo](tests/visor/medir.py) entrega el mismo estado a ambas versiones, verifica el encuadre, la escala y la resolución de 1.800 × 1.332 píxeles y toma la mediana de al menos 40 cuadros por escena.

| Escena | Llamadas del autor | Llamadas del fork | Reducción | Triángulos del autor | Triángulos del fork |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vista global | 603 | 35 | 94,2 % | 161.868 | 125.732 |
| Pueblo | 1.326 | 35 | 97,4 % | 423.200 | 189.904 |
| Campo | 620 | 51 | 91,8 % | 1.807.824 | 510.264 |
| Plaza | 3.231 | 77 | 97,6 % | 2.381.318 | 249.960 |
| A pie | 1.689 | 50 | 97,0 % | 1.769.246 | 241.100 |

La reducción de llamadas describe envíos a la GPU. Para estimar los cuadros por segundo hay que observar también la carga, la sincronización vertical, la GPU y la pestaña activa.

## Cambios que conviene comunicar al autor

### Un cumpleaños podía detener el reloj a las 06:00

[El cambio de rol](campo/dynamics.py) conserva el identificador del familiar y le asigna el distrito de su hogar. La red de confianza se actualiza con ese dato. Al reutilizar el agente en [Live.register](campo/Live.java), el distrito de la persona adulta se quedaba en el valor inicial de Java, cero. El motor podía consultar parcelas de otro distrito. En la siguiente [contratación](campo/land.py) buscaba vínculos que no estaban en el grupo de origen y podía lanzar un `KeyError`.

Se reprodujo el fallo con el código del autor en `e14f224`. Al incorporar una persona de cada distrito en una misma medianoche, las seis quedaron en el distrito 0. En otra ejecución con una sola incorporación del distrito 2 falló la contratación de las 06:00. La [prueba de regresión](test_lifecourse.py) verifica la identidad y el distrito de las seis incorporaciones, la cobertura de los vínculos locales y los empleadores de la mañana. El agente ahora recibe el distrito ya decidido por el modelo. Se conservan el salario, la prioridad y los valores de confianza.

**Partidas anteriores.** La corrección de Java se aplica a las nuevas incorporaciones. Para revisar un guardado previo, conviene comparar antes del arranque el distrito de cada trabajador que conserva un identificador de familiar con el de su hogar. Verificar el hogar de origen en `lab.dynamics.origin`, las mudanzas y la pertenencia familiar antes de corregir una copia. Al cargar el mundo, `Society.members` puede crear enlaces para un distrito equivocado y encubrir la inconsistencia. La actualización no migra archivos históricos ni borra relaciones.

**Aviso en pantalla.** Si el servidor continúa atendiendo solicitudes después de que termine el hilo de simulación, el número de paso queda inmóvil. [La respuesta en vivo](deploy.py) cambia de versión en ese momento y muestra «Reloj detenido» en el campo. El aviso tiene prioridad sobre un avance programado y se distingue de una pausa voluntaria. Se conserva el último estado y no se añade una consulta periódica.

### Tránsito e interacciones

- **Vehículos y fachadas.** Se reproducía la ambulancia orientada hacia su destino incluso al circular en otra dirección. Su carrocería tocaba una fachada y el despacho permitía atajos por la plaza. El camión podía cortar la esquina al recibir varios pasos juntos. [Las rutas](web/ruta-vial.js) retienen los vértices confirmados y el vehículo gira en el cruce. La ambulancia combina dos lotes de piezas y sus dimensiones se comprueban en el navegador.
- **Asistencia en la vía.** [El motor](campo/Rescue.java) permite caminar hasta una calle, conducir por tramos libres y continuar a pie. Ante una obstrucción se detiene. [La descripción del tránsito](campo/TRANSITO.md) detalla los límites. La alerta mantiene visible a quien espera auxilio, aunque el despacho clásico use `indoors` para retirarlo del tránsito. La tecla E abre la ficha. El modo experimental de auxilio sigue sus propias decisiones.
- **Estacionamiento y motos.** Se comprueba el área ocupada al girar, incluidas ruedas y manillar. Se intenta dejar libres la calzada, los accesos y un paso junto a la cancha. El ajuste de una moto o bicicleta aparcada se limita a 1,3 unidades respecto al registro. El propietario y la asignación de plaza se conservan. Si falta la bahía en una grabación antigua se ensayan ambas orientaciones en el punto registrado.
- **Cambios de vehículo.** Una persona puede montar, estacionar, caminar y volver a montar entre dos respuestas. El medio de transporte del último minuto no describe ese recorrido completo. Se asocia el vehículo al tramo que le corresponde y se cambia el índice de estacionamiento antes de separar los cuerpos. [La nota de escala](ESCALA_VISOR.md) documenta los costos y límites.
- **Mobiliario.** Los postes de parqueo, los andamios, las vallas y los puestos nocturnos activos ocupan espacio. El mercado aprovecha el mostrador existente. Se corrigió la ubicación visual de árboles, faroles y objetos que bloqueaban las vías.
- **Lecturas largas.** Un paquete de 32 pasos puede necesitar 33 vértices con su origen. El recorte por número de vértices descartaba también esquinas útiles. Al iniciar otra entrega se admiten hasta 96 vértices previos y 64 minutos entre el origen pendiente y el nuevo extremo. El servidor sigue enviando como máximo 32 pasos. Una pausa, una discontinuidad larga o un salto de reloj aún pueden requerir reubicación.

### Alcance de las comprobaciones

Se ensayaron dos pueblos de prueba y una reproducción local más poblada. El [barrido de tráfico](tests/visor/trafico.py) compara las dimensiones y giros del chasis con la escena por medio de una prueba geométrica independiente del cálculo de la ruta. Repite los cruces y los tramos cada 1/8 de unidad al cambiar el mapa o el mobiliario. Comprueba también el transporte que circula y el estacionado. En las tres series de 361 estados se evaluaron 201.288 posiciones y orientaciones de la ambulancia en la red, incluidas las repeticiones por cambios del entorno. No aparecieron contactos en esos barridos. La cifra cuenta poses de prueba, no viajes ni accidentes distintos.

En las tres series, las pruebas a 15, 30, 60 y 120 Hz y con demoras irregulares cubrieron 28.144.364 posiciones exteriores en 127.497 cuadros. No se detectaron cruces de los obstáculos representados, superposiciones ni saltos peatonales mayores de una unidad. Los volúmenes de colisión son aproximaciones. En relojes muy acelerados puede haber diferencias entre el lugar dibujado y la ruta interpolada. La [nota de escala](ESCALA_VISOR.md) cuantifica esos límites.

En una medición anterior a las marcas de vehículo, con 45 estados, la mediana de la respuesta completa comprimida de ocho pasos fue de 507.715 bytes. La lectura del visor con ocho pasos usó 256.562 bytes. Con 32 usó 281.224 bytes. [El ensayo de costo](tests/visor/costos.py) permite repetir la comparación. La ventana de 32 necesita más memoria temporal. La búsqueda de la ruta médica se hace al despachar, sin añadir solicitudes por cuadro.

## Mediciones anteriores del visor en `682205e`

Las secciones siguientes conservan el punto de comparación anterior a los cambios del motor. Las cifras de esta sección corresponden a otras revisiones.

Las mediciones proceden de partidas locales, sin carga de prueba en la instancia pública. Se usó un Mac con Apple M5 Pro, Chromium con Metal, una partida con 300 campesinos y 120 hogares, semilla 381 y paso 80. El [ensayo de dibujo](https://github.com/IsaacDev2024/matuya-campo-vivo/blob/682205e/tests/visor/medir.py) usa el mismo estado para ambas versiones, fija el encuadre global y comprueba posición, giro, escala y resolución de 1.800 × 1.332 píxeles. Son medianas de al menos 40 cuadros por escena tras estabilizar la cámara.

| Escena | Llamadas originales | Llamadas del fork | Reducción | Triángulos originales | Triángulos del fork |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vista global | 603 | 72 | 88,1 % | 161.868 | 126.428 |
| Casco urbano | 1.326 | 70 | 94,7 % | 423.200 | 189.592 |
| Campo | 620 | 51 | 91,8 % | 1.807.824 | 510.264 |
| Plaza | 3.232 | 86 | 97,3 % | 2.381.670 | 248.316 |
| A pie | 1.689 | 61 | 96,4 % | 1.769.246 | 240.104 |

Una llamada de dibujo envía trabajo a la GPU. El navegador, la pantalla y los tiempos de red también influyen en la fluidez. Estos porcentajes solo describen las llamadas. El campo `envio_ms` del ensayo mide tiempo de CPU dentro de `renderer.render`. La GPU puede terminar después. El resultado varía ligeramente, en especial cuando se mueven personajes en el borde de la cámara.

En una comprobación aparte del centro a las 19:52 del primer día, con las etiquetas desactivadas en ambas vistas, se observaron 3.441 llamadas de dibujo en el original y 116 en el fork. Se comprobó que seguían visibles los 13 faroles, con dos luces puntuales dinámicas en la escena del fork.

### Recorrido de una jornada

El [ensayo de trayectorias](https://github.com/IsaacDev2024/matuya-campo-vivo/blob/682205e/tests/visor/recorrer.py) avanza 1.440 minutos con la semilla 678, toma una respuesta cada cuatro pasos y entrega esas 360 respuestas al navegador. El reloj de la prueba intercala cuadros con cuatro frecuencias simuladas. Se toma el número entero de cuadros más cercano a 450 ms por respuesta, con 7, 14, 27 y 54 cuadros respectivamente. Estas frecuencias son condiciones de prueba.

| Reloj de dibujo | Cuadros revisados | Posiciones exteriores | Cruces detectados | Superposiciones detectadas |
| --- | ---: | ---: | ---: | ---: |
| 15 Hz | 2.520 | 549.728 | 0 | 0 |
| 30 Hz | 5.040 | 1.099.447 | 0 | 0 |
| 60 Hz | 9.720 | 2.120.362 | 0 | 0 |
| 120 Hz | 19.440 | 4.240.718 | 0 | 0 |
| **Total** | **36.720** | **8.010.255** | **0** | **0** |

Se revisaron los volúmenes de colisión registrados en el visor, los segmentos de desplazamiento, los vehículos y la separación entre cuerpos peatonales. Se excluyen los instantes sin presencia exterior y el traslado en ambulancia. Una manga, un sombrero o una hoja pueden sobresalir de esos volúmenes. El ensayo cubre una jornada de una semilla. Ante una pausa, un cambio de época o una interrupción larga se retoma el estado disponible.

En dos secuencias locales a velocidad 24 se contaron 6.648 desplazamientos de campesinos en el exterior que superaron las 0,05 unidades. El visor original hizo 725 cambios sin trayecto interpolado. El fork conservó 6.645 recorridos continuos y tres con tramos separados por pérdida explícita de presencia exterior o por un corte pendiente. En ambas versiones las secuencias ensayadas a velocidades 4 y 8 ya permitían interpolar todos los cambios contabilizados. El [límite original de ocho pasos](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/web/marchas.js#L3-L17) explica por qué acelerar el reloj podía hacer más visibles los saltos incluso en local.

### Qué pasaba con un cuadro lento

Durante un recorrido con el reloj real del navegador, en el paso 1.192 se observaron dos puntos libres de R88 cuyo segmento cortaba una caja de La Vega. El retraso fue de 226 ms. La primera corrección del fork aún dejaba de comprobar esquinas por encima de 150 ms. La comprobación ahora se mantiene en cuadros tardíos, incluidos los ensayados a 226, 480 y 1.200 ms. También se corrigió el [nombre que heredaban los graneros de La Loma y La Vega](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/web/territory.js#L433-L457). En el original ambos podían dar el aviso de colisión «Casa comunal».

Al perder varios cuadros, el visor reparte hasta 200 ms de marcha entre los siguientes. Todas las personas de una respuesta comparten el mismo reloj de presentación. Se descarta el retraso al recibir otro estado o tras una suspensión. En el ensayo adicional con demoras artificiales de hasta 226 ms se contaron 6.948 saltos de más de una unidad antes de activar este reparto y 13 después. Se revisaron 5.744 cuadros y 1.250.891 posiciones exteriores en la variante final, sin cruces ni solapamientos detectados. Ambas variantes ya conservaban las esquinas. Son dos variantes del fork bajo carga artificial. Es posible percibir un salto ocasional.

En otra reproducción local de esas 360 respuestas con el reloj real de Chromium se registraron 9.950 cuadros y 2.174.247 posiciones exteriores. La prueba no detectó cruces, solapamientos ni posiciones sin asignar. Hubo dos desplazamientos superiores a una unidad de mapa entre cuadros. El mayor fue de 1,24 unidades. Estos valores dependen del ritmo del navegador y del escenario.

## Tiendas e interacciones

**La tienda se adjudica a una vivienda existente.** La [regla de las 06:02](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/EMPRESAS.md) y la [apertura de hasta seis comercios](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/empresas.py#L133-L178) asocian el negocio al hogar del titular. No se encontró evidencia de que la apertura crease otra edificación sobre un solar ocupado.

En el paso 1.324 de la semilla 678, día 2 a las 06:04, tenían tienda H2, H31, H32, H42, H91 y H113. El [mueble exterior original](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/web/obras.js#L34-L45) estaba centrado en `y - 0,96`. Coincidía con puntos del [patio que el motor asigna a los familiares](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/Paths.java#L100-L111). Los casos observados fueron R39 en H31, R114 en H91 y R141 en H113.

El [nuevo mostrador](https://github.com/IsaacDev2024/matuya-campo-vivo/blob/682205e/web/tiendas.js) se encaja dentro de la vivienda. Los envases y la bandeja distinguen aceite, leche y huevos. La cantidad expuesta es ilustrativa y es independiente de las existencias y del horario de atención. Al cerrar se restaura la fachada. Se ensayaron los tres productos en las 120 casas, con 360 combinaciones. Se verificaron el espacio de paso, las matrices originales tras el cierre y la igualdad del estado antes y después.

**Interacción a través de la pared.** Desde `(-22.479, -3.660)` frente a H2, el visor original ofrecía ver a R146, que estaba detrás de la casa. La acción ahora comprueba la línea de visión al torso y la cabeza. Un objeto bajo puede dejar visible a la persona. Una fachada opaca la bloquea. También se comprueba la visibilidad al seleccionar una persona con el ratón. En las seis tiendas se abrió la ficha del hogar apropiado con el botón o con `E` y se detuvo el avance en la fachada. En otra comprobación se pudo enfocar a los 304 habitantes exteriores presentes en la muestra.

## Evasión de familiares en el motor original

En una partida temporal de 1.440 minutos, el [registro de observaciones](https://github.com/IsaacDev2024/matuya-campo-vivo/blob/682205e/tests/visor/observaciones.py) comparó las coordenadas de los familiares entre minutos consecutivos antes de dibujarlos. Excluye el bus escolar y los instantes sin coordenadas exteriores. Detectó ocho cambios de posición de seis familiares etiquetados como «En pausa» y dos desplazamientos de más de una casilla en al menos un eje. Una casilla mide 0,5 unidades. Un paso diagonal ordinario queda fuera del recuento.

La [reserva de posiciones en Paths.java](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/Paths.java#L78-L128) ubica primero a los vehículos. Si la casilla anterior está ocupada, `vacancy` puede reubicar al familiar. La referencia para calcular la marcha y el gasto energético se toma después de esa reubicación. En una copia separada se siguieron los pasos intermedios de tres casos.

| Paso | Familiar | Posición inicial | Tras ceder el paso | Posición al cierre | Marcha |
| ---: | --- | --- | --- | --- | --- |
| 528 | R8 | (-6, 6.5) | (-5.5, 6.5) | (-5, 6.5) | Paseando |
| 591 | R136 | (-9, 3.5) | (-9, 3) | (-9, 3) | En pausa |
| 593 | R138 | (-9.5, 2.5) | (-9, 1.5) | (-8.5, 1.5) | Paseando |

En [la corrección del motor](campo/Paths.java) una evasión ocupa el paso del minuto y se registra la marcha. Se cobra el costo ya definido, 0,012 al caminar o 0,035 al correr. Esperar sin moverse mantiene el metabolismo ordinario. Las reservas anticipan la llegada de vehículos. En la repetición con semilla 678 y 105.578 observaciones exteriores, los ocho movimientos etiquetados como pausa y los dos avances de más de media unidad por eje pasaron a cero. Los pasajeros de una misma ruta pueden compartir posición.

## Cómo reproducir la revisión

Con `bash ops/pruebas.sh` se puede verificar en Docker el conjunto del motor y la API seleccionado para el contenedor. Incluye las pruebas de auxilio, gobierno, red vial, rescate y respuesta compacta de `/live`. El contenedor de prueba se ejecuta sin red y usa datos temporales.

Para abrir la aplicación con Docker, desde la raíz de esta revisión se puede usar `docker compose -p matuya-visor up -d --build --wait` y visitar [el visor local](http://127.0.0.1:8770/campo.html). El nombre de proyecto mantiene un volumen propio. Para detener esa instancia se usa `docker compose -p matuya-visor down`.

Las pruebas se realizaron con Python 3.12, JDK 21, Node 24, Playwright, Chromium y WebKit. Para comparar versiones en macOS o Linux se necesita un historial de Git que incluya `e14f224`. Los guiones de `tests/visor` usan partidas temporales y sirven los datos al navegador de forma local.

```bash
# Ejecutar desde la raíz de la revisión que se desea probar.
bash campo/install.sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt flask==3.1.3 waitress==3.0.2 duckdb==2.0.1
python -m playwright install chromium webkit

node --test tests/visor/*.test.mjs
python -m unittest -v
python tests/visor/controles.py
python tests/visor/controles.py --webkit
python tests/visor/fachadas.py
python tests/visor/medir.py --base e14f224
python tests/visor/auxilio.py
python tests/visor/auxilio.py --webkit
python tests/visor/paneles.py
python tests/visor/paneles.py --webkit
python tests/visor/trafico.py
python tests/visor/ventanas.py --rapido
python tests/visor/animacion.py
python tests/visor/animacion.py --webkit
python tests/visor/archivos.py
python tests/visor/archivos.py --webkit
python tests/visor/fluidez.py --base e14f224
python tests/visor/costos.py --visor --chromium
python tests/visor/recorrer.py --irregular
python tests/visor/observaciones.py > pasos-observados.csv
```

Con el ajuste de velocidad del visitante pasaron 307 pruebas de Python, 73 de JavaScript, 32 combinaciones de controles por navegador y 360 combinaciones de fachada y producto. Se comprobaron la ficha de la persona atendida, el trackpad, los gestos táctiles, el recorrido, la repetición y las obras en instancias locales. Los comandos anteriores generan sus propias partidas. Las cifras de series privadas no se reproducen sin sus estados originales. No se incluyen partidas, cuentas ni respaldos en Git.
