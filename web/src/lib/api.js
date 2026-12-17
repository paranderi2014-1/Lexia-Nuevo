// Cliente HTTP del núcleo multiagente. La URL del servicio llega por entorno
// (VITE_API_URL); sin ella se usa el mismo origen (proxy de desarrollo).
const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');

let token = null;

export function setToken(valor) {
  token = valor;
}

export function getToken() {
  return token;
}

export async function api(ruta, { method = 'GET', body, form } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  let payload;
  if (form) {
    payload = form;
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }

  let respuesta;
  try {
    respuesta = await fetch(`${BASE}${ruta}`, { method, headers, body: payload });
  } catch (error) {
    throw new Error('No se pudo contactar el núcleo multiagente. Verifique que el servicio esté en ejecución.');
  }

  const texto = await respuesta.text();
  let data = null;
  try {
    data = texto ? JSON.parse(texto) : null;
  } catch {
    data = { detail: texto };
  }

  if (!respuesta.ok) {
    const detalle = data?.detail ?? `Error ${respuesta.status}`;
    throw new Error(typeof detalle === 'string' ? detalle : JSON.stringify(detalle));
  }
  return data;
}

export const API_BASE = BASE;
