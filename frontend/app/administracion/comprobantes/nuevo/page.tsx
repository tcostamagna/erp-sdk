"use client";

import { useEffect, useMemo, useState, type FormEvent } from "react";

import { api, listar, mensajesDeError } from "@/lib/api";
import { dinero, num } from "@/lib/formato";
import { CONDICIONES_IVA, TIPOS_COMPROBANTE, type CentroCosto, type Comprobante, type Rubro, type Tercero } from "@/lib/tipos";

type Item = { descripcion: string; centro_costo: string; rubro: string; subrubro: string; neto: string; alicuota_iva: string };

const itemVacio = (base?: Item): Item => ({
  descripcion: "", neto: "",
  centro_costo: base?.centro_costo ?? "", rubro: base?.rubro ?? "", subrubro: base?.subrubro ?? "", alicuota_iva: base?.alicuota_iva ?? "21",
});

const hoy = () => new Date().toISOString().slice(0, 10);

// Solo para mostrar al usuario. El cálculo y las validaciones que valen son las de Django.
function letraSugerida(sentido: string, condicion?: string) {
  if (!condicion) return null;
  if (sentido === "C") return ({ RI: "A", MT: "C", EX: "C" } as Record<string, string>)[condicion] ?? null;
  return condicion === "RI" ? "A" : "B";
}

