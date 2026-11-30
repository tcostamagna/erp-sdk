"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";

import { useUsuario } from "@/components/Shell";
import { api, listar, mensajesDeError } from "@/lib/api";
import { cuit as fmtCuit } from "@/lib/formato";
import { CONDICIONES_IVA, type CondicionIVA, type Rubro, type Tercero } from "@/lib/tipos";

type Borrador = Partial<Tercero> & { id?: number };

const VACIO: Borrador = { cuit: "", razon_social: "", condicion_iva: "RI", es_cliente: false, es_proveedor: true,
  provincia: "", email: "", telefono: "", cbu: "", rubro_default: null, subrubro_default: null, activo: true };

export default function TercerosPage() {
  const { puede } = useUsuario();
  const [terceros, setTerceros] = useState<Tercero[]>([]);
  const [rubros, setRubros] = useState<Rubro[]>([]);
  const [busqueda, setBusqueda] = useState("");
  const [rol, setRol] = useState("");
  const [borrador, setBorrador] = useState<Borrador | null>(null);
  const [errores, setErrores] = useState<string[]>([]);

  const cargar = useCallback(() => {
    const params: Record<string, string | undefined> = { search: busqueda || undefined, ordering: "razon_social" };
    if (rol) params[rol] = "true";
    listar<Tercero>("maestros/terceros", params).then((p) => setTerceros(p.results)).catch((e) => setErrores(mensajesDeError(e)));
  }, [busqueda, rol]);

  useEffect(() => {
    const t = setTimeout(cargar, 250);
    return () => clearTimeout(t);
  }, [cargar]);

  useEffect(() => {
    api<Rubro[]>("maestros/rubros").then(setRubros).catch(() => undefined);
  }, []);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    if (!borrador) return;
    setErrores([]);
    try {
      if (borrador.id) await api(`maestros/terceros/${borrador.id}`, "PATCH", borrador);
      else await api("maestros/terceros", "POST", borrador);
      setBorrador(null);
      cargar();
    } catch (err) {
      setErrores(mensajesDeError(err));
    }
  }

  const set = (campo: keyof Tercero, valor: unknown) => setBorrador((b) => ({ ...b, [campo]: valor }) as Borrador);
  const subrubros = rubros.find((r) => r.id === borrador?.rubro_default)?.subrubros ?? [];
  const editable = puede("maestros.add_tercero") || puede("maestros.change_tercero");

  return (
    <>
      <h1>Terceros</h1>
      <p className="sub">Maestro único de clientes y proveedores: un CUIT, una condición IVA. No se borran, se inactivan.</p>

      <div className="fila">
        <label style={{ flex: 1, minWidth: 220 }}>
          Buscar
          <input value={busqueda} onChange={(e) => setBusqueda(e.target.value)} placeholder="Razón social o CUIT" />
        </label>
        <label>
          Rol
          <select value={rol} onChange={(e) => setRol(e.target.value)}>
            <option value="">Todos</option>
            <option value="es_cliente">Clientes</option>
            <option value="es_proveedor">Proveedores</option>
          </select>
        </label>
        {puede("maestros.add_tercero") && <button onClick={() => { setErrores([]); setBorrador({ ...VACIO }); }}>Nuevo tercero</button>}
      </div>

      {borrador && (
        <form className="caja" onSubmit={guardar}>
          <h2 style={{ marginTop: 0 }}>{borrador.id ? "Editar tercero" : "Nuevo tercero"}</h2>
          <div className="grilla">
            <label>CUIT<input value={borrador.cuit ?? ""} onChange={(e) => set("cuit", e.target.value)} placeholder="30-12345678-9" required /></label>
            <label style={{ gridColumn: "span 2" }}>Razón social<input value={borrador.razon_social ?? ""} onChange={(e) => set("razon_social", e.target.value)} required /></label>
            <label>Condición IVA
              <select value={borrador.condicion_iva} onChange={(e) => set("condicion_iva", e.target.value as CondicionIVA)}>
                {Object.entries(CONDICIONES_IVA).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
            </label>
            <label>Provincia<input value={borrador.provincia ?? ""} onChange={(e) => set("provincia", e.target.value)} /></label>
            <label>Email<input type="email" value={borrador.email ?? ""} onChange={(e) => set("email", e.target.value)} /></label>
            <label>Teléfono / WhatsApp<input value={borrador.telefono ?? ""} onChange={(e) => set("telefono", e.target.value)} /></label>
            <label>CBU<input value={borrador.cbu ?? ""} onChange={(e) => set("cbu", e.target.value)} inputMode="numeric" /></label>
            <label>Rubro por defecto
              <select value={borrador.rubro_default ?? ""} onChange={(e) => { set("rubro_default", e.target.value ? Number(e.target.value) : null); set("subrubro_default", null); }}>
                <option value="">—</option>
                {rubros.map((r) => <option key={r.id} value={r.id}>{r.nombre}</option>)}
              </select>
            </label>
            <label>Subrubro por defecto
              <select value={borrador.subrubro_default ?? ""} onChange={(e) => set("subrubro_default", e.target.value ? Number(e.target.value) : null)} disabled={!subrubros.length}>
                <option value="">{subrubros.length ? "—" : "n/a"}</option>
                {subrubros.map((s) => <option key={s.id} value={s.id}>{s.nombre}</option>)}
              </select>
            </label>
          </div>
          <div className="fila" style={{ marginTop: 12 }}>
            <label className="check"><input type="checkbox" checked={!!borrador.es_cliente} onChange={(e) => set("es_cliente", e.target.checked)} />Cliente</label>
            <label className="check"><input type="checkbox" checked={!!borrador.es_proveedor} onChange={(e) => set("es_proveedor", e.target.checked)} />Proveedor</label>
            <label className="check"><input type="checkbox" checked={borrador.activo !== false} onChange={(e) => set("activo", e.target.checked)} />Activo</label>
          </div>
          {errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}
          <div className="acciones">
            <button type="button" className="sec" onClick={() => setBorrador(null)}>Cancelar</button>
            <button type="submit">Guardar</button>
          </div>
        </form>
      )}

      {!borrador && errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}

      <div className="tabla">
        <table>
          <thead>
            <tr><th>Razón social</th><th>CUIT</th><th>Condición IVA</th><th>Rol</th><th>Rubro por defecto</th><th>Estado</th><th /></tr>
          </thead>
          <tbody>
            {terceros.map((t) => (
              <tr key={t.id}>
                <td><b>{t.razon_social}</b></td>
                <td className="mono">{fmtCuit(t.cuit)}</td>
                <td>{t.condicion_iva_nombre}</td>
                <td>{t.es_cliente && <span className="tag">Cliente</span>} {t.es_proveedor && <span className="tag">Proveedor</span>}</td>
                <td>{t.rubro_default_nombre ? `${t.rubro_default_nombre}${t.subrubro_default_nombre ? " › " + t.subrubro_default_nombre : ""}` : "—"}</td>
                <td>{t.activo ? <span className="tag">Activo</span> : <span className="tag off">Inactivo</span>}</td>
                <td>{editable && <button className="sec chico" onClick={() => { setErrores([]); setBorrador({ ...t }); }}>Editar</button>}</td>
              </tr>
            ))}
            {!terceros.length && <tr><td colSpan={7} className="vacio">Sin terceros para mostrar.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  );
}
