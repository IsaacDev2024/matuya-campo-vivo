# Cómo distinguir aprendizaje propio y transmisión social

En Campo, abre **Bienestar social → Comparar metas entre cierres**. La vista usa el archivo del mismo pueblo. Escoge dos días y abre una meta para consultar a su titular a las 18:00. En las ausencias se abre el primer día, cuando aún se podía inspeccionar la meta. Actualizar vuelve a los dos últimos cierres disponibles. Solo se ofrecen los días comunes al archivo de escenas y a los últimos 30 resúmenes del motor.

## Primera observación del mundo activo

Semilla 381, modo C, 450 personas y 298 trabajadores. El día 220 fue el primer cierre con memoria. El día 221, paso 317400, se alcanzaron las dos muestras mínimas para crear metas. Los datos anteriores al 220 sirven para estudiar alimentos y carecen de medición de aprendizaje.

| Objetivo al día 221 | Altas propias | Hogares | Valores de meta distintos | Recibidas |
|---|---:|---:|---:|---:|
| Reserva alimentaria | 298 | 137 | 1 | 0 |
| Conservación de vivienda | 237 | 109 | 106 | 0 |
| Energía | 0 | 0 | 0 | 0 |

Las 535 metas tienen 535 raíces. Son instancias de tres clases previstas por el [motor](MOTOR_ADAPTATIVO.md). Los agentes ajustan objetivos dentro de esas clases. No hubo retiradas observadas. Es pronto para estimar difusión o duración porque las metas acababan de aparecer.

Los 137 hogares tuvieron faltante en ambos cierres. La demanda diaria fue de 1.221 kg equivalentes y el faltante de 22,1 kg (1,81 %). Los recibos atribuyen la diferencia a disponibilidad del grupo de huevos, leche y aceite. La fracción atribuible a falta de dinero es despreciable. En el día 221, 41 hogares ya tenían en despensa el equivalente agregado de dos días, lo que por sí solo no garantiza variedad.

[El mercado](trading.py) reparte proporcionalmente el suministro limitado de complementos. [El generador](aprendizaje.py) cuenta cualquier faltante positivo en al menos dos muestras de las últimas siete y fija como mínimo dos días de reserva. Así se explica que los 298 trabajadores obtengan el mismo objetivo. Además, quien ya tiene una meta de esa clase queda excluido de recibir otra por diálogo. Esto restringe la difusión observable incluso con muchos contactos.

## Cuatro copias aisladas

Mismo estado guardado el día 220 a las 13:39, paso 315699. Cada copia avanzó 351 minutos simulados con BESA hasta las 19:30. B y C reconstruyeron memoria aplicando el cierre a siete escenas históricas de las 18:00, días 213 a 219. Esto inicializó 568 metas (294 de despensa, 235 de vivienda y 39 de energía). No se recrearon las decisiones ni los contactos de esos siete días. El pueblo activo se inició sin esa memoria reconstruida.

| Datos por copia | Camión (kg) | Aprendidas elegidas / decisiones | Tareas terminadas | Hogares con faltante | Faltante (kg) |
|---|---:|---:|---:|---:|---:|
| [A sin aprendizaje](resultados/tarde-220-A.jsonl) | 100 | 0 / 156 | 80 | 137 | 22,1 |
| [B individual](resultados/tarde-220-B.jsonl) | 100 | 46 / 156 | 81 | 137 | 22,1 |
| [C social](resultados/tarde-220-C.jsonl) | 100 | 46 / 156 | 81 | 137 | 22,1 |
| [C social con mayor carga](resultados/tarde-220-C250.jsonl) | 250 | 46 / 156 | 81 | 0 | ≈0 |

En B y ambas C se eligieron 17 metas de despensa y 29 de conservación. Se evaluaron 28, ocho alcanzaron su objetivo, todas de despensa. Otras 18 quedaron sin desenlace. Terminar una tarea y conseguir el resultado buscado son medidas distintas. La huella de persona, opción y minutos coincide en las tres copias. No se registró transmisión en esa ventana. Los primeros tres archivos conservan la carga original de 100 kg y el cuarto registra el cambio explícito.

El aumento de carga cubrió la demanda de esa tarde. Una semilla y una tarde no permiten calcular una capacidad óptima ni estimar un beneficio general del aprendizaje social. El camión del pueblo sigue en 100 kg.

## Auditoría y repetición

[Agregados de los cierres 213 a 221](resultados/cierres-213-221.jsonl). Para extraer nuevos datos desde el repositorio en el servidor con la base montada en el contenedor, ejecutar

```sh
sudo docker exec -i matuya-social nice -n 15 python - --start 220 < ops/observa_metas.py > cierres.jsonl
```

