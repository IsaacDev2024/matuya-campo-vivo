# Estudio social de Campo

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

[Metas eBDI, cobertura y auditoría por hogar](EBDI.md)

[Incertidumbre, decisiones BESA y recuperación](INCERTIDUMBRE.md)

[Volver al simulador](https://wps.jairoserrano.dev/campo.html) · [Abrir el estudio](https://wps.jairoserrano.dev/estudio.html) · [Contraste territorial](VALIDACION_TERRITORIAL.md) · [Fuentes y supuestos](FUENTES.md)

## Recorrido de auditoría

1. En Campo abre **Vida → Estudiar personas y hogares**. También se accede desde el Observatorio o desde la ficha de Generaciones. El panel es una consulta de solo lectura. Actualizar toma otra muestra si está seleccionado Ahora.
2. Elige un corte, un hogar y un identificador persistente. La cabecera registra día, minuto, paso y semilla. Elige una relación para cambiar de persona en el mismo corte. Los enlaces históricos de Campo llevan a la escena archivada.
3. En **Persona y hogar**, abre una decisión. Los trabajadores muestran motivos, estado previo y posterior y, cuando hubo selección de parcela, la ganadora y su alternativa. El plan de la semana es una intención. Un agente puede estar cuidando a su familia durante el turno propuesto. El resto de residentes se audita mediante cambios de actividad, hitos y diálogos. Los datos antiguos no se completan con información futura.
4. En **Empleo y territorio** compara contrato, tiempo trabajado y servicio actual. En **Indicadores** cambia de métrica. Exportar corte descarga un JSON con la selección, el censo resumido, las reglas, los eventos y los agregados. El archivo carece del estado interno completo necesario para reiniciar el motor.
5. En **Validación** selecciona un registro y una dimensión. La evaluación se descarga en JSON. Las evaluaciones y las observaciones agregadas permanecen en el navegador del evaluador. La muestra selecciona sin reemplazo hasta dos personas en cada combinación de residencia rural o urbana y edad 0–4, 5–17, 18–59 o 60+. Mantiene semilla y orden estable por identificador. Repetir sobre un censo distinto puede cambiar la selección. La muestra deliberadamente pequeña sirve para inspección de casos.

## Ejecución y módulos

El bucle en [live.py](live.py) avanza un minuto. [lab.py](lab.py) coordina módulos activables desde Laboratorio. Las políticas de Python seleccionan candidatos y proponen destinos. Cada persona sigue siendo un agente Human de BESA. [Live.java](Live.java) arbitra prioridades individuales y [Paths.java](Paths.java) resuelve trayectos compartidos. Los contadores se actualizan al recibir la acción efectiva del agente. El presupuesto, las series y los atributos sociales se guardan con la partida. Las altas de estos módulos se hacen al siguiente paso. Si la partida se encuentra pausada, todavía pueden faltar indicadores.

| Bandera | Módulo | Alcance |
| --- | --- | --- |
| careers | [oficios.py](oficios.py) | Contratos, trabajo, pagos, prestaciones y experiencia |
| infrastructure | [territorio.py](territorio.py) | Desgaste, servicios, planes de obra y materiales |
| psychology | [memoria.py](memoria.py) | Episodios, duelo, transmisión familiar y perturbación de preferencias |
| socialLife | [bonds.py](bonds.py) y [municipal.py](municipal.py) | Especialistas, aseo, interacciones y acuerdos |
| lifePlans | [lifecourse.py](lifecourse.py) | Proyecto personal y alternativas |
| demography | [dynamics.py](dynamics.py) | Transiciones vitales, herencias y nuevos hogares |

Cada extensión utiliza identificadores persistentes. Los módulos pueden suspenderse por separado. Se conservan saldos, obras iniciadas y obligaciones pendientes. La reparación requiere infraestructura y un trabajador contratado. Las series de diversidad se calculan también con psicología suspendida. La configuración se comparte con todos los visitantes del mundo activo. Para comparar políticas conviene ejecutar réplicas aisladas.

## Empleo y dinero

Las cinco plazas municipales semanales continúan con sus reglas de [Vínculos](VINCULOS.md). Hay dieciséis contratos adicionales de servicio público. Los importes son unidades monetarias experimentales (UM). Los horarios, tasas, requisitos y edades son parámetros sintéticos, sin equivalencia normativa ni salarial con Colombia.

| Oficios | Pagos por hora efectiva | Resultado |
| --- | --- | --- |
| Dirección escolar | 1,8 UM | Apoya la calidad de clase cuando hay docente y la sede está deteriorada |
| Medicina, enfermería, auxiliar de cuidado | 2,4 / 1,8 / 1,2 UM | Cada perfil que acumula 30 min antes de las 08:30 admite una cita adicional si hay oferta base |
| Comercio, tienda, transporte | 1,2 UM | Manejo reduce la pérdida en el mercado y transporte compensa parte del deterioro vial tras 60 min |
| Construcción, carpintería, mecánica, obras viales, electricidad | 1,8 / 1,2 / 1,8 / 1,2 / 1,8 UM | Viviendas nuevas, reparaciones y mantenimiento |
| Administración, reciclaje | 1,2 UM | Activación vecinal al día siguiente y clasificación posterior a la recogida |
| Liderazgo comunitario y religioso | 1,2 UM | Contacto de proximidad con trabajadores exteriores. El turno religioso opera el fin de semana |

La convocatoria se revisa al cambiar de día y a las 05:30. Exige edad de 18 a 67, disponibilidad y el rasgo mínimo definido por oficio en JOBS. Se excluyen ausencias, enfermedad activa, arriendo, empleo agrícola vigente, titulares municipales y otras contrataciones. Las plazas se cubren secuencialmente por orden del catálogo. La puntuación suma rasgo, 0,4 por habilidad, experiencia limitada a 0,5, incentivo de 0,25 por carecer de título y variación uniforme de ±0,05. Resta 0,012 por unidad de distancia a la sede. La mayor puntuación gana, con desempate por identificador. Se conservan el número de candidatos, la puntuación, el sorteo y la segunda candidatura cuando existe. El contrato dura 28 días y se puede renovar. El nombramiento es una política institucional de asignación, sin negociación salarial individual para estos cargos. La negociación de talleres sigue en su módulo original.

Turnos de 06:30 a 12:00 y de 14:00 a 17:00. El trabajo efectivo acumula experiencia y una obligación en centésimas de UM. Los traslados y ausencias no generan salario. Cada 120 min se suman 0,002 de habilidad hasta 1. A las 17:00 la alcaldía transfiere el efectivo disponible, conservando las deudas impagas. Las obligaciones pasan al heredero registrado si ocurre un fallecimiento. La nómina de los cinco puestos originales se liquida por minuto y se presenta por separado.

Con gobierno activo, a medianoche se aplica un aporte simulado del 0,1 % al saldo individual de trabajadores que exceda 40 UM, máximo 0,25 UM por día. Se paga una prestación de 0,5 UM a integrantes del registro de trabajo de 68 años en adelante, comenzando por los de menor saldo. La prestación no excluye otras actividades. Sin empleo registrado describe ausencia de las categorías reconocidas en ese corte, sin inferir búsqueda activa o desempleo estadístico.

## Territorio

Los índices de estado varían entre 0 y 100. La inicialización y las averías tienen sorteos reproducibles por activo. Cada día se descuenta desgaste y un término de lluvia. Existe una probabilidad de 0,035 de avería de 32 puntos por activo y día. Las casas pierden estado en función de ocupación y lluvia. Una condición inferior a 85 permite emitir una orden por oficio. La carpintería prioriza la peor vivienda. Mecánica atiende acueducto, escuela, centro de salud y mercado. Las carreteras norte y sur limitan el volumen de transporte. La red eléctrica reparte hasta 520 unidades diarias multiplicadas por su estado relativo. La prioridad de los hogares rota. La demanda de cada hogar es 0,8 + 0,45 por integrante + 0,15 por nivel. El agua utiliza la reserva y los segmentos de riego ya existentes. Los índices afectan capacidad y continuidad de los servicios. Los sectores Norte y Sur corresponden al signo de la coordenada Y de las viviendas urbanas. Rural usa la clasificación del hogar.

La primera intervención paga materiales desde la alcaldía a la comunidad del trabajador. Una reparación cuesta 3 UM y 90 minutos efectivos, una vivienda 12 UM y 360 minutos. Con hogares de cinco o más miembros se anticipa una vivienda para la siguiente emancipación. Hay 44 solares en el casco, con crecimiento limitado por la geometría. El matrimonio consume la reserva disponible y, si no se ha completado la obra, admite vivienda básica o parcial para evitar bloquear la formación del hogar. La ampliación no inventa población. [obras.js](../web/obras.js) dibuja vallas, avance y vivienda de reserva. Son objetos visuales sin colisiones adicionales. La casa ocupada pasa a la geometría normal.

## Conducta y diversidad

Cada persona conserva hasta 32 episodios nuevos en su memoria operativa. El archivo de hitos es independiente. El duelo afecta hasta 14 días al hogar y cinco a los demás contactos registrados. Modula sociabilidad, descanso y trabajo. Las reconciliaciones recientes y la actividad administrativa incentivan visitas. La falta de energía eléctrica y una vivienda deteriorada aumentan el peso del descanso. Los menores aproximan su índice de tradición al del hogar en un 2 % diario. Las alternativas semanales reciben perturbaciones reproducibles de ±0,055 por día, UID y alternativa. El desglose distingue base, ajuste y sorteo. El sistema anterior de avisos conserva procedencia, retransmisiones, confianza, conflictos y correcciones tras verificación. Estas son hipótesis sociales que requieren contraste independiente.

La entropía de Shannon usa H = −Σ p log₂ p, en bits. Las distribuciones vacías se representan con cero. Cada 15 minutos se mide el reparto de actividades del pueblo, el promedio entre hogares, el promedio de las actividades acumuladas del día por persona y la participación de cada trabajador en los saldos positivos. El Gini de estos saldos se informa aparte. Se muestra la última muestra de cada uno de hasta 30 días simulados. Los minutos entre oficios y los residuos pendientes entre zonas se miden al consultar el corte. No comparar directamente entropías de poblaciones o catálogos de actividades distintos. Cero diversidad puede corresponder a una clase completa o a un bloqueo. La traza permite distinguirlos.

## API y reproducción

GET /study acepta uid y tick opcionales. El paso debe ser una escena conservada en SQLite. Devuelve estado y evidencia hasta ese paso, con tope de 120 hitos y 80 diálogos. [estudio.py](estudio.py) reutiliza las tablas y transiciones existentes. Sin tick, la persona pertenece al censo actual. Un identificador ausente da 404. Entradas temporales inválidas dan 400. La interfaz vuelve a seleccionar un residente existente si la persona solicitada no había nacido o ya no pertenecía al corte. Los estados previos a esta versión pueden carecer de series, factores o contratos.

En un servidor de pruebas, ejecutar desde la raíz del repositorio. La suite no requiere el volumen de producción.

```sh
sudo bash ops/pruebas.sh
```

Para contrastar una bandera, preparar una copia privada del estado con world.json, montada en solo lectura y legible para UID 10001. La instantánea debe preceder a la intervención. Las ramas arrancan desde los mismos bytes y usan la misma semilla dentro de cada par. Cambiar la semilla modifica los sorteos futuros, sin volver a generar los rasgos heredados de la copia.

```sh
sudo docker run --rm --init --read-only --network none --no-healthcheck --tmpfs /tmp \
  -e PYTHONPATH=/app -e VERSION="$(git rev-parse HEAD)" \
  -v "$PWD/ops:/ops:ro" -v "$SNAPSHOT:/snapshot:ro" matuya-pruebas \
  python /ops/contraste.py careers --minutes 1440 --seeds 381 382 383 > contraste.jsonl
```

Sustituir careers por infrastructure o psychology según el diseño. El resultado contiene hash de la copia, versión, semilla, banderas, pasos, saldos e indicadores. Comparar resultados del mismo par y registrar el intervalo. La JVM reinicia rutas y colas transitorias. La identidad de parámetros no garantiza igualdad bit a bit. La prueba técnica no sustituye la [validación de campo](VALIDACION_TERRITORIAL.md).
