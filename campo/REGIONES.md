# Matuya · Un pueblo y su entorno rural

## Recorrer el territorio

**Vista general** encuadra el mapa completo. Usa **Explorar → Plaza mayor** para ver la fuente, los jardines, el mercado y la alcaldía. **Casco urbano** muestra las manzanas residenciales. En **Enfoque y capas → Zona** puedes ir al centro o a los cultivos del norte, sur, oriente y occidente. Arrastra para desplazarte, gira con el botón derecho y acerca con la rueda, un gesto de pinza o doble clic. El minimapa acepta clics. **Enfoque y capas → Parcela** selecciona P1 a P270 y centra la cámara. La ficha de un agente lleva a su posición y el selector de familia lleva a la vivienda.

**Solo el centro de la vista** mantiene el suelo y los caminos como referencia. Oculta parcelas y agentes cuyo centro queda fuera del 76 % central de cada eje y recorta la geometría de edificios y árboles en ese borde. Puedes apagar etiquetas, plantas 3D o personas independientemente. Los cambios visuales son locales a cada navegador y los agentes siguen tomando decisiones.

El visor ortográfico calcula píxeles CSS por unidad a partir de la altura y el zoom. Por debajo de 8 se ocultan las personas. Desde 20 se instancian los cultivos visibles y se habilitan sombras. Las etiquetas individuales aparecen desde 25 y las de hogares desde 42. Se conservan los modelos de cultivos visitados hasta que cambia la siembra. El servidor sigue enviando el estado regional, excepto los vectores privados de memoria.

## Modelo experimental

El escenario sintético tiene 300 campesinos y 150 familiares. De las 120 viviendas, 108 están en el casco urbano y 12 se intercalan entre los cultivos. Hay una plaza, un mercado, una alcaldía, una casa comunal, un puesto de salud, una escuela, un templo, una cancha y dos cooperativas. Los encuentros vecinales de los domingos se realizan en la plaza. Se conservan los presupuestos, los cupos y las reglas de participación.

El módulo town.py genera anillos cuadrados concéntricos. El casco urbano ocupa 56 × 56 unidades. Cinco anillos de celdas de 5,6 unidades de lado alojan las 270 parcelas y las 12 casas rurales. El terreno mide 124 × 124 con bordes y cauce. Los cuatro lados se amplían por igual al generar un plano de mayor capacidad. La vista en perspectiva oblicua puede acortar visualmente el eje vertical. No se agregan terrenos automáticamente durante la partida.

Los seis grupos de trabajo se conservan para organizar la contratación, los contactos y las alertas. Todos usan el mismo pueblo. Los hogares se ordenan por orientación para acercarlos a sus zonas de cultivo. Los desplazamientos siguen trayectorias directas, por lo que un agente puede atravesar una construcción. Los caminos son visuales. La geometría y la proporción de casas rurales son supuestos del escenario.

La migración del antiguo mapa de seis sectores reasigna coordenadas una sola vez. Mantiene los identificadores, las familias, los saldos, la propiedad, los cultivos y la memoria de parcelas. Un agente con parcela en foco se ubica en ella. Los demás parten de sus viviendas. El marcador town evita reubicar a los agentes en reinicios posteriores.

## Operación

Compose usa CAMPO_POPULATION=50 como censo semilla y CAMPO_EXPAND=300 para ampliar una sola vez. Con CAMPO_EXPAND=0 se puede iniciar un escenario clásico de 1 a 50 personas en un volumen nuevo. La migración exige exactamente 50 agentes, 20 hogares y 45 parcelas. La presencia de regions impide repetirla incluso tras retirar agentes. El máximo ampliado es 300. Cambiar el parámetro no reduce un mundo ya ampliado.

Antes de migrar, detén el servicio y respalda world.json e history.sqlite en conjunto con la imagen anterior. Para revertir, detén el servicio, restaura ambos archivos con sus permisos y arranca la versión anterior. Se perderán los avances posteriores a la copia. Nunca conectes dos simulaciones al mismo volumen en escritura.

El salto horario del escenario ampliado avanza en lotes de dos minutos, puede detenerse y respeta la pausa previa al completar el salto. La velocidad seleccionada es un objetivo. En una copia aislada con historial y sin renderizado, 1440 pasos tardaron 66,55 s con pico de memoria del contenedor de 246 MiB. El rendimiento en vivo depende de carga, clientes y persistencia. Comprueba el medidor del servidor. La prueba de migración y reinicio está en test_regions.py.
