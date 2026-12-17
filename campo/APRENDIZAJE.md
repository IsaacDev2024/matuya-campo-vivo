# Aprendizaje individual, metas emergentes y evolución cultural

[Motor adaptativo · implementación, controles y límites](MOTOR_ADAPTATIVO.md)

**Estado de la propuesta.** Este diseño complementa el [motor actual](MOTOR.md). La memoria social, los rasgos, la confianza, los proyectos y la deliberación eBDI ya existen. La primera versión cubre generación acotada, preferencias, transmisión, genealogía y adopción. Los ejemplos más amplios siguen como diseño de investigación. Las cifras de los ejemplos son ilustrativas.

## Qué cuenta como meta nueva

| Cambio observado | Ejemplo campesino | Cómo clasificarlo |
|---|---|---|
| Preferencia | Tras varias cosechas aumenta el peso que doy al ñame. | Cambia la valoración de una opción existente. |
| Plan | Separo el consumo familiar antes de llevar el excedente a la plaza. | Cambia la secuencia de acciones para un objetivo conocido. |
| Meta | Quiero disponer de dos días de comida antes de una interrupción de transporte prevista. | Se propone una condición de éxito, un ámbito y un horizonte previamente ausentes del repertorio. |
| Práctica colectiva | Varios hogares mantienen reservas y acuerdan avisarse de faltantes. | Hay adopción independiente y coordinación verificable. |
| Institución | La comunidad aprueba un depósito con custodios, presupuesto, aportes y derechos de retiro. | Existen reglas colectivas, recursos comprometidos y rendición de cuentas. |

La reserva alimentaria merece una comprobación especial. Matuya dispone de despensa, reservas configurables y reglas de venta. Antes de registrar el objetivo de dos días, comparar con la política de [comercio](trading.py) y las reglas de [medios de vida](livelihoods.py). Si se limita a variar `reserveDays`, clasificarlo como un ajuste de política. Solo hay una meta diferenciada si existe una condición que antes no se evaluaba, por ejemplo anticipar una interrupción percibida y comprobar cobertura durante un horizonte concreto. Crear otro nombre o traducir una etiqueta no aporta novedad.

En el código actual, con comercio habilitado, la reserva del hogar se calcula a partir de la reserva de la tienda, el perfil de riesgo del primer integrante laboral, el nivel de vivienda y el efectivo disponible. La regla suma un día si el riesgo supera 0,6, añade el nivel de vivienda menos uno y resta un día si el efectivo es menor de 5 UM. El resultado tiene mínimo cero. La meta propuesta tendría que evaluarse frente a esa conducta de referencia, incluyendo el coste de renunciar a vender y el riesgo de merma.

## Arquitectura propuesta

```mermaid
flowchart LR
    subgraph Persona
      P[Percepciones locales] --> B[Creencias y emociones]
      B --> D[Deliberación eBDI]
      D --> I[Intención y plan]
      I --> A[Acciones autorizadas]
      A --> M[Episodios y resultados]
      M --> L[Aprendizaje individual]
      L --> G[Candidatos de meta]
      G --> V[Factibilidad y equivalencias]
      V --> D
    end
    A --> W[Mundo y recursos]
    W --> P
    M --> S[Relaciones y mensajes]
    S --> B
    S --> C[Adopción en otros hogares]
    C --> J[Deliberación comunitaria]
    J --> W
```

El aprendizaje funciona en tres escalas temporales. Las emergencias y restricciones se verifican durante el paso. Una vez conocido el resultado se actualiza el episodio. El cierre diario o semanal busca patrones y propone metas con un presupuesto de cómputo acotado. No se necesita generar texto o entrenar un modelo por residente en cada minuto.

### Qué guardar en la memoria

