# Generaciones, aprendizaje y archivo 3D

En producción, [el archivo de dos niveles](MEMORIA_Y_ARCHIVO.md) reemplaza la caducidad de 90 días descrita para el modo clásico.

[Habitantes 3D y recorrido en primera persona](RECORRIDO_3D.md) · Modelos, controles, interacción y límites.

[Vínculos, memoria y acuerdos BESA](VINCULOS.md) · Desarrollo infantil, círculos, vocaciones, especialidades y formación de hogares.

[Modelo social y arquitectura prevista para todos los habitantes](MODELO_SOCIAL.md)

[Explorar el censo](https://wps.jairoserrano.dev/generaciones.html) · [Red de vida](https://wps.jairoserrano.dev/vida-red.html)

## Recorrido de una revisión

1. En Generaciones observa la pirámide, selecciona una etapa y filtra por sexo, hogar o código. Los indicadores superiores son del pueblo completo. La lista inferior es la selección. El total de mayores de 59 años ya forma parte del de adultos.
2. Elige un residente. La ficha enlaza con sus convivientes y los ascendientes o descendientes registrados. C identifica la participación en el registro laboral. El uid inicial R de un familiar se mantiene al adquirir el código laboral. Ambos grupos usan agentes BESA desde la migración. En el campo de búsqueda también puedes introducir el código de una persona fallecida para consultar sus hitos conservados.
3. Usa el archivo para retroceder de escena en escena con la misma persona seleccionada. Elige **Explorar este corte en 3D**. Los controles de cámara siguen disponibles. Los comandos de edición y reloj no se envían desde la escena. El mundo en vivo continúa avanzando.
4. Abre **Auditar** para revisar la acción y el plan individual. Red de vida consulta eventos hasta un minuto. Al volver desde allí, Generaciones elige la última escena guardada anterior o igual a ese minuto. Comprueba siempre la fecha mostrada.

## Supuestos de población

Este módulo es experimental. Las edades, el umbral de mayoría de edad, los tiempos de actividad, los ritmos de gestación, el apoyo y las probabilidades de transición son parámetros de simulación. No se estimaron aquí tasas clínicas o poblacionales de Colombia. La calibración y las fuentes anteriores están descritas en [Dinámica social](DINAMICA.md) y [Realismo](REALISMO.md).

- Se preservan las edades del mundo migrado. Los cumpleaños iniciales se distribuyen mediante una semilla durante los siguientes 365 días. Los nacimientos posteriores cumplen años al cabo de 365 días. El modelo usa años fijos sin bisiestos.
- El sexo sintético F/M se deriva del rol previo cuando este lo indica. Cuando el rol es ambiguo se usa un sorteo reproducible. No se modela la identidad de género. El sexo no determina oficio, aprendizaje, salario ni reparto del cuidado. El escenario inicial anterior correlacionaba la edad y el sexo por el índice de hogar. Se conserva esa composición en la partida activa. La página advierte si una etapa de menores con diez o más personas solo contiene un sexo. En mundos nuevos de laboratorio la asignación infantil se sortea por hogar con una semilla independiente de la edad.
- Etapas de 0–1, 2–5, 6–11, 12–17, 18–26, 27–59, 60–74 y 75 años en adelante. El cuidado diario previsto para menores sigue siendo 300, 180, 90 y 45 minutos por etapa. Para familiares de 75 años o más se prevén al menos 60 minutos al alcanzar esa edad. La demanda de cuidado en adultos activos es una simplificación pendiente.
- La escuela reparte cupos entre 5 y 17 años de lunes a viernes. Cada día con cupo aporta 0,0004 de habilidad (máximo 1). Desde los 12 años aparecen intereses formativos y una mentoría semanal según la habilidad de un adulto disponible del hogar. La guarda Domestic decide la actividad de los familiares. Su representación 3D en los patios y la escuela es ilustrativa. El mapa no calcula trayectos domésticos individuales. Las solicitudes de cuidado sí se intercambian mediante BESA. Los bebés permanecen en el hogar.
- Con demografía activa, el hijo que cumple 18 años accede a las capacidades adultas sin esperar una vacante y conserva su agente e historia. Consulta el [protocolo de cuidado y registro](MODELO_SOCIAL.md).
- El mecanismo de nacimiento contempla una pareja del hogar con una mujer de 20 a 42 años y un hombre. Usa una probabilidad diaria de 0,09/365 tras el intervalo mínimo de 730 días desde el nacimiento anterior y una espera de 280 días. No modela complicaciones, adopción ni todas las vías de formación familiar. Las uniones se evalúan con independencia del sexo y excluyen orígenes compartidos o parentesco directo conocido. Los datos genealógicos iniciales son incompletos. Los padres iniciales de menores se atribuyen por hogar, rol y diferencia de edad de al menos 16 años.
- La mortalidad modelada desde los 60 años y la herencia siguen las reglas de dinámica social. La muerte de un agente requiere otro agente heredero en el hogar. Esto sesga la longevidad de hogares con un único agente. Las muertes anteriores al despliegue carecen de una biografía reconstruida.

## Decisiones y mecanismos de cambio

**Planes de vida** se puede desactivar en el laboratorio. A las 05:30 se elige entre formación, visita, descanso y faena. La mayor puntuación determina el plan. Se conserva hasta reunir 120 minutos efectivos, cumplir siete jornadas o cambiar la meta personal. La ventana de ejecución es de 14:00 a 16:00. El cuidado, las salidas, otras asignaciones, la ausencia, la salud y las emergencias pueden impedir su cumplimiento. La faena suma tiempo efectivo en parcela. El descanso voluntario recupera energía y la formación incrementa habilidad. La visita requiere proximidad con la contraparte para contar y aumentar confianza.

La habilidad, los objetivos, el dinero disponible, el estrés, la edad, la conexión y la experiencia entran en las puntuaciones. Una visita elige entre contactos conocidos según confianza y días de vínculo. Los eventos de rechazo y falsa alerta aumentan el contador de reveses. Los logros, turnos pagados y verificaciones aumentan el de éxitos. Ambos saturan en cuatro. La actitud ante el riesgo se ajusta en −0,02 o +0,01. La memoria inmediata guarda diez episodios. Con relaciones activas los vínculos y conflictos también modifican la reputación que interviene en la selección de jornaleros junto a la confianza. Estas asociaciones son hipótesis a contrastar. No implican que una inspección de alerta falsa sea un error humano.

## Componentes y conservación

| Componente | Responsabilidad |
| --- | --- |
| campo/lifecourse.py | Identidad, cumpleaños, aprendizaje, planes y memoria |
| campo/dynamics.py y campo/families.py | Nacimientos, transición, parentesco y cuidados |
| campo/lab.py y campo/Live.java | Agenda, prioridad y ejecución BESA |
| campo/chronicle.py | Censo, vistas del mundo comprimidas e hitos en SQLite |
| web/generaciones.js y web/household-models.js | Exploración del censo y representación familiar |

Las rutas GET son relativas al laboratorio. census devuelve el presente y el índice de escenas. census?tick=N recupera un censo histórico y frozen?tick=N devuelve la vista 3D de ese paso. milestones?uid=R1&tick=N limita la consulta a los 120 hitos anteriores o iguales al paso. El almacenamiento de hitos no se purga automáticamente. Las escenas se guardan al primer paso de cada arranque y a las 00:00, 05:30, 07:00, 12:00, 16:00, 18:00 y 21:00. Se conservan según CAMPO_TRACE_DAYS, 90 días simulados por defecto. Son vistas de lectura, sin el estado privado completo de Java, por lo que no permiten reanudar una simulación desde ese punto. La [bitácora individual](RED-DE-VIDA.md) conserva más detalle temporal.

Para comprobar cumpleaños, gestación, diversidad inicial, continuidad al activarse un agente, memoria, prioridades, conservación del corte y rechazo de escritura, ejecutar en el entorno del proyecto `python -m unittest -v test_lifecourse`. La prueba de cinco años de test_dynamics considera solo cierres demográficos y verifica el balance de habitantes. No mide fidelidad empírica.
