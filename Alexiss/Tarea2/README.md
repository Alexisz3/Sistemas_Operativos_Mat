# Guía interactiva de Biblioteca en Ubuntu Server

**Kevin Alexis Patiño Muñoz · Sistemas Operativos**

La [guía de despliegue](biblioteca.html) explica cómo llevamos Biblioteca desde un archivo ZIP hasta un catálogo disponible desde Windows. Está pensada para alguien que usa una máquina virtual por primera vez. Cada palabra clave se define en el paso donde se utiliza.

## Cómo abrirla

Desde GitHub, abre `biblioteca.html`, descarga el archivo con **Download raw file** y ábrelo con doble clic en tu navegador. La página contiene el texto, los estilos y los juegos. Funciona sin conexión y con la VM apagada. Los juegos requieren JavaScript.

## Recorrido de la guía

| Etapa | Palabras clave | Qué hicimos |
|---|---|---|
| Preparar Ubuntu | VM, instantánea, puente, SSH | Guardamos un punto de recuperación y conectamos Windows con la VM. |
| Instalar Biblioteca | scp, Flask, SQLite | Copiamos el proyecto, instalamos sus dependencias y separamos el código de los datos. |
| Mantenerla activa | Gunicorn, systemd | Ejecutamos la aplicación como servicio para que arranque con Ubuntu. |
| Recibir visitas | nginx, UFW, puertos | nginx recibe HTTP en el puerto 80 y reenvía las peticiones a Gunicorn. UFW permite HTTP y SSH. |
| Proteger los datos | respaldo, cron, persistencia | Programamos una copia diaria y comprobamos que el libro seguía disponible después del reinicio. |

## Juegos

- **Arma la ruta de un libro.** El jugador elige las piezas que intervienen en una consulta. La página construye el recorrido, explica cada acierto y da una pista si la pieza está fuera de orden.
- **Encuentra la causa.** Tres casos ponen a prueba el diagnóstico de un servicio detenido, una regla de firewall y la persistencia de los datos. Se puede volver a intentar cada respuesta y reiniciar ambos juegos.

La [entrega de la Tarea 1](../Tarea1/Informe.md) contiene las capturas y los resultados reales en los que se basa la explicación.
