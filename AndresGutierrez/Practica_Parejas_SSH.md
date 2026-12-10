# Práctica en Parejas: Administración de Servidor Ubuntu por SSH

- **Estudiante:** Andrés Gutiérrez
- **Compañero de práctica:** Pablo Ortega
- **Asignatura:** Sistemas Operativos
- **Docente:** Ing. Joaquín Pérez
- **Fecha:** 07/12/2026

---

## 1. Preparación del entorno

Antes de iniciar la práctica se verificó que ambas máquinas virtuales con Ubuntu Server estuvieran configuradas en modo **Adaptador puente** dentro de la misma red local del instituto. En mi máquina virtual (`Ubuntu Server 26.04`) se realizaron los pasos previos:

1. Se tomó la instantánea **`Antes_Parejas`** en VirtualBox para poder restaurar el sistema ante cualquier fallo.
2. Se asignó el nombre de host del servidor con:
   ```bash
   sudo hostnamectl set-hostname server-andres
   ```
3. Se verificó la dirección IP en la red puente con `hostname -I` (`192.168.20.54`) y se confirmó que el servicio OpenSSH estaba activo (`systemctl status ssh` en estado `active`).

---

## 2. Ronda 1: Andrés como Anfitrión (`server-andres`)

En la primera ronda actué como **Anfitrión** (`192.168.20.54`) y Pablo Ortega como **Invitado** (desde `192.168.20.170`).

### Configuración del usuario, grupo y carpeta compartida

```bash
sudo useradd -m -s /bin/bash pablo
sudo passwd pablo
sudo groupadd pareja
sudo usermod -aG pareja pablo
sudo usermod -aG pareja labadmin
sudo mkdir -p /srv/compartida
sudo chown root:pareja /srv/compartida
sudo chmod 2770 /srv/compartida
ls -ld /srv/compartida
```

Resultado de permisos en `/srv/compartida`:

```text
drwxrws--- 3 root pareja 4096 Dec  7 15:23 /srv/compartida
```

El bit `s` (setgid, `2` en `2770`) asegura que cualquier carpeta o archivo nuevo creado dentro de `/srv/compartida` herede automáticamente el grupo `pareja`, mientras que los permisos `770` bloquean por completo el acceso a usuarios que no pertenezcan al grupo.

### Verificación de la sesión activa y archivos creados por el Invitado

Cuando Pablo se conectó por SSH (`ssh pablo@192.168.20.54`), creó su carpeta `PabloOrtega` y el archivo `saludo.txt`.

> **Nota técnica sobre Ubuntu 26.04:** En esta versión de Ubuntu se retiró el registro clásico `utmp`/`wtmp`, por lo que `who` y `last` no listan sesiones SSH. Para comprobar las sesiones activas en tiempo real se utilizó `w` y `loginctl list-sessions`:

```text
$ w
 15:25:48 up 29 min,  2 users,  load average: 0.51, 0.35, 0.29
USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU  WHAT
labadmin          192.168.20.109   15:25           0.00s  0.05s sshd-session: labadmin [priv]
pablo    pts/0    192.168.20.170   15:22   23.00s  0.21s  0.21s -bash

$ loginctl list-sessions --no-pager
SESSION  UID USER     SEAT LEADER CLASS   TTY IDLE SINCE
     10 1002 pablo    -    5870   user    -   no   -
     11 1002 pablo    -    5876   manager -   no   -
```

![Verificación en servidor Anfitrión: w, permisos y saludo de Pablo](Imagenes/r1_anfitrion_who_compartida.png)

### Auditoría en `/var/log/auth.log`

En el registro de autenticación quedó constancia de los inicios de sesión aceptados del usuario `pablo` desde la IP `192.168.20.170`:

![Registro auth.log mostrando el acceso SSH de Pablo](Imagenes/r1_anfitrion_authlog.png)

---

## 3. Ronda 2: Andrés como Invitado (`server-pablo`)

En la segunda ronda intercambiamos roles. Pablo preparó su servidor **`server-pablo`** con IP **`192.168.21.188`** y me asignó la cuenta **`andres`** dentro del grupo `pareja`.

### Comprobación de red (`ping`), conexión SSH y trabajo en `/srv/compartida`

Desde PowerShell en Windows verifiqué la conectividad con `ping -n 4 192.168.21.188` (4 paquetes recibidos, 0% pérdida), inicié sesión con `ssh andres@192.168.21.188`, verifiqué mi identidad y host (`whoami`, `hostname`, `hostname -I`), y creé mi carpeta con el archivo de saludo:

```bash
cd /srv/compartida
mkdir AndresGutierrez
echo "Hola, soy Andres y estuve en este servidor" > AndresGutierrez/saludo.txt
ls -l
cat AndresGutierrez/saludo.txt
```

![Ping exitoso, conexión SSH a server-pablo y creación de AndresGutierrez/saludo.txt](Imagenes/r2_ping_y_ssh.png)

### Pruebas de seguridad como Invitado

Dentro de `server-pablo` ejecuté los tres comandos restringidos para comprobar el principio de mínimo privilegio:

| Comando ejecutado | Mensaje obtenido | Por qué falla |
| --- | --- | --- |
| `ls /home/pablo` | `ls: no se puede abrir el directorio '/home/pablo': Permiso denegado` | El directorio personal de `pablo` tiene permisos privados (`700` o `750`), por lo que otro usuario sin privilegios no puede listarlo. |
| `sudo apt update` | `sudo: I'm sorry andres. I'm afraid I can't do that` | El usuario `andres` no pertenece al grupo `sudo` ni tiene reglas en `/etc/sudoers`, por lo que no puede ejecutar tareas administrativas. |
| `cat /etc/shadow` | `cat: /etc/shadow: Permission denied` | `/etc/shadow` guarda los hashes de las contraseñas del sistema y solo es legible por `root` y el grupo `shadow`. |

![Pruebas de seguridad fallidas como usuario limitado andres](Imagenes/r2_pruebas_seguridad.png)

---

## 4. Resolución de los Retos

Con la instantánea tomada, se probaron los cuatro escenarios de control de acceso y servicio sobre `server-andres` (`192.168.20.54`), restaurando cada configuración al terminar la prueba:

1. **Quitar al Invitado del grupo (`sudo gpasswd -d pablo pareja`):**
   - **Resultado:** Al abrir una nueva sesión SSH con `pablo` y ejecutar `cd /srv/compartida`, el sistema devolvió `bash: line 1: cd: /srv/compartida: Permission denied` (código de salida `1`).
   - **Explicación:** La carpeta `/srv/compartida` tiene permisos `2770` (`drwxrws---`), lo que otorga `0` permisos a "otros". Al sacar a `pablo` del grupo `pareja`, pierde el bit de ejecución (`x`) necesario para entrar al directorio. Se restauró con `sudo usermod -aG pareja pablo`.

2. **Bloquear la cuenta (`sudo usermod -L pablo`):**
   - **Resultado:** Al intentar conectar por SSH (`ssh pablo@192.168.20.54`), la autenticación fue rechazada (`Authentication failed` / `Permission denied`).
   - **Explicación:** `usermod -L` coloca un prefijo `!` delante del hash de la contraseña en `/etc/shadow`, invalidando cualquier inicio de sesión con contraseña hasta que se desbloquea con `sudo usermod -U pablo`.

3. **Cambiar la contraseña (`sudo passwd pablo`):**
   - **Resultado:** Al intentar ingresar con la contraseña anterior (`Invitado2026!`), el servidor SSH rechazó el acceso (`Authentication failed`).
   - **Explicación:** El hash en `/etc/shadow` se reemplaza de inmediato, por lo que las credenciales previas dejan de ser válidas. Luego se restauró la contraseña de laboratorio.

4. **Detener el servicio SSH (`sudo systemctl stop ssh.socket ssh.service`):**
   - **Resultado:** El cliente SSH recibió el error `Connection refused` al intentar conectar al puerto 22.
   - **Explicación:** En Ubuntu moderno OpenSSH funciona con activación por socket (`ssh.socket`). Al detener tanto el socket como el servicio, ningún proceso queda escuchando en el puerto TCP 22 y el kernel rechaza la conexión de inmediato. Se reactivó con `sudo systemctl start ssh.socket ssh.service`.

![Evidencia de los 4 retos ejecutados y restaurados](Imagenes/retos_evidencia.png)

---

## 5. Conclusiones

La práctica permitió experimentar la administración remota real entre dos servidores Linux en red local mediante SSH. Separar los roles de administrador e invitado demuestra cómo los usuarios, grupos (`pareja`) y permisos con setgid (`2770`) permiten colaborar en una carpeta específica (`/srv/compartida`) sin exponer directorios personales, archivos críticos como `/etc/shadow` ni privilegios de `sudo`. Además, revisar `w`, `loginctl` y `/var/log/auth.log` brinda trazabilidad completa sobre quién se conecta al servidor y cuándo, mientras que los retos confirman cómo revocar accesos, bloquear cuentas o detener el servicio SSH de forma inmediata ante un incidente.