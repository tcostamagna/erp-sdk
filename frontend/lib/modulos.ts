// Módulos del ERP con los nombres definidos por SDK. Cada módulo tiene sus funciones.
// `disponible: false` muestra la función en el menú como "próx." con su alcance.

export type Funcion = {
  nombre: string;
  ruta: string;
  disponible: boolean;
  alcance?: string;
};

export type Modulo = {
  clave: string;
  nombre: string;
  funciones: Funcion[];
};

const f = (modulo: string, slug: string, nombre: string, disponible: boolean, alcance?: string): Funcion => ({
  nombre,
  ruta: `/${modulo}/${slug}`,
  disponible,
  alcance,
});

export const MODULOS: Modulo[] = [
  {
    clave: "maestros",
    nombre: "Maestros",
    funciones: [
      f("maestros", "terceros", "Terceros", true),
      f("maestros", "centros-costo", "Centros de costo", true),
      f("maestros", "articulos", "Artículos", false, "Catálogo con unidad y subrubro por defecto, para que pedidos, facturas y stock se clasifiquen solos."),
      f("maestros", "cuentas-bancarias", "Cuentas bancarias", false, "Cuentas de Galicia, Bancor y caja, base de tesorería y conciliación."),
    ],
  },
  {
    clave: "administracion",
    nombre: "Administración",
    funciones: [
      f("administracion", "comprobantes", "Comprobantes", true),
      f("administracion", "comprobantes/nuevo", "Cargar comprobante", true),
      f("administracion", "certificaciones", "Certificaciones", false, "Certificados de avance contra el itemizado del contrato, con amortización de anticipos y redeterminaciones."),
      f("administracion", "tesoreria", "Tesorería", false, "Órdenes de pago con retenciones practicadas, recibos con retenciones sufridas y e-cheq."),
      f("administracion", "conciliacion", "Conciliación bancaria", false, "Importación del CSV de Galicia y Bancor y matching por importe, fecha y referencia."),
      f("administracion", "arca", "Facturación ARCA", false, "Emisión de comprobantes con CAE por webservice."),
    ],
  },
  {
    clave: "compras",
    nombre: "Compras",
    funciones: [
      f("compras", "pedidos", "Pedidos de obra", false, "Pedidos desde obra por usuario y obra, con aprobación y seguimiento de estados."),
      f("compras", "cotizaciones", "Cotizaciones", false, "Comparativa de presupuestos de proveedores."),
      f("compras", "ordenes", "Órdenes de compra", false, "OC en PDF enviada por mail al proveedor."),
      f("compras", "recepciones", "Recepciones", false, "Remito contra OC, destino directo a obra o a pañol."),
      f("compras", "stock", "Stock y pañol", false, "Inventario de herramientas y mantenimiento."),
      f("compras", "caja-chica", "Caja chica", false, "Gastos con foto del ticket y rendición semanal."),
      f("compras", "evaluacion", "Evaluación de proveedores", false, "Puntaje por plazo y calidad de recepciones."),
    ],
  },
  {
    clave: "comercial",
    nombre: "Comercial",
    funciones: [
      f("comercial", "presupuestos", "Presupuestos y licitaciones", false, "Ofertas de precio al cliente y seguimiento de licitaciones."),
      f("comercial", "ventas", "Estado de ventas", false, "Embudo de oportunidades y adjudicaciones."),
    ],
  },
  {
    clave: "rrhh",
    nombre: "RRHH",
    funciones: [
      f("rrhh", "legajos", "Legajos", false, "Personal, seguros y capacitaciones con avisos de vencimiento."),
      f("rrhh", "asistencia", "Asistencia", false, "Parte diario por obra; las horas se imputan a cada centro de costo."),
      f("rrhh", "difusion", "Difusión", false, "Avisos al personal por WhatsApp."),
    ],
  },
  {
    clave: "estrategico",
    nombre: "Estratégico",
    funciones: [
      f("estrategico", "rentabilidad", "Rentabilidad por obra", false, "Ingresos, costos por rubro y margen por obra y por estructura."),
      f("estrategico", "indicadores", "Indicadores", false, "Constructor de indicadores de cualquier módulo."),
    ],
  },
];

export function moduloPorClave(clave: string): Modulo | undefined {
  return MODULOS.find((m) => m.clave === clave);
}

/** Módulo y función activos según la ruta (la función con la ruta más larga que coincida). */
export function ubicar(pathname: string): { modulo?: Modulo; funcion?: Funcion } {
  const modulo = moduloPorClave(pathname.split("/")[1] ?? "");
  if (!modulo) return {};
  const funcion = modulo.funciones
    .filter((fn) => pathname === fn.ruta || pathname.startsWith(fn.ruta + "/"))
    .sort((a, b) => b.ruta.length - a.ruta.length)[0];
  return { modulo, funcion };
}
