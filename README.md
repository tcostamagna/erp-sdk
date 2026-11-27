# ERP SDK Ingeniería

ERP interno de SDK Ingeniería (Córdoba): gestión económica por obra, compras, administración, RRHH y calidad.

## Estructura

| Carpeta | Contenido |
|---|---|
| `docs/arquitectura/` | Decisiones de modelo de datos e integraciones (fuente de verdad del diseño) |
| `docs/mvp/` | Registro de versiones del prototipo |
| `prototipo/` | Prototipo navegable (HTML único) usado para validar pantallas, campos y reglas |

## Prototipo

`prototipo/index.html` se abre directo en el navegador. Fuera de claude.ai corre en **modo demo** (los datos viven en memoria y se pierden al recargar), porque la persistencia del prototipo usa la base del artifact de Claude.

Módulos: Gestión · Administración · Compras · RRHH · Maestros.

## Próximo paso

Pasar del prototipo a la aplicación definitiva: web multiusuario con PostgreSQL, permisos por rol y el modelo de `docs/arquitectura/decisiones-base.md`.
