# Solicitudes de cambio

Registro de la fase 4 del módulo de auxilio. Cada solicitud indica la fase dueña de la decisión. Las opciones son propuestas y las decide el modelador.

## CR-1 (abierta en fase 4, dueña: fase 3) · Traslado del caso grave
- **Evidencia:** la especificación (11.2) exige personal médico y traslado al puesto en un caso grave. El traslado depende de la red por medio de transporte (AX11, sección 3.4), que aún no existe.
- **Filas:** AX2, AX4, AX11.
- **Implementación provisional:** un caso grave se cierra como "Atención completada" tras 15 minutos de atención médica en el lugar.
- **Opciones:** (a) mantener lo provisional hasta implementar AX11; (b) exigir desde ya que el personal médico acompañe a pie a la víctima hasta el puesto.
- **Decisión:** (a) mantener lo provisional hasta implementar AX11 (etapa 3). Decidido por delegación (D), 18 de diciembre de 2026.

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
- **Decisión:** Reputación, relato (C4) y memoria de lugar (C5) entran en la etapa 2, porque las señales de lugar se construyen con relatos y reportes. Las llamadas de menores y mayores quedan para después. D, 18 de diciembre de 2026.

## CR-6 (abierta en fase 4, dueña: fase 3) · Aprobación de peticiones sin asamblea
- **Evidencia:** la especificación (8.2) pide que la junta convoque y vote con quórum. En la etapa 2a una petición queda aprobada al reunir 5 hogares firmantes.
- **Filas:** AX6.
- **Opciones:** (a) etapa 2b: asamblea con los adultos de los hogares firmantes, que deciden asistir y votar en BESA, con el quórum de 12 de la junta del agua; (b) mantener las firmas como aprobación.
- **Decisión:** TBD (propuesta: a).

## CR-7 (abierta en fase 4, dueña: fase 3) · Capacidades de la partida de salud
- **Evidencia:** la sección 8.4 lista horas de personal, citas y capacitación en primeros auxilios.
- **Filas:** AX7.
- **Implementación:** con más de 20 UM en la partida de salud, se pagan hasta 3 citas adicionales diarias a 1 UM cada una (D). La nómina del personal médico se paga de la partida de salud. La capacitación queda para la etapa 2b.
- **Decisión:** TBD.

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
- **Decisión:** TBD.
