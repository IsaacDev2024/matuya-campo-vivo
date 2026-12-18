# Contraste de campo del laboratorio social

Este documento es un protocolo de trabajo pendiente. No contiene respuestas reales. La simulación describe mecanismos hipotéticos. Las entrevistas deben hacerse con consentimiento y sin recoger nombres, direcciones, teléfonos, ubicación precisa o identificadores de predios. Hay que evitar que una combinación de respuestas permita reconocer un hogar pequeño.

## Propósito y selección

Contrastar el mecanismo de decisión con experiencias de personas adultas. Buscar deliberadamente hogares del centro y de zonas dispersas, con y sin títulos, incluyendo quienes usan terrenos mediante arriendo o acuerdos familiares. No convertir esta selección intencional en una estimación de prevalencia. Reservar parte de las observaciones para contrastar la versión ajustada.

## Conversación

Presentar primero la situación sin describir lo que hizo el agente. Después, mostrar la traza de la decisión. Distinguir el orden de las acciones de su duración y costo.

| Situación | Pregunta abierta | Registro comparable |
|---|---|---|
| Ningún adulto disponible para el cuidado | ¿Quién podría ayudar y cómo se acuerda la devolución del favor? | Relevo, relación, tiempo efectivo y compromiso posterior |
| Aviso de un tercero pendiente de confirmar | ¿A quién consultaría antes de dejar su actividad y qué cambia si esa persona se equivocó anteriormente? | Procedencia de avisos, confianza y demora |
| Trabajo en una parcela distante | ¿Cómo llega, qué gastos tiene y qué cambia si el camino se cierra? | Tiempo de viaje, medio, desvíos y costo |
| Cosecha con cobro aplazado | ¿Cómo decide cuánto guardar, compartir o vender y cuándo acepta esperar el pago? | Reserva, canal elegido y plazo |
| Nuevo hogar o sucesión | ¿Qué acuerdos cambian sobre vivienda, uso de tierra, cuidado y participación en ingresos? | Acceso, titularidad y reparto |
| Apoyo por cuidado | ¿Cambiaría quién cuida o cuánto tiempo dedica, y por qué? | Reasignación de tareas frente a simple cambio de ingreso |

## Registro agregado

Guardar versión del escenario, zona amplia, modalidad de uso de la tierra, mecanismo evaluado, número de entrevistas, coincidencias, contradicciones y rango agregado de tiempos. Suprimir celdas pequeñas. Describir mecanismos ausentes sin transcribir testimonios identificables. Registrar qué cambiar, qué queda sin evidencia y qué se conservará para verificar por separado.

## Contraste posterior

Comparar tiempos y decisiones de las copias de control y tratamiento con la misma semilla. Reportar medianas, percentil 90 y pendientes por grupo. Si una regla se contradice sistemáticamente, revisar su estructura antes de ajustar coeficientes. Mantener el escenario anterior como referencia y documentar las diferencias.

## Instrumento disponible

La pestaña **Validación** del [Estudio social](https://wps.jairoserrano.dev/estudio.html?view=review) admite observaciones agregadas locales. El encabezado literal del CSV es `indicador,observado,n`. Se usa punto decimal, una fila por indicador y tamaño muestral entero positivo. Los identificadores y unidades se consultan en la página. Ejemplos de unidades son los minutos de clase con docente para teaching, los hogares sin agua para water y el índice de concentración entre 0 y 1 para gini. Conservar fuera de la aplicación los metadatos de muestreo, territorio, fecha y método de medición. El navegador calcula modelo menos observado. No se realiza un ajuste automático ni se envían registros al servidor.

El juicio profesional registra persona sintética, paso, semilla, dimensión y evaluación. La unidad de análisis es un cambio de actividad registrado. La herramienta no infiere causalidad a partir del juicio ni verifica por sí sola que los grupos sean comparables.

## Verificación del instrumento

[Ensayo técnico pareado](resultados/contratos-90min.jsonl) con versión 78d712e9e652, 450 residentes, semilla 381 y pasos 300800 a 300890. Cada rama avanzó 90 minutos continuos en un contenedor de pruebas. En la muestra de las 06:45 del día 210 se observaron cero contratos en el control y 16 con la política. Había cero puestos nuevos en servicio en ambos brazos. La entropía de actividades fue respectivamente 2,6488 y 2,6740 bits. Se mantuvo el mismo saldo municipal. Es una verificación funcional de horizonte corto con una semilla. No estima ingresos diarios ni efectos de largo plazo. El archivo contiene resultados simulados y el hash de la instantánea privada. No contiene microdatos de campo.
