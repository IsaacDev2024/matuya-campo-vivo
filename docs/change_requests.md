# Solicitudes de cambio

Registro de la fase 4 del módulo de auxilio. Cada solicitud indica la fase dueña de la decisión. Las opciones son propuestas y las decide el modelador.

## CR-1 (abierta en fase 4, dueña: fase 3) · Traslado del caso grave
- **Evidencia:** la especificación (11.2) exige personal médico y traslado al puesto en un caso grave. El traslado depende de la red por medio de transporte (AX11, sección 3.4), que aún no existe.
- **Filas:** AX2, AX4, AX11.
- **Implementación provisional:** un caso grave se cierra como "Atención completada" tras 15 minutos de atención médica en el lugar.
- **Opciones:** (a) mantener lo provisional hasta implementar AX11; (b) exigir desde ya que el personal médico acompañe a pie a la víctima hasta el puesto.
- **Decisión:** (a) se mantuvo lo provisional hasta implementar AX11 (D). **Resuelta en la etapa 3:** con la bandera `redVial`, el caso grave termina al llegar al puesto de salud. Lo cargan a pie el personal médico y al menos otra persona, a medio paso por minuto. Si no llega antes de 180 minutos, el caso queda sin atención.

## CR-2 (abierta en fase 4, dueña: fase 3) · Secuelas del caso atendido
- **Evidencia:** la especificación define las secuelas de un caso sin atención. No define las de un caso moderado o grave que sí recibió atención.
- **Filas:** AX2.
- **Implementación provisional:** energía +5 y sin enfermedad, igual que la versión anterior.
- **Opciones:** (a) moderado atendido: 1 día de enfermedad; grave atendido: 7 días; (b) mantener lo provisional.
- **Decisión:** (a) moderado atendido: 1 día de enfermedad; grave atendido: 7 días. D, 18 de diciembre de 2026. Implementado en `auxilio.close` con prueba `test_attended_severe_still_ill`.

## CR-3 (abierta en fase 4, dueña: fase 3) · Contacto físico y resolución de la red
- **Evidencia:** la red de rutas tiene celdas de media unidad (≈ 55 m). Un herido puede quedar dentro de una parcela cercada, sin celda accesible.
- **Filas:** AX1, AX4.
- **Implementación:** `R_CONTACT = 0,5 u`. Quien llega a la celda accesible más cercana, a lo sumo a 2 u, cuenta como presente (`ACCESS`).
- **Opciones:** (a) aceptarlo como límite de implementación; (b) afinar la red alrededor de las parcelas.
- **Decisión:** (a) se acepta como límite de implementación y se declara en la sección de limitaciones. D, 18 de diciembre de 2026.

## CR-4 (abierta en fase 4, dueña: fase 3) · Pesos de la disposición a ayudar
- **Evidencia:** la especificación (5.2) deja los pesos para la fase 4.
- **Filas:** AX3.
- **Valores implementados (D):**
  - gravedad 0,5; vínculo 0,4; solidaridad 0,3; distancia 0,2; costo de agenda 0,3; fatiga 0,2; difusión 0,3;
  - umbral `θ = 0,35`;
  - ruido estable por persona y suceso de ±0,1;
  - las personas del hogar (menores y mayores) usan solidaridad constante 0,15, porque sus agentes no tienen ese rasgo.
- **Opciones:** confirmar como supuesto D que se varía en la fase 5, o ajustarlos con una fuente.
- **Decisión:** Se confirman como supuestos D que se varían en la fase 5 (AC8). D, 18 de diciembre de 2026.

## CR-5 (abierta en fase 4, dueña: fase 3) · Alcance de la primera entrega
- **Evidencia:** quedaron sin implementar:
  - C2 reputación: no existe un campo de reputación; solo se guarda la memoria "Auxilió";
  - C4 relato a otros;
  - C5 memoria de lugar y evitación del tramo;
  - llamadas desde menores y mayores del hogar: hoy solo gritan o dan primeros auxilios leves;
  - la capacidad laboral reducida del caso grave se aproxima con un tope de energía de 50.
- **Filas:** AX5, AX9.
- **Opciones:** incluirlos en la etapa 2 junto con las señales de lugar (AX6), o recortarlos del alcance.
- **Decisión:** Reputación (C2: +0,02 por auxilio), relato (C4) y memoria de lugar (C5: el lugar se recuerda 90 días y las rutas evitan un radio de 1,5 unidades, con costo ×4) quedaron implementados en las etapas 2a y 2b. Entraron en la etapa 2, porque las señales de lugar se construyen con relatos y reportes. Las llamadas de menores y mayores quedan para después. D, 18 de diciembre de 2026.

