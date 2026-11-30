"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

import { api } from "@/lib/api";
import { MODULOS, ubicar } from "@/lib/modulos";
import type { Usuario } from "@/lib/tipos";

const UsuarioContexto = createContext<Usuario | null>(null);

/** Usuario logueado. Usar `puede("administracion.add_comprobante")` para mostrar u ocultar acciones. */
export function useUsuario() {
  const usuario = useContext(UsuarioContexto);
  const puede = (permiso: string) => !!usuario && (usuario.es_superusuario || usuario.permisos.includes(permiso));
  return { usuario, puede };
}

export default function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [cargando, setCargando] = useState(true);
  const enLogin = pathname === "/login";

  useEffect(() => {
    if (enLogin) {
      setCargando(false);
      return;
    }
    api<Usuario>("auth/yo")
      .then(setUsuario)
      .catch(() => router.replace("/login"))
      .finally(() => setCargando(false));
  }, [enLogin, router]);

  if (enLogin) return <>{children}</>;
  if (cargando || !usuario) return <main className="hint">Cargando…</main>;

  const { modulo, funcion } = ubicar(pathname);

  async function salir() {
    await api("auth/logout", "POST").catch(() => undefined);
    router.replace("/login");
  }

  return (
    <UsuarioContexto.Provider value={usuario}>
      <div className="top">
        <header className="barra">
          <b>SDK Ingeniería · ERP</b>
          <nav className="modulos" aria-label="Módulos">
            {MODULOS.map((m) => (
              <Link key={m.clave} href={`/${m.clave}`} className={m === modulo ? "on" : ""}>
                {m.nombre}
              </Link>
            ))}
          </nav>
          <span className="usuario">
            {usuario.nombre}
            <button className="sec chico" style={{ color: "inherit" }} onClick={salir}>
              Salir
            </button>
          </span>
        </header>
        {modulo && (
          <nav className="funciones" aria-label={`Funciones de ${modulo.nombre}`}>
            {modulo.funciones.map((fn) => (
              <Link key={fn.ruta} href={fn.ruta} className={`${fn === funcion ? "on" : ""} ${fn.disponible ? "" : "prox"}`}>
                {fn.nombre}
                {!fn.disponible && <span className="tag off" style={{ marginLeft: 6 }}>próx.</span>}
              </Link>
            ))}
          </nav>
        )}
      </div>
      <main>{children}</main>
    </UsuarioContexto.Provider>
  );
}
