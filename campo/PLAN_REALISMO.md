# Matuya · Cómo decide un hogar cuando detecta un problema en el cultivo

[Laboratorio de realismo](REALISMO.md) · Acceso al ensayo aislado, módulos, fuentes, configuración y mediciones.

**Propuesta para revisión, 16 de diciembre de 2026.** El escenario de referencia tiene 300 agentes BESA, 120 hogares, 150 familiares y 270 parcelas. Se mantiene un pueblo con casco urbano y viviendas rurales. La propuesta se probaría primero en copias independientes. Quedan fuera de esta aprobación la migración de la partida activa y cualquier modificación de sus saldos.

## Pregunta central

¿Qué cambia si los campesinos solo conocen lo que observan y lo que alguien les comunica? ¿Quién consigue ayuda, cuánto tarda y qué otra actividad deja de hacer? La comparación debe permitir que dos familias con los mismos recursos tomen decisiones distintas y que una misma familia cambie de estrategia después de una experiencia.

**Ejemplo sintético.** Al salir hacia un jornal, una persona observa una señal sospechosa en una parcela cercada. Puede avisar a la propietaria, pedir una segunda opinión o seguir su camino. La propietaria cuida a un familiar. Puede esperar, pedir relevo o autorizar a un vecino. Si la señal era falsa, la visita costó tiempo y quizá un jornal. Si era cierta, responder temprano pudo evitar pérdidas. La siguiente vez importan la experiencia con esa fuente, el saldo familiar y la disponibilidad de ayuda.

## Qué sabemos y cómo usarlo