## CR-6 (abierta en fase 4, dueña: fase 3) · Aprobación de peticiones sin asamblea
- **Evidencia:** la especificación (8.2) pide que la junta convoque y vote con quórum. En la etapa 2a una petición queda aprobada al reunir 5 hogares firmantes.
- **Filas:** AX6.
- **Opciones:** (a) etapa 2b: asamblea con los adultos de los hogares firmantes, que deciden asistir y votar en BESA, con el quórum de 12 de la junta del agua; (b) mantener las firmas como aprobación.
- **Decisión:** (a) asamblea con todos los adultos del registro laboral. Cada uno decide asistir y votar en la guarda `Deliberate`. Quórum de 12 y aprobación por mayoría. Implementado en la etapa 2b (D, 18 de diciembre de 2026). Reglas: asistir si `0,4·afectado + 0,3·civismo + 0,2·confianza + 0,3·saliencia − 0,2·distancia ± 0,1 > 0,45`; votar sí si está afectado, si su saliencia supera 0,2 o si su civismo supera 0,6.

## CR-7 (abierta en fase 4, dueña: fase 3) · Capacidades de la partida de salud
- **Evidencia:** la sección 8.4 lista horas de personal, citas y capacitación en primeros auxilios.
- **Filas:** AX7.
- **Implementación:** con más de 20 UM en la partida de salud, se pagan hasta 3 citas adicionales diarias a 1 UM cada una (D). La nómina del personal médico se paga de la partida de salud. La capacitación queda para la etapa 2b.
- **Decisión:** Capacitación implementada en la etapa 2b (D, 18 de diciembre de 2026). En cada reparto, si la partida de salud tiene al menos 10 UM y hay personal médico, se ofrece un curso de 10 cupos. Cada adulto decide inscribirse en BESA (`0,3·saliencia de salud + 0,3·deber + 0,2·sociabilidad − 0,4·ocupado ± 0,1 > 0,35`). Los cupos se sortean entre los interesados. Cada curso suma 0,3 a `firstAid`, con tope de 0,8. Las 10 UM se pagan al personal que lo dicta. Las citas adicionales se mantienen como estaban.

## CR-8 (abierta en fase 4, dueña: fase 3) · Reglas de decisión cívica
- **Evidencia:** la especificación fija pesos del voto y de la información del alcalde, pero no el umbral de candidatura, el mapeo del aprendizaje ni la regla del predial.
- **Filas:** AX7, AX8, AX10.
- **Valores implementados (D):**
  - candidatura: `0,5·sociabilidad + 0,5·deber + 0,3·saliencia máxima ± 0,1 > 0,75`;
  - reparto del alcalde: `(0,35·agenda + 0,25·petición + 0,4·(0,4 propia + 0,3 contada + 0,3 informe) + 0,02) × (0,5 + estimación)`, con un piso de nómina igual a las obligaciones pendientes, hasta 50 %;
  - resultado del aprendizaje: `0,5 + 5·Δindicador`, acotado a [0, 1];
  - predial: paga todo si le alcanza y su disposición (`0,5·civismo + 0,3·confianza + 0,2·obras`) es al menos 0,4; paga una parte proporcional a su disposición si esta es al menos 0,25; si no, no paga. La reserva es de 3 UM por persona del hogar;
  - "vio obras" se aproxima con las obras terminadas del pueblo (`reparaciones/10`), no con lo que la persona vio;
  - votan los adultos del registro laboral. Los adultos mayores que no trabajan aún no votan.
- **Decisión:** TBD.

## CR-9 (abierta en fase 4, dueña: fase 3) · Impuestos que se conservan
- **Evidencia:** la sección 11.4 reemplaza el impuesto diario al patrimonio y el 5 % sobre ventas, que quedan retirados con la bandera `gobierno`. No dice nada del 10 % sobre utilidades de las empresas ni de los pasajes del transporte público.
- **Filas:** AX10.
- **Implementación:** se conservan los dos. La partida de suelo no tiene programa que la gaste todavía: su saldo vuelve al reparto siguiente.
- **Decisión:** TBD.

## CR-10 (abierta en fase 4, dueña: fase 3) · Recaudo de los impuestos nuevos
- **Evidencia:** prueba de 8 días, población 50, semilla por defecto, con ciclos de 3 días solo para la prueba.
  - Sin la bandera `gobierno`, el presupuesto pasa de 600 a 0 UM. Recauda unos 144 UM: 122 del 5 % sobre ventas y unos 2,7 UM diarios del impuesto al patrimonio.
  - Con `gobierno`, pasa de 600 a 34,6 UM. Recauda 47,6 UM: 46,6 de predial y 1,0 de industria y comercio. 60 hogares quedan con deuda.
  - El agotamiento del presupuesto existía antes del cambio. Los impuestos nuevos, con las tarifas D, recaudan cerca de un tercio de lo anterior. Se registra como señal, no se ajusta.
- **Filas:** AX10.
- **Opciones:** (a) mantener las tarifas D y observar la respuesta del gobierno; (b) revisar la base de industria y comercio, que hoy solo incluye tiendas y empresas, no venues ni comercio de pueblo.py; (c) añadir transferencias nacionales (decisión 6 de la sección 12, aún abierta).
- **Decisión:** (a) mantener las tarifas. Decidido por el modelador (M), 18 de diciembre de 2026.

