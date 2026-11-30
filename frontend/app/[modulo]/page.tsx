import { notFound, redirect } from "next/navigation";

import { moduloPorClave } from "@/lib/modulos";

// /maestros → primera función disponible del módulo (o la primera, si ninguna está lista).
export default async function ModuloPage({ params }: { params: Promise<{ modulo: string }> }) {
  const { modulo: clave } = await params;
  const modulo = moduloPorClave(clave);
  if (!modulo) notFound();
  const destino = modulo.funciones.find((f) => f.disponible) ?? modulo.funciones[0];
  redirect(destino.ruta);
}
