# Almacenamiento y recuperación de Matuya

El servidor guarda el mundo activo en el volumen Docker `matuya_dinamica`. La base SQLite usa WAL. Se mantienen los volúmenes de los experimentos y la versión anterior para reversión. La limpieza se hace sin detener el simulador.

## Inventario del 17 de diciembre de 2026

| Medida | Antes | Después |
| --- | ---: | ---: |
| Uso de la raíz de 45 GiB, redondeado por df | 86 % | 34 % |
| Espacio libre | 6,4 GiB | 30 GiB |
| Imágenes Docker | 26 | 5 |
| Contenedores, incluido el activo | 31 | 8 |
| Caché de compilación | 5,402 GB | 0 |
| Volúmenes | 3 | 3 |

Las capas de imágenes y la caché comparten bloques. Para medir el ahorro total usa `df`. Docker conserva las imágenes etiquetadas de producción y reversión y las que requieren los contenedores de experimentos. Usa la etiqueta explícita del despliegue, ya que se retiró la etiqueta obsoleta `matuya-dynamics:latest`. Los registros y configuraciones de los 23 contenedores retirados se guardaron en `docker-retirados` bajo el directorio privado de respaldos.

### Limpieza del 18 de diciembre de 2026

Se retiraron los doce contenedores `matuya-prev-*` de los despliegues 16 a 32 y sus imágenes, después de guardar en `docker-retirados` la configuración, el registro y las diferencias de cada uno. Quedaron 5 imágenes y 8 contenedores. Se conservan la producción, la reversión `matuya-prev-587756` con la imagen `visita32b` y los contenedores de experimentos.

Las copias sueltas `pre-*`, los mundos horarios anteriores a la carpeta `campo`, `unificacion` y las plantillas antiguas de `.htaccess` se archivaron en Borg como `sueltos-20261218T022117Z` y `sueltos-20261218T022135Z`. Se extrajeron en una carpeta temporal, se compararon con `sueltos-*.sha256` y después se quitaron los originales. Los 284 MB ocupan 38 MB deduplicados. `pre-ae-587756` sigue suelta como punto de reversión. Sus tres carpetas previas compartían el mismo `history.sqlite` por enlace duro, por lo que solo se archivaron sus otros archivos.

## Copia analítica con DuckDB

`history.sqlite` sigue siendo la base donde el pueblo escribe. Para analizar, [analitica.py](analitica.py) copia las tablas de análisis (las de `TABLES` en history.py, más `hitos` y `jornadas`) a Parquet en `/data/analitica/<tabla>/`. Solo lee el historial: no borra ni cambia filas.

* Copia los días cerrados con un día de margen: nunca el día en curso ni el anterior.
* Los días se agrupan en tramos de 30. Un tramo completo queda en `t<inicio>.parquet`. Mientras el tramo está abierto, cada día va en su propio `d<dia>.parquet`, y al cerrarse esos archivos se reemplazan por el tramo. Las vistas nunca repiten un día.
* El tipo de cada columna se fija en `esquema.json`. Si una columna entera recibe un decimal, el tipo se amplía y DuckDB unifica los archivos anteriores.
* Corre en el mismo servicio `matuya-archivo`, después del traslado a `frio`, con un máximo de 60 archivos por pasada.
* Si se borra la carpeta `analitica`, se reconstruye sola desde el historial.

Consultas desde el servidor:

```bash
sudo docker exec matuya-social python -m campo.analitica tablas
sudo docker exec matuya-social python -m campo.analitica consulta "SELECT tipo, count(*) FROM decisiones GROUP BY tipo ORDER BY 2 DESC"
sudo docker exec matuya-social python -m campo.analitica consulta --csv "SELECT dia, avg(energia) e FROM personas GROUP BY dia ORDER BY dia" > energia.csv
```

En el sitio, con sesión, `history/<tabla>.parquet` descarga el historial completo de una tabla, o un intervalo con `?desde=&hasta=`. El observatorio enlaza esas descargas. El CSV por intervalos sigue igual y además incluye los días recientes.

## Tres tipos de copia

