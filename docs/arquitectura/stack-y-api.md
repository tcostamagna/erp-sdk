# Stack, login y contrato de la API

_Decisiones del 2026-11-30._

## Stack
| Capa | Tecnología | Por qué |
|---|---|---|
| Base de datos | PostgreSQL 17 | Integridad referencial, restricciones parciales (unicidad de comprobantes vigentes), apta para Power BI |
| Backend | Django + Django REST Framework | Usuarios, grupos y permisos (roles) de fábrica; migraciones; panel de administración como back-office; PyAfipWs para ARCA más adelante |
| Frontend | Next.js (App Router, TypeScript) | Interfaz moderna, en particular para uso desde el celular en obra |
| Auditoría | django-simple-history | Quién cambió qué y cuándo en maestros y comprobantes (ISO 9001) |

Regla de oro: **la lógica de negocio vive en Django**. El frontend no valida reglas del dominio; muestra los errores que devuelve la API.

## Login
- Sesión de Django con cookie `sessionid` + token `csrftoken`.
- El navegador solo habla con Next.js; Next reenvía `/api/*` a Django (mismo dominio, sin CORS ni tokens JWT).
- Flujo: `GET /api/auth/csrf` → `POST /api/auth/login {usuario, clave}` → `GET /api/auth/yo` (usuario, roles, permisos).

## Roles iniciales (tentativos, `seed_inicial`)
| Rol | Maestros | Administración |
|---|---|---|
| Dirección | ver | ver |
| Administración | ver, crear, editar | ver, cargar, **anular** |
| Compras | ver; crear/editar terceros | ver comprobantes |
| Jefe de obra | ver centros de costo y rubros | — |
| RRHH, Pañol, Calidad | ver centros de costo (Calidad también terceros) | — |

## Endpoints (v0.1)
Sin barra final. Listas paginadas (`page`, `page_size` hasta 1000), con `search` y `ordering`.

| Método | Ruta | Notas |
|---|---|---|
| GET | `/api/auth/csrf` · `/api/auth/yo` | |
| POST | `/api/auth/login` · `/api/auth/logout` | |
| GET, POST, PATCH | `/api/maestros/terceros[/{id}]` | Filtros: `es_cliente`, `es_proveedor`, `activo`, `condicion_iva`. Sin DELETE |
| GET, POST, PATCH | `/api/maestros/centros-costo[/{id}]` | Filtros: `tipo`, `activo`, `cliente`. Sin DELETE |
| GET | `/api/maestros/rubros` | Rubros con subrubros (catálogo editable desde /admin) |
| GET, POST | `/api/administracion/comprobantes[/{id}]` | Filtros: `sentido`, `estado`, `tipo`, `tercero`, `centro_costo`, `fecha_desde`, `fecha_hasta`, `numero`. Sin PUT/PATCH/DELETE |
| POST | `/api/administracion/comprobantes/{id}/anular` | `{motivo}`; requiere permiso `anular_comprobante` |

### Alta de comprobante (ejemplo)
```json
{
  "sentido": "C", "tipo": 1, "punto_venta": 3, "numero": 1234, "fecha": "2026-11-30",
  "tercero": 12, "total_control": "1210.00",
  "percepciones": [{"tipo": "PERC_IIBB", "monto": "0.00", "jurisdiccion": "Córdoba"}],
  "items": [{"centro_costo": 1, "rubro": 1, "subrubro": 4, "neto": "1000.00", "alicuota_iva": "21", "descripcion": "Cable 4x16"}]
}
```
Validaciones del servidor: letra vs condición IVA del tercero, rol del tercero (proveedor/cliente), duplicado vigente,
neto > 0, alícuotas válidas, comprobante C sin IVA, rubro obligatorio en compras, subrubro obligatorio si el rubro lo tiene,
subrubro del rubro correcto, centro de costo activo, total calculado vs. total impreso (± $1).

## Modelo de datos (v0.1)
```
Rubro 1─N Subrubro
Tercero ─(rubro/subrubro por defecto)
CentroCosto N─1 Tercero (cliente, solo obras)
Comprobante N─1 Tercero
  ├─ 1─N ComprobanteItem  → CentroCosto, Rubro, Subrubro   (prorrateo entre obras/rubros)
  └─ 1─N ComprobanteImpuesto (IVA por alícuota, percepciones)
```
