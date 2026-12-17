# Familias, tenencia y economía del cuidado

Esta página describe el escenario clásico. Para la instancia social con un agente BESA por habitante, consulta el [modelo social vigente](MODELO_SOCIAL.md).

El escenario regional de Docker añade 32 parcelas experimentales a los 13 polígonos originales. Las extensiones, los apellidos, las edades y los parámetros son sintéticos. Las cifras de cuidado son supuestos para experimentar y no estimaciones de las necesidades reales de una familia.

## Recorrido

En **Sociedad → Familias y cuidados** selecciona una familia y pulsa **Visitar**. El número junto al apellido indica los agentes BESA presentes sobre el total de agentes del hogar. Los familiares dependientes aparecen en el censo. En **Tierra y trabajo** abre el registro para consultar titulares, saldos y contratos. En **Parcelas → Titular** puedes redistribuir una parcela o devolverla al uso comunal. El cambio es inmediato y gratuito.

## Población inicial

- Hay 20 hogares en dos veredas. Cada uno tiene papá y mamá. Cinco incluyen además una hija adulta y cinco incluyen un abuelo activo. Estas 50 personas toman decisiones en BESA, trabajan y pueden cuidar.
- Otros 20 hijos de distintas edades y cinco abuelos con apoyo adicional forman parte del consumo y la demanda de cuidado del hogar. Estos 25 residentes se modelan estadísticamente, sin movimiento individual. Cada 365 días simulados aumenta la edad. Al cumplir 18 años cesa la demanda infantil de cuidado y cambia la etiqueta de parentesco. La mayoría de edad no crea automáticamente otro agente BESA. No hay nacimientos ni mortalidad.
- La afiliación comunitaria puede cambiar sin modificar parentesco, residencia ni propiedad. Si se retira a un agente, sus parcelas vuelven al uso común y su saldo pasa a la comunidad. Un hogar sin adultos activos acumula déficit de cuidado.

## Tiempo y dinero

El modelo asigna a cada hogar minutos de atención directa diarios según la edad de sus familiares dependientes.

| Edad o perfil | Minutos |
|---|---:|
| Menor de 2 años | 300 |
| 2 a 5 años | 180 |
| 6 a 11 años | 90 |
| 12 a 17 años | 45 |
| Abuelo o abuela con apoyo adicional | 120 |

La asignación rota diariamente y cada 120 minutos efectivos entre adultos con energía suficiente. El horario de cuidado es de 06:00 a 12:00 y de 14:00 a 18:00. El agente regresa a su vivienda y deja de cultivar mientras cuida. Una emergencia puede interrumpir el turno. Solo se contabilizan los minutos efectivos en casa. A medianoche se registra el déficit y se reinicia la jornada. Se excluye del déficit acumulado el primer día si el módulo comenzó después de las 06:00.

El valor estimado equivale a 0,5 UM por hora, incluso sin remuneración. Con **Apoyo público** activado, al completar cada hora individual del día se transfiere hasta 0,5 UM del presupuesto público disponible. No hay pago retroactivo de horas ya cerradas. El valor estimado y el dinero pagado se muestran por separado. Los residentes dependientes también aumentan el consumo comunitario con media ración antes de los 12 años y una después.

En el escenario clásico, de las 45 parcelas, 27 tienen 18 titulares y 18 son comunales. Los propietarios empiezan con 80 UM y los demás con 8 UM. A las 06:00 cada titular con cultivo y fondos puede contratar a una persona sin tierra. Se prioriza a quienes llevan más tiempo sin cobrar, la comunidad, el menor saldo familiar por adulto y la confianza. El primer trabajo completado para ese titular transfiere 4 UM una sola vez al día. El resto puede trabajar tierras comunes. Las urgencias permiten intervenir fuera de la propiedad.

A las 17:00 se reparte la mitad de los ingresos netos nuevos de la comunidad según las tareas acumuladas. Las participaciones privadas corresponden al titular y las comunales a quien realizó el trabajo. A las 18:00 cada agente aporta la mitad de sus ingresos por jornal, reparto y cuidado al fondo familiar. Se distribuye entre los adultos activos del hogar por igual. La suma de saldos individuales constituye el saldo familiar.

## Componentes y experimentos

- `families.py` gestiona padrón, edades, turnos, apoyo y reparto familiar. `land.py` conserva títulos, contratación y liquidaciones. `society.py` gestiona inventarios, ventas y presupuesto. `Live.java` decide desplazamientos, atención y trabajo según la percepción de cada agente.
- `web/families.js` muestra los hogares. En el escenario clásico, `POST /live` acepta `{"op":"care","value":true}` y `{"op":"title","plot":0,"value":50}`. Los índices de parcela empiezan en cero. El titular cero representa el uso comunal.
- Para estudiar una política compara dos copias del mismo estado y observa `care.minutes`, `care.unmet`, `care.paid`, `land.wages`, los saldos y la producción. La transferencia modifica la liquidez y la contratación posterior. El turno de cuidado no depende directamente de la subvención.
- La primera ejecución regional amplía el estado una sola vez. El modo local clásico de 13 parcelas sigue disponible con una partida independiente. La prueba `test_population.py` usa un mundo desechable con la ayuda activada.

Para el pueblo ampliado consulta [tierras y decisiones de inversión](PATRIMONIO.md).
