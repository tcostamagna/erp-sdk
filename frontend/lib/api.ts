// Cliente de la API de Django. Toda la lógica de negocio vive en el backend:
// acá solo se envían datos y se muestran los errores que devuelve.

export class ApiError extends Error {
  constructor(public status: number, public datos: unknown) {
    super(`Error ${status}`);
  }
}

function cookie(nombre: string): string | undefined {
  return document.cookie
    .split("; ")
    .find((c) => c.startsWith(nombre + "="))
    ?.split("=")[1];
}

type Metodo = "GET" | "POST" | "PATCH" | "PUT";

export async function api<T>(ruta: string, metodo: Metodo = "GET", cuerpo?: unknown): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (metodo !== "GET") {
    headers["Content-Type"] = "application/json";
    const token = cookie("csrftoken");
    if (token) headers["X-CSRFToken"] = decodeURIComponent(token);
  }
  const r = await fetch(`/api/${ruta}`, {
    method: metodo,
    headers,
    credentials: "same-origin",
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
  });
  if (r.status === 204) return undefined as T;
  const datos = await r.json().catch(() => null);
  if (!r.ok) throw new ApiError(r.status, datos);
  return datos as T;
}

export type Pagina<T> = { count: number; next: string | null; previous: string | null; results: T[] };

/** Trae hasta 1000 registros de una lista paginada (para selectores y tablas chicas). */
export async function listar<T>(ruta: string, params: Record<string, string | undefined> = {}): Promise<Pagina<T>> {
  const q = new URLSearchParams({ page_size: "1000" });
  for (const [k, v] of Object.entries(params)) if (v) q.set(k, v);
  return api<Pagina<T>>(`${ruta}?${q.toString()}`);
}

/** Convierte la respuesta de error de DRF en una lista de mensajes legibles. */
export function mensajesDeError(e: unknown): string[] {
  if (!(e instanceof ApiError)) return ["No se pudo conectar con el servidor."];
  if (e.status === 403) return ["Tu rol no tiene permiso para esta acción."];
  const salida: string[] = [];
  const recorrer = (v: unknown, prefijo = "") => {
    if (typeof v === "string") salida.push(prefijo ? `${prefijo}: ${v}` : v);
    else if (Array.isArray(v)) v.forEach((x) => recorrer(x, prefijo));
    else if (v && typeof v === "object")
      for (const [k, x] of Object.entries(v)) recorrer(x, k === "detail" || k === "non_field_errors" ? prefijo : k);
  };
  recorrer(e.datos);
  return salida.length ? salida : [`Error ${e.status}.`];
}