| Registro | Datos mínimos | Pregunta de auditoría |
|---|---|---|
| Percepción | UID, paso, variable, unidad, valor, origen, vigencia, confianza | ¿Qué podía saber la persona en ese momento? |
| Decisión | Opciones ofrecidas y excluidas, motivo de exclusión, valores y pesos, semilla, política y versión | ¿Qué alternativa habría ganado sin el ajuste emocional? |
| Intención | Identificador, alcance, meta y versión, compromiso, recursos, vencimiento | ¿Qué esperaba conseguir y a qué coste? |
| Ejecución | Inicio, viaje, tiempo efectivo, interrupciones, reintentos, transferencias | ¿Qué se hizo realmente? |
| Resultado | Paso de evaluación, situación previa y posterior, indicador, daños, datos faltantes | ¿Se alcanzó el criterio y quién soportó el coste? |
| Aprendizaje | Episodios utilizados, estimación anterior y nueva, incertidumbre, contexto | ¿Por qué cambió la preferencia? |
| Transmisión | Emisor, receptor, canal, versión, confianza previa, respuesta y resultado local | ¿Cómo llegó la práctica a este hogar? |

Separar la memoria disponible para el agente del registro completo del investigador. Una oferta rechazada no revela cuánto habría ganado el agente si la hubiera aceptado. Una venta confirmada permite observar el ingreso inmediato. El déficit alimentario posterior se conoce al cerrar la canasta correspondiente. Hasta entonces, el resultado diferido sigue pendiente. Si hay varias causas posibles, conservarlas y evitar conceder a la última acción todo el mérito o toda la culpa.

### Métodos que se pueden sustituir

| Método candidato | Uso | Coste y límite esperado |
|---|---|---|
| Media móvil o aprendizaje tabular | Aprender el rendimiento de acciones repetidas en contextos discretos. | Actualización pequeña por episodio. Demasiadas combinaciones generan tablas poco pobladas. |
| Bandido contextual | Elegir entre alternativas ya factibles considerando necesidad, clima y recursos. | Coste ligado a candidatas y rasgos. Las consecuencias diferidas necesitan seguimiento adicional. |
| Razonamiento basado en casos | Buscar experiencias comparables y explicar el precedente al evaluador. | Requiere índices y memoria acotada. Parecido no implica causalidad. |
| Minería de secuencias | Localizar necesidades repetidas, planes y condiciones de éxito candidatas. | Ejecutar en lotes con longitud y frecuencia limitadas. Filtrar coincidencias. |
| Aprendizaje social | Actualizar expectativas al escuchar o presenciar experiencias de terceros. | Coste por contacto. Evitar que el mismo rumor cuente como evidencia independiente. |
| Búsqueda evolutiva | Explorar planes y políticas en réplicas aisladas. | Muchas simulaciones. Reservar para experimentos fuera del ciclo principal. |
| Modelo de lenguaje | Resumir trazas o proponer hipótesis para revisión humana. | Coste y variabilidad externos. No forma parte del reloj ni tiene autoridad para ejecutar acciones. |

La primera implementación propuesta combina estimaciones tabulares, memoria de casos y búsquedas periódicas. Es posible comparar otras políticas manteniendo las mismas entradas, criterios de éxito y reglas de ejecución.

## Valoración y aprendizaje de preferencias

Primero se aplican restricciones de derechos, edad, solvencia, disponibilidad, cuidado y seguridad. Después se determina el nivel prioritario y se comparan alternativas factibles. Una conducta lucrativa que exige gastar dos veces el mismo saldo queda excluida antes de puntuarla.

Para una meta g en un contexto c se propone la siguiente utilidad, distinta de la fórmula de activación actualmente implementada.

```text
U(g,c) = P(g,c) × B(g,c) − C(g,c) − R(g,c) + E(g,c) + S(g,c)
```

