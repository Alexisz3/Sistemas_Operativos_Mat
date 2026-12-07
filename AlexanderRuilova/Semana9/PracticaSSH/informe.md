# 1. Título

Práctica en parejas: administrar el servidor del compañero por SSH

Estudiante: Wilmer Alexander Ruilova Merchan
Compañero: Luis
Materia: Sistemas Operativos
Fecha: 7 de diciembre de 2026

## 2. Tiempo de duración

Preparación de las máquinas, dos rondas y retos: aproximadamente 1 hora y 30 minutos.

## 3. Fundamentos

SSH es un protocolo que permite administrar un equipo remoto desde una terminal. La comunicación va cifrada, y el usuario debe identificarse con una contraseña o con una llave. La primera vez que se conecta, el cliente muestra la huella del servidor para confirmar que se trata del equipo correcto.

En Linux cada persona usa su propia cuenta. Los grupos permiten dar el mismo permiso a varios usuarios sin abrir el acceso a todos. En esta práctica el grupo `pareja` es dueño de la carpeta `/srv/compartida`. El modo `2770` da lectura, escritura y acceso al dueño y al grupo, no da nada a los demás, y el número 2 hace que los archivos nuevos hereden el grupo de la carpeta.

El principio de mínimo privilegio consiste en dar solo los permisos necesarios. Por eso el invitado puede trabajar en la carpeta compartida, pero no puede leer la carpeta personal del anfitrión, ni el archivo de contraseñas, ni ejecutar tareas de administración.

Los registros del servidor permiten saber quién entró y desde dónde. El archivo `/var/log/auth.log` guarda los intentos de acceso y el uso de `sudo`, y los comandos `w` y `last` muestran las sesiones activas y anteriores.

## 4. Conocimientos previos

- Usar la terminal de Linux y PowerShell.
- Reconocer una dirección IP y el comando ping.
- Entender la diferencia entre usuario, grupo y permisos.
- Crear y manejar máquinas virtuales en VirtualBox.

## 5. Objetivos a alcanzar

- Conectarse a un servidor remoto con SSH desde PowerShell.
- Crear usuarios y grupos y dar permisos a una carpeta compartida.
- Comprobar quién está conectado y revisar los registros.
- Documentar el proceso con capturas.

## 6. Equipo necesario

Computadora con Windows, VirtualBox 7.2.20, PowerShell con OpenSSH 9.5 y dos máquinas virtuales con Ubuntu Server 26.04.1 LTS en adaptador puente. Las dos máquinas virtuales se ejecutaron en una misma computadora, por eso las conexiones aparecen con la misma IP de origen (192.168.137.208).

| Máquina | Anfitrión | Invitado | IP |
|---|---|---|---|
| server-luis | luis | alexander | 192.168.137.220 |
| server-alexander | alexander | luis | 192.168.137.234 |

## 7. Material de apoyo

Guía "Práctica en parejas: administra el servidor de tu compañero por SSH" y páginas de manual de Ubuntu.

## 8. Procedimiento

Antes de empezar se puso nombre a cada servidor con `sudo hostnamectl set-hostname`, se tomó una instantánea de cada máquina, se anotaron las IP con `hostname -I` y se comprobó que el servicio SSH estuviera activo.

### Ronda 1: Luis anfitrión, Alexander invitado (mi rol: invitado)

#### Paso 1. El anfitrión prepara su servidor

Mi compañero Luis creó la cuenta `alexander`, el grupo `pareja` y la carpeta compartida en `server-luis`:

```bash
sudo adduser alexander
sudo groupadd pareja
sudo usermod -aG pareja alexander
sudo usermod -aG pareja luis
sudo mkdir /srv/compartida
sudo chown root:pareja /srv/compartida
sudo chmod 2770 /srv/compartida
ls -ld /srv/compartida
```

<img src="capturas/r1-0-servidor.png" width="800" alt="server-luis con su IP y SSH activo">

Figura 1. Nombre, IP y servicio SSH activo en server-luis.

<img src="capturas/r1-0-grupo-carpeta.png" width="800" alt="Grupo y carpeta compartida en server-luis">

