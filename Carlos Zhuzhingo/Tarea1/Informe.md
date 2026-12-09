# Biblioteca Aula en Ubuntu Server

**Estudiante** · Carlos Zhuzhingo

## Qué hace el sistema

Biblioteca Aula muestra un catálogo público con el título, el autor y la categoría de cada libro. Al iniciar sesión como administrador puedo agregar, editar y eliminar registros desde el navegador. Flask sirve las páginas y SQLite guarda los datos en las tablas `libros` y `categorias`, relacionadas por la clave foránea `libros.categoria_id`.

## Prueba local

Probé una base de datos temporal desde el cliente de pruebas de Flask. Comprobé que el catálogo se puede consultar sin iniciar sesión, que los cambios requieren autenticación y que crear, editar y eliminar libros produce el resultado esperado. También verifiqué la relación entre libros y categorías, la integridad de SQLite y la respuesta `{"ok":true}` de `/api/health`. Corrí el catálogo con Gunicorn y comprobé que respondía por HTTP.

## Usuarios y permisos

El usuario de servicio `biblioteca` ejecuta Gunicorn. Su shell `/usr/sbin/nologin` impide abrir una sesión interactiva con esa cuenta. El modo `700` de `/var/lib/biblioteca` da lectura, escritura y acceso al directorio solo a su propietario, `biblioteca`. Así Gunicorn puede guardar la base de datos sin que la carpeta quede abierta a otros usuarios del sistema.

El servicio lee `ADMIN_USER`, `ADMIN_PASSWORD` y `DATA_DIR` de `/etc/biblioteca.env`. La contraseña se configura en la VM. El ZIP incluye Flask, las plantillas, el CSS, las dependencias y los archivos de despliegue.

## Preparación de la VM

Usé `UBUNTUSERVER` en VirtualBox con el adaptador en puente y la instantánea `antes-de-practica`. La VM recibió `192.168.101.47` en la red local. Para copiar el proyecto monté temporalmente una ISO con el ZIP en la unidad óptica de la VM y descomprimí el proyecto desde Ubuntu.

APT rechazó inicialmente los índices porque el reloj de Ubuntu estaba atrasado. Ajusté el reloj de la VM a la hora del equipo anfitrión y repetí la actualización. Para acelerar la descarga, copié desde Windows los nueve paquetes de Ubuntu y verifiqué su SHA-256 contra el índice de APT. Las dependencias de Python se instalaron desde archivos Wheel en la ISO.

## Despliegue y evidencia

Gunicorn ejecuta Flask en `127.0.0.1:8000`. nginx recibe las peticiones de la red en el puerto 80 y las reenvía a Gunicorn. Verifiqué que UFW permite solo los puertos TCP 22 y 80, con sus reglas IPv4 e IPv6. Los registros de Gunicorn se pueden consultar con `journalctl -u biblioteca`. nginx registra sus peticiones en `/var/log/nginx/access.log`.

Comprobé por HTTP que el usuario `Carlos_Zhuzhingo` podía iniciar sesión y guardar *El principito*, de Antoine de Saint-Exupéry, en la categoría Literatura. El nombre de usuario se carga desde `ADMIN_USER`. La contraseña se generó en la VM y quedó en `/etc/biblioteca.env`, con acceso restringido.

Ejecuté una copia manual con `.backup` y comprobé que `PRAGMA quick_check` devolvió `ok` y que la copia contenía el libro. Cron quedó configurado para ejecutar el mismo script a las 02:30 UTC. El script elimina copias con más de siete días según `find -mtime +7`.

![Servicio biblioteca activo, firewall, permisos de datos, copias y tarea de cron.](evidencias-biblioteca/01-servicio-firewall-datos-respaldo.png)

Abrí el catálogo desde Windows usando la dirección de la VM. En la barra de direcciones aparece `192.168.101.47`.

![Catálogo de Biblioteca Aula en Brave antes de reiniciar.](evidencias-biblioteca/03-catalogo-navegador.jpg)

## Retos

| Prueba | Resultado y recuperación |
| --- | --- |
| Enviar `SIGKILL` al proceso principal de Gunicorn | El PID pasó de `5723` a `6604`. La unidad tiene `Restart=always`, por lo que systemd arrancó otro proceso y la ruta de salud volvió a responder. |
| Detener la unidad `biblioteca` | nginx respondió HTTP `502` y `systemctl is-active biblioteca` devolvió `inactive`. Inicié la unidad y comprobé la ruta de salud. |
| Quitar los permisos de `/var/lib/biblioteca` | Con permisos `000`, el arranque falló y `journalctl` mostró `sqlite3.OperationalError: unable to open database file`. Restauré el modo `700` y confirmé que el servicio volvió a responder. |
| Probar una directiva inválida de nginx | `nginx -t` rechazó la directiva en un archivo de prueba. La validación de la configuración en uso pasó y la aplicación siguió funcionando. |
| Quitar la regla de entrada de UFW para `80/tcp` | Desde Windows la petición excedió el tiempo de espera. Al restaurar la regla, el mismo endpoint volvió a responder HTTP `200`. |

![Reinicio automático de Gunicorn y diagnóstico de los fallos de servicio, SQLite y nginx.](evidencias-biblioteca/02-retos-servicio-datos-nginx.png)

## Verificación después de reiniciar

Ejecuté `sudo reboot`. Ubuntu cerró los servicios y VirtualBox se quedó en la pantalla de arranque. Apagué la VM en esa pantalla y la volví a encender. El identificador de arranque cambió. En una sesión SSH nueva comprobé que `systemctl is-active biblioteca nginx` devolvió `active` dos veces, la ruta de salud respondió `{"ok":true}` y el catálogo seguía mostrando *El principito*. Recargué la página en Windows para comprobarlo también en el navegador. [Salida de la verificación por SSH](evidencias-biblioteca/04-verificacion-reinicio.txt)

![Catálogo recargado después del reinicio con el registro conservado.](evidencias-biblioteca/05-catalogo-despues-del-reinicio.jpg)

[Código y archivos de despliegue en biblioteca.zip](biblioteca.zip)