| Término | Interpretación para el ensayo |
|---|---|
| P | Probabilidad estimada de éxito en el plazo. Guardar cuántos resultados la respaldan. |
| B | Beneficio condicionado al éxito, por ejemplo reducción esperada del faltante. |
| C | Coste esperado de tiempo, recursos y oportunidades, aunque el intento fracase. |
| R | Penalización por daños adicionales o evidencia escasa. Evitar descontar dos veces el mismo riesgo. |
| E | Ajuste por felicidad, seguridad y esperanza. Registrar la contribución de cada eje. |
| S | Evidencia social ponderada por confianza, procedencia y similitud del contexto. |

P está entre cero y uno. Los demás términos se convierten a una escala común mediante pesos explícitos y versionados. Conservar también los valores brutos en kg, UM y minutos. Si el factor emocional ya modifica B, no volver a sumar el mismo efecto en E. El valor de U permite comparar alternativas y no es una probabilidad.

**Ejemplo numérico sintético.** Con P = 0,75, B = 0,80, C = 0,20, R = 0,10, E = 0,05 y S = 0,04, U resulta 0,39. Si otra meta del mismo nivel obtiene 0,44 podría ganar al elegir el máximo. El uso de Softmax exige una temperatura adecuada a esta escala. Con temperatura cero se conserva el desempate estable.

Una primera regla para actualizar P después de un intento evaluable sería la siguiente.

```text
P_nueva = P_anterior + α × (resultado − P_anterior)
```

Con α = 0,20 y P anterior de 0,75, un éxito lleva la estimación a 0,80 y un fracaso a 0,60. Los dos casos parten del mismo valor. Un intento sin observación final no actualiza P. La tasa α es una hipótesis experimental. Conservar recuentos por contexto, antigüedad y dispersión. Comparar la media móvil con un estimador que dé menos peso a muestras escasas. Distinguir experiencia personal, consejo ajeno y resultado de una réplica del investigador.

## Descubrimiento y ciclo de vida

1. **Detectar una necesidad.** Por ejemplo, faltantes repetidos después de vender excedentes. Registrar también periodos en que hubo ventas sin faltante.
2. **Formular una condición verificable.** Combinar únicamente indicadores disponibles, unidades reconocidas, comparadores, ámbito y plazo. Registrar los episodios de origen y la primera fecha posible de observación.
3. **Buscar equivalencias.** Comparar el predicado normalizado con metas originales, prácticas aprendidas y políticas del mundo. Una variación de parámetro puede ser una nueva versión de una misma práctica.
4. **Comprobar factibilidad.** Verificar capacidades, inventario, presupuesto, plazos y restricciones. Si falta una acción, guardar el candidato como bloqueado con la razón. No otorgar recompensas.
5. **Contrastar en una copia.** Ejecutar réplicas pareadas con y sin la propuesta. Los resultados futuros de esas réplicas no se revelan al habitante del mundo activo.
6. **Probar y observar.** Una política experimental habilitada puede ofrecer la meta a su autor. Limitar intentos por necesidad, horizonte, coste y número de candidatos activos.
7. **Revisar, transmitir o retirar.** Guardar cada versión. Una práctica puede caducar al cambiar el clima, dejar de ser viable por falta de tierra o abandonarse tras pérdidas persistentes.

### Ejemplo de registro propuesto

Los siguientes nombres y valores ilustran el contrato de datos. Este JSON no es un comando de la API actual.

```json
{
  "id": "aprendida-H12-001",
  "version": 1,
  "estado": "candidata",
  "autor": "C27",
  "hogar": "H12",
  "origen": ["episodio-8", "episodio-20"],
  "padres": [],
  "contexto": "aviso_local_de_interrupcion",
  "objetivo": {
    "indicador": "cobertura_alimentaria_dias",
    "operador": ">=",
    "umbral": 2,
    "ambito": "hogar",
    "evaluar_en": "inicio_previsto_de_interrupcion"
  },
  "acciones_candidatas": ["reservar_autoconsumo", "vender_excedente"],
  "limites": {"gasto_UM": 6, "trabajo_min": 30},
  "caducidad_dias": 14,
  "politica": "ensayo-1"
}
```

