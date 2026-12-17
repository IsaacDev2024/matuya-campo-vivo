# Tierras, dinero y emociones

## Operaciones del pueblo

En **Parcela**, elige el terreno desde el mapa o desde **Enfoque y capas → Parcela**. El panel identifica al titular. El selector permite consultar el dinero, las parcelas y el ánimo de otro campesino sin cambiar la propiedad.

- Para comprar tierra comunal, selecciona al comprador y pulsa **Comprar**. Queda reservada al menos una parcela comunal por zona de trabajo.
- Para vender, selecciona al dueño y pulsa **Ofrecer**. Después elige al comprador y pulsa **Comprar**. Puedes retirar la oferta sin costo.
- Para construir una cerca, selecciona al titular y pulsa **Cercar**. La obra cancela cualquier oferta previa. La cerca se conserva al sembrar o vender. Las labores quedan restringidas al titular, a su hogar y a sus jornaleros incluso ante alertas. Se representan postes, travesaños y una entrada. Los desplazamientos son directos y pueden atravesar objetos.
- En **Dinero y decisiones BESA** puedes emitir un aporte externo de 10, 50 o 100 UM. El botón crea dinero nuevo. Los visitantes con acceso al editor comparten esta autoridad experimental.
- **Sociedad → Tierra y trabajo** muestra ventas, inversión en cercas, emisión y las 30 operaciones recientes. Los eventos y las emociones se pueden descargar en CSV desde Vereda.

## Parámetros experimentales

La unidad monetaria UM es ficticia. Cada parcela vale 32 UM y cada cerca cuesta 8 UM. La reventa de un lote cercado vale 40 UM. La cooperativa del terreno recibe los pagos de tierra comunal y de construcción. En las ventas privadas cobra el anterior titular. Estas transacciones redistribuyen los saldos existentes.

Las inversiones autónomas se activan por persona. A las 05:55 BESA puede proponer una inversión al día si conserva 20 UM y su estrés no supera 65. Primero intenta cercar una propiedad propia. Después considera la parcela comunal más cercana al hogar dentro de su zona hasta reunir tres títulos. La compra manual permite más títulos. El servidor valida fondos y titularidad en cada operación. Las propuestas simultáneas se procesan en orden de censo.

La API /live recibe op, id del agente, plot desde cero y revision tomada de land.revision. Admite buy, list, fence, invest con value booleano y fund con amount entero. Las dos últimas operaciones prescinden de plot. Cada operación aceptada sube la revisión. El pueblo de 300 rechaza la asignación gratuita title. El escenario clásico conserva la edición administrativa.

## Emociones

Cada agente regional conserva alegría, estrés y conexión social en escalas de 0 a 100. Una partida antigua empieza con 45, 15 y 48 respectivamente. BESA actualiza las variables cada minuto. El hambre, el cansancio, las alarmas y un saldo inferior a 4 UM aumentan la carga. Dormir ayuda a reducirla. Estar en familia, cuidar, asistir a reuniones y practicar deporte fortalece la conexión. Cosechar o completar una inspección produce satisfacción cuya intensidad se multiplica por 0,986 cada minuto.

La ficha muestra la emoción predominante y su motivo. La alegría y el estrés modifican la motivación y con ella el peso de la distancia al escoger una tarea. Con estrés superior a 55 el agente se recupera al bajar de 21 puntos de energía en lugar de 15. Una conexión menor de 22 favorece las parcelas familiares. Son reglas experimentales sin validación psicológica. Cada día a las 18:00 se registra una observación por agente en /history/emociones.csv. La serie comienza con la instalación.

## Cámaras

Usa el selector superior izquierdo. Cada navegador controla su propia cámara.

| Modo | Ratón | Pantalla táctil |
| --- | --- | --- |
| Estratégica | Arrastrar desplaza, botón derecho gira | Un dedo desplaza, dos giran y acercan |
| 3D libre | Arrastrar gira, botón derecho desplaza | Un dedo gira, dos desplazan y acercan |
| A pie | Arrastrar mira, WASD mueve | Arrastrar mira, flechas mueven, pellizcar cambia el campo visual |

**Enfoque y capas → Flechas de navegación** muestra los controles de movimiento. Mantén pulsado para seguir avanzando. **Vista general** recupera la cámara estratégica. La cámara 3D orbita el punto de interés y limita la inclinación para mantenerse sobre el suelo. La cámara a pie está a 1,32 unidades de altura y permite atravesar edificios.
