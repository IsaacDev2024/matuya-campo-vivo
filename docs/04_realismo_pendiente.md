# Novedades de realismo pendientes de modelar

**Estado:** abierto el 18 de diciembre de 2026, para modelar más adelante. R1 y R2 están implementados; R3 y R4 siguen pendientes.
**Origen:** vacíos que dejaron las etapas 1 a 3 del auxilio ante accidentes y del gobierno elegido ([03_especificacion_auxilio.md](03_especificacion_auxilio.md), [change_requests.md](change_requests.md)).
**Convenciones:** igual que en el documento 03.
- **M** es una decisión del modelador.
- **D** es una propuesta delegada, que el modelador aceptó como funcional mientras no la revise.
- **TBD** es un valor sin decidir.
- Las fuentes marcadas "por verificar" se citan de memoria y hay que confirmarlas antes de usarlas como sustento.

Cada tema sigue el mismo orden:
1. qué falta hoy, con la evidencia en el código;
2. por qué es más realista;
3. mecanismo propuesto;
4. decisiones abiertas;
5. oráculo, es decir, qué debería observarse si está bien hecho;
6. dependencias.

Los cuatro principios del proyecto siguen vigentes:
- **Sin gran hermano:** nadie sabe lo que no percibió o no le contaron.
- **Los déficits son señales:** no se ajustan valores para tapar faltantes.
- Las decisiones individuales se toman en BESA.
- Toda novedad entra detrás de una bandera apagada.

---

## R1. Votan todos los adultos, también los que no trabajan

**Qué falta.**
- La elección (`gobierno.vote_tasks`) y la asamblea (`assembly_tasks`) solo recorren `w["farmers"]`.
- Los abuelos y abuelas de 78 a 83 años son familiares sin agente (`h["relatives"]`, `campo/families.py`), así que no votan ni asisten a asambleas.
- Está anotado en CR-8.

**Por qué es más realista.**
- En Colombia vota toda persona mayor de 18 años con cédula, trabaje o no.
- Las personas mayores rurales votan en proporción alta y suelen ser referentes de opinión en su familia (por verificar con datos de la Registraduría).

**Mecanismo propuesto.**
- Opción A (D, simple): el voto del familiar mayor lo decide el agente BESA adulto de su hogar, como delegación declarada. Tiene un sesgo conocido: el voto no es independiente.
- Opción B: darles una decisión propia en la guarda `Domestic` del residente, con la misma regla de voto. Su saliencia saldría de lo vivido en casa y de lo que les cuentan sus vínculos.
- La asistencia a la asamblea depende de la distancia y la movilidad (TBD), porque una persona de 80 años en una vereda lejana rara vez asiste.

**Decisiones abiertas.** Elegir entre A y B. Si votan los menores de edad: no, porque la ley lo impide. Si hay transporte el día de elección (M): en la práctica suele haber, pagado por candidatos.

**Oráculo.** El censo electoral es igual al número de personas de 18 años o más, presentes y con residencia en el municipio. La participación de los mayores cae con la distancia a la mesa.

**Dependencias.** Ninguna. Es el más pequeño de los cuatro.

**Implementado el 18 de diciembre de 2026 (fila AX12, bandera `gobierno`).** Se eligió la opción B, en la que cada familiar adulto decide en su propio agente BESA. Valores, todos D:
- Desde los 75 años, ir a votar cuesta según la distancia a la mesa, de 0 a 1, con el máximo a 3 km. Ese costo pesa 0,3 en la decisión de votar.
- Un vehículo en el hogar reduce el costo a la mitad.
- Los menores de 75 no pagan costo, porque se supone transporte de candidatos el día de elección.
- La decisión de votar tiene una variación individual de ±0,1, como las demás decisiones cívicas.
- En la asamblea, la distancia de las personas mayores pesa el doble.
- Las candidaturas siguen limitadas a los agricultores.

En la primera elección del pueblo de prueba votaron 5 de 30 personas mayores, la mayoría entre las más cercanas a la mesa. Votaron los 300 agricultores. Esto se deja como señal, no se ajusta: nadie tiene un civismo propio, todos llegan con 0,5, y por eso todos los agricultores superan el umbral.

---

## R2. Transferencias de la Nación con destinación específica

**Qué falta.**
- El municipio vive solo de sus impuestos: ICA cada 28 días y predial una vez al año, más la contribución de las empresas.
- Con las tarifas actuales recauda alrededor de un tercio de lo que recaudaba el sistema anterior (CR-10). En la corrida de 8 días el presupuesto pasó de 600 a 55 UM.
- Ese déficit se dejó como señal, no se tapó.