Figura 2. La carpeta queda con permisos drwxrws--- y grupo pareja, y la cuenta alexander pertenece al grupo.

Después se cerró la sesión del anfitrión y se volvió a entrar, porque los grupos nuevos solo se aplican en sesiones nuevas.

#### Paso 2. El invitado se conecta desde PowerShell

```powershell
ping 192.168.137.220
ssh alexander@192.168.137.220
```

<img src="capturas/r1-1-ping.png" width="800" alt="Ping a server-luis">

Figura 3. Ping exitoso al servidor de Luis, sin paquetes perdidos.

<img src="capturas/r1-2-conexion-saludo.png" width="800" alt="Conexión SSH a server-luis">

Figura 4. Lectura del saludo, cierre de la sesión y nueva conexión: el prompt cambia a alexander@server-luis.

#### Paso 3. El trabajo del invitado

```bash
whoami; hostname; hostname -I
cd /srv/compartida
mkdir AlexanderRuilova
echo "Hola, soy Alexander y estuve en este servidor" > AlexanderRuilova/saludo.txt
ls -l
cat AlexanderRuilova/saludo.txt
```

<img src="capturas/r1-3-identidad-carpeta.png" width="800" alt="Identidad y carpeta creada">

Figura 5. whoami, hostname y hostname -I dentro del servidor remoto, y la carpeta AlexanderRuilova con ls -l. La salida del cat se ve al inicio de la Figura anterior.

#### Paso 4. Pruebas de seguridad

<img src="capturas/r1-4-seguridad.png" width="800" alt="Tres comandos rechazados">

Figura 6. Los tres comandos que no puede ejecutar el invitado.

#### Paso 5. El anfitrión revisa lo que pasó

Luis revisó su servidor desde una segunda ventana, con la cuenta `luis`, mientras el invitado seguía conectado.

<img src="capturas/r1-5-who.png" width="800" alt="who y w en server-luis">

Figura 7. who no devuelve nada en Ubuntu 26.04; w muestra a alexander conectado desde 192.168.137.208.

<img src="capturas/r1-6-revision.png" width="800" alt="Carpeta, saludo y last">

Figura 8. El anfitrión ve la carpeta, lee el saludo y consulta las sesiones del invitado con last.

<img src="capturas/r1-7-authlog.png" width="800" alt="auth.log de server-luis">

Figura 9. El registro auth.log muestra "Accepted password for alexander" y la apertura de la sesión.

### Ronda 2: Alexander anfitrión, Luis invitado (mi rol: anfitrión)

Se repitieron los mismos pasos en `server-alexander` (IP `192.168.137.234`), con la cuenta de invitado `luis`.

<img src="capturas/r2-0-grupo-carpeta.png" width="800" alt="Grupo y carpeta compartida en server-alexander">

Figura 10. Grupo pareja y carpeta compartida en server-alexander.

<img src="capturas/r2-1-ping.png" width="800" alt="Ping a server-alexander">

Figura 11. Ping exitoso al servidor de Alexander.

<img src="capturas/r2-2-conexion.png" width="800" alt="Primera conexión SSH a server-alexander">

Figura 12. Primera conexión: se acepta la huella del servidor con yes y el prompt cambia a luis@server-alexander.

<img src="capturas/r2-3-identidad-carpeta.png" width="800" alt="Identidad, carpeta y saludo de Luis">

Figura 13. whoami, hostname, hostname -I, la carpeta Luis y el saludo con cat.

<img src="capturas/r2-4-seguridad.png" width="800" alt="Tres comandos rechazados">

Figura 14. Pruebas de seguridad en el servidor de Alexander.

<img src="capturas/r2-5-who.png" width="800" alt="who y w en server-alexander">

Figura 15. w muestra a luis conectado mientras el anfitrión revisa.

<img src="capturas/r2-6-revision.png" width="800" alt="Carpeta, saludo y last">

Figura 16. El anfitrión comprueba el trabajo del invitado.

<img src="capturas/r2-7-authlog.png" width="800" alt="auth.log de server-alexander">

Figura 17. Inicio de sesión de luis registrado en auth.log.

### Retos

Los retos se hicieron en `server-alexander`: Alexander como anfitrión y Luis como invitado. Los comandos se lanzaron desde un script que muestra cada orden antes de ejecutarla.

