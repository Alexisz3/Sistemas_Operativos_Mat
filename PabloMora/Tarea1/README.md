# Tarea 1: Biblioteca en un servidor Ubuntu

**Estudiante:** Pablo Medardo Mora Piña
**Asignatura:** Sistemas Operativos

## Qué hace el sistema

**Biblioteca** es un sistema web para registrar los libros de una biblioteca y a sus autores. Cualquier persona puede ver el catálogo, buscar por título, autor o género, y saber si un libro está disponible o prestado. Solo el administrador, después de iniciar sesión, puede crear, editar y eliminar libros y autores. Los datos se guardan en una base SQLite en el servidor (`/var/lib/biblioteca/data.db`), así que no se pierden al reiniciar.

## Cumplimiento de requisitos

| # | Requisito | Dónde |
|---|---|---|
| 1 | Python + Flask + SQLite | `biblioteca/app.py` |
| 2 | Datos guardados en SQLite en el servidor | `data.db` dentro de `DATA_DIR` |
| 3 | Dos tablas relacionadas | `autores` y `libros` (`libros.autor_id` → `autores.id`) |
| 4 | CRUD completo | Libros y autores: crear, ver, editar y eliminar |
| 5 | Inicio de sesión | `/login`; sin sesión no se puede crear, editar ni borrar |
| 6 | Contraseña fuera del código | `ADMIN_USER` y `ADMIN_PASSWORD` como variables de entorno |
| 7 | Ruta de salud | `/api/health` → `{"ok": true}` |
| 8 | Carpeta de datos configurable | `DATA_DIR` |
| 9 | `requirements.txt` | `flask` y `gunicorn` |
| 10 | Interfaz presentable | Mensajes de éxito o error, diseño adaptado a celular y computador |

Además: no deja borrar un autor que tiene libros, valida los formularios y protege los formularios con un token CSRF.

## Estructura

```
Tarea1/
├── biblioteca/            ← el proyecto (esto es lo que va en el .zip)
│   ├── app.py
│   ├── requirements.txt
│   ├── templates/
│   └── static/
├── despliegue/            ← archivos de configuración del servidor
│   ├── biblioteca.service       → /etc/systemd/system/biblioteca.service
│   ├── biblioteca.env.ejemplo   → /etc/biblioteca.env
│   ├── nginx-biblioteca         → /etc/nginx/sites-available/biblioteca
│   └── biblioteca-backup        → /usr/local/bin/biblioteca-backup
└── Imagenes/              ← capturas de la entrega
```

En todos los comandos del enunciado, `miapp` se reemplaza por **`biblioteca`**.

## Probar en el computador

```bash
cd biblioteca
python -m venv venv
venv\Scripts\activate          # en Linux: source venv/bin/activate
pip install -r requirements.txt
set ADMIN_USER=PabloMora       # en Linux: export ADMIN_USER=PabloMora
set ADMIN_PASSWORD=MiClave123  # en Linux: export ADMIN_PASSWORD=MiClave123
python app.py
```

Abrir `http://127.0.0.1:5000`.

## Capturas de la entrega

Pendientes de tomar en la VM, con `PabloMora` como usuario administrador:

- [ ] `systemctl status biblioteca` en **active (running)**
- [ ] `sudo ufw status verbose` con solo los puertos 22 y 80
- [ ] `ls -ld /var/lib/biblioteca`
- [ ] `ls -lh /var/backups/biblioteca`
- [ ] El sistema en el navegador con la IP del servidor
- [ ] Después de `sudo reboot`, el sistema sigue funcionando con sus datos

## Preguntas del informe

**¿Por qué el usuario `biblioteca` tiene `nologin`?** Porque es un usuario de servicio: solo sirve para ejecutar la app. Con `/usr/sbin/nologin` nadie puede iniciar sesión con él, así que si alguien encuentra una falla en la app no obtiene una terminal en el servidor.

**¿Qué significa `chmod 700`?** El dueño (`biblioteca`) tiene lectura, escritura y ejecución (7 = 4+2+1), y el grupo y los demás no tienen ningún permiso (0). Solo el servicio puede leer o modificar la base de datos.

**¿Qué pasó con el PID al hacer `kill -9`?** El proceso murió, pero a los pocos segundos systemd levantó el servicio de nuevo con un **PID distinto**. Lo explica la línea `Restart=always` (junto con `RestartSec=3`) del archivo `.service`.

## Retos "rompe y arregla"

_Por completar después de hacerlos en la VM._