Cobertura en días = kg equivalentes aprovechables de la despensa / demanda diaria prevista del hogar en kg equivalentes. El numerador descuenta compromisos y mermas. Si la demanda es cero o desconocida, marcar la métrica como no evaluable. El cálculo debe respetar la composición del hogar y el criterio alimentario de [rural.py](rural.py). No se puede interpretar la masa almacenada como suficiencia nutricional.

El criterio de éxito es alcanzar la cobertura antes de la interrupción prevista. Medir por separado si el aviso fue acertado, si disminuyó el hambre y si se sacrificó demasiado ingreso. Una reserva puede cumplir su objetivo inmediato y aun así perjudicar las finanzas del hogar.

## Del individuo a la sociedad

La difusión propuesta exige un contacto observable. El receptor recibe un relato y su procedencia, forma una expectativa y puede rechazarlo, probarlo o modificarlo. El prestigio o parentesco pueden influir en la expectativa, sin sustituir los resultados propios. Si tres vecinos repiten la experiencia de una misma familia, conservar una fuente original y tres retransmisiones.

| Día hipotético | Hecho | Evidencia necesaria |
|---:|---|---|
| 1 | Un hogar vende su excedente. | Inventario y comprobante de venta. |
| 15–18 | Una interrupción de suministro coincide con déficit. | Precios, capacidad de transporte, demanda y faltantes. |
| 30–35 | Un integrante propone proteger la reserva ante avisos. | Episodios previos, objetivo y comparación con políticas existentes. |
| 60 | Un vecino conoce la práctica. | Conversación o reunión con origen verificable. |
| 90 | Otros hogares la prueban o descartan. | Decisiones locales y resultados por hogar. |
| 150 | Se plantea una reserva común. | Proponentes, participantes, inventario posible y costes. |
| 200 | La asamblea podría aprobar, modificar o rechazar el proyecto. | Quórum, votos, presupuesto, responsables y reglas de retiro. |

Esta cronología ilustra una trayectoria posible. No es una secuencia programada ni un resultado observado. La adopción puede detenerse, surgir en paralelo sin contacto o revertirse. La transmisión entre generaciones requiere episodios de convivencia o mentoría y una decisión posterior del aprendiz. El parentesco por sí solo no prueba transmisión.

Una caja común, cooperativa o depósito colectivo necesita contabilidad propia. La entrega de un hogar debe reducir su inventario y aumentar el de la institución por la misma cantidad, descontando pérdidas registradas. Se requieren derechos de acceso, reglas de reparto, mecanismos de salida y trazas de administración. El mismo esquema permite investigar ayuda mutua, crédito informal, especialización, conflictos y desigualdad sin imponer su aparición.

## Observatorio propuesto

El recorrido de auditoría partiría de una curva del pueblo, seguiría una práctica y su versión, abriría los hogares expuestos y llegaría al episodio que originó una elección individual. Para cada relación conservar fecha, dirección y tipo de vínculo. Separar versiones derivadas, imitaciones y descubrimientos independientes.

| Indicador | Definición operativa |
|---|---|
| Novedad | Predicados nuevos tras deduplicación por periodo. Informar candidatos bloqueados por separado. |
| Adopción | Hogares expuestos y elegibles que ejecutan la práctica por primera vez / hogares expuestos y elegibles durante la ventana. |
| Persistencia | Fracción de una cohorte de adoptantes que sigue ejecutando la práctica tras un plazo declarado y con oportunidades reales. |
| Abandono | Hogares que deciden dejar la práctica. Separar fallecimiento, traslado, falta de oportunidad y pérdida de seguimiento. |
| Difusión | Tiempo desde primera exposición hasta primera ejecución, incluyendo receptores todavía sin adopción como observaciones censuradas. |
| Transmisión intergeneracional | Adopciones posteriores a mentorías identificadas, comparadas con hogares sin esa exposición. |
| Diversidad | Número de estrategias distintas y entropía de Shannon en bits, H = −Σ pᵢ log₂ pᵢ, sobre elecciones o ejecuciones según la serie. |
| Beneficio y distribución | Diferencias de déficit, ingreso, cuidados, asistencia escolar y estrés por hogar y grupo, incluyendo a quienes no adoptan. |
| Coste cognitivo | CPU por paso y por elección efectiva, propuestas descartadas, esperas y memoria por agente. Distinguir el coste del ciclo completo del coste del selector aislado. |

