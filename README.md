# ERP SDK Ingeniería

ERP interno de SDK Ingeniería (Córdoba): gestión económica por obra, compras, administración, RRHH y comercial.

**Módulos:** Maestros · Administración · Compras · Comercial · RRHH · Estratégico.
**Construido hasta ahora:** Maestros (terceros, centros de costo, rubros) y Administración (comprobantes de compra y venta).

## Estructura

| Carpeta | Contenido |
|---|---|
| `backend/` | Django + DRF. Apps `core` (login, permisos, validaciones), `maestros`, `administracion` |
| `frontend/` | Next.js. Menú de módulos en `lib/modulos.ts`, pantallas en `app/` |
| `docs/arquitectura/` | Decisiones de diseño, stack, contrato de la API |
| `docs/mvp/` · `prototipo/` | Prototipo navegable usado para validar pantallas y reglas |
| `CLAUDE.md` | Reglas fijas del proyecto para Claude Code |

## Levantar en desarrollo

Requisito: Docker Desktop.

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:3000
- Back-office (Django admin): http://localhost:8000/admin

El backend, al arrancar, aplica migraciones y carga los datos iniciales (rubros, centros de costo ESANI, ILUMAT, IPMA2, OGHJC, EST, FLOTA y roles).

**Primer arranque:** las migraciones iniciales todavía no están en el repo; el script de arranque las genera.
Después hay que commitearlas:

```bash
git add backend/maestros/migrations backend/administracion/migrations
git commit -m "Migraciones iniciales"
```

Crear el primer usuario (superusuario, ve todo):

```bash
docker compose exec backend python manage.py createsuperuser
```

Para usuarios con rol: crearlos en el back-office y asignarles un grupo (Administración, Compras, Dirección…).

## Tests

```bash
docker compose exec backend python manage.py test
```

Sin Docker, con SQLite: `cd backend && DJANGO_DB=sqlite python manage.py makemigrations && DJANGO_DB=sqlite python manage.py test`.
