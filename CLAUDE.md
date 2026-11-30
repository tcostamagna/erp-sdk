# ERP SDK Ingeniería — instrucciones para Claude Code

ERP interno de SDK Ingeniería (Córdoba): ingeniería, obras civiles y montajes electromecánicos.
Diseño y decisiones: `docs/arquitectura/`. Leelos antes de cambiar modelos.

## Stack
- `backend/`: Django + Django REST Framework + PostgreSQL. **Toda la lógica de negocio vive acá.**
- `frontend/`: Next.js (App Router, TypeScript). Solo muestra y envía datos; no duplica reglas.
- Login por **sesión de Django** (cookie + CSRF). Next reenvía `/api/*` al backend (mismo dominio, sin CORS).
- Rutas de la API **sin barra final** (`/api/maestros/terceros`), porque Next.js la quita al reenviar.

## Módulos (nombres definidos por SDK, respetarlos en código, menú y docs)
Maestros · Administración · Compras · Comercial · RRHH · Estratégico.
Una app de Django por módulo (`maestros`, `administracion`, `compras`, …). Menú del frontend en `frontend/lib/modulos.ts`.

## Reglas fijas del dominio
- **Maestros únicos y compartidos**: un solo `Tercero` (cliente y/o proveedor), un CUIT, una condición IVA.
- **Obra = centro de costo**; Estructura y Flota son centros no-obra. Todo costo e ingreso se imputa a un centro.
- **Nada se borra**: maestros se inactivan; comprobantes se anulan con motivo. Historial con `simple_history` (ISO 9001).
- **Permisos por rol** (Groups de Django) desde el día uno. `core.permisos.PermisosPorRol` exige permiso de ver para leer.
- **Todo en ARS. El IVA no es costo** (SDK es Responsable Inscripto): rentabilidad sobre neto.
- Importes en positivo; el signo lo da el tipo (las notas de crédito restan). Tipos de comprobante = códigos de ARCA.
- Rubros de costo en dos niveles (Rubro → Subrubro); si un rubro tiene subrubros, el subrubro es obligatorio en compras.
- Sin contabilidad de partida doble: solo gestión operativa. Lo contable lo hace el estudio.

## Cómo trabajar
- Reglas de negocio como **funciones puras** (ver `administracion/reglas.py`) con tests; los servicios (`servicios.py`) persisten.
- Cada regla nueva lleva test. Correr: `docker compose exec backend python manage.py test`.
- Migraciones: generarlas con `makemigrations <app>` y commitearlas junto con el cambio de modelo.
- Datos iniciales idempotentes en `core/management/commands/seed_inicial.py`.
- Textos de la interfaz y mensajes de error en español rioplatense, claros para usuarios administrativos.
