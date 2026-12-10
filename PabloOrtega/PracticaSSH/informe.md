# Práctica en parejas: conexión y administración remota por SSH

**Estudiante:** Pablo Ortega  
**Compañero:** Andrés Gutiérrez  
**Institución:** Instituto Sudamericano  
**Asignatura:** Sistemas Operativos · **Semestre:** 4  
**Fecha:** 7 de diciembre de 2026

> **Estado del informe:** se comprobaron las conexiones y el trabajo compartido de ambas rondas, así como los cuatro retos. Se documentaron las evidencias de Pablo y de su servidor. Para completar la entrega, falta incorporar las capturas que Andrés tomó desde su equipo y como anfitrión.

## 1. Objetivo

Conectarse desde Windows al servidor Ubuntu de un compañero mediante SSH, trabajar con una cuenta limitada y comprobar los permisos. Después, intercambiar los roles para recibir al compañero en el servidor propio, revisar los registros y resolver los cuatro retos de la guía.

SSH permite ejecutar comandos en otro equipo a través de una conexión cifrada. En esta práctica se utiliza el puerto TCP 22. El usuario remoto conserva sus permisos de Linux: poder iniciar sesión no lo convierte en administrador. [Documentación de OpenSSH en Ubuntu](https://ubuntu.com/server/docs/how-to/security/openssh/).

## 2. Equipos y roles

| Equipo | Dirección utilizada | Función |
|---|---|---|
| Windows de Pablo | `192.168.20.170` | Cliente SSH de la ronda 1 y equipo de administración |
| `server-andres` | `192.168.20.54` | Anfitrión en la ronda 1; cuenta invitada `pablo` |
| `server-pablo` | `192.168.21.188` | Ubuntu Server de Pablo; cuenta invitada `andres` para la ronda 2 |
| Equipo cliente de Andrés | `192.168.20.109` | Origen de sus conexiones a `server-pablo`, comprobado en `auth.log` |

En `server-andres`, `hostname -I` también devolvió `192.168.21.193`, `172.17.0.1` y `172.18.0.1`. Son otras direcciones del mismo servidor; para esta conexión se utilizó `192.168.20.54`. Las direcciones IP pueden cambiar si el DHCP asigna otras.

La interfaz de `server-pablo` tiene una máscara `/23` (`255.255.254.0`): su red es `192.168.20.0/23`, que abarca tanto `192.168.20.x` como `192.168.21.x`. Por eso no es necesario que todas las direcciones tengan el mismo tercer número para pertenecer a la misma subred.

```mermaid
flowchart LR
    W[Windows de Pablo] -->|Ronda 1: SSH / TCP 22| A[server-andres · 192.168.20.54]
    C[Equipo de Andrés · 192.168.20.109] -->|Ronda 2: SSH / TCP 22| P[server-pablo · 192.168.21.188]
```

Las contraseñas se intercambiaron de forma privada. No se incluyen en este informe ni en las capturas públicas.

## 3. Preparación de VirtualBox

Se utilizó la máquina virtual (VM) existente, llamada **Ubuntu Server**, con **4096 MB de RAM** y **2 procesadores virtuales**. El sistema instalado se identificó como **Ubuntu 26.04.1 LTS**. El adaptador 1 ya estaba configurado en modo **adaptador puente**, asociado a la tarjeta Wi-Fi del equipo; no fue necesario cambiarlo.

Con el modo puente, la VM participa en la red local y obtiene una IP propia. Esto permite que Andrés llegue a ella desde otro equipo de la misma red. No se utilizó una red Host-Only para esta práctica.

Antes de modificar usuarios o permisos se creó la instantánea:

- **Nombre:** `AntesPracticaParejasSSH_20261207`.
- **Identificador:** `09fc1013-f173-43d9-86d6-1383d92ac605`.
- **Finalidad:** disponer de un estado anterior a los cambios de la práctica.

![Adaptador puente, recursos e instantánea de Ubuntu Server](evidencias/13-virtualbox-puente-e-instantanea.png)

*Evidencia: consultas reales a VirtualBox mediante VBoxManage. La instantánea anterior de otra práctica también se conserva.*

## 4. Ronda 1: Pablo como invitado en server-andres

### 4.1. Comprobar la conectividad

Desde PowerShell de Windows se ejecutó:

```powershell
ping 192.168.20.54
```

Se enviaron cuatro paquetes y se recibieron cuatro respuestas: **0 % de pérdida**. Esto confirmó la conectividad IP en ese momento. Un ping exitoso no comprueba por sí solo que el puerto SSH esté abierto; esa comprobación se hizo al iniciar sesión.

![Ping exitoso al servidor de Andrés](evidencias/01-ping-servidor-andres.png)

### 4.2. Iniciar sesión por SSH

El comando básico para conectarse es:

```powershell
ssh pablo@192.168.20.54
```

La sesión documentada se abrió con las opciones adicionales siguientes:

```powershell
ssh -tt -o ServerAliveInterval=30 -o ServerAliveCountMax=60 pablo@192.168.20.54
```

`-tt` solicita una terminal remota. Las opciones `ServerAliveInterval` y `ServerAliveCountMax` comprueban periódicamente que la conexión siga disponible. No conceden permisos adicionales.

Al tratarse del primer acceso, OpenSSH pidió confirmar la clave del servidor. Se aceptó con `yes`; la clave quedó registrada en `known_hosts`. Después se introdujo la contraseña, cuyos caracteres no se muestran.

![Confirmación de la identidad del servidor en el primer acceso](evidencias/02-primera-conexion-ssh.png)

El primer intento de conexión se interrumpió antes de completar la autenticación. Se volvió a abrir la conexión y se consiguió el acceso. Las comprobaciones siguientes corresponden a la sesión autenticada.

### 4.3. Identificar al usuario y al servidor

```bash
whoami
hostname
hostname -I
```

| Comando | Función | Resultado observado |
|---|---|---|
| `whoami` | Muestra el nombre del usuario efectivo | `pablo` |
| `hostname` | Muestra el nombre del servidor | `server-andres` |
| `hostname -I` | Lista las IP asignadas al equipo | `192.168.21.193 192.168.20.54 172.17.0.1 172.18.0.1` |

El indicador de la terminal (prompt) pasó a `pablo@server-andres`. Los comandos confirmaron que el trabajo se estaba realizando en el servidor del compañero.

![Conexión SSH e identificación del servidor remoto](evidencias/03-conexion-e-identificacion.png)

### 4.4. Crear la carpeta y el saludo

```bash
cd /srv/compartida
mkdir PabloOrtega
echo "Hola, soy Pablo Ortega y estuve en este servidor" > PabloOrtega/saludo.txt
ls -l
cat PabloOrtega/saludo.txt
```

- `cd` cambia el directorio de trabajo.
- `mkdir` crea la carpeta `PabloOrtega`.
- `echo` genera el texto del saludo y `>` lo escribe en `saludo.txt`. La redirección reemplaza el contenido si el archivo ya existe.
- `ls -l` muestra nombres, permisos, propietario, grupo, tamaño y fecha.
- `cat` muestra el contenido del archivo.

El saludo guardado fue:

```text
Hola, soy Pablo Ortega y estuve en este servidor
```

El listado confirmó que la carpeta y el archivo pertenecen al usuario `pablo` y al grupo `pareja`. La carpeta heredó el grupo del directorio compartido.

![Creación de la carpeta y del archivo saludo](evidencias/04-carpeta-y-saludo.png)

![Verificación posterior de identidad, archivo y contenido](evidencias/12-identificacion-y-saludo.png)

### 4.5. Verificar las restricciones del invitado

```bash
ls /home/labadmin
sudo apt update
cat /etc/shadow
```

| Prueba | Resultado real | Interpretación |
|---|---|---|
| Listar `/home/labadmin` | `Permission denied` | El invitado no puede listar la carpeta protegida del administrador |
| Ejecutar `sudo apt update` | `sudo: I'm sorry pablo. I'm afraid I can't do that` | La política de sudo no autoriza esa operación |
| Leer `/etc/shadow` | `Permission denied` | El invitado no puede leer los datos protegidos de autenticación |

El mensaje de denegación de `sudo` fue distinto del de las otras dos pruebas, pero también impidió ejecutar la actualización con privilegios. No se leyó el contenido de `shadow` ni se publicaron hashes.

![Las tres pruebas rechazadas en server-andres](evidencias/11-tres-denegaciones.png)

### 4.6. Evidencias que debe completar Andrés como anfitrión

Se mantuvo abierta la sesión para que Andrés pudiera registrar la conexión desde su servidor. Pablo confirmó que Andrés ya tomó la captura. Los comandos del anfitrión para completar la revisión son:

```bash
who
ls -l /srv/compartida
cat /srv/compartida/PabloOrtega/saludo.txt
last -n 5
sudo tail -n 20 /var/log/auth.log
```

**Pendiente:** recibir e incorporar la captura tomada por Andrés y el registro del inicio de sesión desde su servidor. La confirmación de que tomó una captura no sustituye la inclusión de la imagen en el informe. No tenemos acceso administrativo a su servidor y no se han simulado estas evidencias.

Al ejecutar `who` desde la sesión invitada no apareció ninguna fila. Esto se conserva como resultado real; no significa que la conexión SSH no existiera. El prompt, los comandos remotos y los registros del anfitrión permiten comprobarla. Según las herramientas y el sistema, puede ser necesario complementar `who` con `loginctl list-sessions` y los registros de SSH.

Una vez que Andrés confirmó que había tomado su captura, se cerró correctamente la sesión con:

```bash
exit
```

![Cierre de SSH y regreso a PowerShell de Windows](evidencias/20-cierre-sesion-servidor-andres.png)

## 5. Preparación de server-pablo para la ronda 2

### 5.1. Nombre y servicio SSH

```bash
sudo hostnamectl set-hostname server-pablo
systemctl status ssh --no-pager
hostname -I
```

El servidor OpenSSH ya estaba instalado. Se comprobó su funcionamiento y se dejó activo; no fue necesario reinstalarlo. Se abrió una sesión nueva para mostrar el nombre actualizado y aplicar la pertenencia al nuevo grupo.

Si no estuviera instalado, los comandos propuestos por la guía serían:

```bash
sudo apt update
sudo apt install -y openssh-server
```

Estos dos comandos de instalación se incluyen como referencia; no fueron necesarios en esta VM.

### 5.2. Cuenta del compañero y carpeta compartida

Se creó la cuenta `andres` con un directorio personal y Bash como intérprete de comandos. Después, se asignó su contraseña de forma privada y se configuró el grupo. La creación se automatizó mediante `useradd -m -s /bin/bash`; el equivalente interactivo propuesto por la guía es `sudo adduser andres`.

```bash
sudo useradd -m -s /bin/bash -c "Andres - practica SSH" andres
sudo passwd andres
sudo groupadd pareja
sudo usermod -aG pareja andres
sudo usermod -aG pareja pablo
sudo mkdir -p /srv/compartida
sudo chown root:pareja /srv/compartida
sudo chmod 2770 /srv/compartida
ls -ld /srv/compartida
id andres
```

El bloque muestra los pasos de configuración y la asignación interactiva de una contraseña. No debe repetirse completo si el usuario o el grupo ya existen. La contraseña utilizada no se incluye en el bloque.

La comprobación devolvió:

```text
drwxrws--- ... root pareja ... /srv/compartida
uid=1002(andres) gid=1003(andres) groups=1003(andres),1002(pareja)
```

`andres` pertenece a su grupo personal y a `pareja`; no pertenece a `sudo`.

**Significado de `2770`:** el primer `2` activa el bit setgid, que hace que los nuevos elementos hereden el grupo del directorio. El propietario y el grupo tienen permisos `rwx`; los demás usuarios no tienen acceso. En un directorio, `x` permite atravesarlo y acceder a sus elementos. El bit setgid conserva el grupo, pero no garantiza por sí solo que todo archivo nuevo tenga permiso de escritura para ese grupo; también interviene la `umask`.

![Servidor de Pablo: identidad, permisos, grupos y SSH activo](evidencias/07-servidor-pablo-configurado.png)

### 5.3. Datos entregados al compañero

```text
Servidor: server-pablo
IP: 192.168.21.188
Usuario: andres
Acceso: ssh andres@192.168.21.188
Contraseña: comunicada por privado
```

La carpeta personal del administrador en esta VM es `/home/pablo`. Por ello, en la segunda ronda la prueba de seguridad debe usar `ls /home/pablo`, adaptando el nombre genérico de la guía.

## 6. Ronda 2: Pablo como anfitrión y Andrés como invitado

### 6.1. Acceso y trabajo del compañero comprobados

Los registros de `server-pablo` confirmaron accesos de `andres` desde **`192.168.20.109`**, una dirección distinta de la del equipo Windows de Pablo. Entre ellos se registró una autenticación aceptada a las **15:30:07 UTC**, equivalente a las **10:30:07 en Ecuador continental**. Las horas de las capturas y de los registros deben interpretarse según su zona horaria; el servidor utiliza UTC.

Andrés creó el siguiente archivo:

```text
/srv/compartida/AndresGutierrez/saludo.txt
```

Pablo comprobó desde la consola de su VM:

```bash
hostname
ls -l /srv/compartida
ls -l /srv/compartida/AndresGutierrez
cat /srv/compartida/AndresGutierrez/saludo.txt
sudo tail -n 20 /var/log/auth.log
```

El archivo pertenece a `andres`, tiene grupo `pareja` y contiene:

```text
Hola, soy Andres y estuve en este servidor
```

![Revisión como anfitrión: carpeta, saludo y registro real de acceso de Andrés](evidencias/21-anfitrion-revisa-saludo-y-authlog.png)

*La captura incluye `Accepted password for andres from 192.168.20.109`. Los registros conservan el nombre anterior `ubuntu-server` en su etiqueta; el comando `hostname` y el indicador de la terminal confirman el nombre actual, `server-pablo`.*

### 6.2. Captura mientras el compañero estaba conectado

Se detectó otra conexión de Andrés desde su equipo y, mientras seguía activa, se ejecutaron los siguientes comandos:

```bash
who
getent passwd 1002
loginctl list-sessions
```

`getent passwd 1002` relaciona el UID `1002` con `andres`. Este comando consulta `/etc/passwd` a través del sistema de nombres; no muestra la contraseña ni su hash. `loginctl list-sessions` mostró la sesión de usuario de Andrés y su sesión de gestión, además de las sesiones de Pablo.

![Andrés conectado: consulta who, identificación del UID y sesiones activas](evidencias/22-andres-conectado-who-y-sesiones.png)

**Diferencia respecto de la guía:** `who` solo mostró las sesiones locales con UID `1000`; no enumeró la conexión remota de Andrés. En el listado de `loginctl`, su sesión no tenía TTY (`-`). Por eso se conservaron ambas salidas y se complementó la evidencia con el registro SSH y la dirección de origen. No se añadió una fila ficticia a `who`.

El comando `last` no estaba instalado. Al ejecutar `last -n 5`, la consola indicó que el paquete `wtmpdb` podía proporcionarlo. Se conservó ese diagnóstico y se consultó `auth.log`, que ya contenía el registro del inicio de sesión. [Paquete wtmpdb en Ubuntu](https://packages.ubuntu.com/wtmpdb).

![Red de server-pablo y comprobación inicial de herramientas de sesiones](evidencias/09-red-y-registro-de-sesiones.png)

![Diagnóstico: el comando last no está instalado en esta VM](evidencias/23-diagnostico-last-no-disponible.png)

### 6.3. Capturas del cliente de Andrés todavía por incorporar

Para cumplir todos los requisitos mínimos **de cada ronda**, faltan en este informe las capturas de Andrés que muestren:

1. El ping a `192.168.21.188` desde su equipo.
2. La conexión SSH y los comandos `whoami`, `hostname` y `hostname -I`.
3. La creación y lectura de `AndresGutierrez/saludo.txt` desde su sesión.
4. Los resultados de `ls /home/pablo`, `sudo apt update` y `cat /etc/shadow` con su cuenta limitada.

El saludo y los accesos se comprobaron desde el servidor anfitrión. Todavía no se dispone de las salidas de las tres pruebas de seguridad de la ronda 2, por lo que sus resultados quedan pendientes de documentar. Andrés debe compartir sus evidencias para incorporarlas al informe.

## 7. Retos de seguridad

Las verificaciones técnicas locales se realizaron desde Windows mediante conexiones SSH automatizadas con la cuenta `andres` de `server-pablo`. Estas verificaciones complementan la práctica y se documentan por separado de la participación de Andrés en la ronda 2. Se ejecutaron los cuatro retos y se restauraron los cambios temporales. Las capturas muestran los comandos remotos y los resultados de las conexiones, con sus códigos de salida. Se utilizó Paramiko para automatizar las conexiones SSH.

### 7.1. Retirar al invitado del grupo

```bash
sudo gpasswd -d andres pareja
# El invitado debe abrir una sesión nueva:
id
cd /srv/compartida
# Restaurar la pertenencia:
sudo usermod -aG pareja andres
```

Una sesión que ya estaba abierta puede conservar sus grupos. Por eso la prueba se hizo en una conexión nueva después de retirar la pertenencia. **Resultado:** `id` ya no incluyó `pareja`, y `cd /srv/compartida` devolvió `Permission denied` con código de salida `1`. Se restauró el grupo con `usermod -aG`.

![Reto 1: acceso denegado al retirar el grupo y restauración](evidencias/14-reto-quitar-grupo.png)

### 7.2. Bloquear y desbloquear la contraseña

```bash
sudo usermod -L andres
# Intentar un nuevo acceso SSH con contraseña.
sudo usermod -U andres
```

`-L` bloquea la contraseña. No equivale a cerrar todas las sesiones existentes y no garantiza el bloqueo de otros métodos, como una clave pública autorizada. En esta prueba se utilizó autenticación por contraseña. [Administración de usuarios en Ubuntu](https://ubuntu.com/server/docs/how-to/security/user-management/).

**Resultado:** la primera comprobación agotó el límite de espera del cliente. Para evitar confundir una demora con un rechazo, se verificó de nuevo con un límite de autenticación de veinte segundos. `passwd -S andres` mostró `L` durante el bloqueo y la nueva autenticación devolvió `Authentication failed`. Después del desbloqueo, el estado volvió a `P`.

![Reto 2: contraseña bloqueada, rechazo real y desbloqueo](evidencias/19-bloqueo-verificado-y-restaurado.png)

### 7.3. Cambiar la contraseña

```bash
sudo passwd andres
```

**Resultado:** después de cambiarla mediante `passwd andres`, la contraseña anterior produjo `Authentication failed`. La contraseña temporal nueva permitió entrar y ejecutar `id` con código de salida `0`. Se restauró después la contraseña acordada. Ninguno de los valores se muestra.

![Reto 3: rechazo de la contraseña anterior, acceso con la nueva y restauración](evidencias/16-reto-cambiar-contrasena.png)

### 7.4. Detener y restaurar SSH

```bash
sudo systemctl stop ssh
# Probar una conexión nueva.
sudo systemctl start ssh
```

Esta VM también tiene `ssh.socket` activo. El socket puede iniciar otra vez el servicio cuando llega una conexión. Para comprobar una interrupción completa puede ser necesario detener temporalmente ambos:

```bash
sudo systemctl stop ssh.socket ssh.service
# Probar una conexión nueva; mantener disponible la consola de VirtualBox.
sudo systemctl start ssh.socket ssh.service
```

La activación por socket es un comportamiento documentado de OpenSSH en Ubuntu. No se debe interpretar que un servicio permanece detenido solo porque el comando `stop` terminó correctamente. [Explicación de Ubuntu sobre ssh.socket](https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189).

**Resultado real:** detener solo `ssh.service` emitió una advertencia sobre `ssh.socket`; una conexión nueva todavía consiguió autenticarse. Al detener ambos, el cliente no pudo conectar al puerto 22 (`NoValidConnectionsError`). Antes del corte se programó una recuperación automática de doce segundos con `systemd-run`, conservando además la consola de VirtualBox. Después se verificó de nuevo el acceso y se dejaron activos el socket y el servicio.

![Reto 4: activación por socket e interrupción completa del acceso](evidencias/17-reto-detener-ssh.png)

![Restauración: cuenta habilitada, grupo compartido y SSH disponible](evidencias/18-restauracion-final-retos.png)

Los resultados estructurados de los retos también están en [resultados_retos.json](resultados_retos.json).

## 8. Comandos principales y finalidad

| Comando | Para qué se utilizó |
|---|---|
| `ping IP` | Comprobar conectividad IP |
| `ssh usuario@IP` | Abrir una sesión remota cifrada |
| `whoami`, `hostname`, `hostname -I` | Identificar cuenta, servidor y direcciones |
| `hostnamectl set-hostname` | Cambiar el nombre del servidor |
| `useradd -m -s /bin/bash` / `adduser` | Crear una cuenta de usuario |
| `passwd` | Asignar o cambiar una contraseña |
| `groupadd` | Crear un grupo |
| `usermod -aG` | Añadir un grupo suplementario sin reemplazar los anteriores |
| `chown root:pareja` | Asignar propietario y grupo al directorio |
| `chmod 2770` | Configurar setgid y acceso exclusivo de propietario y grupo |
| `id` | Ver el usuario y sus grupos |
| `who`, `loginctl list-sessions` | Consultar sesiones disponibles en el sistema |
| `last -n 5` | Consultar los últimos accesos cuando la herramienta y el historial están disponibles |
| `tail -n 20 /var/log/auth.log` | Revisar los últimos veinte registros de autenticación |
| `systemctl status/start/stop` | Consultar, iniciar y detener servicios |
| `exit` | Cerrar la sesión remota |

## 9. Control de entrega

| Requisito de la guía | Estado |
|---|---|
| Adaptador puente e instantánea de la VM de Pablo | Completado |
| Ping desde Windows al servidor de Andrés | Completado y capturado |
| SSH de Pablo al servidor de Andrés | Completado y capturado |
| Identificación, carpeta y saludo de Pablo | Completado y capturado |
| Tres denegaciones de permisos en server-andres | Completado y capturado |
| Sesiones y `auth.log` desde el servidor de Andrés | Pendiente de recibir sus capturas |
| Servidor de Pablo preparado y cuenta `andres` creada | Completado y capturado |
| Ronda 2: conexión, carpeta y saludo de Andrés | Comprobados desde el anfitrión y con registro de su IP |
| Ronda 2: sesión activa y `auth.log` desde el servidor de Pablo | Capturados; se documenta la alternativa a `who` |
| Ronda 2: ping, identificación y pruebas desde el cliente de Andrés | Pendiente de incorporar sus capturas |
| Cuatro retos y restauración | Completados mediante pruebas técnicas locales, con capturas |
| Informe individual Markdown con imágenes relativas | Preparado; requiere completar evidencias pendientes |
| Pull Request al repositorio del profesor | [Pull Request #17](https://github.com/JAPEREZ1/Sistemas_Operativos_Mat/pull/17) abierto; pendiente de revisión y aceptación del profesor |

## 10. Aprendizajes

Se comprobó que la conectividad de red, la autenticación y los permisos son controles distintos. Un usuario puede conectarse y escribir en una carpeta autorizada sin poder leer la carpeta del administrador, ejecutar sudo o consultar `/etc/shadow`.

La carpeta compartida utiliza un grupo y setgid para organizar el trabajo de la pareja. También se identificaron diferencias entre la guía y las herramientas instaladas: la activación de SSH por socket y la disponibilidad de los registros de sesiones deben comprobarse en el sistema real.

Las dos conexiones y los saludos fueron comprobados. Para completar la entrega documental todavía deben incorporarse las capturas de Andrés como anfitrión y como cliente de la ronda 2. El informe conserva ese límite para distinguir las observaciones del servidor de las evidencias que aún no se han recibido.

## 11. Fuentes

1. **Guía entregada por el docente:** `Practica_parejas_SSH.docx`, archivo facilitado por el estudiante.
2. [Ubuntu: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh/).
3. [Ubuntu: User management](https://ubuntu.com/server/docs/how-to/security/user-management/).
4. [Ubuntu: SSHd now uses socket-based activation](https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189).
5. [Ubuntu: manual de passwd](https://manpages.ubuntu.com/manpages/resolute/man1/passwd.1.html).
6. [Ubuntu: disponibilidad del paquete wtmpdb](https://packages.ubuntu.com/wtmpdb).

Las capturas de la carpeta `evidencias` son imágenes de comandos y resultados reales. Los archivos de credenciales y automatización privada quedan excluidos de la publicación.
