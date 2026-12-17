# Economía y tejido social en Matuya

En [Campo vivo](http://127.0.0.1:8765/campo.html) abre **Sociedad**. Los bordes de color distinguen las parcelas de La Loma y La Vega. Abre **Vínculos y afiliación** para cambiar la comunidad de un campesino. Prueba otra demanda, cambia la ayuda mutua o el programa público y selecciona **Avanzar hasta → 17:00 · Mercado**. Los cambios afectan al mundo compartido. La ayuda al trabajo se aplica en la siguiente decisión y la liquidación económica ocurre en el siguiente cierre.

![Panel de Sociedad](Sociedad.png)

## Supuestos de la primera versión

Las dos comunidades son ficticias. Los valores son parámetros experimentales. Una UM es una unidad monetaria sin equivalencia con pesos. Se agregan kilogramos de diferentes cultivos como bienes intercambiables. El déficit mide la parte de la meta diaria de inventario que no se pudo consumir. No estima nutrición ni inseguridad alimentaria reales.

- **Comunidades.** Las parcelas con coordenada visual X negativa pertenecen a La Loma y las restantes a La Vega. El producto se acredita al grupo de la parcela, aunque la haya cosechado un vecino. Cada grupo administra un inventario por cultivo y una caja común. La caja registra ingresos netos, todavía sin gastos familiares. Los saldos iniciales son 55 y 6 kg de maíz para generar un escenario asimétrico. Se excluyen cosechas históricas anteriores a la migración. Los residentes existentes se reparten alternativamente y los nuevos se afilian según su parcela de incorporación. Cambiar de grupo no traslada los bienes comunes.
- **Tejido social.** Cada pareja de campesinos comienza con confianza de 0,50 y dos contadores direccionales. Una ayuda entre grupos en inspección, riego, cosecha o alimentos incrementa la confianza en 0,03. Si ya existe ayuda en ambos sentidos, el aumento es 0,06. Un día sin colaboración resta 0,01. El intervalo permitido es 0,20 a 1. Para trabajos se atribuye la ayuda al trabajador y al vecino del grupo receptor con el vínculo usado menos recientemente. Para intercambios colectivos se elige la pareja entre grupos con el mismo criterio. El gráfico muestra solo los vínculos entre grupos. Retirar a un campesino elimina sus vínculos activos.
- **Decisiones.** Live.java conserva un AgentBESA por campesino. La confianza media en los vecinos aumenta la prioridad de prestar ayuda. Ante parcelas maduras, cada agente considera el precio relativo y prioriza la producción local si tiene menos de tres días de reserva. Con la cooperación desactivada y ambas comunidades pobladas, cada agente trabaja en su grupo salvo urgencias. Los indicadores de déficit no cambian directamente el hambre individual. Mercado, gobierno y comunidades son reglas de Society en Python. Se pueden sustituir inyectando otra implementación en World.
- **Persistencia.** El esquema 3 guarda estado institucional, caja, inventarios, vínculos y los últimos 16 movimientos en world.json. La primera migración local conserva el estado previo en world.json.pre-society.

## Cierre diario a las 17:00

1. La meta de consumo de cada comunidad es 3 kg por integrante. Antes de vender, si hay ayuda mutua, se comparten excedentes por encima de siete días de consumo para cubrir hasta tres días del otro grupo. La transferencia máxima es 6 kg multiplicados por la confianza media entre comunidades.
2. Cada grupo reserva siete días y ofrece el resto proporcionalmente por cultivo. La demanda privada por cultivo es 80 kg multiplicados por 0,5, 1 o 2. El precio por kg se obtiene multiplicando el precio base por 2 × demanda / (demanda + oferta), con el factor limitado al intervalo de 0,5 a 1,8. Las bases en UM son maíz 2, plátano 1, fríjol 4, ñame 3 y arroz 2,5.
3. El gobierno empieza con 600 UM. Cuando está activo compra hasta el 30 % de la oferta, limitado por presupuesto y capacidad de reserva conjunta de 60 kg. El mercado privado compra el resto hasta su demanda. Los grupos reciben ingresos según la proporción ofrecida. Se recauda el 5 % de las ventas privadas para el presupuesto público cuando el programa está activo.
4. El gobierno activo entrega bienes de la reserva para cubrir el faltante del día. Se consume lo disponible y se acumula el déficit. Con el programa desactivado se conservan las existencias y el presupuesto sin comprar, gravar ni distribuir. El orden fijo de productos y comunidades puede influir en el reparto cuando hay escasez.

## Experimento de diez días

Cada comando inicia un mundo temporal idéntico, con dos agentes, demanda normal y el mismo clima. Los resultados se emiten cada 1440 minutos simulados. Se pueden comparar con [los 40 registros diarios](politicas.csv).

```sh
.venv/bin/python -m campo.batch --days 10 --no-public --no-mutual
.venv/bin/python -m campo.batch --days 10 --no-public --mutual
.venv/bin/python -m campo.batch --days 10 --public --no-mutual
.venv/bin/python -m campo.batch --days 10 --public --mutual
```

| Programa público | Ayuda mutua | Apoyo público (kg) | Compartido (kg) | Déficit acumulado (kg) |
|---|---|---:|---:|---:|
| No | No | 0 | 0 | 27 |
| No | Sí | 0 | 11,34 | 18 |
| Sí | No | 16,2 | 0 | 10,8 |
| Sí | Sí | 9,3 | 11,34 | 8,7 |

Los cuatro escenarios tuvieron una cosecha de fríjol de 1121,03 kg. El déficit se acumuló durante días con reservas insuficientes. Una cosecha posterior no elimina el déficit pasado. Esta corrida determinista ilustra las reglas. Harían falta más distribuciones de existencias, climas y poblaciones para generalizar.

## API y pruebas

POST /live admite los cuerpos siguientes con la cabecera X-Campo igual a 1. El índice de comunidad 0 corresponde a La Loma y 1 a La Vega.

```json
{"op":"public","value":true}
```
```json
{"op":"mutual","value":false}
```
```json
{"op":"demand","value":2}
```
```json
{"op":"join","id":2,"value":0}
```

Ejecuta `.venv/bin/python -m unittest test_society -v` para comprobar la conservación de inventarios y dinero, el límite presupuestario, la confianza, la reacción a la demanda y la persistencia de cambios de afiliación. La prueba check_campo.py cubre los controles en Chrome.
