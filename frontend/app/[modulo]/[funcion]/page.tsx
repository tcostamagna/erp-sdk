import { notFound } from "next/navigation";

import { moduloPorClave } from "@/lib/modulos";

// Funciones todavía no construidas: muestran su alcance previsto.
export default async function FuncionPendiente({ params }: { params: Promise<{ modulo: string; funcion: string }> }) {
  const { modulo: clave, funcion: slug } = await params;
  const modulo = moduloPorClave(clave);
  const funcion = modulo?.funciones.find((f) => f.ruta === `/${clave}/${slug}`);
  if (!modulo || !funcion) notFound();
  return (
    <>
      <h1>{funcion.nombre}</h1>
      <p className="sub">{modulo.nombre} · próxima etapa</p>
      <div className="caja">{funcion.alcance ?? "Alcance a definir."}</div>
    </>
  );
}
