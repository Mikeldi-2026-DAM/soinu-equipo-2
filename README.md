# SOINU - Web Oficial

## Entradas
### Tipos de entrada
1. **Entrada General (Día Suelto):** Acceso general al recinto durante una jornada completa.
2. **Abono Completo (3 Días):** Acceso ilimitado los tres días del festival con pulsera reacceso.
3. **Experiencia VIP:** Acceso a zona elevada, barra privada, baños exclusivos y kit de bienvenida.

### Datos y reglas
- **Datos por tipo:** `id`, `nombre`, `descripcion`, `precio`, `plazas_totales`, `plazas_libres`, `max_por_compra` (6 en general/abono, 4 en VIP para evitar reventa).
- **Datos por compra:** `id`, `entrada_id`, `tipo_nombre`, `cantidad`, `total`, `fecha`, `nombre_comprador`, `correo`.
- **Reglas:** Cantidad entre 1 y `max_por_compra`. No se venden más entradas de las que quedan. El total lo calcula siempre el servidor.

## Usuarios
- **Datos:** `id`, `nombre`, `apellidos`, `correo` (único), `documento` (DNI o NIE único en mayúsculas), `fecha_alta` (automática).
- **Reglas:** No se repiten correo ni documento. La `fecha_alta` no se modifica. La baja borra el registro por `POST`.