# Leer el historial con un LLM

`campo/lector.py` deja que un LLM consulte el historial de la simulación sin poder cambiarlo.

- **Qué lee:** la copia horaria del historial (`/var/backups/matuya/campo/history.sqlite`), nunca la base en vivo. Los datos tienen como mucho una hora de atraso.
- **Cómo se protege:** la base se abre inmutable y en solo lectura, y un autorizador de SQLite rechaza cualquier escritura.
- **Límites por consulta:** 25 segundos, 500 filas y 60.000 caracteres por respuesta.
- **Aislamiento:** el contenedor no tiene red, su disco es de solo lectura y usa como máximo 1 CPU y 1 GB, para no quitarle recursos a la simulación.

El diccionario de datos está en [DICCIONARIO_DATOS.md](DICCIONARIO_DATOS.md). Se regenera con `python -m campo.lector diccionario`. Las descripciones de tablas y columnas están en `campo/lector.py`: si una tabla nueva sale "sin descripción", hay que agregarla ahí.

## Herramientas

| Herramienta | Para qué |
|---|---|
| `tablas` | Tablas, columnas con significado y filas aproximadas. Es la primera llamada. |
| `dia` | Un día: indicadores, comida, eventos por tipo y eventos notables. |
| `persona` | Historia de C<n> o R<n> en un rango de días: estado, emociones, jornadas, eventos e hitos. |
| `hogar` | Historia de H<n>: estado, comida, patrimonio, movilidad, miembros y eventos. |
| `por_que` | Estados BESA de un agente hasta un minuto: regla, motivo, emoción, alternativas y puntajes de la meta elegida y la siguiente. Abre también los días archivados en `frio`. |
| `buscar` | Texto en la bitácora de eventos (`decisiones`). |
| `tipos` | Tipos de evento con su cantidad y un ejemplo. |
| `sql` | SELECT o WITH de solo lectura. Hay que filtrar siempre por `dia`. |

## En el servidor

Hay que instalar una vez el script y construir la imagen del lector cada vez que cambie `campo/lector.py`. No hace falta reiniciar la simulación.

```bash
sudo install -o root -g root -m 0755 ops/matuya-lector /usr/local/sbin/matuya-lector
sudo docker build -q -t matuya-dynamics:lector .
sudo matuya-lector dia '{"dia": 1074}'          # prueba por línea de órdenes
```

## Desde Claude Code o Claude Desktop

El servidor MCP corre en el servidor y se conecta por SSH. Usa tu propio alias de SSH y no lo guardes en el repositorio:

```bash
claude mcp add matuya-historial -s user -- ssh -T <alias-ssh> sudo /usr/local/sbin/matuya-lector
```

En Claude Desktop, el mismo comando va en `claude_desktop_config.json` (`"command": "ssh"`, `"args": ["-T", "<alias-ssh>", "sudo", "/usr/local/sbin/matuya-lector"]`).

Preguntas de ejemplo:

- "¿Por qué C37 estaba revisando la P42 a las 9:47 del día 1074?"
- "¿Qué hogares pasaron hambre por falta de dinero la última semana y qué hicieron?"
- "Cuenta la semana del hogar H8."

## Límites conocidos

- La tabla `decisiones` guarda el detalle como una frase. Las herramientas la devuelven tal cual y el LLM la interpreta.
- `hitos` repite cada evento por persona involucrada.
- No hay trazas BESA anteriores al día 263.
- Las escenas y tablas `rep_*` solo sirven para la reproducción visual.
- Los Parquet de `/data/analitica` no están en el lector. Para series largas basta `sql` con agregados por día.
