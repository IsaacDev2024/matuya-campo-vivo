# Campo vivo en Docker

Para el despliegue social consulta [almacenamiento y recuperación](ALMACENAMIENTO.md).

[Laboratorio de realismo](REALISMO.md) · Acceso al ensayo aislado, módulos, fuentes, configuración y mediciones.

## Arranque y acceso

Se necesitan Docker Engine, Compose v2 o posterior y acceso a Internet para construir la imagen. En Ubuntu con los paquetes de distribución docker.io, docker-buildx y docker-compose-v2, habilita Docker con `sudo systemctl enable --now docker`. Desde la raíz del proyecto ejecuta lo siguiente.

```sh
sudo docker compose up -d --build --wait
sudo docker compose ps
curl -fsS http://127.0.0.1:8770/healthz
```

Abre [el simulador](http://127.0.0.1:8770/). Si está en otro equipo, ejecuta en tu estación el siguiente comando sustituyendo SERVIDOR por su dirección y deja abierta la terminal.

```sh
ssh -NT -L 127.0.0.1:8770:127.0.0.1:8770 ubuntu@SERVIDOR
```

Si el puerto local está ocupado, cambia el primer 8770 y la URL del navegador. El túnel se puede cerrar sin detener el mundo. La API de edición carece de autenticación y todos los visitantes controlan la misma partida. Mantén el puerto limitado a la interfaz local. X-Campo es un encabezado de protocolo, no una contraseña.

## Configuración y arquitectura

Compose para instalaciones nuevas activa CAMPO_REALISM=1 con el [estudio social](ESTUDIO.md). Para un escenario clásico usa CAMPO_REALISM=0. El Compose de desarrollo utiliza su propio volumen. El servicio de producción consolidado utiliza matuya_dinamica, el contenedor matuya-social y el puerto interno 8772. No iniciar otra réplica sobre la partida activa. El dominio público sigue en /campo.html.


- Compose inicia una semilla de 50 y la amplía a 300 agentes BESA con 120 hogares, 150 familiares y 270 parcelas. Consulta [migración, operación y navegación](REGIONES.md). CAMPO_PORT vale 8770.
- Configura CAMPO_EXPAND=0 para un volumen nuevo clásico y CAMPO_POPULATION entre 1 y 50. La ampliación de partidas existentes requiere una copia previa. Consulta [familias y economía del cuidado](FAMILIAS.md).
- Dockerfile compila BESA y Live.java con Java 21 y verifica las descargas mediante SHA-256. La imagen final ejecuta Python 3.12 y una JVM que ajusta automáticamente el heap y el número de procesadores. El navegador renderiza el mapa 3D. El servidor puede funcionar sin GPU.
- deploy.py sirve los archivos de web, /live y /healthz mediante Flask y Waitress. Los adaptadores del mundo se describen en [la guía técnica](README.md).
- Un proceso mantiene un reloj y una JVM. Usa una sola réplica por volumen. El estado se escribe en /data/world.json por reemplazo atómico, cada 20 pasos a velocidad normal, al editar y al apagar ordenadamente. Un corte abrupto puede perder los últimos pasos. El tiempo detenido no se recupera.
- El contenedor comparte todas las CPU y la RAM disponibles con Ubuntu y los demás servicios. Compose no fija cuotas de CPU ni memoria. Si se agota la RAM, Linux podría finalizar procesos. La política unless-stopped permite reiniciar tras fallos o al volver a arrancar Docker. Un apagado manual requiere volver a iniciarlo. El supervisor termina el proceso si muere el hilo del reloj. Un estado unhealthy por sí solo no fuerza el reinicio.
- El estado de salud informa de la JVM, el hilo del reloj, el último error, la pausa, el censo y el paso. Comprueba que tick aumente entre lecturas cuando paused sea false.

## Prueba y mantenimiento

```sh
sudo docker compose logs --tail 50 campo
sudo docker stats --no-stream
sudo docker compose exec -T campo python - < test_population.py
sudo docker compose restart campo
```

La prueba ejecuta un mundo temporal dentro del contenedor y consume recursos adicionales. En la prueba regional de 1.440 pasos con 50 agentes se midieron 12,69 segundos sin esperas. El rendimiento depende de la carga. Los 50 agentes completaron visitas y durmieron 480 minutos cada uno en el ensayo sin emergencias.

Para actualizar el programa ejecuta de nuevo el comando de arranque con --build. Conserva el volumen matuya_mundo y evita usar down -v sobre una partida que necesites.

## Copias horarias en Ubuntu

Estas unidades opcionales de systemd usan el nombre de volumen predeterminado. Guardan copias comprimidas del último estado en /var/backups/matuya durante siete días. Para protegerse de la pérdida del servidor hace falta además una copia externa.

```sh
sudo install -m 755 ops/matuya-backup /usr/local/sbin/
sudo install -m 644 ops/matuya-backup.service ops/matuya-backup.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now matuya-backup.timer
sudo systemctl start matuya-backup.service
sudo systemctl list-timers matuya-backup.timer
sudo ls -lh /var/backups/matuya
```

Para restaurar, sustituye ARCHIVO por el nombre elegido. Estos pasos conservan la partida anterior y solo reemplazan el estado después de validar el JSON.

```sh
set -e
sudo docker compose stop campo
sudo gzip -dc /var/backups/matuya/ARCHIVO.json.gz | sudo docker compose run --rm -T --no-deps campo python -c '
import json, pathlib, sys, time
p = pathlib.Path("/data/world.json")
w = json.load(sys.stdin)
assert all(k in w for k in ("tick", "farmers", "plots", "society"))
if p.exists():
    p.with_suffix(".before-" + str(time.time_ns())).write_bytes(p.read_bytes())
tmp = p.with_suffix(".restore")
tmp.write_text(json.dumps(w))
tmp.replace(p)'
sudo docker compose up -d --wait
curl -fsS http://127.0.0.1:8770/healthz
```

## Acceso compartido con Apache en Ubuntu

Desde el 18 de diciembre de 2026 la instancia pública usa [cuentas propias](CUENTAS.md) (`CAMPO_AUTH=1`): Apache reenvía todo a la aplicación y ya no pide la clave básica. Lo que sigue describe el modo anterior, que se conserva para volver atrás.

El piloto añade Apache delante de Docker. El puerto 80 redirige a HTTPS excepto para validar el certificado. El sitio TLS en 443 usa /var/www/matuya/.htaccess (plantilla en ops/matuya.htaccess), con AllowOverride AuthConfig FileInfo y Options FollowSymLinks. Apache exige contraseña antes de reenviar las solicitudes al puerto local 8770. Quien tenga acceso puede modificar el mundo. El acceso SSH directo a 8770 sigue siendo una vía administrativa de confianza.

Para cambiar la contraseña en el servidor, ejecuta `sudo htpasswd -B -C 9 /etc/apache2/matuya.htpasswd matuya` y actualiza tu copia privada. No incluyas las credenciales en el repositorio. Para cerrar sesión, cierra todas las ventanas privadas si usaste ese modo de navegación.

El certificado de IP se renueva mediante /opt/matuya-certbot/bin/certbot. El temporizador matuya-certbot.timer comprueba la renovación cuatro veces al día. Conserva el acceso al directorio de validación /var/www/matuya-acme por HTTP. Consulta los registros con `sudo journalctl -u matuya-certbot.service`.

### Dominio wps.jairoserrano.dev

La dirección pública es [wps.jairoserrano.dev](https://wps.jairoserrano.dev/campo.html). El registro DNS pasa por el proxy de Cloudflare. El navegador negocia TLS con Cloudflare y Cloudflare vuelve a cifrar hasta Apache con un certificado de Let's Encrypt propio del dominio. Configura Cloudflare en SSL/TLS **Full (strict)** para que verifique ese certificado. El acceso por IP sigue disponible con su propio certificado. SSH y los túneles de [Sociedad.command](../ops/Sociedad.command) usan la IP, porque el proxy de Cloudflare solo transporta HTTP y HTTPS.

[ops/wps.conf](../ops/wps.conf) define dos sitios. El puerto 80 redirige a HTTPS excepto la validación ACME. El puerto 443 sirve /var/www/matuya con la misma autenticación y el mismo proxy al puerto 8772 que el sitio de IP, y añade HSTS de un año. [ops/cloudflare-remoteip.sh](../ops/cloudflare-remoteip.sh) activa mod_remoteip con los rangos publicados por Cloudflare, para que los registros de Apache muestren la IP del visitante. Vuelve a ejecutarlo si Cloudflare anuncia rangos nuevos.

Para reproducir la instalación desde la raíz del proyecto en el servidor:

```bash
sudo /opt/matuya-certbot/bin/certbot certonly --webroot -w /var/www/matuya-acme \
  -d wps.jairoserrano.dev --cert-name wps.jairoserrano.dev --key-type ecdsa
sudo install -m 644 ops/wps.conf /etc/apache2/sites-available/wps.conf
sudo a2ensite wps
sudo ops/cloudflare-remoteip.sh
sudo /opt/matuya-certbot/bin/certbot renew --dry-run --cert-name wps.jairoserrano.dev
```

El mismo temporizador matuya-certbot.timer renueva ambos certificados y recarga Apache. Para comprobar el certificado que entrega el origen sin pasar por Cloudflare usa `openssl s_client -connect 141.148.183.105:443 -servername wps.jairoserrano.dev`.

## Medidor de recursos

En el encabezado abre el botón de pulso junto a **Pausar**. La vista compacta muestra CPU y memoria de Ubuntu. El panel indica la capacidad disponible para el contenedor, su uso, el espacio del sistema de archivos de /data, la suma del historial SQLite y sus archivos auxiliares y el avance del reloj en minutos simulados por segundo real. Las consultas a /metrics requieren la misma autenticación de Apache que el resto del sitio.

Se toma una muestra compartida cada cinco segundos. El gráfico conserva las últimas doce lecturas del contenedor en memoria. Se reinicia con el proceso. El navegador suspende las consultas periódicas en segundo plano. Si la muestra tiene más de quince segundos el servicio responde 503. Las variaciones de un paso por intervalo son normales por la discretización del reloj. El avance manual hasta una hora concreta también aumenta la velocidad observada.

- Ubuntu usa los incrementos de /proc/stat, descontando inactividad y espera de E/S. La memoria usada es MemTotal menos MemAvailable. Véase [proc en Linux](https://docs.kernel.org/filesystems/proc.html).
- Docker usa los incrementos de usage_usec divididos por tiempo real y cuota de cpu.max. Sin cuota se usa el número de CPU del servidor como denominador. La memoria es memory.current frente a memory.max e incluye caché. Si memory.max es max, el panel usa la memoria física total como referencia. Véase [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).
- Los porcentajes del servidor incluyen el contenedor. No se suman. El panel avisa si la memoria del servidor o del contenedor supera el 90 %, queda menos del 10 % de disco, el reloj está activo sin avance entre muestras o hay un error de motor o registro. Son avisos visuales mientras se consulta la página.
- La integración está diseñada para el despliegue Linux actual. No necesita privilegios adicionales ni acceso al socket de Docker. Las métricas de infraestructura no se almacenan en las series de investigación.
