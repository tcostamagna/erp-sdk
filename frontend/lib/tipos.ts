// Tipos de la API (reflejan los serializers de Django). Los importes llegan como string decimal.

export type CondicionIVA = "RI" | "MT" | "EX" | "CF";

export const CONDICIONES_IVA: Record<CondicionIVA, string> = {
  RI: "Responsable Inscripto",
  MT: "Monotributo",
  EX: "Exento",
  CF: "Consumidor Final",
};

export type Usuario = {
  id: number;
  usuario: string;
  nombre: string;
  roles: string[];
  permisos: string[];
  es_superusuario: boolean;
};

export type Subrubro = { id: number; nombre: string };
export type Rubro = { id: number; nombre: string; subrubros: Subrubro[] };

export type Tercero = {
  id: number;
  cuit: string;
  razon_social: string;
  condicion_iva: CondicionIVA;
  condicion_iva_nombre: string;
  es_cliente: boolean;
  es_proveedor: boolean;
  condicion_iibb: string;
  numero_iibb: string;
  provincia: string;
  email: string;
  telefono: string;
  cbu: string;
  rubro_default: number | null;
  rubro_default_nombre: string | null;
  subrubro_default: number | null;
  subrubro_default_nombre: string | null;
  activo: boolean;
};

export type TipoCentro = "OBRA" | "ESTRUCTURA" | "FLOTA";

export type CentroCosto = {
  id: number;
  codigo: string;
  nombre: string;
  tipo: TipoCentro;
  tipo_nombre: string;
  cliente: number | null;
  cliente_nombre: string | null;
  monto_contrato: string | null;
  fecha_inicio: string | null;
  fecha_fin: string | null;
  activo: boolean;
};

export const TIPOS_COMPROBANTE: [number, string][] = [
  [1, "Factura A"], [6, "Factura B"], [11, "Factura C"],
  [3, "Nota de crédito A"], [8, "Nota de crédito B"], [13, "Nota de crédito C"],
  [2, "Nota de débito A"], [7, "Nota de débito B"], [12, "Nota de débito C"],
];

export type ComprobanteItem = {
  id: number;
  descripcion: string;
  centro_costo: number;
  centro_costo_codigo: string;
  rubro: number | null;
  rubro_nombre: string | null;
  subrubro: number | null;
  subrubro_nombre: string | null;
  neto: string;
  alicuota_iva: string;
  iva: string;
};

export type Comprobante = {
  id: number;
  sentido: "C" | "V";
  sentido_nombre: string;
  tipo: number;
  tipo_nombre: string;
  letra: string;
  signo: 1 | -1;
  numero_formateado: string;
  fecha: string;
  tercero: number;
  tercero_razon_social: string;
  tercero_cuit: string;
  neto_gravado: string;
  no_gravado: string;
  exento: string;
  iva: string;
  percepciones: string;
  total: string;
  estado: "VIGENTE" | "ANULADO";
  estado_nombre: string;
  motivo_anulacion: string;
  items: ComprobanteItem[];
};