| Evidencia consultada | Consecuencia para el diseño | Límite |
|---|---|---|
| El [Banco de la República, Aguilera-Díaz, documento 195](https://www.banrep.gov.co/es/dtser-195) describe la coexistencia de producción campesina y empresarial en Montes de María. [Marún-Uparela, Arrieta-Flórez y Guzmán-Vega](https://www.mundoagrario.unlp.edu.ar/article/download/mae229/18738) contrastan producción de 2007–2018 con entrevistas y grupos focales en María la Baja. Documentan tensiones por tierra, agua y alimentos. | Separar propiedad, acceso al agua y capacidad de cultivar. Representar hogares que dependen del jornal y otros que combinan varias fuentes. | Contexto territorial e histórico. Las entrevistas permiten identificar mecanismos, no estimar su frecuencia municipal. |
| [Jaime Forero Álvarez, Economía campesina y sistema alimentario en Colombia](https://cifca.agr.una.py/documentos/0035.Econom%C3%ADa%20campesina%20y%20sistema%20alimentario%20en%20Colombia.pdf#page=9) analiza autoconsumo y redes de intercambio. La [ELCA, capítulo 3](https://datoscede.uniandes.edu.co/wp-content/uploads/Una-decada-colombia-en-movimiento-2010-2019.pdf#page=82) estudia contingencias rurales de familia, producción, salud y patrimonio. | Dar al hogar una despensa, compromisos y estrategias de contingencia. Antes de vender, decidir cuánto guardar, compartir o intercambiar. | Comparar hogares de las zonas estudiadas. Evitar inferir probabilidades diarias de un porcentaje entre rondas. |
| El [DANE, ENUT 2024–2025, gráfico 1](https://www.dane.gov.co/files/operaciones/ENUT/bol-ENUT-2024-2025-2.pdf#page=1) registra 8 h 35 min para mujeres y 3 h 09 min para hombres, entre participantes en trabajo no remunerado de centros poblados y rural disperso. | Registrar por separado participación, tiempo efectivo, desplazamientos y simultaneidad. Comparar cuidado, cocina, abastecimiento y otras tareas equivalentes. | Son promedios rurales nacionales por participante y abarcan más que cuidado. No imponer obligaciones individuales por sexo ni equiparar parentesco con sexo. |
| El [capítulo 7 de la ELCA](https://datoscede.uniandes.edu.co/wp-content/uploads/Una-decada-colombia-en-movimiento-2019-C7.pdf#page=22) analiza redes, reuniones y trabajo colectivo. [Cárdenas y Ostrom](https://www.sciencedirect.com/science/article/pii/S0308521X04001234) estudian cooperación con usuarios de recursos en tres comunidades rurales colombianas. | Distinguir confianza técnica, ayuda mutua y cumplimiento de acuerdos. Comparar decisiones privadas, conversación y asamblea. | Una relación comercial o una coincidencia en la plaza no garantiza amistad ni cooperación. |
| [Redes de confianza y riesgo agroclimático](https://cienciasagricolas.inifap.gob.mx/index.php/agricolas/es/article/view/2741) estudia la circulación de información entre asistentes técnicos en tres departamentos. El [Banco Mundial, Mente, sociedad y conducta](https://www.worldbank.org/content/dam/Worldbank/Publications/WDR/WDR%202015/Main-Messages-Spanish.pdf) sintetiza decisiones automáticas, influencia social y modelos mentales. | Registrar procedencia y antigüedad de avisos. Probar si ante presión de tiempo se recurre a una fuente conocida. | La muestra de técnicos difiere de la población del pueblo. El efecto del estrés sobre cada decisión es una hipótesis experimental. |
| La [UPRA, Bolívar, sección 5.1.9](https://upra.gov.co/sites/default/files/2026-11/DT_PDR_Bolivar_20251031.pdf#page=181) recoge que el 67 % de productores del departamento vende a intermediarios. | Ofrecer compra en finca con pago inmediato frente a plaza o acopio con costos y demoras. | Es una proporción de productores departamental. No representa un porcentaje del volumen ni la probabilidad de cada venta. |

## Diseño por etapas

### 0 · Línea base reproducible

Guardar una copia con versión, semilla, calendario, ritmo, políticas, saldos y estado de los agentes. Medir durante 30 días simulados la distribución de tiempos, visitas, cosechas, jornales, alertas, faltantes, uso de CPU y memoria. Identificar hogares sin tierra, con varias parcelas, rurales y urbanos. Registrar la escala de distancias antes de interpretar minutos de viaje. Conservar la referencia actual como escenario de control.

### 1 · Información imperfecta, confianza y avisos

- **Brecha actual.** En campo/agro.py la aparición natural activa simultáneamente el problema y la alerta. En campo/Live.java los agentes evalúan todas las parcelas antes de aplicar filtros. En campo/society.py buena parte de los vínculos depende del distrito o de la diferencia entre identificadores.
- **Propuesta.** Separar estado real, señal observable, aviso, verificación y respuesta. Cada agente BESA recibe observaciones locales y mensajes con emisor, origen, momento, confianza y vencimiento. Mantiene memoria por parcela. Cinco retransmisiones de un mismo aviso cuentan como una fuente. Mantener las alertas del operador como intervención identificable.
- **Red social.** Conservar los vínculos históricos como punto de partida. Permitir nuevos contactos por parentesco, vecindad, trabajo compartido y encuentros. Actualizar la fiabilidad técnica con resultados verificables. La negativa por estar cuidando a alguien se distingue de una promesa incumplida.
- **Interfaz.** Alternar entre la vista del investigador y lo que conoce una persona. Mostrar en el mapa el recorrido del aviso y en la ficha qué alternativas tenía, qué eligió y por qué. Hacer visible una señal incierta sin revelar el estado real del lote al agente.
- **Prueba.** Comparar A, comportamiento actual, B, observación individual, y C, observación más avisos. Mantener iguales las condiciones iniciales y el calendario de incidentes. Medir tiempo hasta primera observación, verificación y respuesta, falsas alarmas, casos sin detectar, visitas duplicadas y pérdidas. Separar el efecto de compartir información comparando C con B.

### 2 · El hogar negocia tiempo, comida y trabajo

Sustituir la rotación por identificador de campo/families.py y los horarios uniformes por una propuesta diaria de tareas que cada persona pueda aceptar o renegociar. Mantener prioridades de descanso y cuidado. El hogar comunica qué necesita cubrir y cada agente considera compromisos, habilidades, dinero, distancia y carga acumulada. Permitir relevo de cuidado y devolución de jornadas entre hogares. Evitar que un agente cobre dos jornales simultáneos o que una ayuda cree horas adicionales.

Introducir rutas sobre calles, caminos y entradas de fincas. Hoy las trayectorias rectas permiten cruzar obstáculos. Un aviso sobre tierra cercada da lugar a pedir autorización temporal. Si la familia no responde, la solicitud caduca. Probar el mismo incidente en una vivienda central y otra apartada. Medir minutos de viaje, cuidado pendiente, pérdida de ingresos y distribución de carga dentro del hogar.

### 3 · Mercado, ahorro, crédito y patrimonio

Simular compradores con liquidez, capacidad de transporte, fecha de pago y reputación. El hogar compara ingreso neto, tiempo hasta cobrar, riesgo de merma y reserva de comida. Introducir fiado con límite y vencimiento, préstamo familiar y arrendamiento temporal separado del título. Conservar la posibilidad de decidir manualmente sobre el patrimonio. Comparar crisis de precios y retrasos del camión con y sin crédito. Medir flujo de caja, deuda vencida, faltantes y concentración de tierra. Toda transacción debe conciliar las cuentas de ambas partes. Registrar la emisión experimental aparte.

### 4 · Agua, gobierno y acción colectiva

Representar fuentes, tramos de canal, usuarios aguas arriba y abajo, mantenimiento y acceso doméstico. Comparar la asignación vigente de campo/rural.py con una rotación acordada y un turno de emergencia. La junta puede proponer una reparación, registrar asistencia y compromisos y explicar qué se ejecutó. Probar una temporada seca y el cierre de un camino. Medir hogares sin servicio, riego recibido, costo de transporte, participación y distribución de beneficios.

### 5 · Trayectorias de vida y cultura

Probar calendarios familiares heterogéneos y eventos comunitarios opcionales. Hoy la preferencia de reunión inicial y parte de la participación deportiva y escolar dependen del identificador en campo/community.py. Dar alternativas de aprendizaje, estudio, descanso, culto, cuidado, oficio no agrícola y trabajo temporal fuera del pueblo. Simular migración y remesas solo tras acordar cómo mantener el censo experimental. Para decisiones de largo plazo usar cohortes y períodos más largos que en las pruebas de alertas.

## Arquitectura y datos

Conservar la decisión individual en BESA. Python valida recursos, tiempo, permisos y efectos. El visor representa los resultados. Separar percepción, memoria, red, agenda doméstica, transporte y contabilidad en módulos sustituibles. Cada cambio se activa por escenario. Registrar en SQLite eventos con momento, agente y hogar sintéticos, información disponible, acción, motivo y resultado. Exportar CSV. Procesar mensajes por eventos, evitando recorrer todos los pares en cada minuto.

Para calibrar, revisar los diccionarios y factores de expansión de la [ECV 2025 del DANE](https://microdatos.dane.gov.co/index.php/catalog/905) y la ENUT. Alinear definiciones y dominios antes de comparar. La ECV permite distinguir autorreconocimiento campesino y residencia rural. Para precios usar [SIPSA](https://www.dane.gov.co/index.php/estadisticas-por-tema/agropecuario/sistema-de-informacion-de-precios-sipsa/mayoristas-boletin-mensual-1) como índice mayorista relativo por producto y mercado, manteniendo separadas las UM y los pesos. Para lluvia consultar [IDEAM DHIME](https://www.ideam.gov.co/dhime) y verificar estación, unidades, cobertura y faltantes. Registrar enlace, versión, variable, período, transformación y límites. Esta revisión consultó publicaciones y catálogos. No se descargaron ni ajustaron microdatos.

## Criterios para decidir si se avanza

1. Repetir cada escenario con las mismas condiciones y un flujo aleatorio separado por fuente de incertidumbre. Empezar con tres semillas emparejadas y siete días por variante para comprobar el funcionamiento. Ampliar las réplicas según la variabilidad observada antes de sacar conclusiones.
2. Verificar que un agente aislado no conoce incidentes no observados, que un aviso duplicado no aumenta la confianza y que el reinicio conserva memoria y mensajes pendientes. Las alertas urgentes del operador siguen disponibles.
3. Informar mediana, percentil 90 y casos no resueltos, por hogar y grupo. Mostrar si la mejora de unos se consigue a costa de otros. No declarar éxito porque suba la cosecha total.
4. Comparar rendimiento al mismo ritmo y carga de usuarios. Como umbral inicial propuesto, sostener cuatro minutos simulados por segundo con 300 agentes, sin errores de persistencia. Registrar cualquier deterioro del visor.
5. Revisar los resultados con personas conocedoras del territorio cuando sea posible. Documentar discrepancias y mantener desactivada en producción cualquier regla que todavía requiera aprobación.

**Decisión solicitada.** Autorizar las etapas 0 y 1 en copias aisladas. Revisar juntos las trazas, las diferencias entre A, B y C y el costo de servidor antes de decidir la siguiente etapa.
