# Cuentas, roles y registro de actividad

Matuya puede exigir una cuenta para todo el sitio. Se activa con la variable de entorno `CAMPO_AUTH=1` en el contenedor. Sin esa variable, la aplicación funciona como antes y la protección queda en manos de Apache.

## Roles

| Rol | Puede |
|---|---|
| lector | Ver el pueblo, el observatorio, las fichas y la repetición. Descargar los CSV. Cambiar su propia contraseña. |
| admin | Lo mismo que el lector, más cambiar el pueblo (pausa, velocidad, laboratorio, banderas, parcelas) y gestionar cuentas en `admin.html`. |

Sin sesión solo se ve `login.html`. Cualquier otra página lleva a la entrada, y cualquier consulta de datos responde 401. `/healthz` responde sin sesión solo a peticiones directas desde el servidor o Docker, para la verificación de salud y `ops/publicar_social.py`. Lo que llega por Apache trae `X-Forwarded-For` y necesita sesión.

## Cómo se guarda

- La base `cuentas.sqlite` vive junto al mundo, en el volumen de datos (`/data`). Nunca va al repositorio ni a los respaldos públicos.
- Las contraseñas se guardan con scrypt de Werkzeug. Deben tener al menos 10 caracteres.
- La sesión es un testigo aleatorio en una cookie `Secure`, `HttpOnly` y `SameSite=Lax`, válida 12 horas. La base guarda solo su huella SHA-256.
- Restablecer la contraseña o desactivar una cuenta cierra todas sus sesiones.
- Tras 5 intentos fallidos, la cuenta queda bloqueada 15 minutos.
- No se puede quitar ni desactivar al último administrador activo.
- Toda petición que cambia algo exige el encabezado `X-Campo: 1` y el mismo origen, como defensa contra peticiones desde otros sitios.

## Registro de actividad

En `admin.html`, el registro muestra:
- entradas y salidas, e intentos fallidos o bloqueados;
- páginas vistas y descargas de CSV;
- cada cambio al pueblo, con el comando;
- cada acción de administración.

Las ediciones del mundo guardan además el usuario en la bitácora histórica (`edicion`).

## Primera cuenta

Dentro del contenedor, con la contraseña escrita por la propia persona administradora:

```bash
sudo docker exec -it <contenedor> python -m campo.cuentas crear <usuario> admin
```

Para restablecer una contraseña desde la consola: `python -m campo.cuentas clave <usuario> -`.

## Detrás de Apache

En producción desde el 18 de diciembre de 2026. Los nombres de usuario y las contraseñas no se publican en el repositorio.

Con `CAMPO_AUTH=1`, Apache debe enviar todas las rutas a la aplicación, también `campo.html`, y dejar de pedir la clave básica. Si no, se pediría dos veces o se serviría `campo.html` sin control. La aplicación toma la IP real y el dominio de `X-Forwarded-For` y `X-Forwarded-Host`, que Apache añade al reenviar. Waitress debe conservar esos encabezados (`clear_untrusted_proxy_headers=False`, ya en deploy.py); si los borra, toda petición parece venir de otro origen y el ingreso responde 403. El `.htaccess` del modo con cuentas necesita `Require all granted`, porque el sitio niega la carpeta por omisión.

Para probar sin HTTPS, por ejemplo por un túnel a `localhost`, se puede usar `CAMPO_COOKIE_SECURE=0`.

## Paso a producción

1. Reconstruir la imagen y recrear el contenedor con `CAMPO_AUTH=1`, usando `ops/social.yaml`. El mundo sigue desde su volumen.
2. Crear la primera cuenta de administración con `python -m campo.cuentas crear`, como se indica arriba.
3. Publicar las reglas de Apache del modo con cuentas: `sudo python3 ops/publicar_social.py --cuentas`. El script se niega si la aplicación no exige sesión.
4. Entrar con la cuenta nueva y crear las demás desde `admin.html`. La clave básica anterior (`matuya.htpasswd`) deja de usarse y se puede retirar.

Para volver atrás: publicar sin `--cuentas` restaura la clave básica y las reglas anteriores, y recrear el contenedor sin `CAMPO_AUTH`.
