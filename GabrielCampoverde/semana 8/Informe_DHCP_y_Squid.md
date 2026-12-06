# Servidor DHCP y proxy Squid

**Asignatura:** Administración de redes  
**Grupo 4:** Pedro Pozo, Gabriel Campoverde y Telmo Tinitana

## Introducción

La presentación del Grupo 4 describe dos servicios de red en Ubuntu Server. DHCP automatiza la configuración de los equipos y Squid actúa como intermediario para aplicar reglas de navegación. El ejemplo utiliza una red de laboratorio aislada, `192.168.1.0/24`.

## 1. Asignación automática con DHCP

Cuando un equipo se conecta con la configuración automática activada, DHCP le entrega una dirección IP, la máscara de subred, la puerta de enlace y los servidores DNS. El servidor usa el puerto UDP 67 y el cliente, el UDP 68.

![Cuatro mensajes de DHCP: Discover, Offer, Request y ACK](/GabrielCampoverde/imagenes/dhcp.png)

*Figura 1. Intercambio de mensajes para obtener una dirección IP.*

### Configuración del laboratorio

La exposición usa ISC DHCP. En `/etc/dhcp/dhcpd.conf` se definen el rango dinámico, los parámetros que recibe el cliente y la duración de la concesión.

| Parámetro | Valor en el laboratorio |
| --- | --- |
| Subred y máscara | `192.168.1.0/24` y `255.255.255.0` |
| Rango dinámico | De `192.168.1.100` a `192.168.1.200` (101 direcciones) |
| Puerta de enlace | `192.168.1.1` |
| Servidor DNS | `8.8.8.8` |
| Concesión | 1 hora predeterminada y 24 horas como máximo |

### Reservas y seguridad

Una reserva por dirección MAC permite que un equipo reciba siempre la misma IP. En el ejemplo, las reservas se ubican fuera del rango dinámico. La presentación menciona DHCP Snooping para mitigar el riesgo de servidores DHCP no autorizados que entreguen una puerta de enlace o un DNS incorrectos.

## 2. Control de navegación con Squid

Squid recibe las solicitudes web de los clientes y aplica reglas antes de permitir que lleguen a su destino. En el ejemplo funciona como proxy directo. El cliente configura manualmente la dirección `192.168.1.10` y el puerto `3128`.

![El cliente envía una solicitud a Squid. El proxy permite el acceso a Internet o rechaza la solicitud con HTTP 403](/GabrielCampoverde/imagenes/squid.png)

*Figura 2. Squid decide si permite o bloquea una solicitud web.*

### Reglas de acceso en el laboratorio

Las listas de control de acceso (ACL) identifican la red de origen y los dominios bloqueados. Las directivas `http_access` aplican las decisiones en el orden en que aparecen.

El archivo `/etc/squid/squid.conf` contiene las reglas del ejemplo.

```conf
http_port 3128
acl red_local src 192.168.1.0/24
acl bloqueados dstdomain .facebook.com
http_access deny bloqueados
http_access allow red_local
http_access deny all
```

El orden importa. Squid aplica primero el bloqueo de `facebook.com`, incluso si el cliente pertenece a la red local. Después permite las demás solicitudes de la red local. La última regla deniega las solicitudes restantes.

### Caché y registro de solicitudes

La caché permite reutilizar recursos web compatibles. El contenido HTTPS cifrado queda fuera de la caché en la configuración descrita por la presentación. El archivo `/var/log/squid/access.log` registra las solicitudes y permite comprobar si una regla las bloqueó.

## 3. Pruebas de laboratorio

La presentación propone comprobar ambos servicios desde un cliente conectado a la red de laboratorio. Las siguientes pruebas indican qué ejecutar y qué resultado se espera observar.

### Comprobar la asignación DHCP

En el servidor, se revisa si el servicio está activo.

```bash
systemctl status isc-dhcp-server
```

En Windows, se activa la obtención automática de IP, se renueva la concesión y se consultan los parámetros que recibió el cliente.

```cmd
ipconfig /renew
ipconfig /all
```

> **Resultado esperado.** El equipo recibe una IP dentro del rango dinámico, la máscara de subred, la puerta de enlace y el DNS.

### Comprobar el acceso web por Squid

Tras editar `squid.conf`, se valida su sintaxis y se reinicia el servicio para aplicar los cambios.

```bash
sudo squid -k parse
sudo systemctl restart squid
```

En el cliente se configura el proxy `192.168.1.10:3128` y se prueba un dominio permitido y otro bloqueado.

> **Resultado esperado.** El dominio permitido abre y Squid rechaza el bloqueado. La denegación se identifica como `TCP_DENIED/403` en `access.log`.

### Diagnóstico

Si el cliente no recibe los parámetros de red, se revisa primero el estado de DHCP y la configuración automática del equipo. Si el problema es de navegación, se verifica la dirección y el puerto del proxy y se consulta `access.log` para determinar si Squid registró el rechazo.

## Conclusión

DHCP y Squid resuelven necesidades complementarias. El primero reduce la configuración manual de los equipos y el segundo aplica y registra las decisiones de acceso web. La renovación de la IP y las pruebas con dominios permitidos y bloqueados permiten verificar cada servicio por separado.

## Fuente

*Servidor DHCP y proxy Squid*, presentación del Grupo 4, diapositivas 1 a 7.
