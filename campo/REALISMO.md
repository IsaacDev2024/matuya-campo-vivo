# Laboratorio de Matuya

[Laboratorio social](DINAMICA.md) · Demografía, redes, patrimonio, subsidios y calibración ECV 2025.

[Observatorio de comportamiento](https://wps.jairoserrano.dev/analisis.html) · [Indicadores, resultados de las tres semillas y límites](OBSERVATORIO.md)

El [diseño original](PLAN_REALISMO.md) plantea medir quién se entera de un incidente, qué decide y qué deja de hacer. El laboratorio implementa las seis etapas como hipótesis experimentales. Las 300 personas BESA, 150 familiares y 120 hogares son sintéticos. Las reglas y resultados no permiten predecir cómo actuaría una familia concreta.

## Abrir el ensayo privado

En macOS, abre [Laboratorio.command](../ops/Laboratorio.command) o ejecuta `bash ops/Laboratorio.command` desde la raíz. Utiliza la llave configurada en SSH. Abre el navegador y deja la terminal abierta hasta pulsar Intro. El túnel cifra el tráfico entre el equipo y el servidor. La aplicación de ensayo escucha en la interfaz de bucle local del servidor. El acceso depende de SSH y de la confianza en los usuarios locales de ambos equipos. La simulación corre en Docker remoto.

El contenedor de ensayo usa su propio volumen y arranca desde una copia pausada. La partida compartida conserva su versión, su reloj y sus saldos. Pulsa **Laboratorio**, elige una persona y usa **Enfocar** o **Casa**. El punto blanco identifica a la persona. En **Investigador** selecciona una parcela sembrada, introduce una señal falsa y pulsa **Continuar**. Si es de noche, espera hasta la mañana o usa el salto de horario. Las líneas muestran vínculos entre posiciones actuales, sin reconstruir trayectorias históricas. La bitácora registra quién informó a quién y cuándo.

En **Individual** se filtran banderas, avisos y contactos. Es una ayuda visual. El cliente recibe el estado del mundo completo y el investigador conserva los controles del simulador. Las capas adicionales muestran dinero, cuidado, salud, servicio doméstico de agua, tenencia y emociones. Cerrar el panel restaura la vista normal. Cada cambio de escenario afecta a todos los observadores de esa copia.

## Ejecutar otra copia

Desde la raíz del proyecto con Docker Compose, usa un proyecto y un puerto nuevos. Esto crea un pueblo sintético nuevo.

```sh
CAMPO_REALISM=1 CAMPO_PORT=8771 docker compose -p matuya-lab up -d --build
curl -fsS http://127.0.0.1:8771/healthz
```

Para reproducir una partida antigua, copia una instantánea consistente a un **volumen nuevo** antes de su primer arranque. El UID 10001 necesita escritura en /data. Un proceso por volumen. No montes el volumen de producción en el ensayo. El estado inicial de 300 personas se obtiene ampliando el de 50. CAMPO_REALISM vale 0 por defecto y controla la inicialización. Una copia que ya contiene lab conserva las reglas al volver a abrirse. Para recuperar el mundo clásico usa la instantánea original. No mezcles historiales.

## Componentes y reglas

| Etapa | Implementación y comportamiento observable |
|---|---|
| 0 · Referencia | [baseline.py](../ops/baseline.py) mide jornadas completas de 1.440 pasos en copias clásicas. Registra huella de la partida, hora, ritmo, lluvia, p10/p50/p90 de cuidado, visitas y faltantes, cosecha, jornales, revisiones, riego, CPU acumulada y pico de memoria del contenedor. |
| 1 · Conocimiento | [perception.py](perception.py) distingue problema agrícola, señal, observación, mensaje, permiso y cierre. A dispone de información global. B ve señales próximas. C permite además avisos entre contactos. El observador debe estar fuera y a 3,8 unidades o menos. Las alertas del operador son públicas en las tres variantes. La memoria dura 360 minutos. Los avisos tardan entre 3 y 25 minutos y se retransmiten hasta dos saltos. Se conserva el origen. Un aviso repetido no refuerza la confianza. Una verificación cambia la confianza técnica hacia la fuente en +0,06 o −0,14, acotada entre 0,05 y 0,95. Una coincidencia puede crear contacto. Los permisos de inspección vencen tras 90 minutos. Una señal falsa sin verificar caduca a las 24 horas. |
| 2 · Tiempo | [households.py](households.py) propone bloques de hasta 120 minutos, con renegociación por ausencia, carga, compromisos, energía y distancia. Registra minutos efectivos de ayuda y reciprocidad entre hogares. Una persona ejecuta una acción principal por minuto. No se suman desplazamientos al cuidado ni se simula multitarea. [Paths.java](Paths.java) ejecuta A* sobre celdas de media unidad, costes 10 en vías y 15 fuera, excluye edificios y deja entrada en las cercas. Un paso ortogonal o diagonal consume un minuto. Las distancias son unidades visuales, sin equivalencia validada en metros. |
| 3 · Economía | [livelihoods.py](livelihoods.py) comparte excedentes, protege una reserva y compara plaza, intermediario y acopio. Los compradores externos comienzan con 450 y 600 UM, capacidad de 75 y 95 kg por jornada y pago inmediato o a dos días. El cobro aplazado se inmoviliza en garantía. El cierre reduce capacidad y puede aplazar un día el cobro. El fiado o préstamo de un contacto tiene un límite de 6 UM y vence a siete días. Se intenta cobrar manteniendo 4 UM. El arriendo de siete días cuesta 6 UM, mantiene el título y transfiere el aprovechamiento. La mejora de vivienda cuesta 25 UM y aumenta la reserva objetivo. El riesgo de merma se aproxima con una penalización por plazo y el deterioro del inventario. |
| 4 · Agua | [commons.py](commons.py) comparte la reserva entre uso doméstico y riego. Hasta seis turnos domésticos de 20 hogares preceden al riego. Tres tramos norte, centro y sur se deterioran a ritmos distintos. El turno agrícola se asigna con la regla original, rotación o prioridad de menor humedad. Una junta convoca representantes en la plaza, registra un voto por hogar presente y resuelve a las 13 h 59. Requiere 12 hogares, mayoría favorable, gobierno habilitado y 18 UM de presupuesto. La reparación se paga a la comunidad. Se simula capacidad agregada, sin hidráulica física. |
| 5 · Vida y cultura | [community.py](community.py) y hogares gestionan consulta, reposo, escuela, culto, encuentros, formación, deporte, fiestas y oficios de comercio, transporte y taller. Los familiares que llegan a la adultez conservan su hogar y siguen estudios, aprendizaje agrícola u oficio. La salida temporal opcional mantiene la identidad BESA y dura siete días con remesas de 3 UM por amanecer intermedio. No se agregan al censo los trabajadores ausentes por segunda vez. |

[lab.py](lab.py) coordina los módulos. [evidence.py](evidence.py) genera flujos reproducibles separados por semilla, mecanismo, persona y fecha. Python prepara ofertas y valida recursos. [Live.java](Live.java) recibe la percepción de cada agente y elige la tarea, considerando emergencias, fatiga y opciones válidas. El puente serializa las decisiones por turno de prioridad y reserva destinos. El arranque adquiere el monitor del agente al invocar start para evitar una notificación prematura del canal BESA. El visor lee el resultado. Se puede sustituir el puente en World y los módulos de percepción, hogar, agua y economía en lab.py.

### Operaciones y contabilidad

POST /live acepta JSON con la cabecera X-Campo de valor 1. Los identificadores personales y de hogar empiezan en 1. El índice de parcela de la API empieza en 0. El visor y el CSV de decisiones muestran P1 para el índice 0.

```json
{"op":"lab","key":"mode","value":"C"}
{"op":"lab","key":"policy","value":"emergency"}
{"op":"lab","key":"credit","value":true}
{"op":"lab","key":"signal","value":4}
{"op":"lab","key":"proposal","value":true}
{"op":"lab","key":"lease","plot":4,"owner":12,"value":21}
{"op":"lab","key":"build","value":5}
```

Envía cada objeto por separado. El ejemplo de arriendo requiere que C12 sea titular de P5 y que C21 pueda pagar. Las claves booleanas iniciales activas son personality, households, roads, commerce, water, climate y culture. Las opcionales son credit, migration, drought, closure y crisis. Sequía modifica la lluvia generada al inicio del día. Crisis modifica el índice de precio y la reventa. Un cambio de modo borra mensajes y permisos pendientes. Desactivar crédito conserva vencimientos existentes. Usa copias independientes para comparaciones causales.

La deuda del hogar corresponde al saldo por cobrar de la tienda u otro hogar. La garantía suma las órdenes pendientes y se descuenta al comprador una sola vez. Los pagos por oficios, remesas y reventas externas se registran por separado de la emisión experimental de land.issued. Las UM son unidades ficticias. El mercado puede intercambiar con el exterior. No se supone que la masa monetaria del pueblo sea constante.

## Datos y límites

- [DANE, serie histórica SIPSA 2025](https://www.dane.gov.co/files/operaciones/SIPSA/anex-SIPSA-SerieHistoricaMayorista-2025.xlsx). Hoja 2025, mercado Cartagena, Bazurto. Arroz de primera, maíz amarillo trillado, ñame espino, plátano hartón verde y fríjol Zaragoza. Cada una de las cinco series tiene doce observaciones. Se divide cada precio mensual por la media anual simple de su producto. El índice multiplica el precio base antes de aplicar demanda y oferta. Es una referencia mayorista, con diferencias de variedad y presentación respecto al cultivo.
- [IDEAM, normales climatológicas](https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Normales-Climatol-gicas-de-Colombia/nsz2-kzcq). San Pablo 29035110, María la Baja, 1991–2020. Se usan los doce totales mensuales medios de precipitación en mm y los días de lluvia. Se divide el número de días de lluvia por los días del mes. En día húmedo se suma 1 mm a una variable exponencial con media igual a los mm mensuales divididos por los días húmedos menos 1. La sequía multiplica el resultado por 0,15. La evapotranspiración uniforme de 3 a 6 mm sigue siendo hipotética. Se repite el calendario de 2025. El primer día parcial hereda el clima guardado.
- [ECV 2025](https://microdatos.dane.gov.co/index.php/catalog/905) y [ENUT 2024–2025](https://www.dane.gov.co/files/operaciones/ENUT/bol-ENUT-2024-2025-2.pdf) son referencias de contraste. [calibrate.py](../ops/calibrate.py) recibe por entrada estándar CSV anonimizado y armonizado con columnas fuente,periodo,dominio,unidad,indicador,peso,valor. Usa el factor de expansión de la unidad adecuada. Entrega proporción positiva y medias general y condicional. Mantén separados ruralidad y autorreconocimiento campesino. La suma de cuidado, cocina y huerta es una cobertura parcial del trabajo no remunerado. No hay ajuste a microdatos ni inferencia municipal o por sexo. No se estiman errores de muestreo. Las fuentes sociales, artículos y límites se detallan en el [plan](PLAN_REALISMO.md) y [bibliografía](FUENTES.md).
- Las tasas de enfermedad, preferencias, confianza, horarios, salarios, capacidad, distancias y costos de decisión son hipótesis. Los parámetros de estrés y alegría sirven para comparar escenarios. Falta contrastarlos con habitantes y especialistas del territorio.

Para regenerar [series.json](series.json), que conserva las huellas SHA-256 de ambos archivos, desde la raíz se puede ejecutar lo siguiente.

```sh
curl -fL https://www.dane.gov.co/files/operaciones/SIPSA/anex-SIPSA-SerieHistoricaMayorista-2025.xlsx -o precios.xlsx
curl -fL 'https://www.datos.gov.co/resource/nsz2-kzcq.json?$limit=50000' -o normales.json
uv run --no-project --with openpyxl python ops/series.py precios.xlsx normales.json
```

## Reproducibilidad y resultados

Con la imagen matuya-lab y una copia clásica llamada world.json en el directorio MATUYA_SNAPSHOT, ejecuta en el servidor solo los experimentos elegidos. Cada ejecución guarda JSONL y el identificador de imagen en el directorio de trabajo. El contenedor de cálculo no abre un servidor web ni escribe en la instantánea.

```sh
bash ops/experiments.sh baseline 30
bash ops/experiments.sh trials ABC 7 381 382 383
python3 ops/report.py < archivo-del-ensayo.jsonl > comparacion.csv
bash ops/experiments.sh scenarios referencia,directo,sin_relevo 7 381
bash ops/experiments.sh scenarios crisis,credito 14 381
bash ops/experiments.sh scenarios original,turnos,urgencia 14 381
bash ops/experiments.sh scenarios cohortes 365 381
```

El ensayo A/B/C desactiva las extensiones restantes y programa tres señales cada seis horas. Una señal de cada tanda es falsa. Si la parcela está ocupada por otro incidente, se registra la omisión. El informe exige huellas, paso inicial, opciones y ventanas compatibles. Compara únicamente los incidentes que coinciden por instante, parcela y clase en las tres ramas. Informa mediana y p90 de tiempos observados en minutos, casos sin verificar, cobertura, duplicados y pérdidas. Los tiempos de resolución excluyen los casos abiertos, que deben interpretarse junto con la proporción pendiente. Una verificación aplica la respuesta en el mismo paso. El piloto inicial, congelado antes de ampliar el registro, puede carecer de datos de observación de casos aún abiertos y de columnas por hogar. Las celdas vacías indican mediciones no disponibles. Los contrastes largos requieren revisar la dispersión por semilla antes de sacar conclusiones.

El programa [scenarios.py](../ops/scenarios.py) guarda saldos y carga por hogar, tramos, votaciones, remesas e ingresos. En el contraste geográfico introduce un incidente en una parcela de titular rural y otro de titular central cuando hay candidatos. Compara variaciones respecto al inicio por hogar, estratificando por residencia y número de títulos. Los contadores acumulados deben diferenciarse entre cortes.

Los CSV /history/decisiones.csv y /history/laboratorio.csv permiten auditar el mundo interactivo. El primero registra cambios relevantes y eventos. El segundo mide hogares al inicio y a las 23 h. Viaje y relevo son acumulados. Trabajo no remunerado y participantes son diarios. La emisión total se repite como referencia global y no se debe sumar entre hogares. El parámetro desde y el parámetro hasta aceptan días simulados con un máximo de 366 días por solicitud. Las sesiones distintas se identifican en la primera columna. Las tablas anteriores siguen disponibles según la [guía de observación](OBSERVACION.md).

## Verificación del 16 de diciembre de 2026

![Red de contactos de C27 en el ensayo aislado](Laboratorio.png)

La instantánea de partida está en el paso 155220, día 109, a las 03 h. Su huella SHA-256 es 1dafd5796ec8901cad3aa53c900b5bc9195699b5b55e0974b88be4e094c22d40. El servidor conservó separadas la imagen clásica y la de laboratorio. Se verificaron 37 pruebas distintas en Docker, incluidas las doce de [test_realism.py](../test_realism.py). Seis arranques consecutivos con 300 agentes respondieron en 2,19 a 2,69 segundos. Se probaron el visor de escritorio, la pantalla de 390 × 840, el cambio de perspectiva, el enfoque, las capas y el cambio reversible del cierre vial por HTTP dentro del túnel.

| Ensayo de ingeniería | Tiempo para 1.440 pasos | Minutos simulados por segundo |
|---|---:|---:|
| Integración inicial, con convocatoria | 167,92 s | 8,58 |
| Con todos los interruptores activos, convocatoria y tres señales falsas | 218,38 s | 6,59 |

En el segundo ensayo se observaron tres señales, 23 avisos, tres verificaciones falsas, 17 transferencias de alimentos y una votación. La carga concurrente y la versión cambiaron entre ensayos. Los números solo verifican el funcionamiento bajo esas condiciones. El umbral inicial de cuatro minutos por segundo se superó en ambas mediciones por lotes. Queda por medir la experiencia continua de varios usuarios simultáneos y el efecto de cada política en réplicas largas.

En el servidor, la referencia de 30 días escribe en /var/backups/matuya/realismo/base30.jsonl. El contenedor de referencia heredó la sonda HTTP del servidor web y puede aparecer como unhealthy porque ejecuta un cálculo por lotes. Verifica el avance en el archivo. El primer piloto de percepción se interrumpió al sustituirlo por la comparación definitiva con sincronización de arranque y mediciones ampliadas. No mezcles abc.jsonl con los resultados definitivos.

La unidad transitoria matuya-comparacion ejecuta [paired.sh](../ops/paired.sh). El directorio /var/backups/matuya/realismo/pareadas contiene el manifiesto, un JSONL por semilla y variante y, tras completar cada trío, informe.csv. Un archivo con sufijo .part indica trabajo en curso. El ejecutor comprueba la identidad de imagen, código y partida antes de reanudar. Si el servidor se reinicia, ejecuta desde el directorio del proyecto de ensayo en el servidor lo siguiente, solo cuando la unidad esté detenida.

```sh
cd ~/matuya-next
sudo bash ops/paired.sh /var/backups/matuya/realismo/pareadas
```

La comparación cubre 63 días simulados en total. Usar los resultados para evaluar la distribución de efectos requiere completar las réplicas. Los contrastes adicionales de crisis, crédito, acceso al agua y cohortes cuentan con ejecutores separados.
