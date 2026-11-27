# ERP SDK — MVP (prototipo iterativo)

Prototipo vivo en claude.ai: https://claude.ai/artifact/2zydhPK3GAmd3iyjhA9MBR · copia en `prototipo/index.html`.

## v0.2 — 2026-11-27
- Navegación por módulos con funciones internas: **Gestión** (Rentabilidad por obra · Presupuesto vs real* · Asignación de indirectos*), **Administración** (Cargar comprobante · Comprobantes · Certificaciones* · Tesorería* · Conciliación bancaria* · Facturación ARCA*), **Compras** (Nuevo pedido · Pedidos de obra · Cotizaciones* · Órdenes de compra* · Recepciones* · Caja chica* · Evaluación de proveedores*), **RRHH** (Legajos* · Asistencia y horas* · Costo laboral*), **Maestros** (Terceros · Centros de costo · Artículos*). (*) = placeholder con alcance descripto.
- **Pedidos de obra**: numeración PE-0001, obra, solicitante, fecha de necesidad, prioridad, renglones (descripción, cantidad, unidad, rubro, subrubro opcional, observación).
- Estados: Pendiente de aprobación → Aprobado → En cotización → OC emitida → Recibido; Rechazado / Anulado. Historial con fecha y nota; rechazo exige motivo y OC exige número.
- Bandeja de Compras: abiertos primero, urgentes arriba, por fecha de necesidad; alerta de vencidos; filtros por estado y obra.

## v0.1 — 2026-11-27
- Maestros: terceros (CUIT con dígito verificador, condición IVA, flags cliente/proveedor, rubro/subrubro por defecto, activo/inactivo), centros de costo (Obra/Estructura/Flota, cliente, contrato neto).
- Comprobantes compra/venta: FA/FB/FC, NC, ND; ítems con prorrateo por centro de costo y rubro/subrubro; IVA por alícuota; no gravado; percepciones; total de control.
- Validaciones: letra vs condición IVA, duplicado (tercero+tipo+PV+número), Materiales exige subrubro, C sin IVA, total calculado vs impreso (±$1). Anulación en lugar de borrado.
- Rentabilidad por obra (neto): facturado, % facturado sobre contrato, costos por rubro, margen; indirectos separados; filtro por mes.

## Backlog
Cotizaciones → OC → recepción (3-way match) · certificaciones y presupuesto_item · anticipos y redeterminaciones · tesorería, OP/recibos, retenciones · conciliación bancaria · ARCA/CAE · RBAC · legajos y partes de horas · OCR de facturas.
