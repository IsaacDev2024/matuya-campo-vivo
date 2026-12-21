# Matuya · Fuentes y supuestos del escenario rural

[Metas eBDI, cobertura y auditoría por hogar](EBDI.md)

[Incertidumbre, decisiones BESA y recuperación](INCERTIDUMBRE.md)

[Estudio social](https://wps.jairoserrano.dev/estudio.html) · [Contratos, infraestructura, memoria y guía de auditoría](ESTUDIO.md)

[Laboratorio social](DINAMICA.md) · Demografía, redes, patrimonio, subsidios y calibración ECV 2025.

[Laboratorio de realismo](REALISMO.md) · Acceso al ensayo aislado, módulos, fuentes, configuración y mediciones.

**Versión 7 del estado · 15 de diciembre de 2026.** Matuya es un laboratorio de hipótesis inspirado en María la Baja, Bolívar. Los hogares, saldos, turnos y votaciones son simulados. No se importaron microdatos de personas ni registros administrativos del distrito. No se deben interpretar las salidas como estimaciones municipales, pronósticos de producción o recomendaciones de riego.

## Qué información entra al cálculo

| Origen | Uso efectivo | Alcance |
| --- | --- | --- |
| TensioSim, geometría | Coordenadas de los 13 polígonos centrales | Copia verificada punto por punto |
| TensioSim, agronomía | Parámetros de ñame y arroz y adaptación de ecuaciones | Herencia de software, sin validación independiente de los rendimientos |
| ADR, DANE, publicaciones académicas y casos locales | Selección de procesos, variables e indicadores | Referencias conceptuales y contexto, sin ajuste estadístico |
| Escenario Matuya | Demografía, tiempo, precios, clima, agua, propiedad, costos y políticas | Parámetros experimentales editables en el código o la interfaz |

## Insumos reproducibles de TensioSim

Se revisó la versión local de TensioSim en la revisión Git `803f12d6bcbdb7ff3303221c85d79d071cba7bfa`. Los dos archivos consultados estaban sin cambios locales.

- **T1 · Territorio.** `assets/terrain/matuya.v1.json`, campo `zones[].polygon`. Coincide con los 13 polígonos de `web/matuya.json` y `web/campo.json`. El sistema es cartesiano local de imagen, sin CRS horizontal, elevación ni fecha de adquisición. La imagen original no está publicada. La transformación a coordenadas visuales se aplica en `campo/live.py` y `web/campo.js`. Los 32 lotes adicionales, casas, vías, río y edificios son representaciones sintéticas. No se deduce la superficie catastral del dibujo.
- **T2 · Producción.** `lib/features/wellprod/domain/crop_growth_model.dart`, tipos CropType y CropParcel. SHA-256 del archivo consultado: `6724cbbe67d13fac40741f7e92bf7950adc609459df6c9c645c3634e81abfc19`. La adaptación en `campo/agro.py` y `campo/crops.json` simula una hectárea de cálculo por parcela. Ñame usa 210 días, 12.000 kg/ha potenciales y coeficiente 0,65. Arroz usa 135 días, 5.000 kg/ha y 0,95. La referencia a una tesis en comentarios del código no se verificó de forma independiente.
- **T3 · Extensiones.** Maíz, plátano y fríjol usan perfiles de demostración. Las lluvias y la evapotranspiración se generan con la semilla 7819 más el día. Las alertas de plaga se disparan por reglas de humedad y edad o por edición. No se leen estaciones meteorológicas, sensores, precios SIPSA en vivo ni registros reales de plagas.

## Fuentes institucionales y territoriales

**R1 · Agencia de Desarrollo Rural.** [Ficha del distrito de adecuación de tierras de María la Baja, página 1](https://www.adr.gov.co/wp-content/uploads/2026/04/DAT_MARIA_LA_BAJA.pdf#page=1). La ficha identifica los embalses Matuya y Arroyo Hondo, la asociación administradora y un área neta de riego de 9.689 ha. Inspira el recurso compartido y la gestión de turnos en `rural.prepare`. El área y el número de beneficiarios del distrito no se extrapolan a los 45 lotes.

**R2 · DANE.** [Encuesta Nacional de Uso del Tiempo, septiembre de 2024 a agosto de 2025, boletín técnico](https://www.dane.gov.co/files/operaciones/ENUT/bol-ENUT-2024-2025-2.pdf). Véanse las tablas de participación en trabajo remunerado y no remunerado por dominio y sexo. El 93,4 % publicado para mujeres en centros poblados y rural disperso mide participación en trabajo no remunerado y actividades conexas. No mide horas de cuidado directo. Se registran por separado cuidado, cocina, huerta y trabajo agrícola familiar en `families.py` y `rural.py`. Las rotaciones del piloto no reproducen la distribución observada por sexo.

**R3 · DANE y CASEN.** [Caracterización sociodemográfica del campesinado colombiano, página 60](https://www.dane.gov.co/files/investigaciones/notas-estadisticas-casen/doc-CASEN-CaracsociodemoCampesinadoCO.pdf#page=60). Las categorías laborales motivan la distinción entre titularidad, trabajo familiar sin jornal y contratación remunerada. La asignación de 18 titulares no se estimó a partir de esta publicación.

**R4 · DANE, SIPSA.** [Boletín semanal de precios mayoristas, 9 al 15 de mayo de 2026, sección sobre comercialización](https://agronet.gov.co/sites/default/files/2026-05/bol-SIPSASemanal-09may15may-2026.pdf#page=4). Los ejemplos de negociación en finca y acopio, transporte y distribución de costos orientan el diseño de `rural.settle`. El caso de ahuyama comercializada en Santa Marta no permite inferir porcentajes del arroz o el ñame en Matuya.

**R5 · Armada de Colombia.** [Relato institucional del traslado de productores de Colú a mercados campesinos regionales](https://www.armada.mil.co/es/content/armada-colombia-comprometida-con-desarrollo-integral-los-campesinos-bolivar). Caso de María la Baja que ilustra la importancia del transporte para acceder a mercados. Sirve como ejemplo local, sin atribuir al municipio la frecuencia ni los costos del piloto.

## Artículos y capítulos de investigación

**A1 · Bolívar Hernández, L. D. y López López, W. I. (2024).** [Estudio de economía del cuidado con mujeres rurales de Boyacá](https://doi.org/10.7764/rts.100.107-119). Revista de Trabajo Social, 100, 107–119. [Ficha editorial](https://revistatrabajosocial.uc.cl/index.php/RTS/article/view/80462). Orienta la separación entre valoración del tiempo y pago efectivo. Boyacá es un contexto comparativo. La tarifa de 0,5 UM/h es hipotética.

**A2 · Moreno Henao, J. M. y Osorio Varón, J. A. (2018).** [Balance económico de la agricultura familiar cafetera en Chaparral, Tolima](https://revistas.ut.edu.co/index.php/agroforesteria/article/view/1342). Revista Agroforestería Neotropical, 1(7), 38–48. Su análisis de seis sistemas diversificados motiva la inclusión de autoconsumo y trabajo familiar. No se transfieren rendimientos cafeteros a Bolívar.

**A3 · Luna-Galván, M.** [Capítulo 11 sobre acaparamiento de tierras y conflictos socioambientales en Montes de María](https://biblioteca-repositorio.clacso.edu.ar/bitstream/CLACSO/171218/1/Innovacion-ambiental.pdf#page=256), [DOI del capítulo](https://doi.org/10.21892/978-958-5547-65-0.11). Casos de María la Baja y Ovejas. Aporta contexto sobre desigualdad de acceso a tierra y agua. El modelo distingue propiedad individual y uso comunal. No simula desplazamiento, despojo histórico ni títulos jurídicos reales.

## Registro de decisiones del modelo

Todos los valores siguientes son supuestos de trabajo. UM representa una unidad monetaria ficticia sin conversión a pesos.

| Módulo | Regla inicial | Referencia conceptual |
| --- | --- | --- |
| `land.py` | 27 parcelas privadas, 18 comunales, 18 titulares y 32 agentes sin tierra. 4 UM por jornal y 80 u 8 UM de saldo inicial | R3, A3 |
| `families.py` | 300 agentes y 150 familiares adicionales en 120 hogares del escenario ampliado. Cuidado diario de 300, 180, 90 o 45 minutos por edad infantil y 120 por mayor con apoyo. Bloques de 120 minutos. Reparto del 50 % de ingresos | R2, A1 |
| `rural.prepare` y `Live.java` | 45 minutos de cocina y 30 de huerta por hogar. Prioridad al cuidado y las emergencias. El trabajo doméstico se cuenta al llegar al hogar | R2, A1, A2 |
| `rural.pantry` | El patio aporta hasta 0,9 o 1,5 kg según lluvia y trabajo. La ración de 3 kg equivale a una unidad de inventario experimental, sin interpretación nutricional. Menores de 12 años consumen media ración | A2 |
| `rural.prepare` y `live.py` | Capacidad de 40 turnos, 28 disponibles al inicio y tope diario de 12. Recarga redondeada de 0,8 por mm de lluvia. Se alternan veredas dando prioridad a los lotes más secos. Un turno añade 25 puntos de agua | R1 |
| `rural.vote` | Un voto por hogar habitado cada siete días. Menos de 6 UM por adulto o faltante alimentario favorecen finca. Con solidaridad mínima de 0,3 y distancia visual mayor a 22 o lluvia mayor a 10 mm se favorece acopio. En otro caso se favorece mercado. Los empates siguen el orden finca, mercado, acopio | R4, R5. La votación es un diseño experimental |
| `rural.settle` | Costos sobre ventas privadas después de impuestos de 23 %, 8 % y 12 % en finca, mercado y acopio. Con lluvia superior a 10 mm se suman 1, 18 y 4 puntos. Merma diaria de plátano 4 %, ñame 0,8 %, arroz y maíz 0,2 %, fríjol 0,3 % | R4, R5 |
| `society.py` | Siete días de reserva, demanda base de 80 kg por producto, impuesto del 5 % y compras públicas hasta el 30 % de la oferta sujetas a presupuesto y almacenamiento | Reglas experimentales. No representan una obligación legal |

## Cómo interpretar una prueba

Guarda la versión del código, el estado inicial, el día, las políticas y cada edición. Compara copias del mismo mundo. Revisa por hogar la identidad entre necesidad, huerta, entrega comunitaria y faltante. Contrasta la distribución del tiempo por persona, no solo el total. La merma se descuenta antes del cierre y los costos privados antes del reparto. Los contadores del módulo rural comienzan al migrar la partida.

Para calibrar el escenario serían necesarios registros autorizados de turnos y caudales, calendarios agrícolas, diarios de uso del tiempo, precios en finca y destino, fletes y pérdidas por cultivo. La evidencia territorial, los artículos y la simulación representan niveles distintos de información. No se atribuyen relaciones causales a las cifras simuladas.

## Versión 8 · Bienestar, salud, educación y vida social

**R6 · DANE.** [Encuesta Nacional de Calidad de Vida 2025, comunicado de resultados](https://www.dane.gov.co/files/operaciones/ECV/cp-ECV-2025.pdf). Se toma la distinción entre asistencia escolar y otros componentes de calidad de vida. El modelo presenta varias dimensiones por separado. Los resultados nacionales no se usan como tasas de María la Baja.

**R7 · DANE.** [Tablero de uso del tiempo ENUT, categorías de actividades](https://sitios.dane.gov.co/enut_dashboard/). Motiva distinguir deporte, vida social y tiempo doméstico. Las horas del visor suman minutos de las personas que llegaron a cada actividad. No miden la duración de apertura de cada edificio.

**R8 · Ministerio del Interior, 27 de marzo de 2026.** [Comunicado sobre pluralidad religiosa](https://www.mininterior.gov.co/noticias/comunicado-oficial/). Referencia contextual para ofrecer opciones independientes de participación. Ninguna opción representa una medición de las creencias de habitantes reales.

Las reglas de `campo/community.py` y `campo/Live.java` son experimentales. El día 1 equivale a lunes. De lunes a viernes todos los residentes de 5 a 17 años tienen clase de 07:00 a 12:00 por defecto. Si se limitan los cupos se priorizan ausencias previas. Las citas disponibles se asignan a las 08:30 a agentes libres según la antigüedad del turno. Se completan al acumular 30 minutos de presencia. El plazo inicial de 0 a 13 días y el siguiente de 21 días son un ejercicio de capacidad de servicio, sin interpretación médica. No se modelan enfermedades reales ni eficacia de tratamientos.

Por las tardes hay rotación recreativa y formación sabatina. El domingo se puede optar individualmente por un encuentro religioso, una reunión vecinal o tiempo libre en casa. La distribución inicial se alterna por identificador. La coincidencia efectiva cada 30 minutos en una actividad compartida incrementa la confianza en 0,005, con el mismo criterio para las reuniones religiosas y laicas. El sueño, los faltantes alimentarios y la atención familiar se reportan sin combinarlos en una puntuación clínica ni de bienestar validada.

## Versión 9 · Consumo y comercio minorista

El circuito de la plaza se inspira en R4 y R5 y en la distinción entre autoconsumo y venta de A2. Los valores que siguen son escenarios sintéticos. Ninguna cifra es una cotización de SIPSA ni una referencia nutricional.

- De cada cosecha privada, el hogar titular recibe 25 % y la vereda 75 %. Una cosecha comunal ingresa completa a la vereda. El inventario previo a la migración permanece en su lugar.
- A las 17:00 se calcula la demanda en kg equivalentes. Los básicos representan el 90 %, los huevos el 4 %, la leche el 5 % y el aceite el 1 %. La huerta y la despensa cubren básicos primero. Luego intervienen la distribución comunitaria, el apoyo público existente y la plaza minorista.
- El mercado comienza con 1.200 UM de capital independiente y sin mercancía. Las familias pueden vender lo que excede la reserva elegida, inicialmente dos días de básicos. La plaza rota el orden de compra, admite hasta 200 kg por producto en esta etapa y paga a los adultos del hogar en partes iguales. También puede comprar existencias comunitarias por encima de la reserva de siete días para cubrir faltantes locales.
- La plaza aparta primero los básicos demandados y ofrece el excedente a un mayorista externo con un máximo de 40 kg por cultivo multiplicado por el factor de demanda y una prima del 5 %. Las veredas conservan su canal mayorista independiente. Las cuentas de la plaza excluyen las ventas que las veredas realizan por su cuenta.
- Se piden al exterior los complementos y el maíz necesario para cubrir básicos faltantes. Los costos base de huevos, leche y aceite son 1,8, 1,2 y 3,2 UM por kg equivalente. El transporte añade 5 % o 20 % si la lluvia supera 10 mm. En ese caso solo llega el 60 % de la capacidad del camión. El pedido se reduce proporcionalmente si faltan fondos o capacidad. El límite inicial es 100 kg y el margen comercial es 15 %.
- La familia paga proporcionalmente al saldo de sus adultos. Se compran básicos en orden de precio y después huevos, leche y aceite. Ante escasez se asignan cupos proporcionales. Los cupos no comprados permanecen en bodega sin segunda ronda. Las mermas diarias de huevos, leche y aceite son 1 %, 8 % y 0,1 %. Los demás productos siguen las tasas del módulo rural.
- Los intercambios se liquidan en un cierre diario, sin simular desplazamientos individuales al comercio. Las decisiones corresponden a reglas del hogar y del mercado. No hay crédito, deuda, cambio de moneda ni transporte físico minuto a minuto.

### Cómo leer los archivos

En **Explorar → Mercado** se encuentran los CSV del último mes simulado. También se pueden solicitar rangos con los parámetros desde y hasta de la API. La unidad física es el kg equivalente. Los cálculos conservan decimales aunque el panel redondee.

| Archivo | Interpretación |
| --- | --- |
| transacciones | Una fila por movimiento de la plaza. Parte indica el hogar en family y retail, el índice de vereda en village y cero para exterior y merma. El importe siempre es positivo o cero. |
| mercado | Por producto, el inventario final es el inicial más compras familiares, comunitarias e importaciones, menos ventas internas, exportaciones y merma. |
| canastas | Por hogar, la necesidad es la suma de consumo propio, huerta, entrega comunitaria, compra y faltantes. La falta de presupuesto se mide sobre el cupo disponible. |
| caja | El saldo final es el inicial más ventas y exportaciones, menos pagos a familias, veredas y proveedores externos. La variación de caja no equivale al beneficio contable. |

En el CSV histórico de hogares, entregado_kg incluye desde la versión 9 el consumo propio y las compras además de la entrega comunitaria. El campo huerta_kg continúa separado. El nuevo CSV de canastas desglosa cada componente. Para distinguir versiones consulta el evento de inicio de sesión.

## WellProdSim y trazabilidad de las decisiones

- Rivera, Serrano y González (2023), [World Model for the WellProdSim Agent-Based Social Simulator](https://perfilesycapacidades.javeriana.edu.co/es/publications/world-model-for-the-wellprodsim-agent-based-social-simulator/). Antecedente del mundo agrícola, su entorno y la cooperación entre agentes.
- Serrano y González (2024), [Emotional BDI Model (eBDI) of the Peasants Families WellProdSim Social Simulator](https://doi.org/10.1007/978-3-031-75233-9_8). El [resumen institucional](https://perfilesycapacidades.javeriana.edu.co/es/publications/emotional-bdi-model-ebdi-ofthepeasants-families-wellprodsim-socia/) explica cómo el estado emocional influye en la evaluación y activación de metas.
- En TensioSim, revisión `803f12d6bcbdb7ff3303221c85d79d071cba7bfa`, los archivos `lib/features/wellprod/domain/peasant_goals_catalog.dart` y `ebdi_emotional_axes.dart` atribuyen a la tesis el catálogo de 41 metas y los ejes felicidad/tristeza, seguridad/inseguridad y esperanza/incertidumbre. Se consultaron estos archivos y los resúmenes académicos. Queda pendiente cotejar el texto doctoral íntegro. Matuya usa sus propias variables emocionales y un subconjunto de proyectos.
- Las dos temperaturas Softmax, límites, incidentes, tiempos de remisión y porcentajes iniciales son hipótesis experimentales de Matuya. No se atribuyen a la tesis ni a observaciones representativas de Colombia.
- Tesis doctoral de Jairo Serrano, artículo de IEEE SMCS 2026 y código de wpsSimulator (rama main, junio de 2025) con eBDIBESA: fuente de las opciones `indicesTesis`, `productividad`, `apreciacion`, `difuso`, `poblacionTesis`, `recursos`, `metasTesis`, `perturbaciones`, `capacitacion`, `lluviaTesis`, `angstrom`, `pAjustada`, `biomasaTesis` y `yuca`. Cuando el artículo y el código difieren, se sigue el artículo. Cada valor, su origen y las señales que dejaron están en [TESIS.md](TESIS.md).
