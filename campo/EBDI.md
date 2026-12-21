# Deliberación emocional y metas de Matuya

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

[Motor BESA y rendimiento](MOTOR.md) · [Diseño de aprendizaje individual y colectivo](APRENDIZAJE.md)

[Estudio social](https://wps.jairoserrano.dev/estudio.html?view=town) · [Campo](https://wps.jairoserrano.dev/campo.html) · [Procedencia](FUENTES.md) · [Incertidumbre](INCERTIDUMBRE.md)

## Qué se puede observar

En **Campo → Laboratorio → Escenario** se activa **Metas y emociones eBDI**. Está habilitado por defecto. El interruptor suspende las nuevas elecciones, el seguimiento y el ajuste de compañía doméstica. Conserva los registros y los demás subsistemas, incluido el plan semanal. Un día con activación parcial solo incluye las observaciones hechas mientras estuvo activo.

En **Estudio social → Indicadores → Metas del pueblo** se pueden abrir los identificadores de las personas que han deliberado ese día. Al elegir una se conserva el corte seleccionado. En **Persona y hogar** se ven los ejes actuales y la última deliberación individual, que puede ser de un día anterior. Se guardan los valores al elegir, opciones ofrecidas, umbral, probabilidades, extracción, minutos en destino y paso de finalización. Los resultados del hogar agrupan a quienes residían allí al elegir.

El archivo incluye escenas a las 16:00 y a las 18:00. Para auditar una tarde terminada conviene elegir las 18:00. Antes del primer turno puede haber cero decisiones. El sistema no reconstruye deliberaciones de días previos a la instalación. Los cortes se pueden descargar en JSON. El panel de cierres muestra los últimos siete días registrados de hasta treinta en memoria.

## De WellProdSim a Matuya

[metas.py](metas.py) transcribe los identificadores, nombres, categorías y niveles del archivo peasant_goals_catalog.dart de TensioSim, revisión 803f12d6bcbdb7ff3303221c85d79d071cba7bfa. Hay 7 metas de deber, 26 estratégicas y 8 abiertas. Su conjunto supportedGoalIds enumera 13 en aquel programa. Aquí la cobertura se determina por las conexiones propias de Matuya. Los costos en pesos y horas de TensioSim quedan fuera de esta adaptación en unidades monetarias simuladas y minutos.

El antecedente académico es [Serrano y González, 2024](https://doi.org/10.1007/978-3-031-75233-9_8). En diciembre de 2026 se cotejaron el texto de la tesis, el artículo de IEEE SMCS 2026 y el código de WellProdSim. Lo que se trajo de ahí (emociones por eventos, operador difuso, factor de productividad y las 16 metas que faltaban) está en [TESIS.md](TESIS.md) y funciona con sus opciones. Sin ellas rigen las reglas de esta página, que son una adaptación experimental.

## Un agente, varias capacidades

[lab.py](lab.py) organiza el paso. [ebdi.py](ebdi.py) transforma percepciones en opciones y verifica resultados. [Ebdi.java](Ebdi.java) ordena y elige dentro de la guardia React de [Live.java](Live.java). El UID del residente enlaza su estado BESA y la memoria persistente de socialBook. La decisión vuelve a Python con la acción del agente. La planificación eBDI de tarde se aplica a trabajadores. En Domestic se ajusta el umbral para buscar compañía de menores y mayores en sus tiempos libres a 45 − 8 × (felicidad + seguridad) × peso emocional. Se mantienen sueño, escuela, comida y cuidados.

Al entrar al sistema y a las 05:30 y 16:00 se actualizan las percepciones individuales. Se parte de (0,15, −0,20, 0,25), según ebdi_emotional_axes.dart. Cada eje conserva el 75 % anterior e integra el 25 % del objetivo, con límites de −1 a 1. Los objetivos de Matuya son los siguientes.

- **Felicidad** = contacto − tensión − 0,4 × déficit.
- **Seguridad** = 0,3 × título familiar + 0,25 × agua − 0,65 × deuda − 0,55 × déficit.
- **Esperanza** = 0,5 × contacto + 0,25 × presencia de vínculos − 0,45 × tensión − 0,35 × lluvia menor de 1.

Contacto y tensión dividen conexión y estrés por 100. Cuando falta estrés se usa hambre como aproximación. El déficit es la falta de alimentos registrada por persona, limitada a uno. La deuda se divide por 20 y se limita a uno. Las condiciones lógicas valen cero o uno. Se usan los últimos datos disponibles, sin información futura. El primer día sin canasta se presupone déficit cero.

## Opciones y ejecución

La oportunidad de elegir empieza a las 16:00 más el residuo del identificador laboral al dividirlo por 30. Se ofrece hasta las 16:59, una vez por día si el agente está disponible. BESA respeta emergencias, reposo, turnos, tareas familiares y parcelas en curso. Una intención puede reanudarse hasta las 17:59 si sigue en el mismo hogar. Para realizarla se requieren diez minutos acumulados de la actividad en destino. Los viajes e interrupciones se excluyen. Las consecuencias discretas se aplican una sola vez.

| Meta elegible | Cuándo se ofrece | Puntuación de base y resultado |
|---|---|---|
| Descanso fisiológico | Energía menor de 32 | 1 − energía/100. Recupera energía durante la pausa. |
| Autoevaluación familiar | Deuda vencida | 0,6 + mínimo de 0,4 y mora/20. Registra deuda y saldo individual. |
| Mantenimiento del hogar | Infraestructura habilitada y condición menor de 80 | 1 − condición/150. Conservación menor de 0,15 puntos, sin materiales. |
| Capacitación | Habilidad menor de 0,45 y curiosidad mayor de 0,55 | Curiosidad × (1 − habilidad). Aumenta habilidad en 0,003 hasta uno. |
| Precios | Comercio activo y despensa superior a 2 kg sin consulta realizada hoy | 0,3 + 0,45 × ambición. Conserva cotización y día. |
| Ocio | Disponible | 0,15 + estrés/100. Recuperación durante el descanso. |
| Noticias | Disponible | 0,45 × curiosidad. Registra el clima actual. |
| Tiempo familiar | Hogar con más de una persona | 0,2 + sociabilidad × (1 − conexión/100). Cuenta tiempo en casa bajo la actividad familiar. |

La última actividad no exige que un segundo familiar haya respondido. Los encuentros bilaterales se auditan en los diálogos. La cotización, el clima y el balance son observaciones guardadas. No implican compraventa, predicción ni pago automático.

Los multiplicadores brutos siguen las condiciones de ebdi_emotional_axes.dart. Para ocio y familia se usa 1,3 si felicidad > 0,2 y seguridad > −0,2, y 0,4 en otro caso. Para producción y recursos se usa 1,25 si esperanza > 0,1 y felicidad > −0,2, o 0,65 si esperanza o felicidad caen bajo −0,5. En los demás casos se usa 1. El factor efectivo es 1 + peso emocional × (bruto − 1). Matuya activa las estratégicas desde 0,45 puntos ajustados. Compiten las activas del nivel prioritario con Softmax y la misma fórmula de temperatura que el proyecto semanal. Se usa una extracción Java con semilla, UID y paso propios. El primer máximo gana a temperatura cero.

## Evidencia y cobertura

Las 41 filas se generan con [catalog](ebdi.py). Veinte son elecciones, once se asocian a actividades y diez a eventos; ninguna queda pendiente. Las doce elecciones que agregó [metasbdi.py](metasbdi.py) solo se ofrecen con la opción `metasTesis`. Este recuento clasifica cada fila una sola vez aunque aporte varias mediciones. Los minutos de actividad incluyen a familiares, así como acciones independientes del turno. Un diálogo con asesoría aceptada puede aportar evidencia en dos dimensiones. El catálogo distingue las acciones de las transacciones y de las intenciones terminadas.

Los registros son aproximaciones observables. Por ejemplo, la contratación agrícola se mide por jornal pagado, la asistencia técnica por asesoría aceptada y el control fitosanitario por plaga retirada. Una visita puede aportar evidencia de vida social. Un abono no demuestra que toda la deuda se haya pagado. Con la opción `recursos`, el agua de riego se compra (meta ObtainWater) y el turno del reservorio solo se usa con agua comprada.

**Experimento sugerido.** En copias con estado y semilla comunes, comparar pesos emocionales 0 y 70 %, manteniendo los demás controles y repitiendo con distintas semillas. El peso también modifica la temperatura de otros selectores. Para aislar el efecto de los multiplicadores hay que fijar la variabilidad en cero y contrastar agentes con idénticas percepciones. Comparar elecciones, hogares alcanzados, minutos en destino, tasa de realización y estrés. El cambio de estrés solo incluye a quienes finalizaron y está sujeto a selección. Registrar también viajes interrumpidos y quienes no pudieron deliberar. Los coeficientes y horarios no están calibrados con una muestra de campo.

La batería de [pruebas](../test_ebdi.py) usa guardias BESA reales y comprueba prioridad, peso emocional, emergencia, llegada, ejecución única, archivo y desactivación. Se incluye en [ops/pruebas.sh](../ops/pruebas.sh).

## Ensayo pareado de referencia

Con la imagen e2d4af3d878d, el [ensayo de tarde](../ops/ensayo_ebdi.py) inicia 50 trabajadores en un escenario sintético, sitúa el reloj en 15:59 y conserva el mismo estado inicial para los dos tratamientos. No simula la mañana. Para repetirlo desde la raíz del proyecto en una máquina de pruebas se puede usar lo siguiente.

```sh
docker build -t matuya-ensayo .
docker run --rm -i --network none --no-healthcheck --read-only --tmpfs /tmp matuya-ensayo python - < ops/ensayo_ebdi.py
```

| Semilla | Variabilidad | Peso emocional | Elecciones | Hogares | Realizadas | Cambio medio de estrés de quienes completaron |
|---|---:|---:|---:|---:|---:|---:|
| 381 | 0 % | 0 % | 46 | 46 | 25 | +1,25 |
| 381 | 0 % | 70 % | 46 | 46 | 25 | +1,25 |

Ninguno de los 46 UID comunes cambió de meta. El factor emocional es compartido por opciones de la misma categoría y puede mantener el orden cuando se elige el máximo. En el caso controlado de test_besa, con peso del 100 % y base estratégica de 0,4, la esperanza alta lleva la puntuación a 0,50 y la baja a 0,26. Se cruza así el umbral de 0,45 y cambia la elección. El caso controlado comprueba la regla. La pareja de escenarios no demuestra un efecto agregado ni permite generalizar a otros días.

Por separado, en una copia aislada con 450 residentes y reloj situado al inicio de la tarde del día siguiente se registraron 46 elecciones y 21 realizaciones en la prueba de integración previa a la corrección del alta de recién nacidos. Este corte sirvió para verificar la interfaz y el seguimiento hasta las 18:00. No es una observación del mundo en producción.

[Perfil de CPU y diseño experimental de metas emergentes](METAS_EMERGENTES.md)
