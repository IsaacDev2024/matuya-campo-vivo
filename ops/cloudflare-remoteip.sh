#!/usr/bin/env bash
# Regenera la configuración de mod_remoteip con los rangos publicados por Cloudflare.
# Ejecutar como root en el servidor. Cloudflare anuncia cambios de rangos con antelación.
set -euo pipefail
v4=$(curl -fsS --max-time 15 https://www.cloudflare.com/ips-v4/)
v6=$(curl -fsS --max-time 15 https://www.cloudflare.com/ips-v6/)
[[ $(wc -l <<<"$v4") -ge 10 && $(wc -l <<<"$v6") -ge 5 ]] || { echo "Lista de Cloudflare incompleta" >&2; exit 1; }
out=/etc/apache2/conf-available/cloudflare-remoteip.conf
tmp=$(mktemp)
{
  echo "# IP real de visitantes que llegan por Cloudflare (wps.jairoserrano.dev)."
  echo "# Rangos de https://www.cloudflare.com/ips-v4/ e ips-v6/ al $(date -u +%F)."
  echo "RemoteIPHeader CF-Connecting-IP"
  for r in $v4 $v6; do echo "RemoteIPTrustedProxy $r"; done
  echo 'LogFormat "%a %l %u %t \"%r\" %>s %O \"%{Referer}i\" \"%{User-Agent}i\"" combined'
  echo 'LogFormat "%v:%p %a %l %u %t \"%r\" %>s %O \"%{Referer}i\" \"%{User-Agent}i\"" vhost_combined'
} >"$tmp"
install -m 644 "$tmp" "$out" && rm -f "$tmp"
a2enmod -q remoteip
a2enconf -q cloudflare-remoteip
apache2ctl configtest && systemctl reload apache2
