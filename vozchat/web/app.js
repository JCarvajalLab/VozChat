(() => {
  const tokenMeta = document.querySelector('meta[name="vozchat-token"]');
  const token = tokenMeta ? tokenMeta.getAttribute("content") : "";

  const textoInput = document.getElementById("texto-input");
  const contador = document.getElementById("contador-caracteres");
  const btnHablar = document.getElementById("btn-hablar");
  const btnDetener = document.getElementById("btn-detener");
  const feedback = document.getElementById("feedback-msg");
  const selectVoz = document.getElementById("select-voz");
  const rangeVelocidad = document.getElementById("range-velocidad");
  const valVelocidad = document.getElementById("val-velocidad");
  const rangeVolumen = document.getElementById("range-volumen");
  const valVolumen = document.getElementById("val-volumen");
  const selectMonitor = document.getElementById("select-monitor");
  const listaHistorial = document.getElementById("lista-historial");
  const btnLimpiarHistorial = document.getElementById("btn-limpiar-historial");
  const listaDiag = document.getElementById("lista-diagnostico");
  const btnRevisar = document.getElementById("btn-revisar");
  const btnProbar = document.getElementById("btn-probar");
  const meterFill = document.getElementById("meter-fill");
  const meterValor = document.getElementById("meter-valor");
  const alertaCritica = document.getElementById("alerta-critica");
  const alertaCriticaTexto = document.getElementById("alerta-critica-texto");
  const btnEstadoPill = document.getElementById("btn-estado-pill");
  const estadoPillTexto = document.getElementById("estado-pill-texto");
  const panelEstado = document.getElementById("panel-estado");

  let maxCaracteres = 500;

  async function api(ruta, opciones = {}) {
    const headers = {
      "Content-Type": "application/json",
      "X-VozChat-Token": token,
      ...(opciones.headers || {}),
    };
    const resp = await fetch(ruta, { ...opciones, headers });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      throw new Error(data.detail || `Error ${resp.status}`);
    }
    return data;
  }

  function mostrarFeedback(mensaje, esError = false) {
    feedback.textContent = mensaje;
    feedback.classList.toggle("error", esError);
  }

  function actualizarContador() {
    contador.textContent = `${textoInput.value.length} / ${maxCaracteres}`;
  }

  function renderHistorial(items) {
    listaHistorial.innerHTML = "";
    if (!items || items.length === 0) {
      const li = document.createElement("li");
      li.className = "empty-state";
      li.textContent = "Aún no has enviado mensajes.";
      listaHistorial.appendChild(li);
      return;
    }
    for (const item of items) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "history-item";
      const textoSpan = document.createElement("span");
      textoSpan.textContent = item.texto;
      const metaSpan = document.createElement("span");
      metaSpan.className = "history-meta";
      metaSpan.textContent = `${item.hora} · ${item.voz}`;
      btn.appendChild(textoSpan);
      btn.appendChild(metaSpan);
      btn.addEventListener("click", () => enviarTexto(item.texto));
      li.appendChild(btn);
      listaHistorial.appendChild(li);
    }
  }

  function renderDiagnostico(diag) {
    listaDiag.innerHTML = "";
    const tieneAmarillo = diag.items.some((i) => i.estado === "amarillo");

    btnEstadoPill.className = "status-pill";
    if (diag.tiene_criticos) {
      btnEstadoPill.classList.add("status-rojo");
      estadoPillTexto.textContent = "Revisar VB-Cable / TTS";
      alertaCritica.classList.remove("hidden");
      const rojo = diag.items.find((i) => i.estado === "rojo");
      alertaCriticaTexto.textContent = rojo ? rojo.mensaje : "Hay un problema de audio.";
    } else if (tieneAmarillo) {
      btnEstadoPill.classList.add("status-amarillo");
      estadoPillTexto.textContent = "Salida alternativa";
      alertaCritica.classList.add("hidden");
    } else {
      btnEstadoPill.classList.add("status-verde");
      estadoPillTexto.textContent = "Todo listo";
      alertaCritica.classList.add("hidden");
    }

    for (const item of diag.items) {
      const li = document.createElement("li");
      li.className = `diag-item estado-${item.estado}`;

      const titulo = document.createElement("div");
      titulo.className = "diag-title";
      titulo.textContent = item.titulo;

      const msg = document.createElement("div");
      msg.className = "diag-msg";
      msg.textContent = item.mensaje;

      li.appendChild(titulo);
      li.appendChild(msg);

      if (item.accion === "descargar_vbcable" && item.url) {
        const link = document.createElement("a");
        link.href = item.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.className = "btn btn-primary btn-sm diag-action";
        link.textContent = "Descargar VB-Cable";
        li.appendChild(link);
      } else if (item.accion === "usar_cable_input") {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-primary btn-sm diag-action";
        btn.textContent = "Usar CABLE Input";
        btn.addEventListener("click", async () => {
          try {
            await api("/api/config", {
              method: "POST",
              body: JSON.stringify({ usar_cable_input: true }),
            });
            await cargarEstado(false);
          } catch (err) {
            mostrarFeedback(err.message, true);
          }
        });
        li.appendChild(btn);
      }

      listaDiag.appendChild(li);
    }
  }

  function renderMonitor(dispositivos, monitorId) {
    selectMonitor.innerHTML = "";
    const optOff = document.createElement("option");
    optOff.value = "";
    optOff.textContent = "Desactivado";
    selectMonitor.appendChild(optOff);

    for (const dev of dispositivos) {
      if (dev.es_vb_cable || dev.es_virtual) continue;
      const opt = document.createElement("option");
      opt.value = String(dev.indice);
      opt.textContent = dev.es_predeterminado
        ? `${dev.nombre} (Principal de Windows)`
        : dev.nombre;
      if (monitorId !== null && dev.indice === monitorId) {
        opt.selected = true;
      }
      selectMonitor.appendChild(opt);
    }
  }

  async function cargarVoces(vozActual) {
    try {
      const data = await api("/api/voces");
      selectVoz.innerHTML = "";
      for (const voz of data.voces) {
        const opt = document.createElement("option");
        opt.value = voz.nombre;
        opt.textContent = `${voz.nombre} (${voz.idioma})`;
        if (voz.nombre === vozActual) opt.selected = true;
        selectVoz.appendChild(opt);
      }
    } catch {
      selectVoz.innerHTML = "";
      const opt = document.createElement("option");
      opt.value = vozActual;
      opt.textContent = vozActual;
      selectVoz.appendChild(opt);
    }
  }

  async function cargarEstado(revisarTts = false) {
    const data = await api(`/api/estado?revisar_tts=${revisarTts}`);
    maxCaracteres = data.config.max_text_length;
    textoInput.maxLength = maxCaracteres;
    actualizarContador();

    rangeVelocidad.value = String(data.config.velocidad);
    valVelocidad.textContent = `${Number(data.config.velocidad).toFixed(2).replace(/\.00$/, ".0")}x`;
    const volPct = Math.round(data.config.volumen * 100);
    rangeVolumen.value = String(volPct);
    valVolumen.textContent = `${volPct}%`;

    renderMonitor(data.dispositivos, data.config.monitor_id);
    renderDiagnostico(data.diagnostico);
    renderHistorial(data.historial);
    if (selectVoz.options.length === 0) {
      await cargarVoces(data.config.voz);
    }
  }

  async function enviarTexto(textoOpcional = null) {
    const texto = (textoOpcional !== null ? textoOpcional : textoInput.value).trim();
    if (!texto) {
      mostrarFeedback("Escribe un mensaje antes de hablar.", true);
      return;
    }
    try {
      mostrarFeedback("Generando voz...");
      const data = await api("/api/hablar", {
        method: "POST",
        body: JSON.stringify({ texto }),
      });
      if (textoOpcional === null) {
        textoInput.value = "";
        actualizarContador();
      }
      renderHistorial(data.historial);
      mostrarFeedback("Reproduciendo por VB-Cable.");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  textoInput.addEventListener("input", actualizarContador);
  textoInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      enviarTexto();
    }
  });

  btnHablar.addEventListener("click", () => enviarTexto());
  btnDetener.addEventListener("click", async () => {
    await api("/api/detener", { method: "POST" });
    mostrarFeedback("Reproducción detenida.");
  });

  selectVoz.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ voz: selectVoz.value }),
    });
  });

  rangeVelocidad.addEventListener("input", () => {
    valVelocidad.textContent = `${Number(rangeVelocidad.value).toFixed(2).replace(/\.00$/, ".0")}x`;
  });
  rangeVelocidad.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ velocidad: Number(rangeVelocidad.value) }),
    });
  });

  rangeVolumen.addEventListener("input", () => {
    valVolumen.textContent = `${rangeVolumen.value}%`;
  });
  rangeVolumen.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ volumen: Number(rangeVolumen.value) / 100 }),
    });
  });

  selectMonitor.addEventListener("change", async () => {
    const val = selectMonitor.value;
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify(
        val === "" ? { desactivar_monitor: true } : { monitor_id: Number(val) }
      ),
    });
    await cargarEstado(false);
  });

  btnLimpiarHistorial.addEventListener("click", async () => {
    await api("/api/historial", { method: "DELETE" });
    renderHistorial([]);
  });

  btnRevisar.addEventListener("click", () => cargarEstado(true));
  btnEstadoPill.addEventListener("click", () => {
    panelEstado.scrollIntoView({ behavior: "smooth" });
  });

  btnProbar.addEventListener("click", async () => {
    try {
      mostrarFeedback("Enviando audio de prueba...");
      const data = await api("/api/probar", { method: "POST" });
      const pct = Math.round((data.nivel || 0) * 100);
      meterFill.style.width = `${pct}%`;
      meterValor.textContent = `${pct}%`;
      mostrarFeedback("Prueba enviada por VB-Cable.");
      setTimeout(() => {
        meterFill.style.width = "0%";
        meterValor.textContent = "0%";
      }, 2200);
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  });

  cargarEstado(true).catch((err) => mostrarFeedback(err.message, true));
})();
