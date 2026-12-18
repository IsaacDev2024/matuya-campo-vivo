# Matuya · Revisión del visor 3D

El objetivo es que se pueda recorrer el campo, seguir a los habitantes y examinar los comercios con menos tirones. Este fork parte de [Matuya de Jairo Serrano, revisión ad9ab3e](https://github.com/jairoserrano/matuya-campo-vivo/tree/ad9ab3e). La implementación revisada se puede consultar en el [código del visor](https://github.com/IsaacDev2024/matuya-campo-vivo/tree/682205e/web) y en la [comparación de archivos](https://github.com/IsaacDev2024/matuya-campo-vivo/compare/ad9ab3e...682205e).

Los cambios de ejecución están en `web/`. Fuera del visor hay pruebas y documentación. Se conservan el motor Java/BESA, la lógica de Python, el reloj, las posiciones registradas, la economía, los contratos, los experimentos, el historial, los datos y las rutas del servidor. La instancia pública sigue siendo la del proyecto original.

## Qué se ve en vivo

El reloj del mundo corre en el servidor. En una partida en vivo, `/live` entrega estados sucesivos y, cuando están activos los caminos y la evasión, [hasta ocho posiciones recientes por habitante exterior](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/live.py#L610-L624). El navegador dibuja los instantes intermedios. El dato de un habitante en su ficha y su posición dibujada pueden diferir brevemente por la interpolación y por un rodeo visual. Para medir una trayectoria científica se debe consultar el estado o el historial del modelo.

La repetición y los cortes históricos muestran instantes guardados. Una partida local tiene sus propios habitantes, reloj y archivos. El panel de recursos consulta la máquina que sirve la partida. Sus valores en una instancia remota no permiten diagnosticar la memoria del computador que está mirando el mapa.

## Cambios que se pueden probar

- **Campo y ciudad.** Las parcelas comparten geometría y texturas. El visor elige cuánto detalle necesita cada grupo de objetos según su tamaño en pantalla. Conserva el cultivo y su etapa desde lejos. Al acercarse aparecen surcos, hojas y figuras articuladas. El horizonte, la luz, las sombras, los chorros de la fuente y la altura del suelo se calculan en el navegador.
- **Noche.** Un mapa de luz de 256 × 256 acumula la contribución de los faroles fijos. En la partida revisada hay 13. Dos luces dinámicas cercanas y los halos complementan ese mapa. Las entradas reciben luz cálida en función de las ventanas encendidas y los horarios existentes. El reloj del modelo sigue determinando la hora del día.
- **Cámaras y accesibilidad.** Se mantienen Estratégica, 3D libre y A pie. Sobre el mapa, `⌘` en Mac o `Ctrl` con la rueda acerca o aleja alrededor del puntero. En Estratégica se puede mantener la misma tecla y arrastrar en vertical con el botón principal. Los paneles conservan el desplazamiento normal. En A pie se puede usar `E` o pulsar el botón de interacción.
- **Controles.** Cámara y seguimiento tienen contornos y espacios independientes, igual que Explorar y Vista general. Las flechas tienen 11 px de margen lateral en escritorio y 8 px en pantallas pequeñas. Se conserva el selector nativo para el teclado y el modo de contraste forzado. Saltar e interactuar tienen áreas de pulsación separadas. Los rótulos se reparten el espacio y dan prioridad a la persona seguida.
- **Movimiento.** El visor aprovecha las muestras recientes, conserva giros pendientes y separa los tramos cuando se indica que alguien está dentro de una construcción. Comprueba el segmento completo frente a obstáculos, usa un rodeo local acotado cuando hace falta y vuelve de forma progresiva al recorrido tras ceder el paso. La figura de un vehículo y su volumen de colisión se actualizan juntos.
- **Carga.** Se agrupan piezas repetidas para enviarlas a la GPU juntas. El búfer 3D ajusta su resolución tras carga sostenida, sin cambiar el tamaño de los textos. La cámara y los paneles siguen disponibles en pausa. Una pestaña oculta deja de consultar el estado y de dibujar el mundo.
- **Red.** Se reutiliza la respuesta inicial y su versión. Las lecturas se serializan, admiten el `204` existente y se espacian al fallar. En un ensayo local sin cambios, el contenido comprimido de `/live` en el arranque pasó de 268.798 a 134.399 bytes. Se comprobó la recuperación tras un `503` simulado. El ahorro de ese arranque no se puede aplicar a todo el tráfico de una sesión.

## Qué se midió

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

## Dos preguntas para el autor del modelo

En una partida temporal de 1.440 minutos, el [registro de observaciones](https://github.com/IsaacDev2024/matuya-campo-vivo/blob/682205e/tests/visor/observaciones.py) comparó las coordenadas de los familiares entre minutos consecutivos antes de dibujarlos. Excluye el bus escolar y los instantes sin coordenadas exteriores. Detectó ocho cambios de posición de seis familiares etiquetados como «En pausa» y dos desplazamientos de más de una casilla en al menos un eje. Una casilla mide 0,5 unidades. Un paso diagonal ordinario queda fuera del recuento.

La [reserva de posiciones en Paths.java](https://github.com/jairoserrano/matuya-campo-vivo/blob/ad9ab3e/campo/Paths.java#L78-L128) ubica primero a los vehículos. Si la casilla anterior está ocupada, `vacancy` puede reubicar al familiar. La referencia para calcular la marcha y el gasto energético se toma después de esa reubicación. En una copia separada se siguieron los pasos intermedios de tres casos.

| Paso | Familiar | Posición inicial | Tras ceder el paso | Posición al cierre | Marcha |
| ---: | --- | --- | --- | --- | --- |
| 528 | R8 | (-6, 6.5) | (-5.5, 6.5) | (-5, 6.5) | Paseando |
| 591 | R136 | (-9, 3.5) | (-9, 3) | (-9, 3) | En pausa |
| 593 | R138 | (-9.5, 2.5) | (-9, 1.5) | (-8.5, 1.5) | Paseando |

1. ¿Apartarse de un vehículo debe consumir el paso de ese minuto o se permite caminar inmediatamente después?
2. ¿La etiqueta «En pausa» y el cálculo de energía describen la decisión de caminar o todo desplazamiento físico, incluida la reubicación?

Son decisiones de modelado pendientes de criterio del autor. El fork conserva ambas reglas. También se observaron coordenadas compartidas de pasajeros durante una ruta escolar. El vehículo explica esa coincidencia.

## Cómo reproducir la revisión

Para abrir la aplicación con Docker, desde una copia de este fork se puede usar `docker compose -p matuya-visor up -d --build --wait` y visitar [el visor local](http://127.0.0.1:8770/campo.html). El nombre de proyecto mantiene un volumen propio. Para detener esa instancia se usa `docker compose -p matuya-visor down`.

Las pruebas se realizaron con Python 3.12, JDK 21, Node 24, Playwright, Chromium y WebKit. Para repetirlas en macOS o Linux se necesita el historial de Git que incluye `ad9ab3e`. Los guiones de `tests/visor` usan partidas temporales y sirven los datos al navegador de forma local.

```bash
git clone https://github.com/IsaacDev2024/matuya-campo-vivo.git
cd matuya-campo-vivo
bash campo/install.sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt flask==3.1.3 waitress==3.0.2
python -m playwright install chromium webkit

node --test tests/visor/*.test.mjs
python -m unittest -v
python tests/visor/controles.py
python tests/visor/controles.py --webkit
python tests/visor/fachadas.py
python tests/visor/medir.py --base ad9ab3e
python tests/visor/recorrer.py --irregular
python tests/visor/observaciones.py > pasos-observados.csv
```

Pasaron las 203 pruebas de Python del proyecto, las 30 de JavaScript del visor y 32 combinaciones de tamaño, puntero y controles en cada navegador. En una instancia aislada se verificaron además el trackpad, los gestos táctiles, el recorrido, la repetición, las obras, los paneles y el editor. Las pruebas operativas de `ops/` tienen destinos preconfigurados. Para esta revisión se dirigieron expresamente a una instancia temporal en `127.0.0.1`.
