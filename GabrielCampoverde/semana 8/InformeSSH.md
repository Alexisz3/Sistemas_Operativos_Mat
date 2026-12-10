# Informe de práctica en parejas — Administración remota por SSH

Gabriel Campoverde  
7 de diciembre de 2026  
Windows PowerShell 5.1 y servidor Ubuntu `jarvissegt`

## 1. Introducción

En esta práctica se utilizó SSH para administrar un servidor Ubuntu desde Windows. Se configuró una carpeta compartida para que el invitado pudiera crear archivos con su propia cuenta. Después se verificó que esa cuenta tuviera acceso a la carpeta de trabajo y que el sistema restringiera operaciones reservadas al anfitrión o al administrador.

## 2. Objetivo

Comprobar el acceso remoto por SSH, la asignación de permisos mediante un grupo de Linux y las restricciones de una cuenta de invitado. La guía solicita repetir el procedimiento intercambiando los roles y documentar los cambios de acceso en cuatro retos.

## 3. Desarrollo de la ronda documentada

### 3.1. Conectividad y acceso remoto

En `jarvissegt`, con la cuenta `practica`, se ejecutó un ping a `192.168.1.9`. Se recibieron 19 de 19 paquetes, con 0 % de pérdida. Esa dirección ya aparecía en la salida de `hostname -I` del mismo servidor. La prueba confirma una respuesta local. La conexión entre Windows y Ubuntu se comprueba en la captura siguiente.

![Ping ejecutado en el servidor](/GabrielCampoverde/imagenes/01-ping-local.webp)

*Figura 1. Respuesta de la IP local del servidor a un ping ejecutado desde Ubuntu.*

Desde PowerShell se ejecutó `ssh invitado2@192.168.1.9`. Tras la autenticación, apareció el mensaje de bienvenida de Ubuntu. También se documentó una conexión auxiliar por SSH con la cuenta `jarvisseg`, seguida de un cambio a la cuenta `practica` mediante `su - practica`. Las dos conexiones apuntan a direcciones del mismo servidor.

![Inicio de sesión SSH desde PowerShell](/GabrielCampoverde/imagenes/02-ssh-invitado.webp)

*Figura 2. Conexión desde PowerShell con la cuenta `invitado2`.*

![Conexión auxiliar y cambio de usuario](/GabrielCampoverde/imagenes/03-ssh-y-cambio-de-usuario.webp)

*Figura 3. Conexión auxiliar con `jarvisseg` y cambio a la cuenta `practica`.*

### 3.2. Identificación y permisos

El invitado verificó su identidad con `whoami`, el nombre del servidor con `hostname` y sus direcciones con `hostname -I`. El comando `groups` mostró que `invitado2` pertenecía a `pareja2`. Luego `pwd` confirmó que la cuenta había entrado en `/srv/compartida`.

La comprobación desde la cuenta `practica` mostró `/srv/compartida` con propietario `root`, grupo `pareja2` y modo `2770` (`drwxrws---`). El modo concede acceso al propietario y al grupo, y el bit setgid permite que los elementos nuevos hereden el grupo del directorio.

![Identidad del invitado y acceso al directorio compartido](/GabrielCampoverde/imagenes/04-identidad-y-grupo.webp)

*Figura 4. Identidad, pertenencia al grupo y acceso a `/srv/compartida`.*

### 3.3. Creación y lectura de saludo.txt

La cuenta `invitado2` creó el directorio `gabrielCampoverde` dentro de `/srv/compartida`. En los primeros intentos aparecieron errores `No such file or directory`. Se usó una mayúscula inicial que no coincidía con el nombre de la carpeta y, en otros intentos, se repitió el nombre del directorio en la ruta relativa estando ya dentro de él. Además, `<` se usó en intentos de escritura. Ese operador redirige la entrada, mientras que `>` redirige la salida.

![Directorio creado y diagnóstico de la ruta](/GabrielCampoverde/imagenes/05-carpeta-y-ruta.webp)

*Figura 5. Directorio `gabrielCampoverde` y verificación de su ruta con `pwd`.*

La escritura se completó usando `>` con la ruta absoluta `/srv/compartida/gabrielCampoverde/saludo.txt`. La salida de `ls -l` mostró un archivo de 54 bytes, propiedad de `invitado2` y con grupo `pareja2`. La lectura con `cat` confirmó el saludo. La cuenta `practica` también pudo leerlo desde la carpeta compartida.

