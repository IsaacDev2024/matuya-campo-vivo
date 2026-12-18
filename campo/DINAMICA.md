# Campo · Simulación social de Matuya

La [entrada principal](https://wps.jairoserrano.dev/) abre [Campo](https://wps.jairoserrano.dev/campo.html). El [observatorio](https://wps.jairoserrano.dev/analisis.html), [Generaciones](https://wps.jairoserrano.dev/generaciones.html) y la [red personal](https://wps.jairoserrano.dev/vida-red.html) usan la misma partida. El paseo diurno es una reproducción de solo lectura. Las ediciones del mapa afectan al mundo compartido.

La única instancia de producción es el contenedor matuya-social en 127.0.0.1, puerto 8772, con el volumen matuya_dinamica. Se conservaron estos nombres internos para preservar el estado. Apache autentica el acceso, sirve campo.html y envía los recursos y las API al mismo contenedor. Los marcadores antiguos con /social se redirigen a la raíz. Para actualizar el acceso se ejecuta `sudo python3 ops/publicar_social.py` en ~/matuya-dynamics. El Compose clásico crea un mundo separado y no debe usarse para reiniciar esta instancia. Para reiniciarla se utiliza `sudo docker restart -t 45 matuya-social`.

El temporizador matuya-backup guarda el estado por hora y la última copia de SQLite en /var/backups/matuya/campo. Las partidas clásica y de ensayo se retiraron del servicio. Sus volúmenes y copias en /var/backups/matuya/unificacion se conservan aparte. El acceso SSH alternativo de [Sociedad.command](../ops/Sociedad.command) abre el observatorio de la misma partida.

## Historia de la migración

El nuevo mundo arrancó a cuatro minutos simulados por segundo desde una copia del paso 155220, día 109 a las 03 h. Los 300 agentes y 150 familiares siguen formando parte del censo de partida. El reloj avanza mientras el servicio está activo. Los contadores de las nuevas extensiones parten de cero. El resto se hereda de la copia. El primer día es parcial.

## Qué explorar

- En **Ahora**, selecciona un hogar y una persona. La red de contactos muestra hasta 20 vecinos directos. Toca un nodo para cambiar de persona y limpiar los filtros. El hogar u origen común aparece en azul, los contactos frecuentes en verde y un conflicto activo en naranja. La pareja registrada y los destinatarios de información confirmada aparecen debajo. Las líneas representan relaciones dirigidas desde la selección. Una persona del mismo hogar no necesariamente es familiar biológico. El color de conflicto tiene prioridad.
- En **Generaciones**, compara la estructura de edad de los agentes adultos y el dominio de referencia. El panel muestra matrimonios, hogares rurales con títulos, nacimientos y fallecimientos desde la activación.
- En **Movilidad de los hogares**, consulta hasta diez cierres de la ventana elegida. La descarga de los CSV de movilidad y patrimonio incluye todos los hogares y usa por defecto los últimos 30 días. Las trayectorias interactivas se limitan a la última sesión disponible. La racha y el quintil anterior persisten entre reinicios.
- En **Ensayo del subsidio de cuidado** se muestran solo parejas de réplicas terminadas. Cambia el grupo para ver titulares, hogares sin títulos, área rural o centro. El presupuesto corresponde al pago de todo el pueblo. Pulsa Actualizar para incorporar nuevos resultados. Los datos de este ensayo son independientes de los filtros, el reloj y los interruptores del mundo interactivo.
- En el mapa, **Laboratorio → Escenario** permite desactivar o reactivar demografía y conflictos. Los ajustes iniciales de población y residencia solo se ofrecen sobre una copia pausada en su paso inicial. En el mundo ya iniciado aparecen deshabilitados.

![Exploración de la red de una persona](RedSocial.png)

## Residencia y propiedad

El escenario clásico ubicaba las viviendas rurales al final de cada distrito y asignaba parcelas a quienes aparecían primero. Los 12 hogares rurales resultaban sin tierra. La nueva variante intercambia la ubicación completa de dos hogares en cada distrito donde ningún hogar rural tiene título. Prioriza igual número de agentes y después la menor diferencia de efectivo por agente. Se trasladan coordenadas, clasificación rural y tramo de agua, conservando la identidad del hogar, títulos, inventario y efectivo. Se recalculan domicilio, contactos iniciales y rutas.

En la copia inicial, los pares de hogares fueron 20–2, 40–34, 60–42, 79–73, 100–94 y 119–103. Seis hogares rurales tienen en conjunto 16 títulos. Los otros seis siguen sin títulos. Es un diseño para comparar grupos, sin estimación de la proporción regional de propietarios. Cambian simultáneamente distancias, contactos y acceso al agua. Esta intervención sola no identifica un efecto puro del transporte.

## Demografía y relaciones

El módulo reemplazable [dynamics.py](dynamics.py) opera sobre el estado del laboratorio. Se conserva el límite de 300 agentes BESA. El censo total sí puede variar. Los menores pertenecen al hogar y no toman decisiones autónomas. Al llegar a la mayoría de edad pueden asumir un puesto disponible como agentes. Si no hay vacante, continúan como familiares con su trayectoria de estudio, aprendizaje u oficio.

Se registran parejas iniciales de los adultos identificados como papá y mamá. Una nueva unión semanal exige dos adultos de 18 a 45 años, libres de pareja, contactados, del mismo distrito, de distinto hogar de origen registrado, con al menos otro miembro BESA en cada hogar que dejan. El primer candidato recibe una oportunidad con probabilidad 0,003 cada semana. Se conservan ingresos y títulos individuales. El modelo reserva 44 lotes adicionales. [Infraestructura](ESTUDIO.md) permite anticipar construcción con fondos municipales. La red de parentesco identifica el núcleo inicial, sin genealogía completa. Las viviendas adicionales provocan una actualización del mapa.

Cada día se evalúan nacimientos para parejas convivientes cuyo integrante más joven tiene de 20 a 42 años, con probabilidad 0,09/365 y separación mínima de 730 días desde el último nacimiento registrado. Desde 60 años se evalúa una probabilidad diaria de fallecimiento sintética de min(0,25, 0,015 × 1,09 elevado a los años sobre 60) / 365. El último agente de un hogar queda protegido para mantener la administración de bienes y cuidados. El efectivo se distribuye en partes iguales entre los demás agentes convivientes. Los títulos y participaciones laborales pasan a la pareja presente o, en su defecto, al primer heredero conviviente por identificador. Los arriendos del arrendatario fallecido terminan. Son reglas de simulación sin pretensión de reproducir el derecho sucesoral colombiano. Todos envejecen en el aniversario del mundo.

Los rasgos personales, la habilidad y la memoria de fuentes se mantienen por agente. Los encuentros cercanos en tres jornadas distintas, con separaciones de hasta 30 días, dan prioridad al contacto en futuras comunicaciones. Cada persona recuerda hasta 12 vínculos de este tipo. La activación del mecanismo requiere comunicación C. Cada aviso falso verificado genera tensión hacia su fuente y reduce la confianza técnica. En conflicto, la confianza efectiva de nuevos mensajes de la fuente se multiplica por 0,6. La tensión influye en el estrés y la prioridad de inspecciones dentro de BESA. Una comunicación acertada verificada o una conversación próxima tras dos días permiten reconciliarse. La influencia cuenta entregas atribuidas a una fuente acertada. Un mismo receptor puede volver a contar en incidentes posteriores.

## Movilidad, concentración y límites de interpretación

A las 18 h, después del reparto familiar, se registra cada hogar en /history/movilidad.csv y /history/patrimonio.csv. Las columnas comunes identifican sesión, paso, día y minuto. Se pueden consultar con desde y hasta como en la [guía del observatorio](OBSERVATORIO.md).

- El saldo neto por residente suma efectivo y cuentas pendientes de cobro, resta deuda y divide por todos los residentes, incluidos los familiares.
- El indicador relativo de liquidez utiliza el 60 % de la mediana de los saldos netos por residente entre hogares. Se guardan días totales y racha consecutiva bajo el umbral. No es la línea de pobreza monetaria del DANE.
- La movilidad mide el cambio de quintil de ese saldo. Los empates reciben rango medio. En el primer corte de cada hogar se toma el mismo quintil como inicial y final.
- El capital estima tierra y cercas a precios de referencia del registro, más 25 UM por ampliación de vivienda. El patrimonio neto suma capital y saldo neto familiar. La concentración es la fracción del patrimonio neto total en el quinto superior de hogares, redondeado al hogar más próximo. No se incluyen existencias alimentarias, vivienda básica, herramientas ni capital humano. Los datos de concentración se repiten por hogar y no se suman.

## Calibración parcial con microdatos

[ECV 2025 del DANE, catálogo 905](https://microdatos.dane.gov.co/index.php/catalog/905/get-microdata). Se enlazaron los CSV de [datos de la vivienda](https://microdatos.dane.gov.co/index.php/catalog/905/download/24628) y [características y composición del hogar](https://microdatos.dane.gov.co/index.php/catalog/905/download/24631) por DIRECTORIO. El programa valida unicidad en viviendas. Se filtran P1_DEPARTAMENTO 13, [CLASE 2](https://microdatos.dane.gov.co/index.php/catalog/905/variable/F1/V11), [P2057 igual a 1](https://microdatos.dane.gov.co/index.php/catalog/905/variable/F9/V527) y P6040 de al menos 18 años. Se usa FEX_C de la persona. Solo se conservan agregados y las huellas de los ZIP en [ecv.json](ecv.json).

| Edad | Registros | Proporción ponderada | Agentes iniciales |
|---|---:|---:|---:|
| 18–29 | 356 | 23,25 % | 70 |
| 30–44 | 486 | 29,94 % | 90 |
| 45–59 | 511 | 26,12 % | 78 |
| 60 o más | 441 | 20,69 % | 62 |

Las 1.794 observaciones son de personas adultas autorreconocidas campesinas en centros poblados y rural disperso de Bolívar. Este dominio sirve como referencia para los agentes del pueblo y sus alrededores. No ofrece una estimación de Matuya ni un perfil de toda la población infantil. Se asignan los grupos por cuantiles y se generan edades internas por semilla respetando 16 años de separación mínima entre generaciones registradas. La categoría abierta de 60 o más usa 79 años como extremo inicial sintético. No se han estimado errores de muestreo, tasas vitales ni parámetros de personalidad con esta encuesta.

```sh
python3 ops/ecv.py vivienda.zip composicion.zip > /tmp/perfil-ecv.json
cmp /tmp/perfil-ecv.json campo/ecv.json
```

## Evaluación de una política

[policy.py](../ops/policy.py) vuelve a abrir la copia clásica para cada rama y verifica una huella común de estado antes de activar el subsidio. El experimento piloto cubre 915 minutos, de las 03 h a las 18 h 15, por rama y semilla. La única intervención entre ramas es el apoyo de 0,5 UM por cada 60 minutos efectivos de cuidado individual, sujeto al presupuesto. Las diferencias son tratamiento menos control, con una observación por hogar. Estrés es el promedio de los agentes en el hogar. Los resúmenes incluyen media, mediana, p90 y conteos con diferencia positiva y negativa. El CSV de historia del mundo interactivo no contiene las réplicas.

El piloto comenzó con la primera asignación de edades que ya reproducía las cuotas de la ECV, antes de corregir la separación entre generaciones. El intervalo no atraviesa la medianoche y la migración temporal está apagada. El indicador monetario y las decisiones de cuidado no usan directamente la edad del adulto. Para estudiar demografía se debe usar la versión corregida.

## Verificación

La prueba de cinco años ejecuta únicamente las actualizaciones demográficas y de edades con los demás procesos congelados. De 450 habitantes iniciales se pasó a 449, con 27 nacimientos, 28 fallecimientos, 3 hogares nuevos y 300 agentes activos. Se verificaron conservación del efectivo y consistencia entre censo e integrantes de cada vivienda. No se simularon cinco años de economía completa ni se estimó una predicción poblacional.

Para contraste territorial siguen pendientes una revisión con personas de la región, tasas vitales observadas y validación del comportamiento de hogares por tenencia y acceso a servicios. El contraste de corto plazo no establece efectos sobre pobreza persistente ni movilidad intergeneracional.

## Reproducir una instancia aislada

El [archivo Compose](../ops/social.yaml) permite preparar otro servidor. Requiere una copia clásica con 300 agentes y 120 hogares, sin extensiones del laboratorio ni arriendos. El inicializador se niega a escribir si el volumen contiene datos. Los directorios de origen y resultados deben permitir lectura al UID 10001. Usa un nombre de proyecto nuevo y un puerto disponible. No conectes un segundo reloj a un volumen activo.

```sh
export SOCIAL_SNAPSHOT=/ruta/a/copia
export SOCIAL_RESULTS=/ruta/a/resultados
export SOCIAL_PORT=8773
mkdir -p "$SOCIAL_RESULTS"
docker compose -f ops/social.yaml -p ensayo-nuevo run --build --rm inicializar
docker compose -f ops/social.yaml -p ensayo-nuevo up -d --build laboratorio
curl -fsS "http://127.0.0.1:$SOCIAL_PORT/healthz"
```

Para realizar el contraste en ese servidor con la misma versión de código se puede usar el siguiente comando. El directorio no debe contener resultados anteriores con el mismo nombre. El archivo se publica al final para que el observatorio nunca lea una línea incompleta. La API /policy entrega resultados agregados por semilla y grupo, sin los saldos individuales del ensayo.

```sh
docker build -t matuya-social-estudio .
docker run --rm --network none --read-only --tmpfs /tmp --no-healthcheck \
  -v "$SOCIAL_SNAPSHOT:/snapshot:ro" -v "$PWD/ops:/ops:ro" \
  -e PYTHONPATH=/app matuya-social-estudio python /ops/policy.py 915 381 382 383 \
  > "$SOCIAL_RESULTS/care.jsonl.part" &&
mv -n "$SOCIAL_RESULTS/care.jsonl.part" "$SOCIAL_RESULTS/care.jsonl"
```

Las opciones demography y relations se pueden alternar desde el panel o mediante POST /live con op igual a lab y una clave booleana. Las claves balance y ages requieren value igual a true, pausa y paso inicial. Los nuevos campos quedan en el archivo world.json de la copia. El perfil ECV y los indicadores existen fuera del motor BESA, que sigue decidiendo la acción individual. Para agregar políticas, mantener las dos ramas iniciales idénticas hasta el punto de intervención en [policy.py](../ops/policy.py).

## Revisión territorial pendiente

Contrastar con hogares de residencia central y dispersa, con y sin tierra. Registrar por separado si la descripción corresponde a la experiencia de la persona, qué decisión habría tomado y por qué. Preguntar cómo se acuerdan los relevos, a quién se llama ante una señal dudosa, cómo se negocian ventas, cuáles son los tiempos reales de viaje y qué sucede con una parcela al separarse un hogar. Trabajar con resultados agregados y consentimiento previo. Distinguir una discrepancia en la regla de una discrepancia en su frecuencia. Validar los cambios con nuevas réplicas y mantener una muestra de contraste separada.

## Interpretar las comparaciones

El contraste de la semilla 381 se repitió con la corrección de edades. Coincidieron los valores de saldo, faltante alimentario, cuidado, estrés, deuda, residencia y títulos de los 120 hogares en cada rama y el gasto público. Esta verificación se limita a esa ventana y semilla. No implica que las edades carezcan de efecto a largo plazo.

En el primer cierre del laboratorio social se registraron 38 hogares bajo el umbral relativo de 41,78 UM por integrante y una concentración estimada del 48,6 % del patrimonio en el quinto superior. El primer cierre fija la categoría inicial de cada hogar. Se necesitan al menos dos cierres para medir movilidad. La distribución experimental no debe interpretarse como una estimación de riqueza para Bolívar.

La integridad de SQLite se verificó con quick_check. La suite de 45 pruebas se ejecutó en Docker sin abrir puertos ni montar el volumen de producción. Se comprobaron los filtros territoriales, la navegación entre personas, la tabla de cierres y el selector de política en el navegador. La validación con habitantes está pendiente y cuenta con un [protocolo de contraste territorial](VALIDACION_TERRITORIAL.md).

### Resultados del ensayo de cuidado

El [CSV de impacto](ImpactoCuidado.csv) contiene 75 filas de resultados agregados. El [verificador](../ops/care_report.py) comprueba las huellas iniciales, las ventanas, la cobertura y las medias a partir de los pares por hogar. Los importes expresan UM ficticias.

| Semilla | Pago total | Diferencia media de saldo por hogar | Centro | Rural | Diferencia media de cuidado |
|---|---:|---:|---:|---:|---:|
| 381 | 129 | +1,068 | +1,108 | +0,708 | 0 min |
| 382 | 130 | +1,076 | +1,117 | +0,709 | 0 min |
| 383 | 130 | +1,076 | +1,113 | +0,750 | 0 min |

En cada réplica, un hogar redujo su faltante alimentario y ninguno lo aumentó. El gasto se repite en el archivo para contextualizar cada indicador y no se debe sumar entre filas. Se contabilizan cambios superiores a 0,0000001 en valor absoluto. Variaciones de precio y reparto pueden producir diferencias de saldo muy pequeñas incluso en hogares que no cobraron el apoyo directamente.

El subsidio remunera minutos ya realizados. El modelo no incluye una decisión explícita sobre cuánto cuidado ofrecer a cambio de una tarifa. El resultado sirve para estudiar la distribución del dinero en esa jornada. Para analizar cambios de conducta, se necesita contrastar reglas de negociación que incorporen el beneficio anticipado y observar varias jornadas. La diferencia territorial de saldos no aísla el efecto de residir en una zona.