export default function NuevoComprobantePage() {
  const [terceros, setTerceros] = useState<Tercero[]>([]);
  const [centros, setCentros] = useState<CentroCosto[]>([]);
  const [rubros, setRubros] = useState<Rubro[]>([]);

  const [sentido, setSentido] = useState<"C" | "V">("C");
  const [cab, setCab] = useState({ tipo: "1", punto_venta: "", numero: "", fecha: hoy(), tercero: "", no_gravado: "", total_control: "", observaciones: "" });
  const [percepciones, setPercepciones] = useState({ iva: "", iibb: "" });
  const [items, setItems] = useState<Item[]>([itemVacio()]);
  const [errores, setErrores] = useState<string[]>([]);
  const [guardado, setGuardado] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    listar<Tercero>("maestros/terceros", { activo: "true" }).then((p) => setTerceros(p.results)).catch(() => undefined);
    listar<CentroCosto>("maestros/centros-costo", { activo: "true" }).then((p) => setCentros(p.results)).catch(() => undefined);
    api<Rubro[]>("maestros/rubros").then(setRubros).catch(() => undefined);
  }, []);

  const tercerosFiltrados = terceros.filter((t) => (sentido === "C" ? t.es_proveedor : t.es_cliente));
  const tercero = terceros.find((t) => String(t.id) === cab.tercero);
  const letra = letraSugerida(sentido, tercero?.condicion_iva);

  const totales = useMemo(() => {
    const neto = items.reduce((s, i) => s + num(i.neto), 0);
    const iva = items.reduce((s, i) => s + Math.round(num(i.neto) * num(i.alicuota_iva)) / 100, 0);
    const perc = num(percepciones.iva) + num(percepciones.iibb);
    const total = neto + iva + perc + num(cab.no_gravado);
    return { neto, iva, perc, total, dif: cab.total_control ? num(cab.total_control) - total : null };
  }, [items, percepciones, cab.no_gravado, cab.total_control]);

  function elegirTercero(id: string) {
    setCab((c) => ({ ...c, tercero: id }));
    const t = terceros.find((x) => String(x.id) === id);
    if (t && sentido === "C" && t.rubro_default) {
      setItems((its) => its.map((i) => (i.rubro ? i : { ...i, rubro: String(t.rubro_default), subrubro: t.subrubro_default ? String(t.subrubro_default) : "" })));
    }
  }

  function cambiarItem(n: number, campo: keyof Item, valor: string) {
    setItems((its) => its.map((it, i) => (i !== n ? it : { ...it, [campo]: valor, ...(campo === "rubro" ? { subrubro: "" } : {}) })));
  }

  function reiniciar(nuevoSentido = sentido) {
    setSentido(nuevoSentido);
    setCab({ tipo: "1", punto_venta: "", numero: "", fecha: hoy(), tercero: "", no_gravado: "", total_control: "", observaciones: "" });
    setPercepciones({ iva: "", iibb: "" });
    setItems([itemVacio()]);
    setErrores([]);
  }

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setErrores([]);
    setGuardado(null);
    const perc = [
      ...(num(percepciones.iva) > 0 ? [{ tipo: "PERC_IVA", monto: percepciones.iva }] : []),
      ...(num(percepciones.iibb) > 0 ? [{ tipo: "PERC_IIBB", monto: percepciones.iibb }] : []),
    ];
    try {
      const c = await api<Comprobante>("administracion/comprobantes", "POST", {
        sentido,
        tipo: Number(cab.tipo),
        punto_venta: Number(cab.punto_venta),
        numero: Number(cab.numero),
        fecha: cab.fecha,
        tercero: cab.tercero ? Number(cab.tercero) : null,
        no_gravado: cab.no_gravado || "0",
        total_control: cab.total_control || null,
        observaciones: cab.observaciones,
        percepciones: perc,
        items: items
          .filter((i) => num(i.neto) !== 0 || i.centro_costo)
          .map((i) => ({
            descripcion: i.descripcion,
            centro_costo: i.centro_costo ? Number(i.centro_costo) : null,
            rubro: sentido === "C" && i.rubro ? Number(i.rubro) : null,
            subrubro: sentido === "C" && i.subrubro ? Number(i.subrubro) : null,
            neto: i.neto || "0",
            alicuota_iva: i.alicuota_iva,
          })),
      });
      setGuardado(`${c.tipo_nombre} ${c.numero_formateado} guardada · total ${dinero(c.total)}`);
      reiniciar();
    } catch (err) {
      setErrores(mensajesDeError(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <>
      <h1>Cargar comprobante</h1>
      <p className="sub">Cabecera, imputación por ítem a centro de costo y rubro, y control contra el total impreso.</p>
      {guardado && <div className="ok">{guardado}</div>}

      <form onSubmit={guardar}>
        <div className="caja">
          <div className="fila">
            <button type="button" className={sentido === "C" ? "" : "sec"} onClick={() => reiniciar("C")}>Compra (factura de proveedor)</button>
            <button type="button" className={sentido === "V" ? "" : "sec"} onClick={() => reiniciar("V")}>Venta (factura emitida)</button>
          </div>
          <div className="grilla">
            <label>Tipo
              <select value={cab.tipo} onChange={(e) => setCab({ ...cab, tipo: e.target.value })}>
                {TIPOS_COMPROBANTE.map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
            </label>
            <label>Punto de venta<input inputMode="numeric" maxLength={5} value={cab.punto_venta} onChange={(e) => setCab({ ...cab, punto_venta: e.target.value })} required /></label>
            <label>Número<input inputMode="numeric" maxLength={8} value={cab.numero} onChange={(e) => setCab({ ...cab, numero: e.target.value })} required /></label>
            <label>Fecha<input type="date" value={cab.fecha} onChange={(e) => setCab({ ...cab, fecha: e.target.value })} required /></label>
            <label style={{ gridColumn: "1 / -1" }}>{sentido === "C" ? "Proveedor" : "Cliente"}
              <select value={cab.tercero} onChange={(e) => elegirTercero(e.target.value)} required>
                <option value="">Elegí…</option>
                {tercerosFiltrados.map((t) => <option key={t.id} value={t.id}>{t.razon_social} · {t.cuit}</option>)}
              </select>
              {tercero && letra && <span className="hint">{CONDICIONES_IVA[tercero.condicion_iva]} → corresponde letra <b>{letra}</b>.</span>}
            </label>
          </div>
        </div>

        <div className="caja">
          <h2 style={{ marginTop: 0 }}>Ítems e imputación</h2>
          <div className="tabla" style={{ border: 0 }}>
            <table>
              <thead>
                <tr>
                  <th>Descripción</th><th>Centro de costo</th>
                  {sentido === "C" && <><th>Rubro</th><th>Subrubro</th></>}
                  <th className="n">Neto</th><th>IVA %</th><th />
                </tr>
              </thead>
              <tbody>
                {items.map((it, n) => {
                  const subs = rubros.find((r) => String(r.id) === it.rubro)?.subrubros ?? [];
                  return (
                    <tr key={n}>
                      <td><input value={it.descripcion} onChange={(e) => cambiarItem(n, "descripcion", e.target.value)} /></td>
                      <td>
                        <select value={it.centro_costo} onChange={(e) => cambiarItem(n, "centro_costo", e.target.value)}>
                          <option value="">—</option>
                          {centros.map((c) => <option key={c.id} value={c.id}>{c.codigo}</option>)}
                        </select>
                      </td>
                      {sentido === "C" && (
                        <>
                          <td>
                            <select value={it.rubro} onChange={(e) => cambiarItem(n, "rubro", e.target.value)}>
                              <option value="">—</option>
                              {rubros.map((r) => <option key={r.id} value={r.id}>{r.nombre}</option>)}
                            </select>
                          </td>
                          <td>
                            <select value={it.subrubro} onChange={(e) => cambiarItem(n, "subrubro", e.target.value)} disabled={!subs.length}>
                              <option value="">{subs.length ? "—" : "n/a"}</option>
                              {subs.map((s) => <option key={s.id} value={s.id}>{s.nombre}</option>)}
                            </select>
                          </td>
                        </>
                      )}
                      <td><input type="number" step="0.01" value={it.neto} onChange={(e) => cambiarItem(n, "neto", e.target.value)} style={{ textAlign: "right", minWidth: 110 }} /></td>
                      <td>
                        <select value={it.alicuota_iva} onChange={(e) => cambiarItem(n, "alicuota_iva", e.target.value)}>
                          {["21", "10.5", "27", "0"].map((a) => <option key={a} value={a}>{a.replace(".", ",")}</option>)}
                        </select>
                      </td>
                      <td>{items.length > 1 && <button type="button" className="sec chico" onClick={() => setItems(items.filter((_, i) => i !== n))} aria-label="Quitar ítem">×</button>}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <button type="button" className="sec chico" style={{ marginTop: 8 }} onClick={() => setItems([...items, itemVacio(items[items.length - 1])])}>
            + Agregar ítem (prorratear entre obras o rubros)
          </button>
        </div>

        <div className="caja">
          <div className="grilla">
            <label>No gravado / exento<input type="number" step="0.01" value={cab.no_gravado} onChange={(e) => setCab({ ...cab, no_gravado: e.target.value })} /></label>
            <label>Percepción IVA<input type="number" step="0.01" value={percepciones.iva} onChange={(e) => setPercepciones({ ...percepciones, iva: e.target.value })} /></label>
            <label>Percepción IIBB<input type="number" step="0.01" value={percepciones.iibb} onChange={(e) => setPercepciones({ ...percepciones, iibb: e.target.value })} /></label>
            <label>Total según comprobante (control)<input type="number" step="0.01" value={cab.total_control} onChange={(e) => setCab({ ...cab, total_control: e.target.value })} placeholder="Opcional" /></label>
          </div>
          <div className="totales" style={{ marginTop: 16 }}>
            <span>Neto gravado</span><span className="n">{dinero(totales.neto)}</span>
            <span>IVA</span><span className="n">{dinero(totales.iva)}</span>
            <span>No gravado</span><span className="n">{dinero(num(cab.no_gravado))}</span>
            <span>Percepciones</span><span className="n">{dinero(totales.perc)}</span>
            <span className="grande">Total</span><span className="n grande">{dinero(totales.total)}</span>
            {totales.dif !== null && (<><span>Diferencia vs comprobante</span><span className={`n ${Math.abs(totales.dif) > 1 ? "neg" : ""}`}>{dinero(totales.dif)}</span></>)}
          </div>
          <p className="hint">Los totales de esta pantalla son orientativos; el cálculo que se guarda lo hace el servidor.</p>
        </div>

        {errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}
        <div className="acciones">
          <button type="button" className="sec" onClick={() => reiniciar()}>Limpiar</button>
          <button type="submit" disabled={enviando}>{enviando ? "Guardando…" : "Guardar comprobante"}</button>
        </div>
      </form>
    </>
  );
}
