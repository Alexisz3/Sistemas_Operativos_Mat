# Informe de practica de administracion remota por SSH

**Estudiante:** Telmo tinitana  
**Fecha de ejecucion:** 8 de diciembre de 2026  
**Entorno observado:** Windows PowerShell y servidor Ubuntu 

## 1. Introduccion

En la practica se uso SSH para administrar un servidor Ubuntu desde Windows. Se configuro una carpeta compartida para que un usuario invitado pudiera crear archivos con su propia cuenta. Despues se verifico que esa cuenta tuviera acceso a la carpeta de trabajo y que el sistema restringiera operaciones reservadas al anfitrion o al administrador.

## 2. Objetivo

Es comprobar que el usuario invitado o usuario con permisos limitados por medio de ssh puede administrar de manera mas limitada algunas funciones de un servidor de ubuntu, como tambien puede ser restringido por un administrador o ser expulsado por el mismo.

## 3. Desarrollo de la ronda documentada

### 3.1. Conectividad y acceso remoto

En `el servidor para la practica`, se creo una cuenta llamada `practica` para manejarla y poder realizar la practica y tambien se le otorgo todos los permisos de administrador, tambien se ejecuto un ping a `192.168.1.9` para verificar la conexion del powershell asia el servidor. Se recibieron 19 de 19 paquetes, con 0 % de perdida. `192.168.1.9` es la direccion que tiene el servidor y aparecia en la salida del comando `hostname -I`. La prueba confirma una respuesta local. La conexion entre Windows y Ubuntu se comprueba en la captura siguiente.



*Figura 1. Respuesta de la IP local del servidor a un ping ejecutado desde Ubuntu.*

Desde PowerShell se ejecuto el comando de `ssh invitado2@192.168.1.9` y nos pidio introducir la contraseña. Tras la autenticacion, aparecio el mensaje de bienvenida de Ubuntu.



*Figura 2. Conexion desde PowerShell con la cuenta `invitado2`.*



*Figura 3. Conexion auxiliar con `jarvisseg` y cambio a la cuenta `practica`.*

### 3.2. Identificacion y permisos

El invitado verifico su identidad con `whoami`, el nombre del servidor con `hostname` y sus direcciones con `hostname -I`. El comando `groups` mostro que `invitado2` pertenecia a `pareja2`. Luego `pwd` confirmo que la cuenta habia entrado en `/srv/compartida`.

La comprobacion desde la cuenta `practica` mostr `/srv/compartida` con propietario `root`, grupo `pareja2` y modo `2770` (`drwxrws---`). El modo concede acceso al propietario y al grupo, y el bit setgid permite que los elementos nuevos hereden el grupo del directorio.


*Figura 4. Identidad, pertenencia al grupo y acceso a `/srv/compartida`.*

### 3.3. Creacion y lectura de saludo.txt

La cuenta `invitado2` creo el directorio `gabrielCampoverde` dentro de `/srv/compartida`. En los primeros intentos aparecieron errores `No such file or directory`. Se uso una mayuscula inicial que no coincidia con el nombre de la carpeta y, en otros intentos, se repiti0 el nombre del directorio en la ruta relativa estando ya dentro de el. Ademas, `<` se uso en intentos de escritura. Ese operador redirige la entrada, mientras que `>` redirige la salida.



*Figura 5. Directorio `gabrielCampoverde` y verificacion de su ruta con `pwd`.*

La escritura se completo usando `>` con la ruta absoluta `/srv/compartida/gabrielCampoverde/saludo.txt`. La salida de `ls -l` mostro un archivo de 54 bytes, propiedad de `invitado2` y con grupo `pareja2`. La lectura con `cat` confirmo el saludo. La cuenta `practica` tambien pudo leerlo desde la carpeta compartida.


*Figura 6. Creacion de `saludo.txt` mediante una ruta absoluta y comprobacion con `ls -l`.*


*Figura 7. Lectura de `saludo.txt` con la cuenta `practica`.*

## 4. Pruebas de permisos y sesiones

| Prueba como `invitado2` | Resultado observado | Interpretacion |
| --- | --- | --- |
| `ls /home/practica` | `Permission denied` | El invitado carecia de permiso para listar el directorio personal de `practica`. |
| `sudo apt update` | `I'm sorry invitado2. I'm afraid I can't do that` | La politica de `sudo` rechazo la ejecucion del comando. |
| `cat /etc/shadow` | `Permission denied` | Los permisos del archivo impidieron que el invitado lo leyera. |

La misma captura confirma la lectura del saludo desde la cuenta invitada. La salida de `who` muestra solo `seat0` y `tty1`. Queda pendiente la captura de ese comando desde la consola del anfitrion con el invitado visible. Los avisos de ultimo inicio de sesion que muestra Ubuntu son evidencia complementaria. Queda pendiente la entrada correspondiente de `auth.log` o del registro de SSH.


*Figura 8. Lectura del saludo, salida de `who` y tres operaciones rechazadas para `invitado2`.*

## 5. Retos de la guia

| Reto | Resultado respaldado por las capturas |
| --- | --- |
| Retirar al invitado del grupo | `gpasswd -d invitado2 pareja2` confirmo la retirada. Otra captura muestra que una sesion de `invitado2` recibio `Permission denied` al entrar en `/srv/compartida`. Las capturas muestran la retirada y la denegacion por separado. La configuracion final incluyo otra vez al invitado en `pareja2`. |
| Bloquear y desbloquear la contraseña | Se ejecutaron `usermod -L invitado2` y `usermod -U invitado2`. Quedo pendiente la evidencia del intento de inicio de sesion durante el bloqueo. |
| Cambiar la contraseña | `passwd invitado2` confirmo la actualizacion. Quedaron pendientes las pruebas de acceso con la contraseña anterior y con la nueva. |
| Detener y reactivar SSH | Quedaron pendientes las capturas de la detencion del servicio, del intento de conexion durante la interrupcion y de la recuperacion del acceso. |


*Figura 9. Retirada y restitucion del invitado en el grupo, cambios de contraseña y verificacion final de la carpeta compartida.*


*Figura 10. Una sesion de `invitado2` recibe `Permission denied` al intentar entrar en `/srv/compartida`.*

## 6. Evidencias pendientes para completar la guia

- Capturar el ping desde PowerShell del invitado hacia la VM anfitriona.
- Capturar `who` desde la consola del anfitrión con la sesión de `invitado2` visible y registrar el inicio de sesión en `auth.log` o en el registro de SSH.
- Completar las comprobaciones pendientes de los retos, incluida la detención y reactivación de SSH.
- Documentar la segunda ronda con el intercambio de roles en la VM del compañero. Las sesiones aportadas identifican a `jarvissegt`.

## 7. Conclusiones

La conexion SSH desde Windows permitio operar en Ubuntu con la cuenta `invitado2`. Los integrantes de `pareja2` pudieron trabajar en `/srv/compartida`, como se comprobo al crear y leer `saludo.txt` desde ambas cuentas.

Las pruebas mostraron que el invitado tenia acceso a los archivos de la practica y que el sistema rechazo el uso de `sudo`, la lectura de `/etc/shadow` y el listado del directorio personal de `practica`. La verificacion de la ruta con `pwd` tambien permitio corregir los errores de escritura y confirmar donde quedo guardado el archivo.

**Documento base:** *Practica en parejas — Administra el servidor de tu compañero por SSH*.
