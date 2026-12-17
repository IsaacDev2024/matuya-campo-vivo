# Motor de Matuya · agentes BESA, deliberación y aprendizaje

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

**Decisión de arquitectura.** Mantener un agente BESA por persona. Medir y optimizar cuándo delibera, qué información recibe y cómo se coordinan sus decisiones antes de considerar un cambio de plataforma. El experimento inicial encontró una diferencia pequeña al desconectar la deliberación de tarde. No aisló el coste de BESA.

| Pregunta | Dónde buscar |
|---|---|
| ¿Qué hace hoy un habitante y cómo se coordina con otros? | [Ciclo actual](#ciclo-actual) |
| ¿Por qué eligió esa actividad? | [Decisión individual](#decisión-individual) y [ficha eBDI](EBDI.md) |
| ¿Dónde consume CPU? | [Interpretación del perfil](#interpretación-del-perfil) y [cuatro corridas originales](METAS_EMERGENTES.md#medición-inicial) |
| ¿Qué se puede cambiar sin alterar la sociedad? | [Optimización propuesta](#optimización-propuesta) |
| ¿Cómo surgiría una meta nueva? | [Diseño del aprendizaje](APRENDIZAJE.md) |
| ¿Cómo se comprobaría que funciona? | [Plan de entrega](#plan-de-entrega) y [protocolo experimental](APRENDIZAJE.md#protocolo-experimental) |

Este documento describe el motor de la imagen `e2d4af3d878d`. Las secciones de diseño futuro son propuestas. El estado de población y las mediciones corresponden a cortes de prueba y no constituyen límites de capacidad.

## Ciclo actual

Matuya es un modelo basado en agentes (ABM). El estado social resulta de decisiones individuales, relaciones, liquidaciones compartidas y reglas institucionales. BESA proporciona la identidad, el estado y las guardias que procesan eventos. Matuya define qué percibe cada persona, cómo puntúa sus opciones, cuándo se ejecutan las guardias y qué resultados quedan registrados. El modelo emocional se inspira en WellProdSim. La [trazabilidad de fuentes](FUENTES.md) distingue la publicación y el código consultados de los supuestos propios.

### Un minuto del pueblo

```mermaid
sequenceDiagram
    participant W as Mundo en Python
    participant J as Coordinador Java
    participant D as Agentes domésticos
    participant T as Trabajadores BESA
    participant H as Historia y estudio
    W->>W: Avanzar el reloj y preparar percepciones
    W->>J: Lote JSON de parcelas, personas y agendas
    J->>J: Sincronizar identidades y red de caminos
    J->>D: Eventos Domestic
    D-->>T: Solicitudes de cuidado cuando corresponda
    loop Turno de cada trabajador
        J->>T: Evento React con ocupación conocida
        T-->>J: Acción, destino y estado
        J->>J: Confirmar movimiento y reservar cupo
    end
    T-->>D: Respuestas de cuidado cuando corresponda
    J-->>W: Resultados y padrón de agentes
    W->>W: Aplicar trabajo, intercambios y consecuencias
    opt Encuentros sociales
        W->>J: Lote de diálogos para Converse
        J-->>W: Respuestas y acuerdos
    end
    W->>H: Registrar actividad, decisiones y cortes
```

El diagrama agrupa los mensajes de cuidado. Cada trabajador puede responder durante su turno. El coordinador espera las confirmaciones pendientes antes de devolver el lote. El agente doméstico puede convertirse en trabajador conservando su UID. El número de trabajadores es un subconjunto de la población.

| Responsabilidad | Implementación actual | Consecuencia para el diseño |
|---|---|---|
| Tiempo y estado | [World.advance y Bridge](live.py) | Cada paso avanza un minuto simulado. Aumentar la velocidad exige procesar más pasos por segundo real. |
| Contexto e instituciones | [lab.py](lab.py), [oficios.py](oficios.py), [commons.py](commons.py) | Los horarios, las obligaciones y los recursos disponibles restringen los destinos. |
| Identidad, cuidados y conversación | [humans.py](humans.py), [Live.java](Live.java), [bonds.py](bonds.py) | Human mantiene la identidad. Domestic, Contact, React y Converse tienen funciones distintas. |
| Creencias y deseos | [ebdi.py](ebdi.py), [metas.py](metas.py) | Se construyen percepciones y opciones a partir del estado del hogar y de la persona. |
| Elección e intención | [Ebdi.java](Ebdi.java), [Live.java](Live.java) | React puede resolver una obligación antes de consultar la agenda. La respuesta elegida se guarda por UID. |
| Movimiento y concurrencia | [Paths.java](Paths.java), [Live.java](Live.java) | Un destino puede estar ocupado cuando llega el turno del agente. |
| Observación | [audit.py](audit.py), [chronicle.py](chronicle.py), [estudio.py](estudio.py) | Las trazas, las escenas archivadas y los agregados responden preguntas diferentes. |

El puente intercambia JSON por los flujos del proceso Java. Tras el arranque omite las matrices `last` y `seen` de cada trabajador y reconstruye su actualización al recibir efectos. El envío de la red de caminos también tiene reutilización. El resto del lote todavía incluye las parcelas y buena parte del estado individual. El navegador consulta los resultados y envía intervenciones. Cerrar una pestaña no detiene el servidor.

## Decisión individual

Conviene distinguir los mecanismos que pueden producir una acción visible.

| Mecanismo | Momento y evidencia |
|---|---|
| Reglas de protección y compromisos | En cada paso. Se registran acción, motivo y regla. Una urgencia agrícola depende también del estado de energía. |
| Proyecto semanal | [lifecourse.py](lifecourse.py) revisa el proyecto a las 05:30. Una intención puede seguir vigente mientras el agente está ocupado. |
| Selección agrícola | React filtra acceso, permisos y capacidad. Conserva los factores de puntuación de las dos mejores alternativas y el sorteo cuando corresponde. |
| Deliberación emocional de tarde | Oportunidad escalonada entre las 16:00 y las 16:59. Hasta las 17:59 puede acumular diez minutos efectivos en destino. |
| Vida doméstica | Domestic evalúa edad, escuela, descanso, cuidado y compañía. Un menor no recibe por defecto el menú de trabajo de un adulto. |
| Negociación | Converse procesa intercambios con otros agentes. Una propuesta, su aceptación y una transferencia efectiva se distinguen en la auditoría. |

Las 41 metas del [catálogo](metas.py) se distribuyen en 7 de deber, 26 estratégicas y 8 abiertas. La cobertura actual incluye **8 elegibles por la agenda de tarde, 8 asociadas a actividades, 9 a eventos y 16 pendientes**. El panel puede mostrar actividad sin que exista una elección de tarde. La lista completa de reglas y consecuencias está en [EBDI.md](EBDI.md).

### Ejemplo verificable de selección

Con una opción de capacitación de base 0,40 y otra de ocio de base 0,99, el agente evalúa primero la activación y el nivel. En la prueba controlada se usa peso emocional 1, felicidad 0,40, seguridad 0,30 y variabilidad cero.

| Esperanza | Factor de capacitación | Puntuación | Umbral estratégico de 0,45 | Resultado |
|---|---:|---:|---|---|
| 0,30 | 1,25 | 0,50 | Se activa | Capacitación |
| −0,60 | 0,65 | 0,26 | Queda fuera | Ocio |

Si se ofrece una alternativa de deber, su nivel tiene precedencia. Una emergencia puede impedir incluso la consulta de la agenda. Estos casos se ejercitan en [test_ebdi.py](../test_ebdi.py). Con temperatura positiva se aplica Softmax solo al nivel prioritario activo. La [guía de incertidumbre](INCERTIDUMBRE.md) explica las semillas y los demás sorteos.

En el [ensayo pareado](../ops/ensayo_ebdi.py) de semilla 381, pesos emocionales 0 y 70 % y variabilidad cero, coincidieron las 46 elecciones y 25 realizaciones. Un factor común puede mantener el orden de las alternativas. La existencia de una regla sensible en un ensayo unitario no demuestra que la población atraviese con frecuencia ese umbral.

### Cómo auditar a una persona

1. En **Estudio social → Indicadores**, elegir un corte de las 18:00. Abrir una de las decisiones individuales del día.
2. Conservar UID, hogar al elegir, día, paso, semilla y versión. Comparar percepciones al decidir con las actuales. Pueden diferir.
3. Revisar disponibilidad, nivel, base, factor emocional, umbral y probabilidad. Una probabilidad cero puede deberse a prioridad, inactividad o selección determinista.
4. Comparar la intención con la acción, minutos efectivos y paso de cierre. Un desplazamiento o una interrupción no acredita realización. Si falta una traza, registrar evidencia insuficiente.
5. Seguir el resultado en el hogar y el pueblo. El cambio medio de estrés de quienes finalizaron excluye a quienes abandonaron. Exportar el corte y anotar esa selección al interpretar la cifra.

## Interpretación del perfil

El [perfil ABBA](../ops/perfil_ebdi.py) alternó dos condiciones sobre una copia del mismo estado, con el servicio principal en marcha. Se calentaron 12 pasos y se midieron los 60 siguientes. Cada condición conservó BESA, la movilidad y la selección agrícola. El interruptor modifica además el seguimiento y la respuesta doméstica. El ensayo excluyó la escritura histórica, el guardado periódico y la carga web de la copia.

| Media por 60 pasos | eBDI activo | eBDI inactivo | Lectura |
|---|---:|---:|---|
| Tiempo real | 10,14 s | 10,04 s | Diferencia aproximada del 1 %. Las corridas se solapan. |
| CPU Python + Java | 11,57 s | 11,41 s | Segundos acumulados de procesador. Los procesos pueden trabajar a la vez. |
| Tiempo dentro de Bridge.exchange | 4,01 s | 3,98 s | Incluye codificación, comunicación, guardias y esperas. Ya forma parte del tiempo real. |
| Agendas propuestas | 751 | 0 | Incluye reintentos. Una persona puede recibir varias propuestas antes de elegir. |

La suma de update, schedule, proposals y observe de Python fue 79,6 y 72,6 ms en las dos corridas activas. Falta instrumentar por separado la función Java de selección. Dos repeticiones por condición son insuficientes para concluir que ambas versiones cuestan lo mismo o fijar el tamaño máximo de un servidor.

En otra lectura puntual del servidor de cuatro CPU lógicas, el proceso Java mostraba 921 hilos con 450 agentes registrados. El número incluye hilos de la JVM y del entorno. Para interpretar el consumo hacen falta estados de ejecución, tiempos de CPU por hilo y esperas. Atribuir esos 921 hilos directamente a 450 decisiones daría una lectura equivocada.

**Dónde mirar primero.** Para 298 trabajadores y 270 parcelas, los dos recorridos principales pueden llegar a 2 × 298 × 270 = 160.920 iteraciones por minuto simulado. Hay salidas anticipadas. Además se envían hasta 17.880 turnos React en 60 pasos con esa población constante. Son estimaciones de trabajo y no porcentajes de CPU. En el recorrido actual se espera una respuesta antes de reservar el cupo del siguiente trabajador. Con capacidad compartida rota el primer turno cada hora.

## Optimización propuesta

### Preservar el reloj, reducir deliberaciones

El motor ya usa eventos BESA. Se propone cambiar **qué activa una nueva deliberación**. El reloj sigue avanzando cada minuto y los agentes siguen consumiendo, descansando, caminando y atendiendo obligaciones. La política conserva el plan mientras sean válidas sus dependencias.

```mermaid
flowchart TD
    A[Avanzar fisiología y reloj] --> B{Hay obligación o emergencia}
    B -->|Sí| C[Interrumpir o suspender con motivo]
    B -->|No| D{Intención vigente y factible}
    D -->|Sí| E[Continuar el plan]
    D -->|No| F[Actualizar opciones afectadas]
    C --> F
    F --> G[Elegir dentro de la prioridad activa]
    G --> H[Arbitrar recursos en orden estable]
    H -->|Concedido| E
    H -->|Denegado| I[Registrar causa y próximo intento]
    E --> J[Observar resultado y actualizar memoria]
    I --> A
    J --> A
```

| Señal que invalida la decisión | A quién despertar | Qué conservar |
|---|---|---|
| Alerta, plaga o cambio de propiedad | Quienes la perciben y tienen acceso, más quienes perdieron un permiso | La memoria previa y la información que conocía cada agente |
| Hambre, agotamiento, cuidado o escuela | Persona afectada y cuidadores pertinentes | Alertas urgentes y obligaciones que siguen vigentes |
| Destino ocupado, trayecto bloqueado o recurso agotado | Solicitantes y titulares de la reserva afectada | Trabajo ya realizado según la regla de la tarea |
| Fin, vencimiento o rechazo | Titular de la intención y las contrapartes que esperan respuesta | Resultado, motivo y plazo de reintento |
| Cambio de precio o información social | Agentes que recibieron el aviso y usan esa información | Origen, fecha y confianza de la señal |

Ejemplo propuesto para riego. Al llegar a una parcela se guarda el identificador, la versión del permiso, el cupo de agua y el próximo control. En el paso siguiente se verifica si el canal sigue disponible. Si nada cambió el agente continúa. Si se agota el agua se libera la reserva, se registra la interrupción y se buscan alternativas. La finalización y la interrupción simultáneas deben tener una precedencia especificada y probada contra el motor de referencia.

### Contratos de módulos reemplazables

Los nombres siguientes describen responsabilidades propuestas. Todavía no son rutas HTTP ni clases públicas.

| Módulo | Entrada → salida | Invariante |
|---|---|---|
| Percepción | Estado local y mensajes → creencias con procedencia y vigencia | Un vecino no recibe información privada por consultar un índice global. |
| Índice de candidatos | Distrito, títulos, arriendos, empleo y permisos → conjunto ordenado | Debe recuperar las mismas opciones que el recorrido exhaustivo, incluidas excepciones por urgencia. |
| Agenda | Eventos y plazos → UID que necesitan revisar la intención | Un cambio crítico nunca espera al cierre diario. |
| Selector | Creencias, opciones y semilla → intención con explicación | El reemplazo debe registrar la política y su versión. |
| Árbitro | Propuestas y disponibilidad → asignaciones y rechazos | No se duplica dinero, tiempo, agua ni ocupación. |
| Ejecutor | Intención autorizada → avances y efectos | Reenviar una confirmación no repite un pago. |
| Aprendizaje | Episodios ya observados → cambios propuestos | Las decisiones pasadas quedan inmutables. |
| Observatorio | Trazas y cortes → informes y exportaciones | Leer un corte no avanza el mundo ni incorpora información futura. |

### Riesgos de implementación

- **Caché obsoleta.** Versionar dependencias. Invalidar por arrendamiento, cambio de acceso, cierre de canal, alerta o transición de rol. Al reiniciar, reconstruir índices derivados desde el estado persistido.
- **Paralelismo y orden.** Hoy se reutiliza una percepción mutable entre turnos. Antes de paralelizar habría que aislar las entradas y correlacionar respuestas por UID y paso. La reserva final debe conservar el orden de referencia. Una propuesta calculada sobre un cupo ya tomado requiere reevaluación.
- **Mensajes incrementales.** Introducir versión de esquema, número de secuencia y referencia al último estado confirmado. Si falta un cambio, solicitar sincronización completa. Una alta, baja o transición de edad debe actualizar el padrón antes de la siguiente percepción.
- **Azar y equivalencia.** Saltarse una evaluación que habría hecho un sorteo cambia la trayectoria. Mantener claves de semilla, orden y oportunidades de elección en el modo de compatibilidad. Si cambia la política, registrarla como otro tratamiento experimental.
- **Inanición.** Registrar la espera desde el primer intento, el número de denegaciones y el motivo de reactivación. Vigilar hogares o zonas que dejan de recibir turnos.

## Plan de entrega

| Fase | Cambio propuesto | Condición para avanzar |
|---|---|---|
| 1 | Perfil por fase, índices, eventos y puente incremental | Comparación paso a paso con el motor completo, sin pérdidas de eventos y con coste medido. |
| 2 | Memoria de episodios con resultados diferidos | Reconstruir un caso desde la percepción hasta el resultado sin datos futuros ni duplicados. |
| 3 | Aprendizaje individual de preferencias | Comparar contra pesos fijos y explicar cada actualización. |
| 4 | Generación acotada de metas | Detectar equivalencias y rechazar candidatos imposibles o sin evidencia. |
| 5 | Difusión social | Identificar emisor, receptor, canal y resultado local de cada adopción. |
| 6 | Instituciones | Demostrar que una decisión colectiva exige reglas, quórum, presupuesto y ejecución. |
| 7 | Panel de emergencia social | Poder recorrer una práctica desde el indicador agregado hasta el episodio de origen. |
| 8 | Experimentos y validación | Publicar configuración, semillas, réplicas, resultados adversos y límites de inferencia. |

Para la fase 1, medir percentiles 50 y 95 por paso, CPU por minuto simulado, bytes del puente, espera de guardias, memoria, reintentos y decisiones efectivas. Cubrir jornadas completas con noche, entrada al colegio, mercado, emergencias y cierre diario. Comparar con y sin clientes y persistencia. El criterio para una optimización equivalente es que, con el mismo estado e intervenciones, se preserven UID, acciones, efectos, saldos y reservas en cada paso. Cualquier tolerancia numérica debe estar declarada antes de comparar.

La [batería de regresión](../ops/pruebas.sh) y las [pruebas eBDI](../test_ebdi.py) cubren la versión actual. Los experimentos e invariantes futuros requieren pruebas adicionales. La referencia de despliegue pasó 93 pruebas, incluida la sincronización de la memoria al nacer. Esa cifra no certifica las extensiones propuestas.
