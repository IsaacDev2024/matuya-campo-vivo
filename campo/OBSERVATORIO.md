# Observatorio de Matuya

[Estudio social](https://wps.jairoserrano.dev/estudio.html) · [Contratos, infraestructura, memoria y guía de auditoría](ESTUDIO.md)

[Laboratorio social](DINAMICA.md) · Demografía, redes, patrimonio, subsidios y calibración ECV 2025.

[Entrar al panel](https://wps.jairoserrano.dev/analisis.html) con el acceso habitual del sitio. El panel publicado lee la partida compartida. La copia privada del laboratorio y sus operaciones siguen aisladas. El panel no envía comandos al mundo.

## De una persona al pueblo

1. Elige un periodo de 7, 30 o 90 días simulados. **Ahora** es una muestra puntual. Pulsa **Actualizar** para renovarla. El gráfico usa únicamente los cortes diarios de las 18 h. El dato actual y el último punto pueden corresponder a horas o días distintos.
2. Filtra por lugar de residencia y número de títulos del hogar. La tabla compara subgrupos dentro de los filtros activos. Pulsa un grupo para seleccionarlo y repite para retirarlo. El gráfico conserva el pueblo entero como referencia.
3. Selecciona un hogar en la tabla, elige uno de sus agentes y cambia de indicador. La línea de la persona se compara con las medias de su hogar, la selección y el pueblo. El faltante alimentario solo se registra a escala familiar. No se reparte artificialmente entre personas.
4. Toca un punto o usa **Momento** para examinar un corte histórico. El panel de actividad cambia a las emociones registradas. Los motivos de la acción presente no se atribuyen a días anteriores. El detalle de eventos solo aparece cuando el mundo proporciona bitácora de laboratorio.
5. Descarga el CSV de la curva. El archivo contiene los identificadores, filtros, unidad y tamaño de la selección en cada fecha. No incluye la instantánea parcial actual ni las réplicas independientes.

El saldo se expresa en UM. La tarjeta muestra el promedio por agente y la tabla de hogares muestra la suma familiar. El Gini se calcula sobre sumas familiares sin ajustar por integrantes. La carga no remunerada suma minutos de cuidado y labores domésticas, sin contar los viajes. La tabla de hogares muestra el trabajo total y las curvas miden minutos por agente. El hambre, el estrés, la energía y la alegría usan escalas sintéticas de 0 a 100. El sueño corresponde al descanso registrado en el último despertar. Los indicadores de tenencia cuentan títulos, sin equipararlos con el derecho de uso por arriendo.

La interacción solo usa GET /live y los CSV hogares, personas y emociones de /history. La última sesión con cortes se identifica por sesion. Se enlazan registros por paso, hogar y agente. Si falta un dato se deja el indicador sin valor. La zona se reconstruye con el domicilio actual de cada hogar. Los cambios de residencia y las composiciones de grupos pueden afectar las comparaciones. El panel conserva los cortes ya consultados mientras no cambie la ventana. Recargar el navegador fuerza una nueva lectura.

**Comprobación del día 198.** En el corte de las 18 h, el trabajo no remunerado fue de 96,6 min por agente en el pueblo, 57 en los hogares rurales, 60 en el hogar 20 y 45 para C50. Las cuatro cifras se contrastaron con SQLite. Se probaron navegación, descarga CSV y pantallas de 1440 y 390 píxeles.

## Experimento de información finalizado

El experimento se realizó sobre copias del paso 155220. Cada variante parte del mismo estado y mantiene apagadas las demás extensiones. La referencia clásica completó 30 días. Las tres semillas por tres variantes y siete días completaron otros 63 días simulados. La tarjeta experimental es un informe fijo, independiente de los filtros del mundo interactivo.

| Semilla | Incidentes reales comparables por variante | A global | B observación | C observación y avisos | P90 B y C | Sin verificar por variante |
|---|---:|---:|---:|---:|---:|---:|
| 381 | 53 | 80 | 163 | 163 | 695 | 2 |
| 382 | 56 | 193 | 205 | 188,5 | 645 | 2 |
| 383 | 56 | 141,5 | 257 | 173 | 697 | 2 |

Las columnas A, B y C expresan la mediana de minutos hasta la respuesta entre casos reales verificados. De 165 incidentes reales por variante quedaron seis sin verificar al terminar las ventanas. Cada variante verificó 81 de 84 señales falsas. Con avisos, la mediana de respuesta bajó en dos semillas pero el P90 y los pendientes permanecieron iguales en las tres. Estos resultados no establecen un beneficio general de la red. La simulación aún necesita más réplicas, análisis del tiempo de seguimiento de casos abiertos y contraste con agentes humanos.

**Límite territorial.** En las tres semillas no hubo incidentes emparejados con titular de residencia rural. En el día 202 del mundo compartido, los 12 hogares rurales no tenían ninguno de los 163 títulos. La ubicación física del lote y la residencia del titular son variables distintas. Para aislar el efecto de la distancia, preparar copias con tenencia y riqueza comparables en ambas zonas y variar el acceso a caminos. Mantener intacta la distribución del mundo compartido.

## Operación

Con [cuentas propias](CUENTAS.md) Apache reenvía todas las rutas a la aplicación, que exige la sesión; la excepción estática de abajo corresponde al modo anterior con clave básica. La sección *Historial completo para análisis* enlaza descargas Parquet de cada tabla (`history/<tabla>.parquet`, con `?desde=&hasta=` opcional), servidas desde la [copia analítica](ALMACENAMIENTO.md#copia-analítica-con-duckdb).

Los archivos web/analisis.html, .js, .css y .json se publican en el mismo origen. En Apache, copiar los cuatro al DocumentRoot y aplicar la excepción exacta de [ops/matuya.htaccess](../ops/matuya.htaccess) antes del proxy general. Conservar Require valid-user. Los cuatro recursos devolvieron HTTP 401 sin credenciales. La imagen de Docker los sirve también como archivos estáticos al reconstruirla. La entrada en el mapa de la versión fuente estará disponible al desplegar esa versión. En la partida existente se usa el enlace directo.

Para volver a generar el informe a partir de los archivos del servidor se usa el siguiente comando desde el directorio del proyecto, con permisos de lectura sobre las réplicas.

```sh
python3 ops/observatory.py /var/backups/matuya/realismo > web/analisis.json.tmp &&
mv web/analisis.json.tmp web/analisis.json
```

El generador comprueba la secuencia de referencia, las etiquetas de cada tanda, la huella de partida y el emparejamiento antes de producir los agregados. No publica el archivo world.json ni los registros crudos.
