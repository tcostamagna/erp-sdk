"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { useUsuario } from "@/components/Shell";
import { api, listar, mensajesDeError } from "@/lib/api";
import { dinero, num } from "@/lib/formato";
import type { CentroCosto, Comprobante } from "@/lib/tipos";

export default function ComprobantesPage() {
  const { puede } = useUsuario();
  const router = useRouter();
  const [comprobantes, setComprobantes] = useState<Comprobante[]>([]);
  const [total, setTotal] = useState(0);
  const [centros, setCentros] = useState<CentroCosto[]>([]);
  const [filtro, setFiltro] = useState({ sentido: "", estado: "VIGENTE", centro_costo: "", fecha_desde: "", fecha_hasta: "", search: "" });
  const [anulando, setAnulando] = useState<{ id: number; motivo: string } | null>(null);
  const [errores, setErrores] = useState<string[]>([]);

  const cargar = useCallback(() => {
    listar<Comprobante>("administracion/comprobantes", { ...filtro, ordering: "-fecha" })
      .then((p) => { setComprobantes(p.results); setTotal(p.count); })
      .catch((e) => setErrores(mensajesDeError(e)));
  }, [filtro]);

  useEffect(() => {
    const t = setTimeout(cargar, 250);
    return () => clearTimeout(t);
  }, [cargar]);

  useEffect(() => {
    listar<CentroCosto>("maestros/centros-costo").then((p) => setCentros(p.results)).catch(() => undefined);
  }, []);

  async function anular() {
    if (!anulando) return;
    setErrores([]);
    try {
      await api(`administracion/comprobantes/${anulando.id}/anular`, "POST", { motivo: anulando.motivo });
      setAnulando(null);
      cargar();
    } catch (err) {
      setErrores(mensajesDeError(err));
    }
  }

  const f = (campo: keyof typeof filtro) => (e: { target: { value: string } }) => setFiltro((x) => ({ ...x, [campo]: e.target.value }));

  return (
    <>
      <h1>Comprobantes</h1>
      <p className="sub">{total} comprobantes. No se editan ni se borran: se anulan con motivo y se vuelven a cargar.</p>

      <div className="fila">
        <label>Circuito
          <select value={filtro.sentido} onChange={f("sentido")}>
            <option value="">Todos</option><option value="C">Compras</option><option value="V">Ventas</option>
          </select>
        </label>
        <label>Estado
          <select value={filtro.estado} onChange={f("estado")}>
            <option value="">Todos</option><option value="VIGENTE">Vigentes</option><option value="ANULADO">Anulados</option>
          </select>
        </label>
        <label>Centro de costo
          <select value={filtro.centro_costo} onChange={f("centro_costo")}>
            <option value="">Todos</option>
            {centros.map((c) => <option key={c.id} value={c.id}>{c.codigo}</option>)}
          </select>
        </label>
        <label>Desde<input type="date" value={filtro.fecha_desde} onChange={f("fecha_desde")} /></label>
        <label>Hasta<input type="date" value={filtro.fecha_hasta} onChange={f("fecha_hasta")} /></label>
        <label style={{ flex: 1, minWidth: 200 }}>Tercero<input value={filtro.search} onChange={f("search")} placeholder="Razón social o CUIT" /></label>
        {puede("administracion.add_comprobante") && <button onClick={() => router.push("/administracion/comprobantes/nuevo")}>Cargar comprobante</button>}
      </div>

      {anulando && (
        <div className="caja">
          <label>Motivo de la anulación<input value={anulando.motivo} onChange={(e) => setAnulando({ ...anulando, motivo: e.target.value })} autoFocus /></label>
          <div className="acciones">
            <button className="sec" onClick={() => setAnulando(null)}>Cancelar</button>
            <button className="peligro" onClick={anular}>Confirmar anulación</button>
          </div>
        </div>
      )}
      {errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}

      <div className="tabla">
        <table>
          <thead>
            <tr><th>Fecha</th><th>Tipo</th><th>Número</th><th>Tercero</th><th>Centro(s)</th><th className="n">Neto</th><th className="n">IVA</th><th className="n">Total</th><th>Estado</th><th /></tr>
          </thead>
          <tbody>
            {comprobantes.map((c) => {
              const centrosItem = Array.from(new Set(c.items.map((i) => i.centro_costo_codigo))).join(", ");
              const s = c.signo;
              return (
                <tr key={c.id}>
                  <td className="mono">{c.fecha}</td>
                  <td><span className="tag">{c.sentido_nombre}</span> {c.tipo_nombre}</td>
                  <td className="mono">{c.numero_formateado}</td>
                  <td>{c.tercero_razon_social}</td>
                  <td>{centrosItem}</td>
                  <td className={`n ${s < 0 ? "neg" : ""}`}>{dinero(num(c.neto_gravado) * s)}</td>
                  <td className="n">{dinero(num(c.iva) * s)}</td>
                  <td className={`n ${s < 0 ? "neg" : ""}`}>{dinero(num(c.total) * s)}</td>
                  <td>{c.estado === "VIGENTE" ? <span className="tag">Vigente</span> : <span className="tag off" title={c.motivo_anulacion}>Anulado</span>}</td>
                  <td>{c.estado === "VIGENTE" && puede("administracion.anular_comprobante") && (
                    <button className="sec chico" onClick={() => setAnulando({ id: c.id, motivo: "" })}>Anular</button>
                  )}</td>
                </tr>
              );
            })}
            {!comprobantes.length && <tr><td colSpan={10} className="vacio">No hay comprobantes con estos filtros.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  );
}
