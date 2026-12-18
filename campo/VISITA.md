# Entrega 32 · Visita guiada y despensas vecinales

En [Campo](https://wps.jairoserrano.dev/campo.html), pulsa **Visita guiada**. La cámara cambia a 3D libre. Cada parada dura unos 10,5 segundos de animación, incluidos 2,4 segundos de transición. Se evita el giro automático si el dispositivo pide reducir movimiento. La visita termina en la alcaldía y deja la cámara en la última ubicación.

Las flechas cambian de lugar. **Pausar** detiene el avance automático después de llegar a la parada. **Continuar** lo reanuda. **Salir**, tocar el mapa o cambiar de cámara permite retomar la navegación manual. El reloj y el resto de usuarios siguen independientes de la visita. La visita se ofrece en el mundo vivo con pueblo y comercio.

[El recorrido](../web/visita.js) elige los destinos al comenzar y actualiza los valores con cada estado del servidor. Incluye habitantes y hogares, trabajadores en exteriores, inventario y caja del mercado, asistencia escolar, cultivo y agua de una parcela, una despensa, ayuda comunitaria y finanzas municipales. Si hay actividad, añade un puesto nocturno, un niño explorando o jugando y un hogar donante. Prefiere una parcela con trabajo en progreso. La panorámica inicial cuenta también a los residentes sin empleo agrícola. UM significa unidades monetarias del modelo.

## Intercambios entre hogares

[El módulo vecinal](vecinos.py) realiza una ronda a las 16:30, antes del cierre comercial. Se controla en Laboratorio con **Despensas vecinales** y requiere comercio y vida social. La decisión es una regla agregada del hogar basada en rasgos y afiliación. No incluye negociación individual ni un trayecto de reparto.

- Participa un adulto del grupo laboral presente por hogar, elegido por mayor solidaridad. Se toma como necesidad diaria el valor alimentario del hogar, con mínimo de 1 kg.
- Con menos de media jornada almacenada se registra necesidad. Se prioriza a los hogares que llevan más tiempo sin recibir, luego el déficit mayor. La memoria de turnos se conserva 30 días.
- Para donar se requieren existencias superiores a dos jornadas y solidaridad de al menos 0,55 o pertenencia a la cooperativa. Solo se consideran hogares del mismo sector a 24 unidades de distancia o menos. Se minimiza la distancia menos cuatro veces la fuerza del vínculo.
- Cada hogar interviene como máximo una vez por ronda. Del producto más abundante se mueve el mínimo entre 1 kg, excedente, déficit y cantidad disponible. Se descartan cantidades inferiores a 0,01 kg. Se actualizan ambos vínculos mediante el mecanismo social existente y se anota el intercambio en cada historia personal.

En [Comunidad](https://wps.jairoserrano.dev/estudio.html?view=community) aparecen las últimas 30 rondas y el detalle de la más reciente. El registro representa necesidades estimadas por inventario. No mide hambre declarada ni solicitudes verbales. Los umbrales son hipótesis de simulación.

En una copia del día 406 se ejecutó aisladamente la regla de reparto con el minuto fijado a 990. Se identificaron 101 hogares con necesidad y 32 recibieron 32 kg en total. La diferencia de existencias totales fue cero. [Las pruebas](../test_vecinos.py) cubren rotación, reserva, vínculo, distancia, desactivación e idempotencia.
