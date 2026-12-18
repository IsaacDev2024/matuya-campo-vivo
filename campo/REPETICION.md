# Entrega 31 · Cámara lenta, actividades y costumbres

[Última hora simulada](https://wps.jairoserrano.dev/campo.html?replay=last) · [Ejemplo conservado del día 385](https://wps.jairoserrano.dev/campo.html?replay=plaza) · [Costumbres por sector](https://wps.jairoserrano.dev/estudio.html?view=community)

## Cómo observar un fenómeno

1. Abre **Repetición** desde Campo. Solo se hacen lecturas. La sesión tiene un reloj independiente y abre el episodio en pausa.
2. Elige un suceso en **Explorar fenómenos**. Se solicitan hasta 20 minutos anteriores y 40 posteriores. También puedes elegir el pico de asistencia de un día o escribir dos pasos en **Recortar episodio**. Los extremos se incluyen.
3. Selecciona una persona. La cámara la sigue cuando se conoce su ubicación exterior. La ficha muestra actividad, motivo, regla cuando existe, energía y parcela. La vivienda sirve de referencia si no se registró una posición exterior.
4. Usa los botones de un minuto, el control de tiempo o la reproducción en bucle. A 1× pasa un minuto simulado por segundo real. A 0,1× cada minuto dura diez segundos. El control superior permite volver al mundo vivo.
5. **Copiar enlace** conserva intervalo, minuto actual, persona seleccionada y velocidad para episodios recientes. **Guardar episodio** conserva el intervalo completo como JSON. **Abrir archivo** verifica su huella y lo procesa en el navegador sin subir el archivo. Empieza en el primer minuto. La vista y el ángulo se pueden cambiar libremente. El visor necesita acceso a los módulos web de la aplicación.
6. El tablero **Comunidad** muestra las costumbres de cada sector. En la ficha personal, **Mi noche** indica la contribución de la costumbre a la puntuación de la invitación.

El ejemplo permanente abarca los pasos 553681 a 553741 del día 385, de 20:01 a 21:01. En el minuto 20 del deslizador, a las 20:21, se observaron 11 participantes en la plaza y 7 en el café. Incluye la población simulada de entonces. El fichero protegido en el servidor ocupa unos 403 KiB comprimidos. Su ubicación es `plaza-385.json.gz` junto al archivo del mundo. Es opcional para otras instalaciones y se excluye de Git.

Huella del contenido del ejemplo

```
172e647eceaacecb33524b9ddd8cfe4d0173a62847a9ef98cde41db9362de449
```

## Qué reproduce

[El registrador](replay.py) toma una muestra al final de cada minuto calculado, tras las acciones, los encuentros y las liquidaciones. Guarda el UID, edad, sexo, hogar, coordenadas exteriores redondeadas a tres decimales, actividad, motivo, energía, regla, marcha, parcela y efecto. Incluye cultivos, crecimiento, sequedad, ocupación de los lugares nocturnos y sucesos del módulo social. El mapa de referencia cambia cuando cambia la revisión del pueblo o el tamaño de su estructura.

[El visor](../web/replay.js) usa esas muestras. Solo interpola desplazamientos inferiores a 1,6 unidades entre dos posiciones exteriores conocidas. Las posturas intermedias, la brisa, la iluminación, los objetos de mano y la representación de la huerta en el patio son ilustraciones procedimentales. El registro no incluye todas las rutas de vehículos, las colisiones intermedias, el estado interno completo de BESA, los objetos editables ni las trayectorias físicas de las herramientas. La asistencia a clase se cuenta aunque el alumno esté en el interior.

[Los gestos](../web/gestos.js) se aplican en vivo y en la repetición al observar de cerca. El riego utiliza una regadera y gotas en caída. Hay lupa para inspección y revisión, azada en la huerta y canasta en la recolección. La resiembra representa la renovación automática del cultivo tras cosechar. Los saltos, pelota y cometa son variantes visuales de juego, exploración y cancha. Las hojas se doblan con la altura y conservan las raíces ancladas. Se mantiene la representación simplificada a distancia.

La huella SHA-256 cubre los bytes UTF-8 del objeto `data` serializado, sin normalizar espacios ni números. El archivo incluye el esquema de filas en `fields`, la semilla por mapa, los mapas únicos y la secuencia de minutos. Modificar los datos rompe la verificación. Alguien con capacidad para reemplazar archivo y huella podría recalcularla. Para comprobar procedencia se necesita conservar una referencia independiente.

**Alcance científico.** Una repetición permite revisar la misma evidencia. Para volver a ejecutar el modelo o modificar una variable se necesita además un estado inicial completo, versión del código, parámetros, secuencias aleatorias e intervenciones del operador. El JSON del visor no sustituye ese estado. Para experimentos pareados existe [el comparador de escenarios](../ops/comparar_pueblo.py). El siguiente paso recomendado es poder iniciar una rama aislada desde un estado completo asociado al episodio y comparar con la trayectoria observada.

## Emergencia colectiva y evolución histórica

Cada mediodía [pueblo.traditions](pueblo.py) revisa la última noche una sola vez. Para cada sector y lugar se cuentan visitantes adultos del grupo laboral, presentes al menos diez minutos y sin turno en el lugar. Se divide por el número de trabajadores adultos presentes del sector al cierre. La tendencia se actualiza con `T = 0,75 T anterior + 0,25 visitantes / población`. Se conservan catorce noches. Una transición por encima o por debajo del 5 % se anota como cambio de costumbre. Es un umbral experimental.

[La asignación de invitaciones](ritmos.py) añade `mín(0,22, 1,5 T)` a la prioridad del lugar para personas del sector. La respuesta individual sigue en BESA y depende del estado del agente. Resulta posible que una práctica gane fuerza, se estabilice o desaparezca. Para estudiar el efecto, desactiva **Costumbres del sector** en una copia de comparación. La regla no demuestra la existencia de una tradición real en una población colombiana.

El índice reconoce aperturas, cierres, pasos por cinco asistentes en puestos o diez en escuela, ejemplos de acciones cada quince minutos y eventos sociales. Los resúmenes diarios muestran el primer pico simultáneo y la suma de asistencias minuto a minuto. Una persona presente 20 minutos aporta 20 minutos-persona. El día de instalación, el día corriente y los periodos de registro interrumpido pueden tener cobertura parcial.

## Almacenamiento, API y pruebas

- **Series horarias sociales** controla también la captura detallada. Los minutos anteriores al despliegue conservan los cortes originales del archivo. No se inventan minutos faltantes.
- SQLite conserva minutos comprimidos en `rep_minuto`, mapas deduplicados en `rep_mapa` y máximos y acumulados en `rep_dia`. La limpieza horaria conserva aproximadamente 72 horas simuladas de detalle y 90 días de resúmenes. En una muestra de 1.014 minutos se observaron unos 9 KB comprimidos por minuto, equivalentes a unos 39 MB de contenido en la ventana de detalle, sin índices, páginas SQLite ni copias. Si el servidor vuelve a un guardado anterior, se retiran los minutos posteriores de esa rama y se recalculan sus totales del día.
- `GET /replay` devuelve disponibilidad, marcas y resúmenes. `GET /replay?start=553681&end=553741` devuelve hasta 121 muestras consecutivas. Intervalos inválidos o futuros producen 400. Un hueco produce 404. `GET /replay/example` sirve el ejemplo conservado si está instalado. El archivo se trata como información privada porque permite estudiar identidades simuladas individuales.
- [Pruebas de registro y API](../test_replay.py) cubren continuidad, reanudación, limpieza, cambios de mapa, huella, rechazo de escritura y actualización colectiva. [Prueba de navegador](../ops/verificar_replay.py) comprueba lectura, pausa, exportación, reapertura y rechazo de un archivo alterado con las variables de entorno de acceso de las demás pruebas web.
