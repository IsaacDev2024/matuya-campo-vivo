# Incertidumbre y recuperación en el ABM de Matuya

[Campo](https://wps.jairoserrano.dev/campo.html) · [Indicadores](https://wps.jairoserrano.dev/estudio.html?view=town) · [Fuentes](FUENTES.md) · [Auditoría](ESTUDIO.md)

Cada habitante tiene un agente Human en BESA y un identificador persistente. La misma persona cambia de capacidades al crecer. En [Live.java](Live.java) las guardias React, Domestic, Contact y Converse atienden trabajo, vida doméstica, cuidado y conversaciones. El coordinador Python prepara percepciones, proyectos e instituciones y liquida resultados. El navegador presenta el mundo y envía intervenciones. Una unidad de tiempo del motor equivale a un minuto simulado. Acelerar la reproducción cambia cuántos pasos se procesan por segundo.

## Cómo experimentar

1. Abre **Laboratorio → Incertidumbre y recuperación** en la vista de investigador. Anota el paso, la semilla y los parámetros. Los cambios se guardan y afectan a todos los observadores. Para un ensayo controlado usa una copia aislada del estado inicial.
2. Ajusta los controles. Con incidencia cero puedes introducir solo los incidentes que elijas. **Provocar incidente** aplica el tipo seleccionado, intensidad del 1 al 100 % y duración inicial de 1 a 72 horas. La selección de persona u hogar es reproducible. La duración excluye la fase de recuperación.
3. En **Estudio social → Indicadores** abre **Comparar antes, durante y después**. Cada caso guarda una línea base inmediatamente anterior al efecto, la última muestra cada 15 pasos, el cierre y una observación 1.440 pasos después del cierre. El estrés es la media de trabajadores con datos en el ámbito afectado. El déficit de alimentos de los hogares, caja del mercado y total de reparaciones son del pueblo. El déficit refleja la última actualización alimentaria. Las composiciones de los grupos pueden cambiar.
4. En **Persona y hogar** revisa el plan semanal, las alternativas y el sorteo. Abre una decisión agrícola para ver los factores y la probabilidad. Los registros anteriores a esta versión carecen de estos datos. Puedes exportar el corte desde el estudio.
5. Para estimar efectos compara réplicas con y sin intervención, partiendo de la misma copia y semilla por par, repitiendo con varias semillas y a iguales horas simuladas. Controla solapamientos, cambios de composición y calendario laboral. Una variación antes y después por sí sola no identifica causalidad.

## Procesos y límites

[incertidumbre.py](incertidumbre.py) administra el estado serializable en `lab.risk`. [lab.py](lab.py) valida cada entero de 0 a 100 y comunica los valores a BESA. La tabla indica los valores iniciales que se instalaron como hipótesis de trabajo. En las fórmulas se dividen por 100.

| Control | Clave | Inicial | Alcance |
|---|---|---:|---|
| Variabilidad | variability | 25 | Temperatura de proyectos y parcelas. Cero elige el máximo y conserva el primer empate. |
| Influencia | influence | 40 | Confianza en avisos recibidos multiplicada por 0,6 + influencia, acotada a 1. También escala el peso de reconciliaciones en las visitas. |
| Desgaste | wear | 30 | Escala lluvia, desgaste y probabilidad de avería en infraestructura y deterioro de casas en proporción a desgaste / 0,3. |
| Incidencia | incidence | 15 | Probabilidad diaria de intentar iniciar un incidente a las 05:00 para todo el pueblo. |
| Emoción | emotion | 70 | Peso del estrés en las temperaturas. Otras vías emocionales existentes siguen operando. |
| Olvido | forget | 20 | Cada reconciliación de menos de 14 días aporta 0,03 × (1 − olvido) elevado a los días transcurridos, con suma limitada a 0,12 antes de influencia. No borra el archivo. |
| Recuperación | recovery | 50 | Acelera la remisión y escala el avance de obras por 0,5 + recuperación. Los materiales siguen requiriendo presupuesto. |
| Volatilidad | volatility | 15 | Máximo recargo durante alzas del costo de huevos, leche y aceite. |

La diversidad de actividades medida con Shannon en [memoria.py](memoria.py) se expresa en bits. Puede subir por horarios distintos aun sin sorteos. El deterioro material se mide en puntos de condición. La incertidumbre se expresa mediante probabilidades de alternativas. Ninguna de estas magnitudes equivale por sí sola a bienestar o fidelidad del modelo.

### Elección y persistencia

Para proyectos semanales, [lifecourse.py](lifecourse.py) excluye visitas sin contactos disponibles y puntúa formación, visitas, descanso y faena. Se sustituyó el ruido aditivo anterior por un solo sorteo Softmax. Con puntuaciones s y temperatura T positiva se normalizan los pesos exp((s − máximo) / T). La temperatura es variabilidad × (0,18 + 0,24 × emoción × estrés / 100). La selección guarda puntuaciones, probabilidades, máximo, temperatura y extracción. La intención se mantiene hasta la próxima planificación. Las obligaciones pueden desplazar su ejecución.

En React se conservan las restricciones de acceso, turnos, descanso, comida, cuidados y emergencias. Solo al iniciar una tarea se consideran las dos primeras parcelas elegibles si coinciden prioridad y ocupación, no hay urgencia y la diferencia es como máximo 120 puntos. T = variabilidad × (65 + 40 × curiosidad + 0,7 × emoción × estrés). La segunda opción gana si el sorteo es menor que 1 / (1 + exp((primera − segunda) / T)). Los índices internos parten de cero. La interfaz parte de uno. La guardia vuelve a evaluar necesidades al desplazarse sin repetir el sorteo durante el trayecto. Los menores y demás residentes domésticos conservan sus propias reglas por edad, escuela y cuidado.

Python usa [evidence.stream](evidence.py) con BLAKE2s, semilla del mundo y claves por proceso, día o paso, tipo o UID. Java usa SplittableRandom con semilla, paso y hash del UID. La reproducción requiere conservar estado, versión, semilla, orden de candidatos e intervenciones. No se garantiza equivalencia de trayectorias entre versiones.

### Incidentes y respuesta

Cada intento automático elige un tipo equiprobable, intensidad entre 0,25 y 0,85 y duración entera de 6 a 36 horas. Solo se permite un caso activo por tipo, incluida la remisión. Un intento duplicado se descarta. El operador puede enviar, por ejemplo, este cuerpo por POST autenticado a `/live` en una copia de pruebas.

```json
{"op":"lab","key":"incident","value":"familiar","peak":50,"hours":12}
```

| Tipo | Efecto con intensidad I |
|---|---|
| Personal | Un trabajador seleccionado por UID recibe presión. |
| Familiar | El hogar de un trabajador recibe presión. Los hogares con más trabajadores tienen mayor probabilidad de selección. |
| Comunitario | Los avisos indirectos multiplican su confianza por 1 − 0,7 I antes de aplicar tensiones. Las verificaciones posteriores alimentan la confianza existente. |
| Económico | El costo de los complementos se multiplica por 1 + volatilidad × I en la liquidación comercial. |
| Ambiental | La capacidad de transporte restante se multiplica por 1 − 0,8 I. |
| Institucional | El avance de obras se multiplica por 1 − 0,75 I. |

Las presiones personal y familiar suman como máximo uno. Añaden hasta 42 puntos a la carga objetivo de estrés del trabajador despierto y hasta 0,04 de gasto adicional de energía por minuto activo del residente doméstico. Los efectos se transmiten por los procesos existentes de relaciones, mercado y obras. Una perturbación breve puede terminar antes del mercado y no alterar ninguna compra.

Al finalizar la fase inicial, cada paso resta intensidad máxima × (1 + 5 × recuperación) / 1.440, con un multiplicador de 1,2 si Administración acumuló al menos 60 minutos en la jornada previa. La carga integra intensidad por minuto. El historial en memoria retiene los últimos 12 cierres y los casos activos. Un caso desplazado antes de las 24 horas pierde el seguimiento tardío en este panel. Los cortes conservan el estado disponible al archivarse. El cierre mide la desaparición del estímulo directo. La recuperación observada de la sociedad requiere comparar indicadores con controles.

## Verificación reproducible

Ejecuta `bash ops/pruebas.sh` en un servidor de pruebas con Docker. [test_incertidumbre.py](../test_incertidumbre.py) verifica límites, repetición, cierre, seguimiento, mercado y una guardia BESA real ante empate y emergencia.

En la imagen d183b07db6d6 se ensayó el selector de proyectos con día 1, UID C1, estrés 50, emoción 70 %, puntuaciones A = 1 y B = 0,9, semillas 0 a 999. Se obtuvo lo siguiente.

| Variabilidad | T | Probabilidad B | Veces B en 1.000 |
|---:|---:|---:|---:|
| 0 % | 0 | 0 % | 0 |
| 25 % | 0,066 | 18,02 % | 183 |
| 100 % | 0,264 | 40,64 % | 402 |

```python
from campo import incertidumbre as r

for v in (0, 25, 100):
    w = dict(day=1, lab={})
    r.configure(w, "variability", v)
    count = 0
    for seed in range(1000):
        w["lab"]["seed"] = seed
        k, p = r.project(w, dict(uid="C1", stress=50), dict(A=1, B=.9))
        count += k == "B"
    print(v, p["temperature"], p["probabilities"]["B"], count)
```

Esta prueba caracteriza el selector aislado. La calibración empírica de las probabilidades y la validación externa quedan abiertas.
