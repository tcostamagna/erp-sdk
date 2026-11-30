"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { api, mensajesDeError } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [usuario, setUsuario] = useState("");
  const [clave, setClave] = useState("");
  const [errores, setErrores] = useState<string[]>([]);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    // Recibe la cookie csrftoken antes de enviar el login.
    api("auth/csrf").catch(() => undefined);
  }, []);

  async function ingresar(e: FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setErrores([]);
    try {
      await api("auth/login", "POST", { usuario, clave });
      router.replace("/");
    } catch (err) {
      setErrores(mensajesDeError(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <main className="login">
      <h1>SDK Ingeniería · ERP</h1>
      <p className="sub">Ingresá con tu usuario.</p>
      <form className="caja" onSubmit={ingresar}>
        <div className="grilla" style={{ gridTemplateColumns: "1fr" }}>
          <label>
            Usuario
            <input value={usuario} onChange={(e) => setUsuario(e.target.value)} autoComplete="username" required autoFocus />
          </label>
          <label>
            Clave
            <input type="password" value={clave} onChange={(e) => setClave(e.target.value)} autoComplete="current-password" required />
          </label>
        </div>
        {errores.length > 0 && <ul className="errores">{errores.map((m) => <li key={m}>{m}</li>)}</ul>}
        <div className="acciones">
          <button type="submit" disabled={enviando}>{enviando ? "Ingresando…" : "Ingresar"}</button>
        </div>
      </form>
    </main>
  );
}
