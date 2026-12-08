export async function solicitar(ruta, { metodo = "GET", datos } = {}) {
  const opciones = {
    method: metodo,
    headers: { Accept: "application/json" },
  };
  if (datos !== undefined) {
    opciones.headers["Content-Type"] = "application/json";
    opciones.body = JSON.stringify(datos);
  }

  let respuesta;
  try {
    respuesta = await fetch(ruta, opciones);
  } catch {
    throw new Error("No se pudo conectar con el servidor.");
  }

  if (respuesta.status === 204) {
    return null;
  }

  const contenido = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    const detalle = contenido?.detail;
    if (typeof detalle === "string") {
      throw new Error(detalle);
    }
    if (Array.isArray(detalle) && detalle.length) {
      throw new Error(detalle.map(({ msg }) => msg).join(" "));
    }
    throw new Error("El servidor no pudo completar la solicitud.");
  }
  if (contenido === null) {
    throw new Error("El servidor devolvió una respuesta inesperada.");
  }
  return contenido;
}
