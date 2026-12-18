# Entregas 21 a 30 · Del habitante a la comunidad

[Mapa](https://wps.jairoserrano.dev/campo.html) · [Comunidad](https://wps.jairoserrano.dev/estudio.html?view=community) · [Persona y hogar](https://wps.jairoserrano.dev/estudio.html?view=life)

## Cómo observar el modelo

En Campo, abre **Laboratorio → Escenario**. Los interruptores son globales. En el observatorio usa **Actualizar** para obtener una nueva fotografía o selecciona un momento archivado. Los cortes previos a esta versión carecen de estas variables. La pestaña Comunidad permite cambiar el indicador horario y seguir los vínculos de los casos y las juntas hasta la ficha individual.

La unidad temporal sigue siendo un minuto. Cada persona conserva su UID y su agente BESA. [pueblo.py](pueblo.py) prepara percepciones y coordina las liquidaciones. [Live.java](Live.java) evalúa autocuidado, participación y voto en las guardas laborales y domésticas. [humans.py](humans.py) devuelve las respuestas de residentes sin puesto agrícola. Los sorteos institucionales se ejecutan en Python. Los municipios externos son mercados agregados y los turistas se representan como demanda de habitaciones. No se crean personajes de paso ni edificios adicionales.

Los módulos viven en `lab.socialBook.pueblo`. El mapa recibe el resumen habitual. [estudio.py](estudio.py) añade a `/study` la ficha elegida, los miembros de ese hogar, las comunidades y los agregados. En cada paso intermedio se reutiliza el balance anterior sin editarlo. Cada cuarto de hora se crea la copia que se va a modificar. Esto evita copiar las memorias nuevas 15 veces por intervalo. Las transacciones de los locales se marcan en el plan nocturno para impedir doble liquidación.

## 21 · Necesidades, recuperación y productividad

**fisiologia** conecta [bienestar.py](bienestar.py) con el reloj individual de [la entrega 20](RITMOS.md). Los procesos de hambre, comidas, energía y cuidados del modelo anterior siguen funcionando. Cada cuarto de hora se muestrea la acción. Dormir o hacer siesta suma 15 minutos estimados. Esta estimación puede diferir del contador nocturno minuto a minuto.

- La necesidad de descanso por día es 630, 570, 525 o 465 minutos según se tengan menos de 6, 12, 18 o más años. Se agregan 45 minutos por gestación o lactancia posible. Esta última se infiere de filiación y convivencia con un menor de un año. Es una simplificación.
- Al cerrar 96 muestras, a las 11:45, la deuda se actualiza con `D = limitar(0,85 D + necesidad − sueño, 0, 1440)`. Un primer intervalo incompleto se descarta. La deuda inicial de cero no demuestra descanso suficiente.
- La sed aumenta de 0,33 a 1,65 puntos por muestra según sueño y actividad. Beber o estar despierto en las tres franjas de hidratación reduce 47 puntos. La necesidad de aseo aumenta 0,32 o 0,95 y asearse reduce 70. El consumo doméstico de agua se aproxima por disponibilidad general y no descuenta litros del sistema de riego.
- La fatiga física aumenta 0,88 al estar activo fuera y 0,22 en interiores. Dormir reduce 1,85. La edad desde 60 años, la gestación y la lactancia posible elevan la demanda física. La fatiga mental depende del estrés, los cuidados, la escuela, el descanso y el tiempo familiar.
- La carga en escala de 0 a 100 es `0,34 física + 0,25 mental + 0,20 sed + 0,12 aseo + 0,09 mín(100, deuda/4)`. Una tarea agrícola requiere `10 + piso(carga/24)` pasos de progreso. La carga influye en estrés, pausas e indisposición. A mediodía, con carga mayor de 52, la probabilidad de indisposición hasta el día siguiente es `(carga − 52)/400`.
- Se ofrecen hidratación desde 65, aseo desde 52, siesta de 13:30 a 14:15 con deuda superior a 80 o fatiga física superior a 58 y desvelos aleatorios de adultos. Escuela, viajes, responsabilidades, emergencias y turnos limitan el autocuidado. Los menores de dos años mantienen el mecanismo de atención del cuidador.

## 22 a 24 · Intercambio y aprendizaje

**locales** utiliza los puestos físicos del restaurante de plaza, café bar, tienda de pan y mercado. Se mantienen inventario, precios y salarios de [ritmos.py](ritmos.py). Cada venta se liquida una vez, en el siguiente cuarto de hora. El 8 % del importe sale de la caja comercial y va al trabajador de menor saldo entre los presentes al vender. Se conserva el dinero. Son unidades contables de un mercado compartido. El café bar no simula alcohol. Las tiendas familiares independientes siguen en [empresas.py](empresas.py).

**habitos** evalúa a mediodía la experiencia nocturna. Compra, conversación o pago aportan una recompensa de 1. Sin ninguno de estos resultados se asigna −0,3. Dormir menos de 360 minutos resta 0,4. Se actualiza la preferencia por lugar mediante `V = 0,7 V + 0,3 recompensa`. El valor aprendido pondera las invitaciones de la tarde. Superar 0,15 permite recomendar un sitio a un contacto. Con deuda superior a 80 minutos se prioriza recuperar sueño. El objetivo aprendido se incorpora a las oportunidades del siguiente ciclo. Se conserva el motor general de metas y planes de [aprendizaje.py](aprendizaje.py).

**vecindad** evalúa parejas de conversación reales. Un desacuerdo tiene probabilidad base de 0,04, con 0,12 adicionales si el primer interlocutor tiene carga superior a 60. Reduce la fuerza del vínculo y la reputación. Una interacción positiva sube 0,012 la reputación y reconoce amistad desde tres días de contacto. Un rumor puede propagarse hasta tres saltos y vence al superar el tercer día posterior al hecho. Eleva la preocupación. La mediación usa el registro del incidente y excluye el rumor como evidencia.

## 25 y 26 · Familia, seguridad y resolución

**convivencia** complementa el noviazgo de [bonds.py](bonds.py) y las uniones, nuevos hogares y nacimientos de [dynamics.py](dynamics.py). Requiere vida social y demografía. La tensión aumenta una unidad al día si algún integrante de la pareja supera 60 de estrés o baja de 18 de conexión. En otro caso disminuye una unidad hasta cero. Desde siete unidades puede ocurrir una separación con probabilidad diaria de 0,04, salvo gestación registrada. Se retira el vínculo en ambas direcciones. Se conserva la vivienda compartida, la filiación y la propiedad. No se adjudican custodias ni se reparte patrimonio.

**justicia** muestrea a las 21:00, 23:00, 01:00 y 03:00 un incidente con probabilidad `0,18/(1 + vigilantes presentes)`. Exige tres adultos fuera y dos participantes cercanos ajenos a la ronda. El evento aleatorio mueve hasta 0,45 UM. La asignación de participantes es sintética y no utiliza sexo, etnia o edad más allá de exigir mayoría de edad. Al mediodía siguiente se intenta devolver el importe con el saldo disponible. Quedan registrados casos reparados, parciales o archivados. No hay procedimiento penal, cárcel ni acusaciones basadas en rumores.

## 27 y 28 · Organización y poder local

**cooperativas** pide a cada adulto presente una decisión a las 18:00. La propensión cívica y organizativa es estable por UID y semilla. BESA acepta la afiliación si `civismo + 0,06(reputación − 0,5) + 0,0003(conexión − 50) > 0,967`. Para la junta se usa otra propensión y un umbral de 0,94. Se selecciona representante por reputación entre trabajadores participantes del sector. La junta busca un vecino con conexión inferior a 30 y crea un contacto recíproco.

Los asociados con cuenta laboral y más de 8 UM aportan 0,08 UM al día. Hasta seis asociados con menos de 5 UM reciben como máximo 0,70 UM, en orden de menor saldo. La caja no se endeuda. Aportes acumulados y saldo son magnitudes distintas.

**elecciones** consulta cada 28 días la prioridad del gasto. Se vota desde los 18 años cuando `civismo + 0,4 reputación > 0,55`. El agente prioriza cuidados si prestó cuidados o tiene carga superior a 52. De lo contrario elige producción si posee títulos y su hambre es inferior a 52, o equidad en el resto de los casos. Gana la pluralidad con desempate alfabético. El municipio activo puede distribuir cada tarde hasta 0,25 UM a cinco personas, ordenadas por dedicación a cuidados, propiedad productiva o menor saldo. Se elige un programa de gasto. No se modelan candidatos, campaña ni legislación electoral.

## 29 · Migración y relaciones regionales

**regionViva** mantiene dos destinos ficticios, Cabecera del valle y Puerto del río. Cada tarde cada destino demanda de una a cuatro habitaciones, limitadas a una por hogar mejorado con anfitrión adulto presente y reputación mínima de 0,45. Requiere locales activos. Entran 1,20 UM externas por habitación. El comercio activo exporta entre uno y cinco kg del producto más abundante, limitado al sobrante sobre 100 kg. Se descuenta inventario y se acredita la venta al precio vigente. El cierre impide nuevas ventas y hospedajes. El ingreso externo del tablero incluye solo estos dos flujos.

**Trabajo fuera** conserva el interruptor `migration` de [households.py](households.py). Se activó en el servidor. Cada semana pueden salir trabajadores sin tierra de 18 a 54 años con bajo arraigo y hogar de bajos recursos que conserva otro adulto disponible. Se mantiene el retorno a siete días y el envío de remesas. La estadística de jornadas por destino incluye otras ausencias laborales del motor. Los destinos se distribuyen por paridad del identificador. No se simula un segundo pueblo completo.

## 30 · Auditoría y comparación

**observatorio** conserva 168 cortes horarios, 60 sucesos recientes, seis sucesos por persona y 30 casos. Cada muestra identifica la población y el grupo laboral. Estrés, aislamiento, efectivo y Gini se refieren al grupo laboral. El Gini usa saldos no negativos y excluye inmuebles y deudas. La carga y el sueño abarcan a toda la población. Los controles desactivados suspenden el mecanismo correspondiente y pueden conservar memoria anterior. La primera medición de acciones agrícolas de una hora puede ser parcial.

[Resultados agregados](resultados/pueblo-379.jsonl) de dos copias aisladas del día 379 a las 17:00, semilla 381, 180 minutos por copia. A desactiva los nueve mecanismos nuevos y conserva la medición. B los activa. Los interruptores preexistentes se mantienen como estaban en la instantánea, incluido trabajo fuera desactivado. Las ventas de A no se contabilizan en el nuevo módulo. Su cero no significa que desapareciera el comercio.

| Indicador a las 20:00 | A | B |
| --- | ---: | ---: |
| Habitantes | 449 | 449 |
| Personas dormidas | 112 | 112 |
| Energía media del grupo laboral | 55,597 | 55,597 |
| Estrés medio del grupo laboral | 17,80 | 17,94 |
| Gini del efectivo del grupo laboral | 0,3613 | 0,3612 |
| Acciones agrícolas acumuladas | 180 | 180 |

B registró 223 votos, 15 afiliaciones, 20 participantes en juntas, 3 hospedajes y 9,534 UM externas. La primera versión produjo 260 afiliaciones. La propensión inicial era demasiado permisiva para un mecanismo voluntario. Se modificó la regla y se repitió el ensayo. Los resultados permiten comprobar el funcionamiento. Tres horas con una semilla no bastan para estimar efectos causales, validar ciclos de 28 días ni demostrar fidelidad al campo colombiano.

Para repetir con una instantánea propia, desde la raíz, con una imagen compilada, sin acceso a producción y con permisos de lectura sobre la copia, ejecutar lo siguiente.

```sh
for arm in A B
do
  docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp \
    -v "$PWD/ops:/ops:ro" -v "$PWD/copia.json:/original:ro" \
    -e PYTHONPATH=/app matuya-pruebas python /ops/comparar_pueblo.py /original "$arm" 180 > "$arm.jsonl"
done
```

[El comparador](../ops/comparar_pueblo.py) verifica población, inventario y fondo, y emite agregados sin identidades. [Las pruebas](../test_pueblo.py) aíslan cierre del día, deuda, límites de memoria, transferencias, juntas, relevo electoral, separación, comercio, aprendizaje y protección de menores en la votación. La instantánea usada contiene historias individuales y no se publica.

### Referencias y límites

- [DANE, Encuesta de Cultura Política 2023, tabla 10](https://www.dane.gov.co/files/operaciones/ECP/bol-ECP-2023.pdf#page=16). En población adulta nacional, 1,4 % reportó pertenencia a cooperativas de trabajo y 5,1 % a juntas de acción comunal. En B se obtuvieron 4,59 % y 6,12 % de 327 adultos. El modelo tiene un fondo de ayuda y juntas de sector con funciones propias. Las categorías y el ámbito geográfico difieren.
- [DANE, ENUT 2020–2021 y necesidades de cuidado](https://www.dane.gov.co/files/investigaciones/boletines/ENUT/Bol_informacion_sobre_las_necesidades_de_cuidado_oct22.pdf). Referencia para separar cuidados y tiempo de trabajo. No se ajustaron coeficientes individuales con microdatos.
- [Desarrollo del sistema circadiano en las primeras etapas de vida](https://pmc.ncbi.nlm.nih.gov/articles/PMC9109407/). Referencia conceptual para distinguir reloj diario y presión de sueño. Los parámetros son experimentales y no ofrecen recomendaciones clínicas.
- [Grimm y colaboradores, protocolo ODD, actualización de 2020](https://www.jasss.org/23/2/7/7.pdf). Guía para hacer explícitas entidades, orden de actualización y supuestos. Quedan pendientes réplicas independientes con distintas semillas y contraste longitudinal con observaciones locales.

Las tasas de conflicto, precios, riesgos, plazos y reglas de voto son decisiones de diseño. Ninguna constituye una estimación de comportamiento del campesinado colombiano.