## CR-11 (abierta en fase 4, dueña: fase 3) · Clases de vía propuestas
- **Evidencia:** la sección 3.4 deja la asignación de clases al modelador, con una propuesta sobre el trazado actual. El plano está en `docs/red_vial_propuesta.svg`, generado con `tools/red_vial.py`.
- **Filas:** AX11.
- **Propuesta (D):**
  - vías principales: Vía norte, Vía sur, vía central del colectivo y eje norte-sur del casco;
  - carreteables: las demás calles del casco y los ejes x = 0 e y = 0 en el campo;
  - trochas: el resto de la cuadrícula rural;
  - senderos: patios, plazas e interior de parcelas;
  - bicicleta y moto: vías principales, carreteables y trochas, a medio paso en trocha;
  - cuatro ruedas: vías principales y carreteables.
- **Decisión:** TBD.

## CR-12 (abierta en fase 4, dueña: fase 3) · Elementos de la red que hoy no tienen efecto
- **Evidencia:**
  - el río del mapa ampliado pasa por y ≈ −59, fuera de la zona transitable (±57), así que no corta caminos y los vados no actúan;
  - no hay vehículos privados de cuatro ruedas ni animales de carga, de modo que el cierre de carreteables por lluvia no se ejerce;
  - el colectivo sigue su línea fija por la vía central.
- **Filas:** AX11.
- **Opciones:** (a) dejarlo así y declararlo como límite; (b) llevar el río al interior del mapa con vados y un puente posible como obra; (c) introducir carros o animales de carga.
- **Decisión:** TBD.

## CR-13 (abierta en fase 4, dueña: fase 3) · Civismo sin variación individual
- **Evidencia:**
  - al implementar R1 (AX12) se vio que ninguna persona tiene `signals.civic`, así que todas llegan a la decisión de votar con 0,5;
  - la reputación también arranca en 0,5;
  - por eso votan los 300 agricultores, una participación del 100 %, sin relación con la participación rural real;
  - antes de agregar variación individual a la decisión de votar, las personas mayores pasaban de votar todas a no votar ninguna según la escala del costo.
- **Filas:** AX8, AX12.
- **Opciones:** (a) derivar el civismo de rasgos ya existentes, como la personalidad, la participación en la junta o los vínculos; (b) asignarlo desde una distribución con fuente; (c) dejarlo como límite declarado.
- **Decisión:** (a), propuesta delegada (D), implementada en la fila AX13:
  - civismo = 0,3·deber + 0,25·arraigo + 0,2·solidaridad + 0,15·tradición + 0,1·sociabilidad;
  - a los familiares se les sortean con semilla los rasgos que no tienen;
  - la experiencia en asambleas suma +0,05 si la asamblea se aprueba y −0,03 si se rechaza o no tiene quórum, con un límite de ±0,3;
  - el civismo se usa en el voto, la asistencia a asambleas y el pago del predial.
- **Resultado en el primer día del pueblo de prueba:**
  - civismo con media 0,50, desviación 0,12 y rango de 0,19 a 0,82;
  - votan 261 de 300 agricultores y 8 de 30 personas mayores;
  - el predial recaudado baja de 46,6 a 31,4 UM: de 120 hogares, 28 pagan completo, 32 una parte y 60 nada.
- **Señal nueva, sin ajustar:** hay 113 candidaturas en 300 agricultores. Esa regla usa sociabilidad y deber, no el civismo, y no se tocó.

## CR-14 (abierta en fase 4, dueña: fase 2) · Las transferencias dependen de una base propia muy pequeña
- **Evidencia:**
  - corrida de 8 días con ciclos de 3, banderas `gobierno`, `auxilio` y `transferencias`;
  - el presupuesto pasó de 600 a 32,5 UM con transferencias y a 31,9 UM sin ellas;
  - la Nación giró 2,64 UM en 8 días, unos 104 UM al año;
  - la base propia liquidada del año (predial sin deudas más ICA) es de unos 50 UM, mientras que solo la nómina gastó 82,9 UM en el último reparto.
- **Interpretación:** la proporción del DNP (67,5 % de los ingresos totales) se cumple, pero sobre una base pequeña frente al gasto que heredaron los programas. El modelo no tiene conversión de UM a pesos, así que no se puede fijar el giro por habitante con una fuente.
- **Filas:** AX7, AX14.
- **Opciones:**
  - (a) anclar la UM a pesos con una fuente, por ejemplo el ingreso rural mensual, y fijar el giro por habitante según el DNP;
  - (b) revisar con una fuente la escala del gasto de los programas, como nómina, cuidado y alimentación;
  - (c) dejarlo como señal: el municipio vive en déficit estructural.
- **Decisión:** TBD. No se ajustó ningún valor para cerrar la brecha, conforme al principio de que los déficits son señales.
