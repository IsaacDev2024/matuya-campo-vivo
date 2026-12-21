# Agricultura y animales de Matuya

Este experimento actualiza la representación de las cinco especies de [campo/crops.json](../campo/crops.json) y de las dos especies de [campo/granja.py](../campo/granja.py). BESA conserva la semilla, la parcela, los inventarios, los propietarios, las cosechas y los resultados de cada oficio. El visor no escribe en la partida.

## Del dato al dibujo

| Estado que llega al visor | Respuesta visual | Alcance |
| --- | --- | --- |
| Cultivo, ciclo y porcentaje de crecimiento | Plántula, desarrollo vegetativo, formación de rendimiento y maduración | Los cortes del 15 %, 50 % y 85 % siguen [Agronomy.stage](../campo/agro.py). La última etapa se mantiene al llegar al 100 %. |
| Preparación, espera de semilla, ciclo inactivo o crecimiento en cero | Tierra sin plantas ni tutor nuevo | La cosecha retira el follaje al reiniciarse el ciclo. El dibujo nunca estima cuántos kg se cosecharon. |
| Porcentaje de agua y lluvia diaria | Tono del suelo, microrelieve y rugosidad | La humedad visual interpola la cantidad de agua disponible. La lluvia diaria tiene una aportación acotada. El contador acumulado de anegamientos queda fuera del cálculo. |
| Indicadores de sequedad y plaga | Cambio de tono del follaje y variación localizada en algunos ejemplares | El visor espera la señal de sequedad del motor. La distribución del daño es ilustrativa. |
| Potrero y cantidades por hogar | Una res o una gallina por unidad en el inventario disponible, ubicada en el potrero o el patio | Se conservan la posición de ordeño, la envolvente de cada res y el espacio del cuidador. |
| Oficio activo y minuto | Durante el ordeño se modera la flexión de la primera res. Al alimentar se acentúa el picoteo. De noche se atenúan ambos gestos. | El trayecto hacia el animal aún no activa el gesto. El gesto no consume alimento ni genera productos. |

**Apoyos.** La comprobación de las patas dejaba pasar casos en los que el pico terminaba sobre un escalón. En el corte de prueba se encontraron 15 desniveles ascendentes y 14 descendentes bajo el pico de 1212 gallinas. Al comprobar también el recorrido de la cabeza se conservaron las 1212 y se evitaron los 29 desniveles. El chequeo se realiza al ubicar el grupo. Los gestos posteriores reutilizan estos apoyos.

**Interpolación visual.** El porte crece con el porcentaje de desarrollo. El pliegue de una hoja, la aparición de un racimo, el llenado de una panícula y los cambios de tono ilustran la etapa del motor. La pérdida acumulada no indica cuántas hojas quedan. Los modelos conservan esa incertidumbre. Los cambios de pose y el viento se congelan al pausar.

**Decoración ambiental.** Las matas bajas del lindero, la hojarasca, las manchas de pelo, los gestos en reposo y la brisa son ilustrativos. Se generan de forma reproducible. Las matas se recortan por el polígono de la parcela, los muros y el acceso al taller. No crean agentes, destinos ni obstáculos en la simulación.

**Repetición.** [El archivo](../campo/replay.py) solo conserva especie, crecimiento y sequedad. La vista anterior descartaba las plantas al faltar el ciclo y consultaba la distancia 3D con un centro de dos coordenadas. Ahora se usa un centro a nivel de la tierra y se muestra la etapa cuando hay crecimiento positivo. La humedad ausente se representa con un tono intermedio. El registro original se mantiene intacto.

**Talleres.** Desde la calle se lee el nombre en una placa de madera anclada al dintel. Desde el plano se recupera la etiqueta flotante sobre la cubierta. El cambio conserva el espacio de la puerta, respeta la opción de nombres y reutiliza la misma textura en ambas vistas.

Si el punto de trabajo se ubica dentro de la parcela, la siembra y la vegetación baja dejan libre el paso desde el centro del primer lindero, donde [se abre el portón](../web/estates.js). También se despeja el frente del taller. Es un ajuste de la distribución visible de las plantas, independiente del trazado de rutas, la superficie productiva y la geometría de la cerca.

## Escala y referencias

