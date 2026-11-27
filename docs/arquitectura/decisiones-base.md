# ERP SDK Ingeniería — Decisiones de arquitectura (base)

_Registro vivo de las definiciones estructurales. Se actualiza a medida que se cierran puntos._
_Última actualización: 2026-11-27._

## Stack y despliegue
- Aplicación **web** (no Power Platform), para control fino de usuarios y base de datos.
- Base de datos **PostgreSQL**.
- Integración futura con **SharePoint vía API** (documental), no como base de datos.
- En la nube, multiusuario.

## Principios de modelado (acordados)
1. **Maestros únicos y compartidos.** Una sola fuente de verdad por cada maestro. Nada de "clientes de Comercial" vs "clientes de Admin".
2. **Terceros unificados.** Una tabla `terceros` con flags `es_cliente` / `es_proveedor` (un CUIT, una condición IVA). Empleados = maestro aparte (legajo), se modela en RRHH.
3. **Obra = centro de costo**, eje de imputación transversal a todos los módulos (base del modelo estrella para analítica). El centro de costo generaliza a la obra: incluye Estructura y Flota como centros no-obra para imputar indirectos.
4. **Permisos por rol (RBAC)** desde el día uno — NO "todos con todos". Roles tentativos: Dirección, Admin/Finanzas, Compras, Jefe de Obra, RRHH, Pañol, Calidad.
5. Integridad referencial estricta; los maestros no se borran (estado activo/inactivo) por trazabilidad ISO 9001.

## Alcance contable
- **Solo gestión operativa** (CxP, CxC, Tesorería con imputación a obra). NO partida doble / libro diario / balance dentro del ERP. Lo contable e impositivo sigue en el estudio contable.
- Rentabilidad por obra se calcula sobre el **neto** (IVA no es costo; SDK es Responsable Inscripto).

## Clasificación económica (ingresos vs costos)
- **Ingresos:** NO hay catálogo interno de rubros. La clasificación de ingresos es el **itemizado del contrato de cada obra** (rubros definidos por el cliente). Se modela como `presupuesto_item` por obra; las certificaciones certifican avance contra esos ítems → "presupuesto vs real" del lado ingreso sale directo.
- **Costos:** set fijo e interno de rubros, transversal a obras, marcado al cargar la factura (default por proveedor/artículo): Materiales · Subcontratos · Mano de obra propia · Equipos y alquileres · Combustible/Flota · Indirectos. **CONFIRMADO** (2026-11-27).
- **Rubro de costo en dos niveles:** Rubro → Subrubro. Cada artículo del maestro de artículos hereda un subrubro por defecto, así la factura y el stock se clasifican solos.
- **Subrubros de Materiales — CONFIRMADO (2026-11-27)** como punto de partida; el catálogo es editable: Hormigón y áridos · Acero y estructuras metálicas · Cañerías y accesorios · Cables y conductores · Tableros y aparatos eléctricos · Iluminación · Bandejas y canalizaciones · Equipos electromecánicos · Ferretería y fijaciones · Soldadura e insumos · Pinturas y revestimientos · EPP y seguridad · Otros materiales.
- Los demás rubros (Subcontratos, Equipos y alquileres, etc.) quedan planos por ahora.
- Opcional por obra: linkear un costo a un `presupuesto_item` para margen a nivel ítem del cliente.

## Capas del sistema
- **Maestros / dimensiones:** Terceros, Centro de costo (Obra/Estructura/Flota), Cuenta bancaria, Artículos, Tipo de comprobante, Rubro de costo (rubro + subrubro).
- **Módulos transaccionales:** Compras (P2P), Comercial (O2C), Finanzas/Admin (CxP, CxC, Tesorería), RRHH, Stock/Pañol, Calidad.
- **Capa analítica:** KPIs e indicadores por obra y por estructura (modelo estrella, apto Power BI).

## Dos circuitos vertebrales
- **Compra-a-pago (P2P):** Pedido de obra → Comparativa de cotizaciones → OC → Remito → Factura → Pago. La factura nace atada a OC + remito (3-way match). OCR/IA como asistente de carga, validado contra OC.
- **Oferta-a-cobro (O2C):** Licitación/Presupuesto → Adjudicación → Certificación → Factura ARCA → Cobranza.
- "Presupuestación" tiene dos acepciones distintas: comparativa de costos (Compras) vs. oferta de precio al cliente (Comercial). Son tablas separadas; el puente es presupuesto comercial vs. costo real por obra.

## Contexto Argentina (definiciones confirmadas)
- **Moneda:** todo en ARS.
- **Redeterminación de precios:** se carga como comprobante aparte, atado a la obra/certificación de origen, con expediente documental propio.
- **Facturación ARCA:** emisión directa desde el ERP (puntos de venta, padrón de tipos de comprobante, pedido de CAE vía WSFEv1 online).
- **Anticipos:** se factura por adelantado sin certificación; genera saldo a aplicar. Amortización **proporcional configurable** (% amortización por contrato). **CONFIRMADO.**
- **Retenciones:** SDK es **agente de retención**. Se calculan en el momento del pago/cobro, NO en el comprobante. Practicadas (Gan/IVA/SUSS/IIBB, genera certificado) y sufridas (crédito fiscal). Una tabla `retencion` con `origen` practicada/sufrida.
- **Stock:** consumo directo a obra (imputa y se consume al recibir) vs. pañol/herramientas (inventario con alta/baja/mantenimiento).

## Módulo Administración — modelo de datos (conceptual)
- **`terceros`:** cuit (validado), razón social, condición IVA, flags cliente/proveedor, condición y nº IIBB, provincia, régimen retención, CBU, email/WhatsApp, estado.
- **`comprobante`** (cabecera única venta/compra): tipo (padrón AFIP), punto de venta/número/letra, tercero, centro de costo, fechas, totales (neto gravado / no gravado / exento / IVA / percepciones / total), CAE+vto (ventas), certificación asociada, comprobante asociado (NC/ND/redeterminación), estado.
- **`comprobante_item`:** descripción, cantidad, precio, neto, alícuota IVA (0/10,5/21/27), rubro y subrubro de costo, centro de costo (prorrateo entre obras).
- **`comprobante_impuesto`:** una fila por impuesto (IVA por alícuota, percepciones IIBB/IVA) con base/alícuota/monto.
- **Presupuesto y certificación:** `presupuesto_item` ← `certif_item` → `certificacion` → `comprobante`.
- **Tesorería:** cuentas Galicia + Bancor + caja. `orden_pago` y `recibo_cobranza`, ambos N:N con comprobantes. Medios: transferencia, e-cheq, efectivo.
- **`cheque_echeq`:** ciclo de estados (emitido → entregado → depositado → acreditado / rechazado).
- **Conciliación:** import CSV de Galicia/Bancor a `movimiento_bancario`; matching por importe + fecha + referencia; pendientes a bandeja manual.

## Orden de fases (acordado)
1. **Administración** (maestros + CxP + CxC/facturación + Tesorería/Bancos).
2. **Compras** (circuito P2P + stock + caja chica + evaluación de proveedores).
3. Comercial, RRHH, Estratégico (orden a confirmar).

## Pendientes abiertos
- Alícuotas/regímenes de retención específicos (los tiene el contador).