**Por qué es más realista.**
- Los municipios pequeños de Colombia, de categorías 5 y 6, dependen sobre todo del Sistema General de Participaciones (SGP, Ley 715 de 2001, por verificar).
- El SGP gira recursos de la Nación con destinación específica: educación, salud (régimen subsidiado y salud pública), agua potable y saneamiento, y propósito general.
- Los ingresos propios suelen ser una fracción menor del presupuesto (proporción por verificar con el Formulario Único Territorial o el Departamento Nacional de Planeación).
- Que el pueblo dependa solo del predial no corresponde a un municipio real. Que dependa de transferencias atadas a destinos fijos sí, y crea una tensión realista: el alcalde no puede mover esa plata a lo que le piden en la asamblea.

**Mecanismo propuesto.**
- Una transferencia mensual (o por ciclo de 28 días) que se calcula con la población y un índice de necesidad. Valor TBD, que debe salir de una fuente y no de cuadrar el déficit.
- Cada componente llega a una partida que el alcalde no puede reasignar:
  - salud a `salud`;
  - agua y saneamiento a `obras`, con una etiqueta de destino;
  - propósito general, con una parte de libre destinación, a `nómina`.
- Solo los ingresos propios (ICA y predial) entran al reparto libre del alcalde. Así la petición de la junta compite por una bolsa pequeña.
- Riesgo realista opcional: el giro se retrasa o se suspende si el municipio no reporta. Hoy el reporte no existe y puede quedar fuera.

**Decisiones abiertas (M).**
- El monto por habitante y por componente, con su fuente.
- Si se modela el retraso del giro.
- Si la destinación específica es una regla dura o permite excepciones.
- Qué pasa con el saldo que no se ejecuta: ¿se devuelve a la Nación o se acumula?

**Oráculo.**
- La suma de lo que se gasta desde cada componente nunca pasa de lo que se giró para él.
- El reparto libre del alcalde solo mueve ingresos propios.
- Con transferencias, la proporción de ingresos propios queda en el rango de la fuente.

**Dependencias.** Ninguna técnica. Cambia el ingreso del gobierno, así que conviene tener R2 antes de estudiar presupuestos.

**Implementado el 18 de diciembre de 2026 (fila AX14, bandera `transferencias`).**
- El giro anual hace que las transferencias sean el 67,51 % de los ingresos totales (DNP, Índice de Desempeño Fiscal 2023, promedio de todos los municipios). Se calcula sobre lo liquidado en predial e ICA, no sobre lo cobrado.
- Componentes según la Ley 1176 de 2007. Educación queda fuera, porque la maneja el departamento:
  - salud (24,5) va a la partida `salud`, con destino fijo;
  - agua (5,4) va a `obras`, con destino fijo;
  - propósito general (11,6): el 42 % es de libre destinación (por verificar) y el resto va a inversión, que es cualquier partida menos nómina.
- El giro se hace cada ciclo de 28 días. Lo que no se gasta conserva su destino.
- Resultado: el giro es pequeño porque la base propia es pequeña frente al gasto (CR-14).