#### Reto 1. Quitar al invitado del grupo

`sudo gpasswd -d luis pareja`

<img src="capturas/reto1-sin-grupo.png" width="800" alt="Invitado fuera del grupo">

Figura 18. Sin el grupo pareja, cd /srv/compartida responde Permission denied. Al final se devuelve al grupo.

**Qué ocurrió y por qué:** el invitado ya no pudo entrar a la carpeta. Los permisos `2770` solo permiten el paso al dueño (root) y al grupo `pareja`. El cambio se nota en una sesión nueva, porque los grupos se leen al iniciar sesión.

#### Reto 2. Bloquear la cuenta

`sudo usermod -L luis`

<img src="capturas/reto2-bloqueada.png" width="800" alt="Cuenta bloqueada">

Figura 19. La cuenta queda con estado L y el acceso responde Permission denied. Luego se desbloquea con usermod -U.

**Qué ocurrió y por qué:** aunque la contraseña era correcta, el servidor la rechazó. El bloqueo inutiliza la contraseña guardada. Este bloqueo no impide entrar con una llave SSH.

#### Reto 3. Cambiar la contraseña

`echo "luis:<nueva>" | sudo chpasswd` (equivale a `sudo passwd luis`; se usó una contraseña nueva aleatoria)

<img src="capturas/reto3-contrasena.png" width="800" alt="Contraseña anterior rechazada">

Figura 20. Después del cambio, la contraseña anterior ya no sirve.

**Qué ocurrió y por qué:** el sistema reemplazó el valor guardado de la contraseña, así que la anterior dejó de ser válida.

#### Reto 4. Detener el servicio SSH

`sudo systemctl stop ssh`

<img src="capturas/reto4a-solo-servicio.png" width="800" alt="ssh.socket sigue activo">

Figura 21. Al detener solo el servicio, ssh.socket sigue activo y el servidor todavía responde.

<img src="capturas/reto4b-refused.png" width="800" alt="Conexión rechazada">

Figura 22. Al detener también ssh.socket, la conexión responde Connection refused.

**Qué ocurrió y por qué:** en Ubuntu 26.04 `ssh.socket` escucha el puerto 22 y vuelve a levantar el servicio cuando llega una conexión. Solo al detener los dos apareció el error. Se reactivó con `sudo systemctl start ssh.socket ssh.service`.

## 9. Resultados

| Comprobación | Resultado |
|---|---|
| Conexión SSH en las dos rondas | Correcta |
| Usuario, grupo y carpeta compartida | Configurados con permisos drwxrws--- |
| Carpeta y saludo del invitado | Creados y leídos por el anfitrión |
| `ls /home/<anfitrión>` | Permiso denegado: la carpeta personal es solo del dueño |
| `cat /etc/shadow` | Permission denied: solo root y el grupo shadow pueden leerlo |
| `sudo apt update` | Rechazado: el invitado no está en el grupo sudo |
| Retos 1 a 4 | Resueltos y explicados |

Problemas encontrados:

- El comando `last` no venía instalado; se añadió con los paquetes `wtmpdb` y `libpam-wtmpdb`.
- `who` no mostró sesiones en Ubuntu 26.04; se usó `w`.
- Al pegar varios comandos en la consola aparecían los caracteres `^[[200~`; se corrigió con `set enable-bracketed-paste off` en el archivo `.inputrc`.

**Conclusión:** con una cuenta propia y un grupo se puede compartir una carpeta sin entregar el control del servidor. Las pruebas que fallaron muestran que los permisos funcionan, y los registros permiten saber quién entró, cuándo y desde qué equipo.

## 10. Bibliografía

- Canonical Ltd. (s. f.). *OpenSSH server*. https://documentation.ubuntu.com/server/how-to/security/openssh-server/
- Canonical Ltd. (s. f.). *User management*. https://documentation.ubuntu.com/server/how-to/security/user-management/
- OpenBSD. (s. f.). *ssh(1) manual page*. https://man.openbsd.org/ssh
- Linux man-pages. (s. f.). *chmod(1)*. https://man7.org/linux/man-pages/man1/chmod.1.html