Publicar periodo, población expuesta, numerador, denominador, faltantes y versión de política. Si el denominador es cero, mostrar «sin observaciones». Una elección no equivale a una ejecución. Una mayor entropía indica dispersión de conductas y admite tanto adaptación como desorganización.

## Protocolo experimental

| Tratamiento | Qué puede cambiar | Qué permite estudiar |
|---|---|---|
| A · Catálogo fijo | Las reglas de referencia, las emociones y la dinámica social actual siguen operando. No se generan objetivos nuevos. | Línea base de Matuya. |
| B · Aprendizaje individual | Cada agente actualiza preferencias y puede formular metas a partir de episodios propios. | Diferencia B − A del aprendizaje individual añadido. |
| C · Aprendizaje colectivo | Se añade transmisión explícita de prácticas, versiones y resultados locales. | Diferencia C − B de la difusión añadida. |

Mantener las conversaciones normales en los tres mundos. Aislar el envío de prácticas aprendidas para que C − B no confunda difusión con simple existencia de interacción. Si se habilitan instituciones nuevas, añadir un tratamiento separado. Para distinguir actualización de pesos de generación de metas, ejecutar también B con el generador deshabilitado.

1. Archivar revisión de código, parámetros, población, semilla inicial, condiciones climáticas, versión del catálogo y estado previo al tratamiento. Emparejar las réplicas por semilla y separar los flujos aleatorios de shocks y aprendizaje.
2. Definir antes de correr el experimento el periodo de adaptación, las ventanas de observación, el indicador principal, los límites de perjuicio y el criterio de abandono. Estimar el número de réplicas con la variación entre semillas de un piloto.
3. Usar estados y oportunidades comparables. Registrar cualquier cambio externo y repetirlo en el mismo paso de cada tratamiento. Si las acciones cambian la exposición, medir también ese cambio.
4. Calcular diferencias pareadas por semilla. La unidad de réplica es el mundo simulado. Los habitantes conectados de un pueblo no aportan cientos de réplicas independientes.
5. Informar dispersión, intervalos de incertidumbre, resultados adversos y sensibilidad a parámetros. Evaluar fuera de las semillas utilizadas para ajustar el modelo. La validación externa requiere evidencia de campo independiente.
6. Conservar un modo de reproducción con la política fija. Desactivar la extensión detiene el aprendizaje futuro. Para deshacer consecuencias económicas o sociales ya ejecutadas, volver a un corte completo en otra réplica.

### Casos mínimos para aceptar la implementación

- La misma observación retransmitida no multiplica el peso de la evidencia. Una práctica puede aparecer independientemente y conservar genealogías distintas.
- Un agente sin acceso a una noticia no la utiliza. Un corte histórico no contiene metas descubiertas en el futuro.
- Un cambio de nombre, idioma o umbral existente no infla el contador de descubrimientos.
- Un intento sin desenlace no se interpreta como fracaso. Una recompensa tardía se acredita una sola vez.
- Una propuesta inviable no produce recursos ni altera el saldo. Una meta aprendida no puede anular sueño, atención prioritaria, derechos de acceso o escuela.
- Después de guardar y restaurar se conservan autoría, versión, episodios, crédito pendiente y semillas. Con el aprendizaje desactivado se conserva la trayectoria de referencia.
