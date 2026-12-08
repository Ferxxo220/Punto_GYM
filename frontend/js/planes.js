import { solicitar } from "./api.js";

const rutaPlanes = "/api/planes";
const formatoPrecio = new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" });
const listado = document.querySelector("#listado-planes");
const mensaje = document.querySelector("#mensaje-planes");
const botonReintentar = document.querySelector("#reintentar-planes");
const abrir = document.querySelector("#abrir-nuevo-plan");
const dialogo = document.querySelector("#nuevo-plan");
const formulario = document.querySelector("#formulario-plan");
const cerrar = document.querySelector("#cerrar-nuevo-plan");
const cancelar = document.querySelector("#cancelar-nuevo-plan");
const guardar = document.querySelector("#guardar-plan");
const errorPlan = document.querySelector("#error-plan");
let consultaActual = 0;

function estadoListado(texto) {
  const fila = document.createElement("tr");
  const celda = fila.insertCell();
  celda.colSpan = 3;
  celda.className = "tabla-estado";
  celda.textContent = texto;
  listado.replaceChildren(fila);
}

function mostrarPlanes(planes) {
  if (!planes.length) {
    estadoListado("No hay planes registrados.");
    return;
  }

  listado.replaceChildren();
  for (const plan of planes) {
    const fila = listado.insertRow();
    fila.insertCell().textContent = plan.nombre;
    fila.insertCell().textContent = formatoPrecio.format(plan.precio_centavos / 100);
    fila.insertCell().textContent = plan.duracion_dias === 1 ? "1 día" : `${plan.duracion_dias} días`;
  }
}

async function cargarPlanes() {
  const consulta = ++consultaActual;
  botonReintentar.hidden = true;
  estadoListado("Cargando planes…");
  try {
    const planes = await solicitar(rutaPlanes);
    if (consulta === consultaActual) {
      mostrarPlanes(planes);
    }
  } catch (error) {
    if (consulta === consultaActual) {
      estadoListado(`No se pudieron cargar los planes. ${error.message}`);
      botonReintentar.hidden = false;
    }
  }
}

function convertirACentavos(texto) {
  const importe = texto.trim();
  const formato = /^(?:(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?|\.\d{1,2})$/;
  if (!formato.test(importe)) {
    return null;
  }
  const [pesos, fraccion = ""] = importe.replaceAll(",", "").split(".");
  const centavos = Number(pesos + fraccion.padEnd(2, "0"));
  return Number.isSafeInteger(centavos) ? centavos : null;
}

function mostrarError(texto, campo) {
  errorPlan.textContent = texto;
  campo?.focus();
}

function estadoGuardado(enCurso) {
  for (const boton of [guardar, cerrar, cancelar]) {
    boton.disabled = enCurso;
  }
  formulario.setAttribute("aria-busy", String(enCurso));
  guardar.textContent = enCurso ? "Guardando…" : "Guardar plan";
}

abrir.addEventListener("click", () => {
  formulario.reset();
  errorPlan.textContent = "";
  dialogo.showModal();
});

cancelar.addEventListener("click", () => dialogo.close());
cerrar.addEventListener("click", () => dialogo.close());
dialogo.addEventListener("cancel", (evento) => {
  if (guardar.disabled) {
    evento.preventDefault();
  }
});

botonReintentar.addEventListener("click", cargarPlanes);

formulario.addEventListener("input", () => {
  errorPlan.textContent = "";
});

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  if (guardar.disabled) {
    return;
  }

  const { nombre, precio, duracion } = formulario.elements;
  const nombrePlan = nombre.value.trim();
  const centavos = convertirACentavos(precio.value);
  const dias = Number(duracion.value);

  if (!nombrePlan) {
    mostrarError("Escribe el nombre del plan.", nombre);
    return;
  }
  if (centavos === null) {
    mostrarError("Escribe un precio válido en pesos, con hasta dos decimales.", precio);
    return;
  }
  if (!Number.isSafeInteger(dias) || dias < 1) {
    mostrarError("Escribe una duración válida en días completos.", duracion);
    return;
  }

  errorPlan.textContent = "";
  mensaje.textContent = "";
  estadoGuardado(true);
  try {
    await solicitar(rutaPlanes, {
      metodo: "POST",
      datos: { nombre: nombrePlan, precio_centavos: centavos, duracion_dias: dias },
    });
    dialogo.close();
    mensaje.textContent = "Plan guardado";
    await cargarPlanes();
  } catch (error) {
    mostrarError(error.message);
  } finally {
    estadoGuardado(false);
  }
});

cargarPlanes();
