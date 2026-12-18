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
