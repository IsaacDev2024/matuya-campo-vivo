# Matuya · Campo vivo

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

[Motor BESA y rendimiento](MOTOR.md) · [Diseño de aprendizaje individual y colectivo](APRENDIZAJE.md)

[Metas eBDI, cobertura y auditoría por hogar](EBDI.md)

[Incertidumbre, decisiones BESA y recuperación](INCERTIDUMBRE.md)

[Laboratorio de realismo](REALISMO.md) · Acceso al ensayo aislado, módulos, fuentes, configuración y mediciones.

[Entrar al mundo compartido](http://127.0.0.1:8765/campo.html) · [Abrir la comparación histórica](http://127.0.0.1:8765/ensayo.html)

En la pestaña **Sociedad** puedes experimentar con el mercado, las compras públicas y la ayuda entre comunidades. Consulta el [modelo económico y los resultados de cuatro escenarios](SOCIEDAD.md).

![Vista regional](Territorio.png)

## Explorar el territorio

La vista ortográfica incluye una franja navegable de 54 × 38 unidades visuales alrededor de las 13 parcelas originales. El relieve, los caminos, el puente, el río y los edificios son una composición ilustrativa sin escala geográfica. La cuadrícula es una referencia visual. La simulación conserva los polígonos originales y las trayectorias directas de los agentes.

- Arrastra para desplazar el mapa o usa WASD y las flechas. Gira con el botón derecho. Acerca o aleja con la rueda o los botones + y −. En pantallas táctiles usa un dedo para desplazar y dos para el zoom y la rotación.
- Pulsa un edificio, su nombre o su punto en el minimapa. El menú **Explorar** también permite llegar a un destino. Selecciona **Cultivos** para acercarte a las parcelas y **Vista general** para recuperar la vista regional.
- El mercado abre demanda y precios. La alcaldía muestra el presupuesto y las compras públicas. La casa comunal permite consultar la confianza y cambiar afiliaciones. La Loma y La Vega tienen cooperativas con un resumen de cosechas, ventas y apoyo recibido.
- **⛶** oculta o restaura el panel. Escape sale de la vista ampliada. El minimapa aparece en escritorio y en la vista ampliada de móvil. **⬡** activa la cuadrícula.
- **⇄** superpone las ventas totales de cada comunidad, el apoyo público y los intercambios vecinales acumulados en kg. Las curvas representan relaciones económicas. No se simulan vehículos ni envíos físicos. Solo aparecen las relaciones con cantidades positivas.

![Rutas y movimientos agregados](Intercambios.png)

## Ejecución y persistencia

Después de la [instalación](../README.md#instalación), desde la raíz del proyecto ejecuta `.venv/bin/python serve.py` si el servidor está detenido. Usa el JDK, BESA y Gson indicados al final de este documento. El modo vivo requiere el servidor Python. El servidor HTTP estático solo permite consultar el ensayo histórico. Cierra el servidor con Ctrl+C para guardar y terminar la JVM local.

El reloj corre sin límite de episodios y sin depender de las pestañas. A velocidad normal cada segundo real transcurre un minuto simulado y cada agente toma una decisión. Todos los navegadores locales comparten mundo, pausa y velocidad. Solo la vista y la selección son individuales. Cerrar el navegador deja corriendo el servidor. Si el equipo duerme o se detiene el proceso, el tiempo simulado queda suspendido. Al arrancar se recupera el último estado. El servidor no se instala como servicio de inicio automático.

El archivo local `campo/world.json` guarda parcelas, contador, agentes, memoria, tareas, velocidad, pausa y últimos doce eventos. Se reemplaza de manera atómica cada 20 pasos o dos segundos reales, lo que tarde más, después de cada edición y al cerrar normalmente. Un cierre forzado puede perder los cambios desde el último guardado. El avance a una hora concreta se guarda al terminar. Para trabajar con otro mundo, indica una ruta a un archivo nuevo en una carpeta existente con `CAMPO_STATE=/tmp/otro-campo.json .venv/bin/python serve.py`. Evita usar dos servidores sobre el mismo archivo.

## Cambiar la escala en vivo

Mueve **Duración del día** a la derecha para acelerar o a la izquierda para observar detalles. El deslizador y el menú superior ofrecen once niveles. El cambio conserva hora, tareas y memoria. En pausa se guarda la escala para la reanudación.

| Duración real de un día | Uso sugerido |
|---|---|
| 60, 30, 24 o 12 minutos | Observar el trabajo individual. El valor inicial es 24 minutos. |
| 6, 3 o 1 minuto | Revisar las rutinas con marcadores. |
| 30 segundos | Observar rápidamente la transición del día a la noche. |
| 10, 5 o 1 segundo | Revisar el crecimiento y las cosechas con luz fija. |

En los tres niveles más rápidos el visor mantiene la iluminación diurna, oculta los desplazamientos y muestra estadísticas acumuladas. Pausa para recuperar la iluminación de la hora simulada, las posiciones y las tareas de los agentes. Al máximo, una semana tarda unos 7 segundos y 30 días unos 30 segundos. La simulación sigue ejecutando las decisiones de BESA minuto a minuto en lotes de hasta 16 pasos. Si el motor se satura, se limita la espera acumulada para responder al cambio de velocidad sin saltar minutos simulados.

**Avanzar hasta** procesa cada minuto hasta la próxima aparición de la hora elegida, incluso en pausa. Si ya pasó esa hora o coincide con la actual, avanza al día siguiente. El cambio afecta al mundo compartido y no se puede deshacer. La velocidad y el estado de pausa se conservan. Para ver el regreso a las parcelas después del almuerzo selecciona 14:00. Prueba 17:00 para ver el atardecer, 18:00 para seguir el regreso y 21:00 para observar el descanso. El amanecer va de 05:00 a 07:00 y el atardecer de 17:00 a 19:00. Cada transición dura dos minutos reales en el modo de 24 minutos por día. La curva solar es ilustrativa.

![Descanso en casa](Noche.png)

El motor de campo usa un minuto lógico por paso, el visor interpola el movimiento y la agricultura se calcula a medianoche. La duración real usa un acumulador monotónico. Un cambio de escala contabiliza la fracción de tiempo previa con la tarifa anterior. Si el equipo no puede procesar suficientes pasos puede haber retraso. Entre 6 minutos y 30 segundos por día el visor representa a los campesinos con marcadores. Conserva la simulación completa y evita animaciones de marcha excesivamente rápidas.

En la primera apertura de un mundo antiguo se crea una copia con sufijo `.pre-clock`. El calendario arranca el día 1 a las 08:00. Las visitas, parcelas, agentes, contador histórico de cosechas y tareas se conservan. La edad se estima a partir del porcentaje anterior y la biomasa inicial asume fertilidad del 75 %. El acumulado de kg empieza en cero porque las cosechas históricas carecían de peso.

## Cómo intervenir

- Haz clic sobre una parcela y usa **Acercar**. La selección queda marcada en amarillo. Arrastra con el botón derecho para rotar y usa la rueda para acercar. **Vista general** restaura la cámara.
- Selecciona **Maíz**, **Plátano**, **Fríjol**, **Ñame** o **Arroz**. Reemplazar el cultivo reinicia su crecimiento y borra las alertas anteriores. **Retirar cultivo** deja la tierra vacía y cancela el trabajo en ese lugar en la siguiente decisión.
- Crea una alerta sobre una parcela sembrada. Aparece una bandera roja. El agente disponible que toma la tarea cambia de rumbo, inspecciona y registra la revisión. También puedes quitar la alerta antes de que llegue. **Secar suelo** genera una necesidad de riego.
- **Añadir aquí** incorpora un campesino. Pulsa su ficha para centrar la cámara o × para retirarlo. Se admiten hasta 50 en el escenario base y 300 en el [ampliado](REGIONES.md). Los cambios de población se sincronizan con BESA en el siguiente paso. Si estás en pausa, pulsa **Continuar** para que los agentes actúen.
- Puedes retirar todos los cultivos. Los agentes esperan hasta que haya una parcela disponible. Si retiras a todos los agentes, los cultivos siguen cambiando y las tareas se acumulan.

## Dónde se decide cada acción

| Archivo | Responsabilidad |
|---|---|
| campo/Live.java | Cada Farmer extiende AgentBESA. Mind extiende StateBESA y conserva posición, objetivo, revisión de cultivo, progreso, visitas y fechas de la última visita. React es una GuardBESA que procesa Perception dentro de un EventBESA. |
| campo/clock.py | Clock acumula minutos simulados y controla la espera. |
| campo/agro.py y campo/crops.json | Balance diario, clima, perfiles por cultivo y cosecha. World acepta agro, climate, clock y bridge alternativos. |
| campo/live.py | World mantiene el reloj, procesa ediciones y aplica efectos. Bridge usa JSON por líneas con una JVM persistente. Un adaptador alternativo debe implementar step(world) y close(). |
| serve.py | GET /live devuelve el estado actual. POST /live recibe una orden JSON con encabezado X-Campo igual a 1. Solo escucha en 127.0.0.1. |
| web/matuya.json | Copia independiente de los trece polígonos de TensioSim. El modo continuo no carga las partidas del ensayo. |
| web/campo.js | Selección, cámara, editor y animación interpolada a partir de las posiciones decididas en Java. |
| web/plantas.js | Modelos procedurales con hojas curvas, tallos, mazorcas, escala de crecimiento y color por humedad. Las instancias comparten geometría. |

En cada paso el puente envía parcelas y agentes. La JVM solo toma la memoria recibida al crear o recuperar un agente. Durante la ejecución la memoria activa reside en Java. Un campesino que desaparece del censo se retira mediante AdmBESA.killAgent. Hasta 13 agentes, el orden de incorporación determina quién elige primero y cada parcela admite un agente. Con más población, el primer turno rota 13 posiciones cada hora simulada y cada parcela admite hasta ⌈población / 13⌉ personas. Se favorecen las parcelas con menos ocupantes. El primero puede regar, cosechar o inspeccionar una alerta. Los demás hacen rondas en puntos cercanos. La rotación reduce el sesgo del orden de incorporación, aunque puede interrumpir trabajos en curso.

Cada guardia evalúa primero alertas, luego riego, cosecha, cambios de cultivo y rondas. Dentro de cada prioridad pondera distancia recta, tiempo sin visitar y continuidad del objetivo. Puede cambiar de plan en cada paso. Camina hasta 0,72 unidades visuales por minuto simulado y trabaja diez pasos al llegar. Efectos posibles en la respuesta de Java: inspect, water, harvest y visit. Al perder la conexión con la JVM, el servidor intenta recrearla usando la última memoria disponible.

### Rutina BESA

El horario es una regla de cada agente. Entre 05:00 y 06:00 se despierta y desayuna. De 06:00 a 12:00 trabaja, de 12:00 a 14:00 almuerza y descansa, y de 14:00 a 18:00 vuelve a trabajar. A las 18:00 inicia el regreso a la casa compartida, cena a las 19:00 y duerme de 21:00 a 05:00 si está en casa. Un agente que está lejos primero completa el trayecto. El horario es sintético. Las etiquetas de ronda matinal y final corresponden a la misma política de patrullaje.

El agente acumula hambre, gasta energía al trabajar y se recupera al descansar. La fatiga es 100 menos la energía. La motivación modifica el coste de distancia. La memoria recoge las visitas por parcela. Con energía inferior a 15 se recupera hasta 25. Las alertas normales esperan a la jornada laboral. **Marcar alerta urgente** permite interrumpir el descanso si quedan al menos 35 puntos de energía. Una respuesta en curso puede continuar hasta 15. La prioridad se asigna según riesgo y reservas. Son heurísticas BESA explícitas, sin entrenamiento ni implementación completa del eBDI de TensioSim.

### Crecimiento y límites

Se adaptó el método CropParcel.advanceDay de `TensioSim/lib/features/wellprod/domain/crop_growth_model.dart`. Cada sector representa una hectárea de cálculo, independientemente de su forma gráfica. Los perfiles de ñame y arroz proceden de ese archivo. Maíz, plátano y fríjol tienen valores sintéticos editables en crops.json. Ninguno de los resultados constituye una predicción de campo.

El clima sintético se obtiene de la semilla 7819 más el día. La lluvia y la evapotranspiración mostradas son totales diarios que se aplican al cerrar ese día. Para sustituirlos se puede inyectar una función climate(day) que devuelva rain y et en milímetros.

- Agua nueva = agua anterior + 1,5 × (lluvia − ET × Kc), acotada entre 0 y 100. Riego por debajo de 30, con incremento de 25 por acción.
- Biomasa diaria en kg = rendimiento potencial por hectárea / días de ciclo × estrés hídrico × fertilidad relativa × factor de plaga. El estrés es agua / 30 acotado entre 0,1 y 1. La fertilidad relativa es fertilidad / 100 acotada entre 0,4 y 1,2. El factor de plaga vale 0,7 si está presente y 1 en otro caso.
- La edad avanza cada día. Las fases cambian al 15 %, 50 % y 85 % del ciclo. La cosecha requiere el 100 %. El agua y la fertilidad afectan los kg acumulados. La altura gráfica sigue la edad. Cada día se descuentan 0,05 puntos de fertilidad y cada cosecha descuenta 5, con mínimo 20.
- Se conserva la condición programada de TensioSim de humedad superior a 85 y edad múltiplo de 15 días sin protección. Las alertas manuales son señales, sin daño directo. Una inspección de un foco activo lo da por resuelto y asigna 30 días de protección simulada. No se modelan propagación ni intervenciones agronómicas reales.
- Para mantener el mundo continuo, después de una cosecha el modelo vuelve a sembrar el mismo cultivo con edad y biomasa cero. Es una diferencia respecto al barbecho de TensioSim. Las trayectorias son rectas en trece sectores fijos.

## Contrato de edición y pruebas

Los índices de parcela empiezan en cero en la API y en uno en la interfaz. Para corn, beans, banana, yam, rice, empty, add, dry, alert, urgent y clear usa un cuerpo como `{"op":"alert","plot":4}`. Para retirar un agente usa `{"op":"remove","id":3}`. El reloj acepta `{"op":"pause","value":true}` y `{"op":"speed","value":2}` con velocidades de 0,4 a 1440. Para una duración D en segundos reales por día envía 1440/D. La API sigue admitiendo valores intermedios. La orden `{"op":"until","value":1260}` avanza hasta las 21:00. Los valores admitidos son 300, 360, 720, 840, 1020, 1080 y 1260 minutos desde medianoche.

Desde la raíz ejecuta `.venv/bin/python -m unittest -v` para probar los motores y `.venv/bin/python check_campo.py` para probar el editor con Chrome. Las pruebas del modo vivo usan estados temporales, incluidas la recuperación de memoria, la reactivación de terrenos vacíos y una corrida de 1440 pasos. Para ejecutar días completos sin gráficos ni esperas usa `.venv/bin/python -m campo.batch --days 3`. Agrega `--source campo/world.json` para trabajar sobre una copia del mundo guardado. Se imprimen los acumulados cada 1440 minutos. No se altera el mundo en vivo.

---

# Matuya · Búsqueda cooperativa de focos

**Pregunta experimental**. Con diez inspecciones disponibles, ¿cuántos focos adicionales se confirman si dos familias comparten las zonas que ya visitaron?

![Semilla 1](Matuya.png)

## Qué se reutilizó

El proyecto de origen TensioSim contiene la aplicación escolar y un simulador comunitario en Flutter. Su clase lib/features/wellprod/domain/peasant_family_agent.dart representa recursos, emociones y parcelas. Su arquitectura eBDI está documentada en docs/architecture.md. No encontré una dependencia BESA en pubspec.yaml. El archivo incluido web/matuya.json recoge los identificadores y polígonos de assets/terrain/matuya.v1.json. Los 13 polígonos son sectores interpretados de uso desconocido en coordenadas locales. No identifican fincas, cultivos ni brotes reales. Los surcos son decoración.

Refugio aporta el servidor, Three.js, los controles de cámara y el patrón de repetición por semilla. La escala territorial favorece un modelo por visitas. La física MuJoCo y la API de cuatro agentes de Arena siguen disponibles en el experimento original. El registro de Campo tiene un esquema propio. El importador de Blender de Refugio solo lee la escena de la arena original.

## Flujo

1. Python genera tres focos ocultos fijos entre 13 zonas y una señal binaria por zona. Las probabilidades elegidas para probar el sistema son 0,75 con foco y 0,20 sin él. Una visita revela el estado con certeza. No se modelan especies, propagación ni errores durante la confirmación.
2. Cada familia comienza en un extremo del índice de zonas (0 y 12). Alternan cinco decisiones por familia, siempre A antes de B. Una visita a la zona inicial también consume turno. La puntuación por zona es señal menos distancia en metros dividida entre 3000. Las posiciones son promedios de vértices. Las distancias son segmentos rectos sin red vial.
3. campo/sim.py envía una línea JSON por decisión con id, turn, score y reported. La lista de zonas visitadas por el equipo solo se transmite en el modo coordinado. No se envía la verdad oculta. Campo.java entrega un EventBESA al Farmer correspondiente. Choose, una GuardBESA, consulta la memoria StateBESA, excluye zonas conocidas y devuelve el índice de mayor puntuación. Los empates favorecen el menor índice. La memoria se limpia en el turno cero. El puente procesa una petición a la vez y espera una línea ZONE seguida del índice. La coordinación está mediada por Python.
4. Python registra la inspección y escribe web/campo.json con zones y runs. Cada par de runs contiene primero el recorrido independiente y luego el coordinado. path guarda agente, zona, confirmación y acumulados. El visor reproduce las decisiones ya calculadas. Cambia la estrategia en cualquier paso para comparar. Los diamantes amarillos son alertas pendientes.

## Reproducir

Desde la raíz de Agents usa los siguientes comandos. El primero regenera el JSON de demostración, por lo que conviene guardar aparte cualquier variante que desees conservar.

```sh
.venv/bin/python campo/sim.py
.venv/bin/python -m unittest -v
.venv/bin/python serve.py
```

Si el servidor está activo basta con recargar [Matuya](http://127.0.0.1:8765/ensayo.html). También funciona con el servidor estático indicado en el README principal. El visor no necesita Java. Para regenerar las decisiones, besa.sh compila Campo.java en campo/build y utiliza .deps/bin/besa.jar y .deps/lib. confbesa.xml selecciona ejecución local. Para usar dependencias alternativas configura CAMPO_JDK, BESA_HOME y MATUYA con rutas absolutas al JDK, la distribución y el JSON territorial. El ensayo usa web/matuya.json por defecto.

Para cambiar el motor de decisión, pasa a play una función decide(id, turn, score, reported) que devuelva un índice entero válido. Para cambiar la estrategia BESA modifica Choose. Para cambiar la distribución sintética sustituye scenario. test_campo.py incluye un ejemplo sin Java y comprueba las 200 trayectorias guardadas.

## Resultado de referencia

| Media de 100 semillas pareadas (0–99) | Independiente | Coordinada |
|---|---:|---:|
| Focos únicos confirmados sobre 3 | 2,39 | 2,71 |
| Zonas únicas sobre 13 | 6,07 | 10 |
| Recorrido agregado en metros simulados | 4872,17 | 4407,44 |

La coordinación mejora 28 escenarios, empata 71 y empeora uno. La cobertura de diez zonas se garantiza por construcción en el modo coordinado. El efecto observado depende de la política, la fiabilidad de las señales y la confirmación perfecta. El presupuesto limita visitas, sin limitar distancia ni cobrar por comunicar. Dos ejecuciones produjeron el mismo SHA-256 de campo.json, 777905e69ac6f5f5ba1d9eae89feef01af63a1b4ad8b4dcdc187cb559b41b643.

Como siguiente experimento conviene comparar también una división previa del terreno sin mensajería, alternar la familia que inicia y dar a ambas estrategias el mismo presupuesto de tiempo de desplazamiento. La incorporación de datos de campo requeriría validar parcelas, señales y visitas con observaciones independientes.
