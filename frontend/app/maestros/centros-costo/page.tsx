"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";

import { useUsuario } from "@/components/Shell";
import { api, listar, mensajesDeError } from "@/lib/api";
import { dinero } from "@/lib/formato";
import type { CentroCosto, Tercero, TipoCentro } from "@/lib/tipos";

type Borrador = Partial<CentroCosto>;

const VACIO: Borrador = { codigo: "", nombre: "", tipo: "OBRA", cliente: null, monto_contrato: null,
  fecha_inicio: null, fecha_fin: null, activo: true };

export default function CentrosCostoPage() {
  const { puede } = useUsuario();
  const [centros, setCentros] = useState<CentroCosto[]>([]);
  const [clientes, setClientes] = useState<Tercero[]>([]);
  const [borrador, setBorrador] = useState<Borrador | null>(null);
  const [errores, setErrores] = useState<string[]>([]);

  const cargar = useCallback(() => {
    listar<CentroCosto>("maestros/centros-costo", { ordering: "tipo" })
      .then((p) => setCentros(p.results))
      .catch((e) => setErrores(mensajesDeError(e)));
  }, []);

  useEffect(() => {
    cargar();
    listar<Tercero>("maestros/terceros", { es_cliente: "true", activo: "true" }).then((p) => setClientes(p.results)).catch(() => undefined);
  }, [cargar]);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    if (!borrador) return;
    setErrores([]);
    const cuerpo = { ...borrador, monto_contrato: borrador.monto_contrato || null, fecha_inicio: borrador.fecha_inicio || null, fecha_fin: borrador.fecha_fin || null };
    try {
      if (borrador.id) await api(`maestros/centros-costo/${borrador.id}`, "PATCH", cuerpo);
      else await api("maestros/centros-costo", "POST", cuerpo);
      setBorrador(null);
      cargar();
    } catch (err) {
      setErrores(mensajesDeError(err));
    }
  }

  const set = (campo: keyof CentroCosto, valor: unknown) => setBorrador((b) => ({ ...b, [campo]: valor }) as Borrador);

  return (
    <>
      <h1>Centros de costo</h1>
      <p className="sub">Obra = centro de costo. Estructura y Flota son centros no-obra para imputar indirectos.</p>
      <div className="fila">
        {puede("maestros.add_centrocosto") && <button onClick={() => { setErrores([]); setBorrador({ ...VACIO }); }}>Nuevo centro de costo</button>}
      </div>

      {borrador && (
        <form className="caja" onSubmit={guardar}>
          <h2 style={{ marginTop: 0 }}>{borrador.id ? `Editar ${borrador.codigo}` : "Nuevo centro de costo"}</h2>
          <div className="grilla">
            <label>Código<input value={borrador.codigo ?? ""} onChange={(e) => set("codigo", e.target.value)} maxLength={12} required placeholder="ESANI" /></label>
            <label>Tipo
              <select value={borrador.tipo} onChange={(e) => { set("tipo", e.target.value as TipoCentro); if (e.target.value !== "OBRA") set("cliente", null); }}>
                <option value="OBRA">Obra</option><option value="ESTRUCTURA">Estructura</option><option value="FLOTA">Flota</option>
              </select>
            </label>
            <label style={{ gridColumn: "span 2" }}>Nombre / descripción<input value={borrador.nombre ?? ""} onChange={(e) => set("nombre", e.target.value)} /></label>
            {borrador.tipo === "OBRA" && (
              <>
                <label>Cliente
                  <select value={borrador.cliente ?? ""} onChange={(e) => set("cliente", e.target.value ? Number(e.target.value) : null)}>
                    <option value="">—</option>
                    {clientes.map((c) => <option key={c.id} value={c.id}>{c.razon_social}</option>)}
                  </select>
                </label>
                <label>Contrato neto (ARS)<input type="number" step="0.01" value={borrador.monto_contrato ?? ""} onChange={(e) => set("monto_contrato", e.target.value)} /></label>
              </>
            )}
            <label>Inicio<input type="date" value={borrador.fecha_inicio ?? ""} onChange={(e) => set("fecha_inicio", e.target.value)} /></label>
            <label>Fin<input type="date" value={borrador.fecha_fin ?? ""} onChange={(e) => set("fecha_fin", e.target.value)} /></label>
          </div>
          <label className="check" style={{ marginTop: 12 }}><input type="checkbox" checked={borrador.activo !== false} onChange={(e) => set("activo", e.target.checked)} />Activo (desmarcar al cerrar la obra)</label>
          {errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}
          <div className="acciones">
            <button type="button" className="sec" onClick={() => setBorrador(null)}>Cancelar</button>
            <button type="submit">Guardar</button>
          </div>
        </form>
      )}

      <div className="tabla">
        <table>
          <thead><tr><th>Código</th><th>Nombre</th><th>Tipo</th><th>Cliente</th><th className="n">Contrato neto</th><th>Estado</th><th /></tr></thead>
          <tbody>
            {centros.map((c) => (
              <tr key={c.id}>
                <td><b>{c.codigo}</b></td>
                <td>{c.nombre}</td>
                <td>{c.tipo_nombre}</td>
                <td>{c.cliente_nombre ?? "—"}</td>
                <td className="n">{dinero(c.monto_contrato)}</td>
                <td>{c.activo ? <span className="tag">Activo</span> : <span className="tag off">Cerrado</span>}</td>
                <td>{puede("maestros.change_centrocosto") && <button className="sec chico" onClick={() => { setErrores([]); setBorrador({ ...c }); }}>Editar</button>}</td>
              </tr>
            ))}
            {!centros.length && <tr><td colSpan={7} className="vacio">Sin centros de costo. Corré el seed inicial o creá uno.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  );
}