![Escritura y listado de saludo.txt](/GabrielCampoverde/imagenes/06-escritura-del-saludo.webp)

*Figura 6. Creación de `saludo.txt` mediante una ruta absoluta y comprobación con `ls -l`.*

![Lectura del saludo desde la cuenta del anfitrión](/GabrielCampoverde/imagenes/07-verificacion-anfitrion.webp)

*Figura 7. Lectura de `saludo.txt` con la cuenta `practica`.*

## 4. Pruebas de permisos y sesiones

| Prueba como `invitado2` | Resultado observado | Interpretación |
| --- | --- | --- |
| `ls /home/practica` | `Permission denied` | El invitado carecía de permiso para listar el directorio personal de `practica`. |
| `sudo apt update` | `I'm sorry invitado2. I'm afraid I can't do that` | La política de `sudo` rechazó la ejecución del comando. |
| `cat /etc/shadow` | `Permission denied` | Los permisos del archivo impidieron que el invitado lo leyera. |

La misma captura confirma la lectura del saludo desde la cuenta invitada. La salida de `who` muestra solo `seat0` y `tty1`. Queda pendiente la captura de ese comando desde la consola del anfitrión con el invitado visible. Los avisos de último inicio de sesión que muestra Ubuntu son evidencia complementaria. Queda pendiente la entrada correspondiente de `auth.log` o del registro de SSH.

![Lectura del saludo y comprobaciones de permisos](/GabrielCampoverde/imagenes/08-pruebas-de-permisos.webp)

*Figura 8. Lectura del saludo, salida de `who` y tres operaciones rechazadas para `invitado2`.*

## 5. Retos de la guía

| Reto | Resultado respaldado por las capturas |
| --- | --- |
| Retirar al invitado del grupo | `gpasswd -d invitado2 pareja2` confirmó la retirada. Otra captura muestra que una sesión de `invitado2` recibió `Permission denied` al entrar en `/srv/compartida`. Las capturas muestran la retirada y la denegación por separado. La configuración final incluyó otra vez al invitado en `pareja2`. |
| Bloquear y desbloquear la contraseña | Se ejecutaron `usermod -L invitado2` y `usermod -U invitado2`. Quedó pendiente la evidencia del intento de inicio de sesión durante el bloqueo. |
| Cambiar la contraseña | `passwd invitado2` confirmó la actualización. Quedaron pendientes las pruebas de acceso con la contraseña anterior y con la nueva. |
| Detener y reactivar SSH | Quedaron pendientes las capturas de la detención del servicio, del intento de conexión durante la interrupción y de la recuperación del acceso. |

![Retos de grupo y contraseña](/GabrielCampoverde/imagenes/09-retos-y-configuracion.webp)

*Figura 9. Retirada y restitución del invitado en el grupo, cambios de contraseña y verificación final de la carpeta compartida.*

![Denegación de acceso a la carpeta compartida](/GabrielCampoverde/imagenes/10-acceso-denegado.webp)

*Figura 10. Una sesión de `invitado2` recibe `Permission denied` al intentar entrar en `/srv/compartida`.*

## 6. Evidencias pendientes para completar la guía

- Capturar el ping desde PowerShell del invitado hacia la VM anfitriona.
- Capturar `who` desde la consola del anfitrión con la sesión de `invitado2` visible y registrar el inicio de sesión en `auth.log` o en el registro de SSH.
- Completar las comprobaciones pendientes de los retos, incluida la detención y reactivación de SSH.
- Documentar la segunda ronda con el intercambio de roles en la VM del compañero. Las sesiones aportadas identifican a `jarvissegt`.

## 7. Conclusiones

La conexión SSH desde Windows permitió operar en Ubuntu con la cuenta `invitado2`. Los integrantes de `pareja2` pudieron trabajar en `/srv/compartida`, como se comprobó al crear y leer `saludo.txt` desde ambas cuentas.

Las pruebas mostraron que el invitado tenía acceso a los archivos de la práctica y que el sistema rechazó el uso de `sudo`, la lectura de `/etc/shadow` y el listado del directorio personal de `practica`. La verificación de la ruta con `pwd` también permitió corregir los errores de escritura y confirmar dónde quedó guardado el archivo.

**Documento base:** *Práctica en parejas — Administra el servidor de tu compañero por SSH*.
