# Entrega 20 · Horarios individuales y vida nocturna

En [Campo](https://wps.jairoserrano.dev/campo.html), **Explorar** muestra con una luna los lugares con actividad o dentro de su horario de apertura. El número suma personal y visitantes presentes. Elige el lugar para enfocar la cámara. La ronda señala el sector de la plaza, ya que sus integrantes se mueven entre cuatro puntos. Las ventanas se iluminan si hay algún trabajador despierto en interiores asociado al hogar. Es una aproximación visual. Los puestos y guirnaldas aparecen al llegar el personal y son decorativos, sin colisiones adicionales.

Para observar el cambio de turno, usa una escala lenta y mira las 21:00, las 23:00, la 01:30 y las 04:00. **Avanzar hasta** mueve el reloj compartido. En velocidades de 144 minutos simulados por segundo o más, la vista general conserva iluminación diurna para evitar parpadeo. El servidor sigue calculando cada minuto.

## De la tarde al día siguiente

[ritmos.py](ritmos.py) determina las oportunidades. [lab.py](lab.py) coordina el cálculo antes y después de las decisiones. [Live.java](Live.java) contiene las guardas BESA y [humans.py](humans.py) incorpora el horario de los demás residentes. La opción **Horarios individuales y vida nocturna** en Laboratorio activa el modelo en mundos con pueblo. Está habilitada por defecto. Al desactivarla se recuperan las franjas generales y cesan las ofertas. El cambio conserva los pagos ya hechos.

A las 16:00 se genera un plan por identidad. Si se incorpora el módulo con la noche en curso, se genera al siguiente paso y el registro queda parcial. La clave es el día de la tarde inicial. Las 00:00 equivalen al minuto 1440 y las 06:00 al 1800. Esto permite conservar el mismo turno al cruzar la medianoche. A las 12:00 termina la observación y se contabiliza el descanso de la jornada en [community.py](community.py). El tablero conserva el último plan hasta la tarde siguiente.

Cada persona recibe un desplazamiento estable de −50 a +70 minutos y otro diario entre −16 y +16. Las semillas dependen del mundo, la identidad y, para la variación diaria, la fecha. Los menores usan la mitad del desplazamiento y despiertan como máximo a las 06:15. Continúa la clase de la mañana.

| Edad | Hora base de acostarse | Descanso previsto antes de ajustar turnos |
| --- | --- | --- |
| Menos de 6 | 19:20 | 635 ± 12 min |
| 6 a 11 | 20:00 | 590 ± 12 min |
| 12 a 17 | 20:50 | 545 ± 12 min |
| 18 a 59 | 21:00 | 445 a 492 min |
| Desde 60 | 20:18 | 445 a 492 min |

El personal de la tarde reserva de 435 a 480 minutos de descanso desde 25 minutos después del turno. El de madrugada adelanta su descanso entre 400 y 450 minutos antes de salir. Las visitas tardías retrasan el descanso y las tempranas lo adelantan. Estos ajustes se hacen al ofrecer el plan, incluso si luego la persona declina. El tiempo real dormido se cuenta por minutos con la acción «Durmiendo». El retorno a casa, las obligaciones de cuidado, los trayectos y las urgencias pueden reducirlo.

## Ofertas y decisiones

| Actividad | Horario nominal | Plazas de trabajo | Invitaciones máximas habituales |
| --- | --- | ---: | ---: |
| Comidas en la plaza | 18:00 a 22:30 | 4 | 32 |
| Café y música | 19:20 a 01:15 | 4 | 30 |
| Ronda nocturna | 19:30 a 00:20 | 3 | 0 |
| Relevo | 23:50 a 05:40 | 3 | 0 |
| Panadería | 00:50 a 05:30 | 4 | 15 |
| Mercado temprano | 02:45 a 06:00 | 8 | 40 |

Cada adulto del grupo laboral presente y sin incapacidad activa puede recibir a lo sumo una propuesta. Para trabajar se exige además tener menos de 66 años, carecer de contrato y vivir a 25 unidades o menos. Se prioriza la rotación y luego se ponderan proximidad, deber, azar e historial en el lugar. La preparación comienza entre 12 y 36 minutos antes de abrir y el cierre puede extenderse 12 minutos. Para las visitas influyen la sociabilidad, la curiosidad, la distancia y la visita anterior. Los viernes y sábados hay diez invitaciones adicionales por lugar en plaza y café.

La guarda BESA exige energía de al menos 22 y estrés inferior a 90 para aceptar trabajo. Para salir requiere energía de al menos 30, estrés inferior a 80 y algún motivo entre conexión social inferior a 65, curiosidad mayor de 0,42 o hambre de al menos 32. Por debajo de 16 de energía abandona la actividad. Asignaciones, cuidados, reposo, viajes reservados y emergencias pueden interrumpir el plan. Una plaza vacante puede quedar sin cubrir.

## Efectos y auditoría

- La caja del mercado paga 0,012 UM por minuto de servicio presencial, incluida la preparación. Las rondas cuestan 0,015 UM por minuto al municipio activo. El pago se limita al saldo. El desplazamiento queda fuera de la nómina.
- Con comercio activo, tras tres minutos de presencia y con personal, cada visitante puede comprar una vez. El mercado transfiere 0,45 unidades a la despensa. Los demás puestos sirven 0,08 unidades a 1,4 veces el precio unitario y reducen el hambre en 15 puntos en el paso siguiente. Se descuenta el primer alimento disponible entre maíz, arroz, banano, ñame y fríjoles. Se exige dinero e inventario. La panadería comparte insumos del mercado y aún carece de una cadena propia de transformación.
- La compañía en el puesto alimenta el cálculo emocional del siguiente minuto. Cada cuarto de hora, con vida social activa, las personas con tres minutos de presencia pueden conversar por parejas. Se registra una pareja por persona y noche como máximo. [bonds.touch](bonds.py) actualiza los dos vínculos y limita el refuerzo diario. Las rondas quedan fuera.
- En [Empleo y territorio](https://wps.jairoserrano.dev/estudio.html?view=work), **Vida nocturna y madrugada** presenta personas únicas y pagos acumulados. La tabla de media hora muestra recuentos instantáneos y cuenta únicamente trabajadores en la columna de sueño. Desde la tabla de propuestas puedes abrir **Mi noche** y navegar a la pareja de conversación. El descanso observado individual incluye también a menores y otros residentes.
- El mapa recibe solo el resumen `night`. El detalle de `socialBook.rhythm` se consulta en `/study` bajo `rhythms`. Se reemplaza cada tarde para mantener acotado el almacenamiento. No existe un archivo exhaustivo de todas las noches por persona.

## Ensayo

Estos horarios, umbrales, aforos y tarifas son hipótesis experimentales sin calibración empírica colombiana. El ensayo verifica el funcionamiento del modelo y no estima la actividad real de un municipio. La continuidad de servicios depende de las decisiones y desplazamientos de los agentes.

[Resultados agregados](resultados/noche-379.jsonl) de una copia privada del día 379 a las 17:00, semilla 381, 449 personas y 298 trabajadores. Cada línea registra día, minuto, trabajadores dormidos y fuera de interiores, y por lugar el par de recuentos de personal y visitantes. Los pagos, parejas y compradores son acumulados. La instantánea privada se excluye del repositorio.

A las 21:00 dormían 133 trabajadores y a las 02:00 dormían 283. A las 05:00 el mercado tenía ocho vendedores y seis visitantes. Al cierre del ensayo se habían registrado 84 compradores, 44 parejas de conversación y 72,162 UM en pagos.

Para repetir el procedimiento con otra copia entre las 16:00 y las 17:59, desde la raíz y con una imagen compilada del proyecto, ejecutar en un entorno aislado.

```sh
docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$PWD/ops:/ensayo:ro" -v "$PWD/copia.json:/original:ro" \
  -e PYTHONPATH=/app matuya-pruebas python /ensayo/ensayo_ritmos.py /original
```

[Pruebas unitarias](../test_ritmos.py) cubren continuidad, diversidad, menores, desactivación, vínculos, compras e insuficiencia de fondos.