Fuentes:
- [Ley 1176 de 2007 (Función Pública)](https://www1.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=28306)
- [DNP, Índice de Desempeño Fiscal municipal 2023](https://www.dnp.gov.co/publicaciones/Planeacion/Paginas/indice-de-desempeno-fiscal-idf-municipal-2023-y-fortalecimiento-de-las-finanzas-territoriales.aspx)

---

## R3. Asistencia técnica agropecuaria (gasto de la partida de suelo)

**Qué falta.**
- La partida `suelo` recibe plata en el reparto, pero ningún programa la gasta, y su saldo vuelve al ciclo siguiente (CR-9).
- La fertilidad de cada parcela solo baja: −0,05 por día de cultivo y −5 por cosecha.
- Solo se recupera 0,3 por día si la parcela queda en barbecho tres días o más (`campo/agro.py`, `campo/emergencia.py`).
- Las plagas aparecen con exceso de agua y se combaten con protección.

**Por qué es más realista.**
- Los municipios prestan asistencia técnica agropecuaria a pequeños productores. Antes lo hacían las UMATA; hoy existe el Servicio Público de Extensión Agropecuaria (Ley 1876 de 2017, por verificar).
- Un técnico visita parcelas, recomienda enmiendas (cal, abonos), manejo de plagas y rotación.
- Las visitas no cubren a todos: se inscriben productores, y el técnico atiende a unos cuantos por semana.

**Mecanismo propuesto.**
- Si la partida de suelo alcanza, el gobierno contrata un técnico. Puede ser una persona del pueblo con oficio afín o alguien externo; el pago queda en el pueblo o sale de él.
- Cada productor decide en BESA si se inscribe, con la misma forma que el curso de primeros auxilios: saliencia de suelo, deber, confianza en el gobierno y costo de tiempo.
- El técnico visita parcelas inscritas, con cupo semanal TBD. Una visita da información, no fertilidad: el productor se entera de la fertilidad real de su parcela, que hoy sabe sin haberla percibido (revisar si hoy se usa así).
- Con esa información el productor decide si compra enmienda, con costo en UM, y si rota o deja en barbecho.
- La fertilidad sube solo si el productor aplica la enmienda; la visita sola no la sube. Así se respeta el principio sin gran hermano.

**Decisiones abiertas (M).**
- El costo y el efecto de la enmienda en fertilidad, con su fuente.
- El cupo de visitas.
- Si la visita también previene plagas.
- Si el técnico es un agente BESA con agenda propia o un servicio.

**Oráculo.**
- Ninguna parcela sube de fertilidad sin una aplicación registrada.
- Los productores visitados aplican enmienda con mayor frecuencia que los no visitados.
- La partida `suelo` se ejecuta y su saldo deja de acumularse.

**Dependencias.** Para que la recomendación sea información, conviene revisar qué sabe hoy cada productor sobre su parcela.

---

## R4. Río dentro del mapa y temporada de lluvias que cierra pasos

**Qué falta.**
- La red por medio de transporte (AX11, bandera `redVial`) ya clasifica río y vado.
- Pero el río del mapa ampliado pasa por y ≈ −59, fuera de la zona donde se puede caminar (±57), así que no corta caminos (CR-12).
- La lluvia diaria existe (`agro.weather`: 28 % de días con 3 a 20 mm), pero solo afecta el agua de las parcelas y la gravedad de los accidentes.
- No hay vehículos privados de cuatro ruedas ni animales de carga, de modo que el cierre de carreteables por lluvia no tendría a quién afectar.

**Por qué es más realista.**
- En las veredas, las crecientes aíslan comunidades por días: no hay paso a la escuela, al mercado ni al puesto de salud.
- El puente es una de las obras más pedidas en las juntas de acción comunal.
- Las trochas se vuelven intransitables para la moto después de varios días de lluvia.

**Mecanismo propuesto.**
- Llevar el río al interior del mapa, para que separe al menos una vereda del casco. Requiere cambiar también el dibujo de `web/territory.js` y la clasificación de `Paths.classify`.
- El río tiene un nivel que sube con la lluvia acumulada de varios días (TBD) y baja con días secos. Con nivel alto, el vado se cierra para todos los medios. Con nivel medio, se cierra para bicicleta y moto.
- Las trochas tienen un estado de barro: con lluvia acumulada alta, la moto pasa a paso de a pie o no pasa (TBD).
- Un puente puede construirse como obra: la asamblea lo pide, el alcalde decide la partida de `vías` u `obras`, y la obra tarda y cuesta TBD. Con puente, el paso no se cierra.
- Sin gran hermano: nadie sabe que el vado está cerrado hasta que llega y lo ve, o alguien se lo cuenta. Quien lo ve lo recuerda, como la memoria de lugares de C5.

**Decisiones abiertas (M).**
- El trazado del río y cuántas veredas separa.
- La relación entre lluvia y nivel del río, con su fuente o como supuesto declarado.
- Si se introducen animales de carga o carros privados.
- El costo y la duración del puente.

**Oráculo.**
- Con vado cerrado, ninguna persona lo cruza.
- Los viajes de esa vereda al casco caen en los días de creciente.
- El tiempo hasta la atención de un accidente en esa vereda sube con el vado cerrado.
- Después de construido el puente, los viajes no caen con la lluvia.

**Dependencias.** Requiere la bandera `redVial` (etapa 3) y cambios en la vista 3D. Es el más grande de los cuatro.

---

## Orden sugerido

| Orden | Tema | Tamaño | Cierra |
|---|---|---|---|
| 1 | R1 Votan todos los adultos | pequeño | CR-8 (parcial) |
| 2 | R2 Transferencias de la Nación | mediano | CR-10 como contexto; sección 12 del documento 03 |
| 3 | R3 Asistencia técnica agropecuaria | mediano | CR-9 (partida de suelo) |
| 4 | R4 Río y lluvias | grande | CR-12 |

Al empezar cualquiera de estos temas:
- se pasa su especificación al documento 03 o a un documento propio;
- se abre su fila en `traceability_matrix.yaml`;
- se implementa detrás de una bandera apagada, como en las etapas anteriores.
