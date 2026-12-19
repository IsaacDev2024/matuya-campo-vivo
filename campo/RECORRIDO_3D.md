# Recorrido 3D por Matuya

[Movilidad BESA y seguimiento de personas](MOVILIDAD.md) · [Paseo diurno en 3D](https://wps.jairoserrano.dev/paseo.html)

[Entrar a pie](https://wps.jairoserrano.dev/campo.html?camera=walk) · [Comparar generaciones](https://wps.jairoserrano.dev/generaciones.html)

Para probar la [escala de calle](../ESCALA_VISOR.md) con [Docker](DOCKER.md), abre [el campo local](http://127.0.0.1:8770/campo.html) o [el paseo local](http://127.0.0.1:8770/paseo.html).

## Cómo recorrer el pueblo

En el selector de cámara elige **A pie · FPS**. Se toma el punto de interés de la cámara anterior y se busca un punto de inicio libre en sus proximidades. En Explorar puedes saltar a un lugar conocido. La cámara estratégica conserva la vista cenital y 3D libre permite orbitar.

| Acción | Teclado y ratón | Pantalla táctil |
| --- | --- | --- |
| Caminar | W, A, S y D o flechas | Palanca izquierda o flechas |
| Correr | Mantener Mayús al caminar | Desplazamiento normal |
| Mirar | Clic sobre el escenario y mover el ratón. Esc lo libera | Arrastrar o usar los controles de giro |
| Acercar | Rueda | Pellizcar |
| Saltar | Espacio | Saltar |
| Consultar | Centrar la mira y pulsar E | Tocar el botón junto a Saltar |

En **Enfoque y capas** se pueden invertir por separado el desplazamiento y el giro. Ambas opciones vienen activadas y se guardan en este navegador. Con desplazamiento invertido, W o ↑ retroceden, S o ↓ avanzan, A o ← llevan a la derecha y D o → a la izquierda. La inversión del ratón y teclado es independiente de la pantalla táctil. Las flechas en pantalla siguen siempre el sentido indicado.

### Trackpad del portátil

En Estratégica el arrastre con clic mantiene el terreno bajo el puntero, independientemente de la inversión de teclado o ratón en 3D. Deslizar dos dedos mueve el mapa y pellizcar acerca o aleja alrededor del puntero. El botón derecho conserva el giro. Para acercar o alejar el mapa alrededor del puntero, mantén pulsada ⌘ en Mac o Ctrl y gira la rueda o arrastra el ratón en vertical.

En **Enfoque y capas → Estratégica** elige Trackpad natural, Trackpad inverso o Ratón · zoom. La opción inversa afecta al deslizamiento de dos dedos. La opción Ratón utiliza la rueda para acercar o alejar. El navegador conserva la preferencia. El valor inicial es Trackpad natural en Mac y Ratón en otros sistemas, porque los eventos de rueda por sí solos no permiten identificar el dispositivo con certeza.

### Pantalla táctil

- **Estratégica**. Arrastra el terreno con un dedo. Con dos dedos puedes pellizcar, trasladar y girar a la vez. El punto bajo el centro de los dedos se mantiene fijo salvo al alcanzar los límites del mapa.
- **3D libre**. Un dedo orbita alrededor del foco. Dos dedos permiten desplazar y acercar la cámara.
- **A pie**. Arrastra la palanca izquierda para avanzar, retroceder o caminar de lado. La velocidad depende de la distancia al centro. Con otro dedo sobre la escena mira en la dirección del gesto. Puedes caminar y mirar a la vez. Al levantar el pulgar se detiene el movimiento. En Enfoque y capas puedes reemplazar la palanca por flechas. El zoom y el salto se conservan.

Si el navegador no permite capturar el ratón, arrastra para mirar. Para recuperar el teclado tras editar un campo, toca el escenario. La barra de duración se oculta durante el recorrido. Cambia de cámara para volver a verla. En Enfoque y capas puedes activar o desactivar las flechas.

**Qué hace E.** Cerca de una persona abre su retrato. En una vivienda muestra la familia. En un servicio abre su panel y, mirando al suelo de una parcela cercana, la selecciona. La interfaz indica el objetivo antes de confirmar. El observador no se registra como habitante, no altera la agenda de los agentes y no efectúa compras ni intervenciones mediante E. Las interacciones con edificios muestran datos de la institución desde el exterior.

## Habitantes y retratos

En **Habitantes 3D** se puede alternar entre una muestra de etapas presentes en el censo, los miembros de un hogar y una persona. El selector permite acceder a cualquier identidad. Arrastra para girar, pulsa una figura para seleccionarla, abre Ficha para auditarla o Ver en mapa para enfocar su ubicación al instante de la consulta. En Generaciones se utiliza el corte elegido. La galería representa un instante y reúne personas que podrían estar en distintos lugares.

Los modelos usan geometrías generadas en Three.js, materiales compartidos y variantes estables por identificador. Se diferencian tamaño, proporción de cabeza y cuerpo, pelo, ropa, accesorios y postura del bebé. Los rasgos gráficos son ilustrativos. No se infieren ingresos, ocupación ni características psicológicas a partir de la apariencia.

Los trabajadores se muestran en sus coordenadas simuladas cuando están en el exterior. Con caminos y evasión activos se usan las posiciones de los agentes domésticos. En los cortes anteriores se representan las actividades junto a casa o en la escuela. Durante el sueño o cuando alguien está dentro, su retrato sigue disponible en la galería. Las figuras no simulan recorridos interiores.

## Implementación y límites

- [personajes.js](../web/personajes.js) crea el cuerpo articulado y su silueta simplificada. [household-models.js](../web/household-models.js) sitúa a la población doméstica y [campo.js](../web/campo.js) interpola el movimiento laboral. [multitud.js](../web/multitud.js) agrupa las figuras por geometría y usa la altura proyectada para asignar hasta 32 esqueletos detallados. El seguimiento y las bicicletas tienen prioridad. Desde lejos se dibujan formas más sencillas.
- [retratos.js](../web/retratos.js) comparte los mismos modelos entre el mapa y Generaciones. Usa un visor independiente con renderizado al cambiar la selección, el tamaño o el ángulo.
- [territory.js](../web/territory.js) agrupa por sectores los detalles de vegetación, ventanas, puertas y mercado. Se activan al superar 27 píxeles por unidad en el centro de cada grupo. Las plantas de parcelas mantienen su propio control de distancia y crecimiento.
- [navigation.js](../web/navigation.js) controla mirada, salto y desplazamiento. En la [escala de calle](../web/medidas.js) el visitante camina a 2,4 m/s y corre a 5,6 m/s. Estas velocidades solo afectan a la cámara A pie. El impulso del salto se calcula para subir 39 cm con una aceleración de 9,80665 m/s². La marcha se calcula independientemente del reloj agrícola. [caminata.js](../web/caminata.js) resuelve las interacciones cercanas por dirección y distancia. Para elegir personas y hogares se comprueba también la línea de visión. Los grandes puntos de interés y las parcelas se siguen eligiendo por dirección y proximidad.

## Colisiones y formas

En A pie, cuando un paso se bloquea, aparece el nombre del obstáculo junto a la mira. [colisiones.js](../web/colisiones.js) representa al visitante como un cilindro de radio 0,10 y altura 0,55 en el mapa, equivalentes a 32 cm y 1,76 m a escala de calle. Utiliza una cuadrícula espacial de dos unidades, desplazamientos parciales de máximo 0,045 y resolución por eje para deslizarse por una pared. El salto comprueba tanto superficies de aterrizaje como techos. Se mantiene un margen exterior de seis unidades. Las cámaras de inspección libre y estratégica pueden atravesar el escenario.

Las cajas y los postes se registran durante la construcción del pueblo, con volúmenes rectangulares y circulares. Las superficies inclinadas se aproximan por su caja envolvente. Las cercas utilizan las matrices de postes y travesaños de [estates.js](../web/estates.js). Si se retira una cerca se libera el paso. La abertura entre postes permite entrar caminando y el salto permite salvar obstáculos bajos. Se actualiza la posición de las personas exteriores antes de mover la cámara. Si un agente se acerca hasta ocupar el espacio del visitante, se permite retroceder para salir. La [separación entre habitantes](../web/separacion.js) se calcula aparte. Ninguna corrección de la cámara modifica la movilidad de BESA. Las hojas, los cultivos y las decoraciones pequeñas no son obstáculos sólidos.

Los hogares tienen cinco variantes de construcción. Se distinguen la casa con chimenea, el corredor con postes, el balcón de dos pisos, la azotea con tanque y la fachada de tablas con buhardilla. La escuela tiene pórtico a dos aguas y el puesto de salud una terraza y marquesina. Las variantes se asignan con el identificador y el entorno rural o urbano. Son decisiones visuales sin efecto en los indicadores de patrimonio. Se puede enfocar un hogar con el parámetro home, por ejemplo [H3 en un corte diurno](https://wps.jairoserrano.dev/campo.html?home=3&tick=270960) mientras ese corte esté disponible. El enlace [H3 en vivo](https://wps.jairoserrano.dev/campo.html?home=3) usa el reloj actual.

Los personajes usan proporciones, peinados, sombreros, gorras, ruanas, petos, delantales, chalecos, gafas, bolsos y botas combinados por identidad. Se comparten las mismas variantes en el mapa y los retratos.

## Verificación

Abrir el mapa en una sesión autenticada. Comprobar que los retratos coinciden por uid entre mapa y Generaciones, seleccionar un bebé y un adulto mayor, alternar Hogar e Individual y girar. En A pie, caminar, saltar y mirar. Elegir Alcaldía, cambiar a Parcelas y pulsar E mirando la fachada. Debe reabrir Sociedad con la Alcaldía sin trasladar la cámara. Repetir con flechas táctiles y pantalla estrecha. Volver a Estratégica y revisar que reaparezcan el tiempo y las capas.


[verificar_recorrido.py](../ops/verificar_recorrido.py) ejecuta pruebas de lectura con Playwright y Chrome. Usa las variables de entorno MATUYA_URL, MATUYA_USER y MATUYA_PASS. Comprueba el avance contra la fuente y la marcha atrás en el mapa. En piezas de prueba independientes revisa la abertura de la cerca, los travesaños, un poste, el salto, el retiro de la cerca, el deslizamiento, el bloqueo en el aire, el aterrizaje, el techo, la presencia y la retirada de una persona.