El visor de calle usa [3,2 m por unidad](../web/medidas.js). La escala regional de percepción y el área productiva de BESA se mantienen independientes. Las medidas de esta tabla describen modelos nominales al final del ciclo. La talla varía por instancia. Una mata de arroz representa un grupo de tallos. Las separaciones de las filas son una muestra visual y no sirven para estimar rendimiento por hectárea.

| Especie | Diseño adoptado | Dimensiones nominales y fuentes |
| --- | --- | --- |
| Plátano | Pseudotallo con vainas, copa espiral, hojas anchas con desgarros, raquis curvo, manos de frutos y bellota violácea. | Pseudotallo de 2,44 m y altura total de 4,11 m. [Catálogo de AUNAP](https://aunap.gov.co/documentos/OGCI/CATALOGO-MATERIAS-PRIMAS-3.pdf#page=4) y [Universidad de Florida](https://edis.ifas.ufl.edu/publication/MG040/pdf#page=2). |
| Maíz | Caña, hojas alternas, mazorca lateral con envoltura y sedas, espiga terminal. | Altura de 1,87 m. Base de la mazorca a 0,89 m. [AGROSAVIA, V-115 del Caribe húmedo](https://www.agrosavia.co/media/mkkhnlwb/2-ficha_ma%C3%ADz-v-115.pdf#page=1) y [Universidad de Minnesota](https://extension.umn.edu/agriculture/crop-production/corn/growth-and-development). |
| Arroz | Macollos, hojas estrechas, hoja bandera, panícula sostenida por la caña e inclinada al madurar. | Altura de 1,05 m. [Fedearroz](https://thinker.fedearroz.com.co/wp-content/uploads/2024/12/CARTILLAVARIEDADES_-1-1.pdf#page=22) y [PhilRice](https://www.philrice.gov.ph/wp-content/uploads/2023/05/Rice-Breeding-Manual_May-2023.pdf#page=42). |
| Ñame | Enredadera con pecíolos, hojas acorazonadas y guía vertical. El tubérculo permanece bajo tierra. La espaldera se interrumpe al encontrar un taller. | Altura de guía de 1,60 m. Filas a 1 m, plantas a 0,50 m, postes hasta cada 8 m. [AGROSAVIA, Caribe húmedo](https://www.agrosavia.co/productos-y-servicios/oferta-tecnol%C3%B3gica/l%C3%ADnea-agr%C3%ADcola/ra%C3%ADces-y-tub%C3%A9rculos/recomendaciones-protocolos-y-metodolog%C3%ADas/657-recomendaciones-de-siembra-tutorado-y-control-de-malezas-en-%C3%B1ame-espino) y [Universidad de Puerto Rico](https://www.uprm.edu/sea/wp-content/uploads/sites/351/2025/10/YAM-IPM-GUIDE-.pdf#page=5). |
| Fríjol | Porte arbustivo, primeras hojas simples, folíolos ovados en grupos de tres, flor axilar y vainas. | Altura de 0,62 m. [NC State Extension](https://plants.ces.ncsu.edu/plants/phaseolus-vulgaris/). |
| Vaca | Cuello articulado, cruz, papada, corvejones, pezuñas hendidas y ubre alineada con el balde y las manos. | Altura máxima del lomo en la malla de 1,37 m. [Anatomía de Purdue](https://www.extension.purdue.edu/county/hancock/_docs/mini-dairy.pdf#page=7) y [ganado del Caribe colombiano en FAO](https://www.fao.org/4/i2200t/i2200t12.pdf#page=3). |
| Gallina | Cuello flexible, pico, cresta, barbillas, rémiges, cola, tarsos y dedos con tres apoyos delanteros y uno posterior. | Hasta 0,58 m con el cuello extendido. [Poultry Extension](https://poultry.extension.org/articles/poultry-anatomy/external-anatomy-of-chickens/) y [diversidad morfológica de las gallinas en Sucre](https://doi.org/10.21897/rmvz.2599). |

Las referencias orientan la anatomía y el contexto regional. El estado recibido carece de datos de cultivar y raza. Todos los modelos se construyeron localmente a partir del código. Las fuentes se consultaron sin incorporar sus fotografías ni sus mallas.

## Coste y reproducción

- [Botánica](../web/botanica.js) genera una geometría indexada por especie, fase y detalle cuando se necesita. Los niveles de distancia conservan la misma semilla y raíces compartidas. El visor recorta tramos de filas antes de enviarlos a la GPU. La vista global utiliza un atlas.
- [Parcelas](../web/parcelas.js) separa las guías rígidas y los matojos. El terreno usa un mapa periódico de relieve, gradiente y terrones. La brisa y el nervio de cada hoja se calculan en el shader. La caché descarta parcelas ocultas cuando sobrepasa 64 entradas.
- [Anatomía](../web/anatomia-rural.js) comparte mallas con tres niveles y el mismo mecanismo de articulación del cuerpo humano. La señal de [granja](../web/granja.js) actualiza los animales cercanos como máximo 30 veces por segundo en una vista estable. El observador conserva sus colisiones originales.
- El [inventario](../web/assets/agricultura/inventario.json) registra las mallas, los mapas y la receta del atlas. El hash y los bytes corresponden a la representación en memoria antes de instanciarla. Las texturas no requieren descargas de servicios externos. El informe tampoco se carga durante el recorrido.

Con Node 22.15 o posterior, desde la raíz del repositorio, se puede reconstruir el inventario y verificar las dimensiones y los apoyos.

```sh
node ops/agricultura/inventario.mjs
node ops/agricultura/inventario.mjs --check
node --test tests/visor/*.test.mjs
```

Las pruebas de navegador emplean las dependencias habituales del repositorio. Sin una muestra, la primera prueba crea un mundo temporal con BESA. Para comprobar también los animales se usa un corte local de lectura en gzip con la granja activa. El corte permanece fuera de Git.

```sh
python tests/visor/agricultura.py
python tests/visor/agricultura.py "$CORTE" --webkit
python tests/visor/granja.py "$CORTE"
python tests/visor/granja.py "$CORTE" --webkit
```

## Medición aislada del frente agrícola

El ensayo compara la base `aa05df9` y `00f9256` en un Mac con M5 Pro, 24 GB y Chromium 160.0.8195.19 con aceleración gráfica. Se usó el mismo corte local en memoria, la misma cámara por escena y un lienzo de 1800 × 1332 píxeles. Las siete escenas cubren una vista general, el campo a media distancia y cinco visitas A pie. Las columnas presentan la mediana de tres rondas por versión en orden alterno. Cada ronda tomó 150 intervalos entre dibujos y 25 consultas asíncronas de GPU por escena.

| Escena | GPU en ms, base → ensayo | p95 entre dibujos en ms | Llamadas por cuadro | Triángulos por cuadro |
| --- | ---: | ---: | ---: | ---: |
| General | 2,15 → 2,55 | 34,3 → 34,1 | 42 → 43 | 307 912 → 346 052 |
| Campo | 3,21 → 2,90 | 34,1 → 34,2 | 43 → 55 | 277 252 → 383 154 |
| Arroz | 2,10 → 3,51 | 34,1 → 34,2 | 63 → 66 | 376 466 → 444 388 |
| Plátano | 1,47 → 3,43 | 34,0 → 34,1 | 53 → 58 | 305 786 → 406 833 |
| Maíz | 2,69 → 3,09 | 34,2 → 34,1 | 93 → 96 | 526 002 → 678 764 |
| Reses | 1,75 → 1,53 | 34,3 → 34,1 | 71 → 73 | 248 634 → 301 835 |
| Gallinas | 1,81 → 2,25 | 34,2 → 34,1 | 85 → 84 | 489 118 → 498 238 |

El mayor coste adicional de GPU se registró en el platanal, con 1,96 ms más por dibujo. Las dos series se mantuvieron cerca de 30 dibujos por segundo. Ninguno de los 6300 intervalos superó 50 ms. Esta muestra cubre cámaras estables, una vez que la escena ha cargado. La cadencia del navegador, la variación entre pasadas y la falta de conexión a un servidor durante el ensayo limitan las conclusiones. La medición precede al ajuste del dintel de los talleres y a la integración de los demás frentes. Para valorar el conjunto conviene repetirla en la rama integrada.

```sh
python tests/visor/rendimiento_agricola.py "$CORTE" --base aa05df9 --vueltas 3 --cuadros 150
```

El comando imprime una línea JSON por ronda y versión. Si el navegador no ofrece `EXT_disjoint_timer_query_webgl2`, los tiempos de GPU quedan vacíos. El programa omite las visitas sin animales o sin cultivos activos en el corte elegido.
