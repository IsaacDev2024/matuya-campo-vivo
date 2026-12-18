# Vivienda y patrimonio en Matuya

En [Contratos y obras](https://wps.jairoserrano.dev/estudio.html?view=work) abre **Mercado inmobiliario**. Una fila representa un inmueble. Pulsa el identificador del titular para consultar **Vivienda y patrimonio**. La ficha reúne la vivienda donde reside, las que posee y las operaciones recientes. Una casa libre puede ser privada. «Libre» describe la ocupación.

Para seguir una decisión individual, compara la última intención con los movimientos del mismo día. Si varias personas intentaron comprar el mismo solar, solo una recibe la escritura. La ficha muestra los recursos al liquidar y las preferencias del agente. La bitácora conserva las 200 operaciones más recientes del pueblo y contadores acumulados. Las escenas anteriores a la incorporación del mercado carecen de escrituras. Para consultar una situación pasada, elige una escena posterior a la activación.

## Estado y calendario

* [Inventario físico](inmuebles.py) gestiona los solares, la ocupación, el desgaste y la entrega municipal. [Mercado](vivienda.py) gestiona las escrituras, los pagos y el informe. El nuevo hogar conserva la escritura de la vivienda libre que ocupa. La formación de parejas sigue las reglas de [demografía](dynamics.py).
* Al activar el mercado se asigna la vivienda existente al trabajador residente de menor identificador numérico. El municipio recibe las unidades libres o sin titular identificable. Es una convención de migración que puede sesgar la distribución por edad o género. Las escrituras existentes se conservan y se empieza sin deudas retroactivas. La herencia transfiere al sucesor los inmuebles con sus obligaciones.
* A las 05:30 [el coordinador](lab.py) cobra las obligaciones una vez por día y presenta oportunidades. Se elige al adulto presente con mayor efectivo disponible para comprar o invertir. La mejora corresponde al titular residente adulto. El [agente BESA](Live.java) evalúa la propuesta en RealtyBid.choose. La liquidación ordena por puntuación descendente y desempata por identificador ascendente. Verifica de nuevo propiedad, fondos y deudas.
* De 15:00 a 16:00 los adultos disponibles pueden trabajar en casa. Solo cuenta cada minuto-persona en que el agente ejecuta la tarea asignada. Desplazamientos, ausencias, bajas de energía, emergencias y otras obligaciones pueden retrasar la entrega. El avance persiste entre días. Los [jornales](AGENDA_Y_VIVIENDA.md) tienen prioridad.

## Reglas experimentales

Las unidades monetarias (UM), distancias, tasas y umbrales son supuestos de simulación. No están calibrados con compraventas ni créditos reales de Colombia. Los importes del módulo se calculan en centavos y se convierten a UM al tocar la caja de otros módulos.

El avalúo en UM es el mayor entre 1 y el valor redondeado a centavos de

    (12 + 25 × (nivel − 1)) × condición / 100 × (0,85 + 0,25 × cercanía + 0,05 × servicios)

La cercanía promedia max(0, 1 − distancia / 40) a plaza, colegio y centro de salud. Cada servicio activo de agua o energía suma uno. Una unidad libre sin datos de servicio recibe cero por ese concepto. El patrimonio atribuye cada inmueble al hogar del titular, descuenta capital e interés pendientes y contabiliza el canon vencido como derecho del arrendador y deuda del hogar ocupante.

El agente reserva 5 UM. Con estrés de 85 o más aplaza la decisión. La puntuación es 0,55 × aspiración + 0,45 × tolerancia al riesgo − 0,002 × estrés.

| Operación | Regla |
| --- | --- |
| Inversión | El candidato con una propiedad y vivienda de nivel 2 o superior necesita dos veces el avalúo disponibles y puntuación mínima de 0,55. Paga el avalúo al municipio. |
| Arriendo | Si el titular vive fuera, se cobra al hogar cada día un 0,3 % del avalúo fijado por 30 días, mínimo un centavo. El faltante se acumula sin desalojo automático. El movimiento Arriendo indica la tarifa y Canon el pago real. |
| Compra de la residencia | Tras 30 días se ofrece al inquilino la compra al avalúo. El vendedor queda obligado por esta regla. Se bloquea la operación con mora de arriendo o préstamo vigente sobre el inmueble. |
| Hipoteca | Con 125 % del precio disponible se prefiere contado. Por debajo, con riesgo de al menos 0,38 y entrada del 25 %, se puede solicitar financiación. Si falla se intenta contado cuando alcanza. La tesorería debe poder financiar el saldo. Se impide originar otro préstamo al mismo deudor con uno vigente. |
| Cuotas | Se divide el principal en 90 abonos diarios redondeados hacia arriba a centavos, limitados al saldo. El interés diario del 0,05 % se redondea sobre capital pendiente. Se paga primero interés, luego capital. El capital vencido es parte del saldo. No se capitaliza interés. La mora puede extender el plazo. |
| Autoconstrucción | Con puntuación mínima de 0,35 el propietario paga a la cooperativa 12 UM para terminar una vivienda inconclusa o 25 UM para ampliar una básica. Se requieren 120 o 90 minutos-persona respectivamente. Al terminar se alcanza nivel 2, condición 100 y se actualiza el mapa. Una nueva vivienda básica sin obra pública dispone de tres días de prioridad privada antes de poder entrar en la agenda municipal. |

En el laboratorio, housingMarket requiere infrastructure. Pausar el mercado detiene cobros, ofertas y autoconstrucción. Se preservan las escrituras, su valor patrimonial y la sucesión. mortgages controla la originación de hipotecas y permite mantener el servicio de las existentes. Las fechas de renovación siguen el calendario del mundo.

## Verificación

Ejecuta `ops/pruebas.sh` con Docker. [Pruebas del mercado](../test_vivienda.py) cubre conservación de caja, límite fiscal, amortización, mora, herencia, competencia y pausas. [Pruebas demográficas](../test_dynamics.py) incluye la formación de un hogar con escrituras activas.

En un [ensayo aislado](resultados/vivienda-333.jsonl) se reprodujeron 960 pasos desde la escena 477600 del día 333, semilla 381. Se registraron 141 casas ocupadas y dos libres. Nueve ofertas de inversión dieron lugar a dos ventas. Las viviendas vendidas siguieron libres. Se financiaron 29 obras con recursos propios y se acumularon 572 minutos-persona hasta las 16:00. El ensayo no observó hipotecas ni arriendos. Es una comprobación del mecanismo, no una estimación de frecuencias poblacionales.

## Recorrido a pie

En [Campo](https://wps.jairoserrano.dev/campo.html?camera=walk), W avanza en la dirección de la mirada, S retrocede, A va a la izquierda y D a la derecha. Espacio salta y E interactúa. La inversión del mapa no altera estas teclas. [La prueba de recorrido](../ops/verificar_recorrido.py) verifica las cuatro direcciones con la inversión del mapa activa, colisiones y acceso a la Alcaldía.
