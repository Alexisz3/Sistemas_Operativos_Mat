# Informe: Conexión SSH y comandos básicos en Ubuntu Server

**Estudiante:** Pablo Medardo Mora Piña
**Asignatura:** Sistemas Operativos
**Fecha:** 03/12/2026

---

## 1. Objetivo

Conectarse a la máquina virtual con Ubuntu Server y usar comandos básicos para conocer el usuario, la IP, la versión del sistema, la memoria y el espacio en disco.

## 2. Flujo de trabajo en GitHub

1. **Fork** del repositorio `Sistemas_Operativos` (rama `main`).
2. **Crear una rama** con el nombre del estudiante: `PabloMora`.
3. Crear la carpeta personal con `Imagenes/` y la carpeta de la semana con su `README.md`.
4. Enviar el trabajo con un **Pull Request**.

## 3. Conexión por SSH

Si el servidor SSH no se instaló al inicio, se instala en la VM:

```bash
sudo apt install openssh-server
```

Luego, desde PowerShell en Windows, se conecta a la VM:

```powershell
ssh usuario@IP
```

La IP de la VM se obtiene con `hostname -I`.

## 4. Comandos ejecutados

| Comando | Para qué sirve |
|---|---|
| `whoami` | Muestra el usuario con el que se inició sesión ("¿quién soy?"). |
| `hostname -I` | Muestra la dirección IP de la VM. |
| `lsb_release -a` | Muestra la versión de Ubuntu. |
| `free -h` | Muestra la memoria RAM total, usada y libre. |
| `df -h` | Muestra el espacio en disco usado y disponible. |

### Captura 1: `whoami`, `hostname` y `hostname -I`

![Captura 1](../Imagenes/cap1_whoami_hostname.png)

El usuario es `pablomora` (Pablo Mora), el nombre del equipo es `vm` y la IP es `192.0.2.2`.

### Captura 2: `lsb_release -a`

![Captura 2](../Imagenes/cap2_lsb_release.png)

El sistema es **Ubuntu 24.04.5 LTS (Noble)**.

### Captura 3: `free -h` y `df -h`

![Captura 3](../Imagenes/cap3_free_df.png)

Hay **15 GiB de RAM**, de los cuales se usan menos de 500 MiB. El disco principal tiene **252 GB**, con **8,8 GB usados (13 %)**.

## 5. Conclusión

Con SSH se puede administrar el servidor desde PowerShell sin trabajar en la ventana de la VM. Los comandos `whoami`, `hostname -I`, `lsb_release -a`, `free -h` y `df -h` dan en segundos el usuario, la IP, la versión del sistema y el estado de la memoria y del disco. Antes de hacer cambios conviene sacar una **instantánea** de la VM para poder volver atrás si algo falla.