* **Horaria.** El temporizador existente ejecuta [matuya-backup](../ops/matuya-backup). En `/var/backups/matuya/campo` conserva siete días de mundos comprimidos y una copia SQLite independiente. La API de SQLite incorpora las transacciones confirmadas del WAL y se ejecuta quick_check. El reemplazo es atómico por archivo. La base y el JSON pueden diferir unos pasos. El proceso necesita espacio temporal para otra base completa.
* **Histórica.** En `/var/backups/matuya/archivo.borg` se guarda el archivo Borg 1.x `cortes`. Contiene los 14 tar anteriores y cuatro bases de datos predespliegue. Borg con fragmentos de tamaño variable y Zstandard redujo 23,99 GB a 4,52 GB. Se exportó el conjunto, comparando cada byte y la lista de nombres con los originales antes de quitar las copias sueltas. `cortes.sha256` contiene las huellas. Las cuatro carpetas conservan sus otros archivos. El enlace de pre-circuito apunta a la última base horaria y cambia con ella.
* **Antes de futuros despliegues.** Ejecuta `sudo /usr/local/sbin/matuya-corte` para archivar la última copia horaria en el mismo repositorio. Si necesitas un corte más reciente, ejecuta primero `sudo systemctl start matuya-backup.service`. El script rechaza copias de más de dos horas, toma enlaces temporales bajo el mismo bloqueo que la copia horaria, guarda el par, lo vuelve a leer y verifica SHA-256. Si falla, revisa el archivo en Borg antes de usarlo. No genera copias completas por cada versión. Estos cortes se conservan hasta una decisión explícita de retención.

Los respaldos son locales y comparten disco con producción. Borg utiliza acceso restringido a root y almacenamiento sin cifrado en este servidor. La deduplicación comparte fragmentos entre versiones. Para cubrir un fallo del disco hace falta una copia independiente en otro soporte. No publiques respaldos, credenciales ni configuraciones del servidor en GitHub.

## Recuperación en un directorio vacío

Ejecuta como root. La extracción requiere espacio para los archivos originales. Para consultar un único respaldo selecciona su ruta en la lista y comprueba su huella.

```bash
set -euo pipefail
umask 077
base=/var/backups/matuya
repo=$base/archivo.borg
borg list "$repo"
borg list --short "$repo::cortes"
dest=$(mktemp -d /var/tmp/matuya-restauracion.XXXXXXXX)
cd "$dest"
file=pre-vivienda-1797522612/history.sqlite
borg extract "$repo::cortes" "$file"
awk -v f="$file" '$2==f' "$base/cortes.sha256" | sha256sum -c -
python3 - "$file" <<'PY'
import sqlite3, sys
db = sqlite3.connect("file:" + sys.argv[1] + "?immutable=1", uri=True)
assert db.execute("pragma quick_check").fetchone() == ("ok",)
PY
```

Para un archivo `corte-...` creado con el nuevo procedimiento, extrae el archivo completo en otra carpeta vacía, ejecuta `sha256sum -c SHA256SUMS` y después `gzip -t world.json.gz`. Verifica mundo, fecha y compatibilidad antes de restaurar. Evita sobrescribir una base abierta o mezclar archivos WAL de diferentes cortes.

## Mantenimiento automático

El [temporizador diario](../ops/matuya-espacio.timer) se ejecuta entre las 04:35 y las 04:40 UTC. [El servicio](../ops/matuya-espacio.service) solicita a Docker eliminar caché sin uso de más de 48 horas con objetivo de 512 MB. Es una política de limpieza del constructor de todo el servidor. No impone límites de CPU ni RAM. La caché reciente puede superar el objetivo. El servicio registra un fallo en systemd cuando el espacio libre es menor que el tamaño de la base más 4 GiB. No envía avisos externos. No elimina automáticamente imágenes, contenedores, volúmenes o cortes históricos.

Para reproducir la instalación en Ubuntu con el mismo volumen y Docker compatible con `--max-used-space`, desde la raíz del proyecto y con el temporizador horario de Matuya instalado:

```bash
sudo apt-get install --no-install-recommends borgbackup
sudo install -m 750 ops/matuya-{backup,corte,espacio} /usr/local/sbin/
sudo install -m 644 ops/matuya-espacio.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now matuya-espacio.timer
sudo systemctl start matuya-espacio.service
sudo systemctl list-timers 'matuya-*'
sudo journalctl -u matuya-espacio.service -u matuya-backup.service -n 20
sudo docker system df
df -h /
```
