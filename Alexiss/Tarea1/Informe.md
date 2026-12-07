# Biblioteca · Despliegue en Ubuntu Server

**Kevin Alexis Patiño Muñoz · Sistemas Operativos · 7 de diciembre de 2026**

Biblioteca es un catálogo que permite consultar títulos y autorías desde el navegador. Cada libro pertenece a una categoría. Al iniciar sesión con mi nombre completo puedo registrar, editar y eliminar libros. La aplicación guarda los cambios en SQLite dentro de Ubuntu Server, de modo que el catálogo sigue disponible después de reiniciar la máquina.

[Descargar el código y la configuración de despliegue](biblioteca.zip)

## Aplicación y acceso

La IP de la VM durante la evaluación fue `10.10.8.225`. Desde Windows abrí `http://10.10.8.225/` mediante el adaptador puente. Conservé el adaptador NAT para la administración por SSH. Antes de los cambios guardé la instantánea **Antes Biblioteca Tarea1** en VirtualBox.

El proyecto incluye `app.py`, plantillas HTML, CSS y `requirements.txt`. La clave foránea `libros.categoria_id` relaciona cada libro con `categorias.id`. En la prueba local creé un libro, lo consulté, cambié su título y lo eliminé. Un intento de crear un registro sin iniciar sesión recibió HTTP 403. En la VM registré **Sistemas operativos modernos** en la categoría Informática mediante el navegador.

![Catálogo antes del reinicio, con la dirección y el administrador visibles](evidencias/navegador-antes.png)

## Servicio, credenciales y permisos

nginx recibe las peticiones HTTP en el puerto 80 y las envía a Gunicorn en `127.0.0.1:8000`. La unidad de systemd inicia dos procesos de trabajo y corre como `biblioteca`. El código está en `/opt/biblioteca`. El usuario administrador de la web se configura por separado mediante `ADMIN_USER`. La contraseña, la clave de sesión y la ruta de datos se leen del entorno. En la VM, `/etc/biblioteca.env` tiene permisos 640 y pertenece a `root:biblioteca`. Gunicorn utiliza un directorio temporal privado.

![Servicio habilitado y activo](evidencias/01-servicio.png)

**¿Por qué nologin?** La cuenta Linux del servicio necesita acceder a sus archivos y ejecutar Gunicorn. La shell `/usr/sbin/nologin` impide usarla para abrir una sesión interactiva.

**¿Qué significa chmod 700?** En `/var/lib/biblioteca`, el propietario puede listar, crear y modificar entradas y atravesar el directorio. El grupo y los demás usuarios carecen de esos permisos. La protección se comprobó también retirando temporalmente el acceso durante el segundo reto.

![Propietario, permisos y shell del servicio](evidencias/03-permisos.png)

**¿Qué ocurrió con el PID?** Al terminar el proceso principal de Gunicorn, su PID cambió de **3325 a 4799**. systemd inició un proceso nuevo porque la unidad contiene `Restart=always`. `RestartSec=3` establece la espera antes de volver a iniciarlo.

## Firewall y copias

UFW quedó activo con entrada denegada por defecto y solo dos puertos TCP permitidos, 22 para SSH y 80 para HTTP. El puerto 8000 se usa dentro de la VM.

![Reglas activas para IPv4 e IPv6](evidencias/02-firewall.png)

El script usa la operación `.backup` de SQLite y valida la integridad antes de dar la copia por terminada. Se ejecuta como `biblioteca` y retira respaldos de más de siete días. Cron quedó habilitado para las **02:30 de la VM (UTC)**. Ejecuté el script con el usuario del servicio y consulté la copia: `PRAGMA integrity_check` devolvió `ok` y la consulta devolvió el libro con ID 1.

![Copias existentes, regla de cron y verificación del respaldo](evidencias/04-respaldo.png)

## Retos de diagnóstico y recuperación

| Prueba realizada | Qué observé | Cómo recuperé el servicio |
|---|---|---|
| Detener biblioteca | nginx respondió HTTP 502. systemd indicó `inactive` y el registro de nginx mostró conexión rechazada al puerto 8000. | Arranqué la unidad y comprobé que la ruta de salud volvió a responder. |
| Quitar permisos a la carpeta de datos | La página respondió HTTP 500. El diario de Gunicorn registró `sqlite3.OperationalError: unable to open database file`. | Restauré los permisos 700 y comprobé el acceso a SQLite por HTTP. |
| Introducir una directiva inválida en nginx | `nginx -t` indicó `unknown directive "directiva_de_prueba"` y señaló la línea 1 del archivo de prueba. | Retiré la directiva, validé la sintaxis y recargué nginx. |
| Retirar la regla HTTP de UFW | Una conexión TCP nueva desde Windows al puerto 80 agotó el tiempo de espera. SSH siguió disponible. | Repuse la regla 80/tcp y verifiqué desde Windows que `/api/health` respondió HTTP 200. |

## Prueba después del reinicio

Antes del reinicio, SQLite devolvió el registro **1 · Sistemas operativos modernos · Andrew S. Tanenbaum y Herbert Bos**. El identificador de arranque era `03711aaf-2b52-4792-acd8-ff54437124dd`. Tras reiniciar Ubuntu, el identificador pasó a `6d45c54a-623e-4bfa-9c4e-a3701aaf4803`. Biblioteca, nginx y cron volvieron a quedar activos. La ruta de salud devolvió `{"ok":true}`, y tanto SQLite como una nueva sesión de navegador mostraron el mismo libro.

![Nuevo arranque, servicios activos, salud y registro persistente](evidencias/06-reinicio.png)

![Catálogo abierto desde Windows después del reinicio](evidencias/navegador-despues.png)
