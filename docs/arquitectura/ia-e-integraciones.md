# ERP SDK Ingeniería — IA e integraciones por circuito

_Complemento de `decisiones-base.md`. Última actualización: 2026-11-27._

## Criterio general
- Tres formas de alimentar cada paso: **IA** (lee o sugiere; una persona confirma), **conexión externa** (ARCA, mail, WhatsApp) y **carga interna** (formulario web o proceso del sistema).
- La IA siempre propone y una persona confirma. Nada impacta en costos o pagos sin validación.

## Compras (P2P)
| Paso | Cómo se alimenta |
|---|---|
| Pedido de obra | Carga interna: app web desde el celular del jefe de obra, atado a la obra |
| Cotizaciones | IA lee los PDF/fotos de presupuestos y arma la comparativa; elige una persona |
| Orden de compra | PDF generado por el sistema; sale solo por mail al proveedor (sin WhatsApp) |
| Remito | Foto o PDF; la IA lee el contenido y lo cruza con la OC |
| Factura | OCR + IA, cruce con OC y remito (3-way match); diferencias quedan observadas |
| Pago | Carga interna: orden de pago con retenciones practicadas y e-cheq |
| Evaluación de proveedores | Automática desde plazo y calidad de recepciones |

## Stock y pañol
- Lo recibido va directo a obra (se consume al recibir) o entra al pañol si es herramienta.
- Pañol y flota: inventario con alta/baja y mantenimiento; avisos de service por mail/WhatsApp.

## Caja chica
- Gasto en efectivo → foto del ticket (IA lee importe y proveedor) → rendición semanal → aprobación de Administración → reintegro desde caja.

## Ventas y facturación
- ARCA: única conexión directa por API (CAE por webservice; requiere certificado digital y delegación).
- Anticipo, certificación y redeterminación convergen en la misma emisión pero se mantienen separados para medir facturado vs certificado.

## Bancos
- Sin API bancaria: CSV/extracto de Galicia y Bancor. Conciliación por importe + fecha + referencia; la IA sugiere pares dudosos.

## Personal
- Legajo con seguros y cursos; vencimientos con aviso. Asistencia cargada por jefe de obra o RRHH; horas imputadas a cada obra; costo laboral con cargas.
- WhatsApp Business API para difusión y recordatorios (plantillas aprobadas, costo por mensaje).

## Estratégico
- Base única, constructor de indicadores, tablero y consulta con IA en lenguaje natural. Conexión opcional con Power BI y SharePoint.