El lector abre SQLite en modo de solo lectura. Para cada día usa la última escena de las 18:00. Se cuentan hogares afectados por encima de 0,000001 kg para omitir ruido numérico. El motor conserva su comparación estricta con cero. Los campos de conteo ausentes en una métrica medida equivalen a cero. Si falta la sección metrics no hubo medición válida.

* La vista compara identificadores. Las altas y ausencias entre extremos omiten las metas que nacieron y desaparecieron entre ambos. El lector diario clasifica altas activas por fecha de creación y distingue retiradas explícitas de desapariciones sin explicación entre días consecutivos.
* Una recepción tiene progenitor. Una adopción exige además al menos una prueba evaluada. La tabla cuenta metas activas, mientras que el resumen de estudio agrupa las adopciones por hogar.
* Cada persona conserva los últimos 20 episodios. El indicador truncated señala historiales que podrían haber perdido eventos del día. Las causas de retirada y los rechazos pueden estar subestimados.
* El contraste requiere una copia privada anterior al aprendizaje, world.json, y cierres.gz con una escena JSON completa por línea, en orden diario consecutivo hasta la víspera. Los agregados públicos permiten revisar resultados. Para repetir exactamente el experimento hacen falta esos estados privados y la versión del motor de 55abfaf. La primera línea de cada ensayo incluye la huella SHA-256 del mundo de partida.

Desde el repositorio, con SNAPSHOT apuntando a la carpeta privada y IMAGE a la imagen del motor, ejecutar cada tratamiento en un contenedor desechable. Los archivos deben admitir lectura por el usuario del contenedor.

```sh
ensayo() {
  docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp \
    -v "$SNAPSHOT":/snapshot:ro -v "$PWD/ops":/ops:ro -e PYTHONPATH=/app \
    "$IMAGE" python /ops/contraste_metas.py "$@"
}
ensayo A > A.jsonl
ensayo B > B.jsonl
ensayo C > C.jsonl
ensayo C --truck 250 > C250.jsonl
```

## Siguiente contraste propuesto

Separar la falta de complementos del agotamiento de reservas básicas. Comparar la regla vigente con una que considere magnitud del déficit y existencias antes de generar una meta. Repetir B y C con varias semillas durante al menos dos periodos de vigencia de 14 días. Medir por clase los encuentros con receptores elegibles, rechazos, adopciones, pruebas exitosas, retiradas y faltante por hogar. Esto permitirá distinguir falta de oportunidad de transmisión de falta de eficacia.

## Segunda prueba con percepción individual y planes de conservación

Se repitió la tarde del día 220 con la [política de umbrales personales y planes](MOTOR_ADAPTATIVO.md) en [B](resultados/planes-220-B.jsonl) y [C](resultados/planes-220-C.jsonl). Mismo estado de partida, siete cierres reconstruidos, semilla 381 y 100 kg de transporte. Para contrastar con el motor anterior se pueden consultar los agregados de la primera prueba o su versión en el commit c0084ec.

| Resultado | C anterior | C con planes |
|---|---:|---:|
| Metas iniciales de despensa | 294 | 0 |
| Metas iniciales de vivienda | 235 | 228 |
| Metas iniciales de energía | 39 | 40 |
| Decisiones | 156 | 157 |
| Planes terminados | 81 | 79 |
| Metas aprendidas elegidas | 46 | 36 |
| Objetivos evaluados y alcanzados | 8 de 28 | 0 de 22 |
| Estado medio de las viviendas | 81,805 | 81,861 |
| Faltante de la canasta (kg) | 22,1 | 22,1 |

En la segunda prueba hubo 28 elecciones con afinidad positiva. Este conteo incluye tanto la aspiración como el proyecto y no identifica cuántas elecciones habrían cambiado al quitar la afinidad. Los 35 planes de conservación seleccionados aportaron 71 bloques de trabajo. Tres quedaron incompletos después de aportar al menos un bloque. Se eligió una pausa aprendida. Hubo 14 elecciones aprendidas sin desenlace. Los ocho éxitos anteriores eran de despensa. Cambió el conjunto de objetivos evaluados y no se puede interpretar la diferencia como una medida aislada del aprendizaje.

Las huellas de elecciones en B y C volvieron a coincidir. Una tarde no alcanza para evaluar transmisión social ni para decidir si el desgaste diario de la vivienda permite sostener la mejora. El nuevo filtro no soluciona la falta de complementos. Conviene medir por separado días con faltante básico, oportunidades de venta, exposición entre hogares y diferencia entre reparación y desgaste. Todos los valores proceden de copias experimentales. En el servidor se conservaron los objetivos y recuerdos existentes.
