const pesos = new Intl.NumberFormat("es-AR", { style: "currency", currency: "ARS", minimumFractionDigits: 2 });

export const dinero = (v: string | number | null | undefined) => (v == null || v === "" ? "—" : pesos.format(Number(v)));

export const cuit = (v: string) => (v.length === 11 ? `${v.slice(0, 2)}-${v.slice(2, 10)}-${v.slice(10)}` : v);

export const num = (v: string | number | null | undefined) => {
  const n = parseFloat(String(v ?? "").replace(",", "."));
  return Number.isFinite(n) ? n : 0;
};
