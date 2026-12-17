# Rendimiento y aprendizaje de metas

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

[Motor BESA y rendimiento](MOTOR.md) · [Diseño de aprendizaje individual y colectivo](APRENDIZAJE.md)

Este documento propone la siguiente extensión. El [selector actual](EBDI.md) tiene un catálogo fijo. La primera versión ya está disponible en el motor adaptativo.

## Qué conviene optimizar primero

En [Live.java](Live.java) cada trabajador recibe un evento React y se espera su respuesta antes de reservar parcelas para el siguiente. La guardia recorre las parcelas para detectar urgencias y, si corresponde, las recorre para elegir destino. En el corte de 298 trabajadores y 270 parcelas esto representa hasta 160.920 iteraciones de esos dos bucles por minuto, antes de contar otros cálculos. Hay retornos tempranos. El selector [Ebdi.java](Ebdi.java) recibe unas pocas opciones en la franja de tarde. BESA proporciona agentes y guardias. La política de puntuación y el orden de despacho son decisiones de Matuya.

1. Medir por fase los tiempos p50 y p95, el uso de CPU por proceso, el número de propuestas, las selecciones efectivas y el tamaño de los mensajes. Separar serialización, espera, cómputo Java, rutas, copia de estado e historia SQLite.
2. Conservar la intención mientras siga siendo válida. Encolar una nueva deliberación cuando cambie una condición relevante, venza un plazo, se termine una tarea o llegue una interrupción. Hambre, sueño, cuidados y emergencias conservan comprobación por minuto. Precalcular el próximo cruce de un umbral solo cuando se conozca su dinámica.
3. Indexar parcelas por distrito, titular, hogar, empleo y permiso. Invalidar índices al cambiar arriendo, cercado, alerta, cosecha o tenencia. Mantener el orden actual al desempatar. Evitar preparar ofertas para agentes que van a descartarlas por un compromiso conocido.
4. Enviar diferencias de estado al puente y reconstruir una copia completa al reiniciar. Si se paraleliza el cálculo, separar propuestas de la reserva ordenada de posiciones, recursos y dinero. Comparar con la trayectoria exhaustiva y comprobar que ningún recurso se asigne dos veces.

## Cómo aprender una meta

Separar tres operaciones. Aprender una preferencia cambia el peso de una meta existente. Aprender un plan añade una secuencia de acciones para llegar a un resultado conocido. Una meta emergente introduce un estado deseado medible que el catálogo no contenía. Antes de crearla, buscar equivalencias entre predicado, población y horizonte.

**Ejemplo de hipótesis.** Varias familias registran faltantes de alimentos después de lluvias intensas. Una familia podría proponer mantener una reserva comestible de dos días antes del próximo periodo de riesgo. La reserva se calcula con existencias aprovechables y consumo esperado de sus integrantes. Se ensayan opciones existentes de autoconsumo, venta de excedentes y colaboración. Para una reserva comunitaria compartida harían falta también reglas nuevas de custodia, derechos de retiro y contabilidad.

- El agente conserva episodios con situación percibida, necesidad insatisfecha, acciones accesibles, costo, resultado y oportunidad perdida. Se usan observaciones locales con procedencia conocida.
- En el cierre diario se buscan discrepancias repetidas y secuencias que preceden a una mejora. Se generan candidatos a partir de variables observables, comparadores, umbrales y plazos acotados. Cada candidato incluye criterio de éxito, caducidad, costo límite, UID proponente y episodios de origen.
- En una réplica se contrasta el candidato frente a la conducta anterior con semillas pareadas. Se miden déficit, carga de cuidados, ingreso, asistencia escolar y distribución del beneficio por hogar. Una correlación histórica solo justifica ensayar el candidato.
- En el agente se conservan pocos candidatos activos por necesidad. La experiencia puede actualizar su beneficio esperado con una media móvil y penalizar costos, riesgo y evidencia escasa. Una meta aprendida no desplaza las obligaciones de supervivencia, escuela ni cuidados.
- Otro agente solo conoce una propuesta por un encuentro, mensaje o reunión. La confianza influye en probarla y su resultado local en conservarla. Una práctica colectiva exige adopción efectiva en hogares distintos. Las decisiones institucionales requieren el mecanismo de votación y su presupuesto.
- Guardar cada versión, autores, motivos, adopciones, rechazos, abandono y resultados. Mantener un catálogo separado de las 41 metas de referencia y un control para desactivar la extensión. Ninguna propuesta puede crear dinero, recursos, competencias ni ejecutar código arbitrario.

**Protocolo experimental.** Comparar catálogo fijo, aprendizaje individual y aprendizaje con difusión social a partir de las mismas réplicas. Medir por día aparición, persistencia, diversidad, hogares alcanzados, tiempo hasta adopción, abandonos y distribución del bienestar. Publicar las diferencias por semilla y la incertidumbre. Una práctica difundida puede perjudicar a una minoría o desaparecer al cambiar el clima.

## Medición inicial

[Perfil reproducible en Docker](../ops/perfil_ebdi.py). El ensayo lee una copia de world.json, sitúa el reloj en la tarde del día siguiente y calienta 12 pasos antes de medir 60 minutos simulados desde las 16:00. La serie alterna activado, desactivado, desactivado y activado. Usa el mismo origen para cada ejecución, sin historia SQLite, clientes web ni guardado periódico. El servicio real seguía en marcha. Se puede repetir con una copia en un directorio de pruebas.

```sh
docker run --rm -i --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$PWD/copia:/snapshot:ro" matuya-ensayo python - < ops/perfil_ebdi.py
```

Imagen e2d4af3d878d, 450 habitantes, 298 trabajadores, 135 hogares, 270 parcelas. Todos los tiempos en segundos por 60 pasos.

| eBDI | Tiempo transcurrido | CPU Python | CPU Java | Puente completo | Propuestas enviadas |
|---|---:|---:|---:|---:|---:|
| Sí | 9,903 | 7,042 | 4,33 | 3,963 | 751 |
| No | 9,989 | 7,173 | 4,05 | 3,970 | 0 |
| No | 10,095 | 7,250 | 4,34 | 3,982 | 0 |
| Sí | 10,378 | 7,448 | 4,33 | 4,055 | 751 |

La media de tiempo fue 10,14 s con el módulo frente a 10,04 s sin él. Las medias de CPU combinada fueron 11,57 y 11,41 segundos de procesador. Las CPU se suman entre procesos y pueden superar el tiempo transcurrido. El puente incluye comunicación, todas las guardias y esperas, y se solapa con el cómputo de ambos procesos. Las propuestas cuentan conjuntos de alternativas enviados, incluidos reintentos. No son elecciones ejecutadas.

Las cuatro funciones Python instrumentadas de eBDI sumaron 79,6 y 72,6 ms en las corridas activas. El cálculo Java de la elección no se aisló. El interruptor deja en funcionamiento BESA, los planes semanales y el selector agrícola. Cambiarlo también puede cambiar trayectorias. Dos réplicas por condición con rangos solapados no permiten atribuir el costo del servidor al selector ni establecer equivalencia de rendimiento.
