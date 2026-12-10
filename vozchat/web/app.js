(() => {
  const tokenMeta = document.querySelector('meta[name="vozchat-token"]');
  const token = tokenMeta ? tokenMeta.getAttribute("content") : "";

  const textoInput = document.getElementById("texto-input");
  const synthProgressWrap = document.getElementById("synth-progress-wrap");
  const synthProgressLabel = document.getElementById("synth-progress-label");
  const synthProgressStats = document.getElementById("synth-progress-stats");
  const synthProgressFill = document.getElementById("synth-progress-fill");
  const barraOrtografia = document.getElementById("barra-ortografia");
  const contador = document.getElementById("contador-caracteres");
  const badgeCola = document.getElementById("badge-cola");
  const btnHablar = document.getElementById("btn-hablar");
  const btnDetener = document.getElementById("btn-detener");
  const feedback = document.getElementById("feedback-msg");
  const selectVoz = document.getElementById("select-voz");
  const rangeVolumen = document.getElementById("range-volumen");
  const valVolumen = document.getElementById("val-volumen");
  const selectMonitor = document.getElementById("select-monitor");
  const selectMicrofono = document.getElementById("select-microfono");
  const btnSilenciarMicro = document.getElementById("btn-silenciar-micro");
  const micMeterWrap = document.getElementById("mic-meter-wrap");
  const micMeterFill = document.getElementById("mic-meter-fill");
  const micMeterTexto = document.getElementById("mic-meter-texto");
  const selectQwen = document.getElementById("select-qwen");
  const qwenRefBloque = document.getElementById("qwen-ref-bloque");
  const qwenRefSinTxt = document.getElementById("qwen-ref-sin-txt");
  const btnAgregarQwenTxt = document.getElementById("btn-agregar-qwen-txt");
  const qwenRefPreview = document.getElementById("qwen-ref-preview");
  const qwenRefPreviewTexto = document.getElementById("qwen-ref-preview-texto");
  const btnEditarQwenTxt = document.getElementById("btn-editar-qwen-txt");
  const qwenRefEditor = document.getElementById("qwen-ref-editor");
  const inputQwenRefText = document.getElementById("input-qwen-ref-text");
  const btnGuardarQwenTxt = document.getElementById("btn-guardar-qwen-txt");
  const btnCancelarQwenTxt = document.getElementById("btn-cancelar-qwen-txt");
  const btnAbrirVocesQwen = document.getElementById("btn-abrir-voces-qwen");
  const btnRecargarVocesQwen = document.getElementById("btn-recargar-voces-qwen");
  const qwenHint = document.getElementById("qwen-hint");
  const qwenNoInstalado = document.getElementById("qwen-no-instalado");
  const btnQwenIrEstado = document.getElementById("btn-qwen-ir-estado");
  const grupoQwenControles = document.getElementById("grupo-qwen-controles");
  const grupoVozBase = document.getElementById("grupo-voz-base");
  const chkSiempreVisible = document.getElementById("chk-siempre-visible");
  const badgeAtajo = document.getElementById("badge-atajo");
  const listaFrases = document.getElementById("lista-frases");
  const btnEditarFrases = document.getElementById("btn-editar-frases");
  const editorFrases = document.getElementById("editor-frases");
  const inputNuevaFrase = document.getElementById("input-nueva-frase");
  const btnAgregarFrase = document.getElementById("btn-agregar-frase");
  const btnRestablecerFrases = document.getElementById("btn-restablecer-frases");
  const btnCfgRestablecerFrases = document.getElementById("btn-cfg-restablecer-frases");
  const listaHistorial = document.getElementById("lista-historial");
  const btnLimpiarHistorial = document.getElementById("btn-limpiar-historial");
  const listaDiag = document.getElementById("lista-diagnostico");
  const diagFeedback = document.getElementById("diag-feedback");
  const btnRevisar = document.getElementById("btn-revisar");
  const btnProbar = document.getElementById("btn-probar");
  const meterFill = document.getElementById("meter-fill");
  const meterValor = document.getElementById("meter-valor");
  const alertaCritica = document.getElementById("alerta-critica");
  const alertaCriticaTexto = document.getElementById("alerta-critica-texto");
  const btnDescargarVbCableAlerta = document.getElementById("btn-descargar-vbcable-alerta");
  const btnIrDiagnostico = document.getElementById("btn-ir-diagnostico");
  const bannerActualizacion = document.getElementById("banner-actualizacion");
  const textoActualizacion = document.getElementById("texto-actualizacion");
  const btnDescargarUpdate = document.getElementById("btn-descargar-update");
  const btnCerrarUpdate = document.getElementById("btn-cerrar-update");
  const cfgVersion = document.getElementById("cfg-version");
  const tabTts = document.getElementById("tab-tts");
  const tabQwen = document.getElementById("tab-qwen");
  const tabEstado = document.getElementById("tab-estado");
  const vistaEscribir = document.getElementById("vista-escribir");
  const estadoPillDot = document.getElementById("estado-pill-dot");
  const estadoPillTexto = document.getElementById("estado-pill-texto");
  const panelEstado = document.getElementById("panel-estado");
  const vramResumen = document.getElementById("vram-resumen");
  const vramBarFill = document.getElementById("vram-bar-fill");
  const cardMotorTts = document.getElementById("card-motor-tts");
  const cardMotorQwenStd = document.getElementById("card-motor-qwen-std");
  const cardMotorQwenFast = document.getElementById("card-motor-qwen-fast");
  const badgeMotorTts = document.getElementById("badge-motor-tts");
  const badgeMotorQwenStd = document.getElementById("badge-motor-qwen-std");
  const badgeMotorQwenFast = document.getElementById("badge-motor-qwen-fast");
  const btnMinimizar = document.getElementById("btn-minimizar");
  const btnConfig = document.getElementById("btn-config");
  const btnAyuda = document.getElementById("btn-ayuda");
  const btnCerrarApp = document.getElementById("btn-cerrar-app");
  const modalConfig = document.getElementById("modal-config");
  const btnCfgCerrar = document.getElementById("btn-cfg-cerrar");
  const modalAyuda = document.getElementById("modal-ayuda");
  const btnAyudaCerrar = document.getElementById("btn-ayuda-cerrar");
  const btnFrasesIzq = document.getElementById("btn-frases-izq");
  const btnFrasesDer = document.getElementById("btn-frases-der");
  const btnCfgVoces = document.getElementById("btn-cfg-voces");
  const btnLimpiarCache = document.getElementById("btn-limpiar-cache");
  const btnCfgMinimizar = document.getElementById("btn-cfg-minimizar");
  const btnSalirApp = document.getElementById("btn-salir-app");
  const cfgFeedback = document.getElementById("cfg-feedback");
  const modalMotor = document.getElementById("modal-motor");
  const modalMotorTitulo = document.getElementById("modal-motor-titulo");
  const modalMotorTexto = document.getElementById("modal-motor-texto");
  const btnModalCancelar = document.getElementById("btn-modal-cancelar");
  const btnModalConfirmar = document.getElementById("btn-modal-confirmar");

  let modoActual = "tts";
  let qwenMotorActual = "faster";
  let vistaActual = "tts";
  let modoInicialSincronizado = false;
  let cambiandoMotor = false;
  let hayCriticosActual = false;
  let qwenDisponibleActual = false;
  let qwenRefTexts = {};
  let editandoRefQwen = false;

  function atraparFocoEnModal(modalEl, ev) {
    if (ev.key !== "Tab") return;
    const focuseables = Array.from(
      modalEl.querySelectorAll(
        'button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
      )
    ).filter((el) => el.offsetParent !== null);
    if (focuseables.length === 0) return;
    const primero = focuseables[0];
    const ultimo = focuseables[focuseables.length - 1];
    if (ev.shiftKey && document.activeElement === primero) {
      ev.preventDefault();
      ultimo.focus();
    } else if (!ev.shiftKey && document.activeElement === ultimo) {
      ev.preventDefault();
      primero.focus();
    }
  }

  function confirmarCambioMotor(
    titulo,
    mensaje,
    textoConfirmar = "Sí, cambiar",
    esPeligro = false
  ) {
    if (!modalMotor || !modalMotorTitulo || !modalMotorTexto || !btnModalCancelar || !btnModalConfirmar) {
      return Promise.resolve(true);
    }
    return new Promise((resolve) => {
      const focoPrevio = document.activeElement;
      modalMotorTitulo.textContent = titulo;
      modalMotorTexto.textContent = mensaje;
      btnModalConfirmar.textContent = textoConfirmar;
      btnModalConfirmar.classList.toggle("btn-danger", esPeligro);
      btnModalConfirmar.classList.toggle("btn-primary", !esPeligro);
      modalMotor.classList.remove("hidden");

      const limpiar = (aceptado) => {
        modalMotor.classList.add("hidden");
        btnModalConfirmar.textContent = "Sí, cambiar";
        btnModalConfirmar.classList.remove("btn-danger");
        btnModalConfirmar.classList.add("btn-primary");
        btnModalConfirmar.removeEventListener("click", onConfirmar);
        btnModalCancelar.removeEventListener("click", onCancelar);
        modalMotor.removeEventListener("click", onBackdrop);
        document.removeEventListener("keydown", onKeydown);
        if (focoPrevio && typeof focoPrevio.focus === "function") {
          focoPrevio.focus();
        }
        resolve(aceptado);
      };
      const onConfirmar = () => limpiar(true);
      const onCancelar = () => limpiar(false);
      const onBackdrop = (ev) => {
        if (ev.target === modalMotor) limpiar(false);
      };
      const onKeydown = (ev) => {
        if (ev.key === "Escape") {
          ev.preventDefault();
          limpiar(false);
          return;
        }
        atraparFocoEnModal(modalMotor, ev);
      };

      btnModalConfirmar.addEventListener("click", onConfirmar);
      btnModalCancelar.addEventListener("click", onCancelar);
      modalMotor.addEventListener("click", onBackdrop);
      document.addEventListener("keydown", onKeydown);
      if (esPeligro) {
        btnModalCancelar.focus();
      } else {
        btnModalConfirmar.focus();
      }
    });
  }

  function actualizarBloqueoQwenEnVista() {
    const bloquear = vistaActual === "qwen" && !qwenDisponibleActual;
    if (qwenNoInstalado) qwenNoInstalado.classList.toggle("hidden", !bloquear);
    if (textoInput) textoInput.disabled = bloquear;
    if (btnHablar) btnHablar.disabled = bloquear;
    if (btnDetener) {
      btnDetener.disabled = bloquear || (!hablarAbortController && !timerPollingCola);
    }
    if (btnEditarFrases) btnEditarFrases.disabled = bloquear;
    if (selectMicrofono) selectMicrofono.disabled = bloquear;
    if (btnSilenciarMicro) btnSilenciarMicro.disabled = bloquear || !microActivoActual;
    if (selectMonitor) selectMonitor.disabled = bloquear;
    if (rangeVolumen) rangeVolumen.disabled = bloquear;
    if (listaFrases) {
      for (const btn of listaFrases.querySelectorAll("button")) {
        btn.disabled = bloquear;
      }
    }
    if (listaHistorial) {
      for (const btn of listaHistorial.querySelectorAll("button")) {
        btn.disabled = bloquear;
      }
    }
  }

  function cambiarVista(vista) {
    vistaActual = vista;
    const mostrarEstado = vista === "estado";
    vistaEscribir.classList.toggle("hidden", mostrarEstado);
    panelEstado.classList.toggle("hidden", !mostrarEstado);

    if (!mostrarEstado) {
      grupoVozBase.classList.toggle("hidden", vista === "qwen");
      grupoQwenControles.classList.toggle("hidden", vista !== "qwen");
    }
    if (alertaCritica) {
      alertaCritica.classList.toggle("hidden", mostrarEstado || !hayCriticosActual);
    }

    const tabs = [
      [tabTts, vista === "tts"],
      [tabQwen, vista === "qwen"],
      [tabEstado, mostrarEstado],
    ];
    for (const [btn, activo] of tabs) {
      btn.classList.toggle("active", activo);
      btn.setAttribute("aria-selected", String(activo));
    }
    actualizarBloqueoQwenEnVista();
  }

  async function seleccionarModo(modo) {
    if (cambiandoMotor) {
      return;
    }
    if (modo === modoActual) {
      cambiarVista(modo);
      return;
    }
    if (modoActual === "qwen" && modo === "tts") {
      const ok = await confirmarCambioMotor(
        "¿Cambiar a TTS?",
        "Se detendrá el proceso de Qwen3-TTS y se liberará la memoria VRAM de la GPU."
      );
      if (!ok) {
        return;
      }
    }

    cambiandoMotor = true;
    cambiarVista(modo);
    const modoAnterior = modoActual;
    modoActual = modo;
    try {
      await api("/api/motor/modo", {
        method: "POST",
        body: JSON.stringify({ modo }),
      });
      if (modo === "qwen" && selectQwen.value) {
        await api("/api/config", {
          method: "POST",
          body: JSON.stringify({ voz_qwen: selectQwen.value }),
        });
      }
      const etiquetas = {
        tts: "Modo TTS activo (Qwen3 liberado de memoria).",
        qwen: "Modo Qwen3-TTS activo.",
      };
      mostrarFeedback(etiquetas[modo] || "");
    } catch (err) {
      modoActual = modoAnterior;
      mostrarFeedback(err.message, true);
    } finally {
      cambiandoMotor = false;
      await cargarEstado(false).catch(() => {});
    }
  }

  let maxCaracteres = 500;
  let frasesRapidas = [];
  let editandoFrases = false;
  let microSilenciadoActual = false;
  let microActivoActual = false;
  let timerNivelMic = null;
  let timerOrtografia = null;
  let reqOrtografiaId = 0;
  let hablarAbortController = null;
  let timerProgresoSintesis = null;
  let timerPollingCola = null;
  let timerOcultarProgreso = null;
  const ultimoTiempoMotor = {
    tts: 0.7,
    standard: 14.0,
    faster: 2.5,
  };

  function claveMotorEstimacion() {
    if (modoActual !== "qwen") return "tts";
    return qwenMotorActual === "standard" ? "standard" : "faster";
  }

  function ocultarBarraProgreso() {
    clearInterval(timerProgresoSintesis);
    timerProgresoSintesis = null;
    clearTimeout(timerOcultarProgreso);
    timerOcultarProgreso = null;
    if (synthProgressWrap) {
      synthProgressWrap.classList.remove("is-active");
      synthProgressWrap.setAttribute("aria-valuenow", "0");
    }
    if (synthProgressLabel) synthProgressLabel.textContent = "Listo para hablar";
    if (synthProgressStats) synthProgressStats.textContent = "0% · 0.0 s";
    if (synthProgressFill) synthProgressFill.style.width = "0%";
    actualizarBloqueoQwenEnVista();
  }

  function iniciarBarraProgreso() {
    if (!synthProgressWrap || !synthProgressFill || !synthProgressLabel || !synthProgressStats) {
      return;
    }
    clearInterval(timerProgresoSintesis);
    clearTimeout(timerOcultarProgreso);
    const t0 = performance.now();
    const est = ultimoTiempoMotor[claveMotorEstimacion()] || 2.0;

    synthProgressWrap.classList.add("is-active");
    synthProgressWrap.setAttribute("aria-valuenow", "4");
    if (btnDetener) btnDetener.disabled = false;
    synthProgressLabel.textContent = modoActual === "qwen"
      ? `Generando voz (${qwenMotorActual === "standard" ? "Qwen3 Estándar" : "Qwen3 Rápido"})...`
      : "Generando voz (TTS)...";
    synthProgressFill.style.width = "4%";
    synthProgressStats.textContent = "4% · 0.0 s";

    timerProgresoSintesis = setInterval(() => {
      const elapsed = (performance.now() - t0) / 1000;
      const pct = Math.max(
        4,
        Math.min(95, Math.round((1 - Math.exp(-elapsed / Math.max(0.35, est * 0.55))) * 96))
      );
      synthProgressWrap.setAttribute("aria-valuenow", String(pct));
      synthProgressFill.style.width = `${pct}%`;
      synthProgressStats.textContent = `${pct}% · ${elapsed.toFixed(1)} s`;
    }, 80);
  }

  function finalizarBarraProgreso(label, pct, stats, autoOcultarMs = 0) {
    clearInterval(timerProgresoSintesis);
    timerProgresoSintesis = null;
    clearTimeout(timerOcultarProgreso);
    if (!synthProgressWrap || !synthProgressFill || !synthProgressLabel || !synthProgressStats) {
      return;
    }
    synthProgressWrap.classList.toggle("is-active", autoOcultarMs === 0 && pct === 100 && label === "Reproduciendo...");
    synthProgressWrap.setAttribute("aria-valuenow", String(pct));
    synthProgressLabel.textContent = label;
    synthProgressFill.style.width = `${pct}%`;
    synthProgressStats.textContent = stats;
    if (autoOcultarMs > 0) {
      timerOcultarProgreso = setTimeout(() => {
        ocultarBarraProgreso();
      }, autoOcultarMs);
    }
  }

  function iniciarPollingCola(tiempoTexto) {
    clearInterval(timerPollingCola);
    timerPollingCola = setInterval(async () => {
      try {
        const res = await api("/api/cola");
        actualizarColaBadge(res.pendientes || 0);
        if (!res.reproduciendo && (res.pendientes || 0) === 0 && !res.sintetizando) {
          clearInterval(timerPollingCola);
          timerPollingCola = null;
          mostrarFeedback(`Listo (${tiempoTexto} s).`);
          finalizarBarraProgreso("Completado", 100, `100% · ${tiempoTexto} s`, 1800);
          actualizarBloqueoQwenEnVista();
        }
      } catch {
        clearInterval(timerPollingCola);
        timerPollingCola = null;
        actualizarBloqueoQwenEnVista();
      }
    }, 250);
  }

  function ocultarOrtografia() {
    reqOrtografiaId += 1;
    clearTimeout(timerOrtografia);
    barraOrtografia.innerHTML = "";
    barraOrtografia.classList.add("hidden");
  }

  function aplicarReemplazosOrtografia(lista) {
    const ordenado = [...lista].sort((a, b) => b.inicio - a.inicio);
    let texto = textoInput.value;
    for (const s of ordenado) {
      if (texto.slice(s.inicio, s.fin) === s.original) {
        texto = texto.slice(0, s.inicio) + s.sugerencia + texto.slice(s.fin);
      }
    }
    textoInput.value = texto;
    actualizarContador();
    textoInput.focus();
    revisarOrtografia();
  }

  function renderOrtografia(sugerencias) {
    barraOrtografia.innerHTML = "";
    if (!sugerencias || sugerencias.length === 0) {
      barraOrtografia.classList.add("hidden");
      return;
    }
    barraOrtografia.classList.remove("hidden");

    const label = document.createElement("span");
    label.className = "spell-label";
    label.textContent = "Sugerencias:";
    barraOrtografia.appendChild(label);

    for (const sug of sugerencias) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "spell-chip";
      btn.textContent = `${sug.original} → ${sug.sugerencia}`;
      btn.addEventListener("click", () => aplicarReemplazosOrtografia([sug]));
      barraOrtografia.appendChild(btn);
    }

    if (sugerencias.length >= 2) {
      const btnTodo = document.createElement("button");
      btnTodo.type = "button";
      btnTodo.className = "spell-fix-all";
      btnTodo.textContent = "Corregir todo";
      btnTodo.addEventListener("click", () => aplicarReemplazosOrtografia(sugerencias));
      barraOrtografia.appendChild(btnTodo);
    }
  }

  async function revisarOrtografia() {
    const texto = textoInput.value;
    if (!texto.trim()) {
      ocultarOrtografia();
      return;
    }
    const id = ++reqOrtografiaId;
    try {
      const data = await api("/api/ortografia", {
        method: "POST",
        body: JSON.stringify({ texto }),
      });
      if (id !== reqOrtografiaId) return;
      renderOrtografia(data.sugerencias || []);
    } catch {
      if (id === reqOrtografiaId) {
        barraOrtografia.classList.add("hidden");
      }
    }
  }

  function programarRevisionOrtografia() {
    clearTimeout(timerOrtografia);
    if (!textoInput.value.trim()) {
      ocultarOrtografia();
      return;
    }
    timerOrtografia = setTimeout(() => {
      revisarOrtografia();
    }, 350);
  }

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
    feedback.title = mensaje || "";
    feedback.classList.toggle("error", esError);
  }

  function actualizarContador() {
    const largo = textoInput.value.length;
    contador.textContent = `${largo} / ${maxCaracteres}`;
    contador.classList.toggle("warn", largo >= Math.floor(maxCaracteres * 0.9) && largo < maxCaracteres);
    contador.classList.toggle("limit", largo >= maxCaracteres);
  }

  function actualizarColaBadge(pendientes) {
    if (pendientes > 0) {
      badgeCola.textContent = `En cola: ${pendientes}`;
      badgeCola.classList.remove("hidden");
    } else {
      badgeCola.classList.add("hidden");
    }
  }

  function actualizarFlechasFrases() {
    if (!listaFrases || !btnFrasesIzq || !btnFrasesDer) return;
    const hayOverflow = listaFrases.scrollWidth > listaFrases.clientWidth + 4;
    if (!hayOverflow) {
      btnFrasesIzq.classList.add("hidden");
      btnFrasesDer.classList.add("hidden");
      return;
    }
    btnFrasesIzq.classList.toggle("hidden", listaFrases.scrollLeft <= 4);
    btnFrasesDer.classList.toggle(
      "hidden",
      listaFrases.scrollLeft + listaFrases.clientWidth >= listaFrases.scrollWidth - 4
    );
  }

  function renderFrases() {
    listaFrases.innerHTML = "";
    for (let i = 0; i < frasesRapidas.length; i++) {
      const frase = frasesRapidas[i];
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quick-chip";
      btn.textContent = frase;

      if (editandoFrases) {
        const x = document.createElement("span");
        x.className = "quick-chip-remove";
        x.textContent = "×";
        x.setAttribute("aria-hidden", "true");
        btn.appendChild(x);
        btn.title = `Quitar frase rápida: ${frase}`;
        btn.setAttribute("aria-label", `Quitar frase rápida ${frase}`);
        btn.addEventListener("click", async () => {
          const nuevas = frasesRapidas.filter((_, idx) => idx !== i);
          await guardarFrases(nuevas);
        });
      } else {
        btn.title = "Clic para hablar al instante · Shift+Clic para cargar en la caja";
        btn.addEventListener("click", (ev) => {
          if (ev.shiftKey) {
            textoInput.value = frase;
            actualizarContador();
            textoInput.focus();
            revisarOrtografia();
            mostrarFeedback("Frase cargada en la caja de texto.");
            return;
          }
          enviarTexto(frase);
        });
      }
      listaFrases.appendChild(btn);
    }
    requestAnimationFrame(actualizarFlechasFrases);
  }

  async function guardarFrases(nuevas) {
    const data = await api("/api/frases", {
      method: "PUT",
      body: JSON.stringify({ frases: nuevas }),
    });
    frasesRapidas = data.frases || [];
    renderFrases();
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
      btn.addEventListener("click", () => {
        textoInput.value = item.texto;
        actualizarContador();
        textoInput.focus();
        textoInput.setSelectionRange(textoInput.value.length, textoInput.value.length);
        revisarOrtografia();
      });
      li.appendChild(btn);
      listaHistorial.appendChild(li);
    }
  }

  function renderDiagnostico(diag) {
    listaDiag.innerHTML = "";
    const tieneAmarillo = diag.items.some((i) => i.estado === "amarillo");
    hayCriticosActual = Boolean(diag.tiene_criticos);

    estadoPillDot.className = "dot";
    if (diag.tiene_criticos) {
      estadoPillDot.classList.add("dot-rojo");
      estadoPillTexto.textContent = "Estado (Revisar)";
      alertaCritica.classList.toggle("hidden", vistaActual === "estado");
      const rojo = diag.items.find((i) => i.estado === "rojo");
      alertaCriticaTexto.textContent = rojo ? rojo.mensaje : "Hay un problema de audio.";
      const faltaCable = diag.items.some(
        (i) => i.id === "vb_cable" && i.estado === "rojo"
      );
      btnDescargarVbCableAlerta.classList.toggle("hidden", !faltaCable);
    } else if (tieneAmarillo) {
      estadoPillDot.classList.add("dot-amarillo");
      estadoPillTexto.textContent = "Estado";
      alertaCritica.classList.add("hidden");
      btnDescargarVbCableAlerta.classList.add("hidden");
    } else {
      estadoPillDot.classList.add("dot-verde");
      estadoPillTexto.textContent = "Estado (OK)";
      alertaCritica.classList.add("hidden");
      btnDescargarVbCableAlerta.classList.add("hidden");
    }

    if (actualizacionRemotaInfo && actualizacionRemotaInfo.hay_actualizacion) {
      const liUpd = document.createElement("li");
      liUpd.className = "diag-item estado-info diag-item-wide";

      const cuerpoUpd = document.createElement("div");
      cuerpoUpd.className = "diag-body";
      const titUpd = document.createElement("div");
      titUpd.className = "diag-title";
      titUpd.textContent = `Actualización disponible (${actualizacionRemotaInfo.version_remota})`;
      const msgUpd = document.createElement("div");
      msgUpd.className = "diag-msg";
      msgUpd.textContent = `Tienes v${actualizacionRemotaInfo.version_actual}. Descarga la nueva versión desde GitHub Releases.`;
      cuerpoUpd.appendChild(titUpd);
      cuerpoUpd.appendChild(msgUpd);

      const btnUpdApp = document.createElement("button");
      btnUpdApp.type = "button";
      btnUpdApp.className = "btn btn-primary btn-sm diag-action";
      btnUpdApp.textContent = "Descargar";
      btnUpdApp.addEventListener("click", () => abrirDescargaConFeedback(btnUpdApp));

      liUpd.appendChild(cuerpoUpd);
      liUpd.appendChild(btnUpdApp);
      listaDiag.appendChild(liUpd);
    }

    for (let idx = 0; idx < diag.items.length; idx++) {
      const item = diag.items[idx];
      const li = document.createElement("li");
      const esUltimoImpar = idx === diag.items.length - 1 && diag.items.length % 2 === 1;
      li.className = `diag-item estado-${item.estado}${esUltimoImpar ? " diag-item-wide" : ""}`;

      const cuerpo = document.createElement("div");
      cuerpo.className = "diag-body";

      const titulo = document.createElement("div");
      titulo.className = "diag-title";
      titulo.textContent = item.titulo;

      const msg = document.createElement("div");
      msg.className = "diag-msg";
      msg.textContent = item.mensaje;

      cuerpo.appendChild(titulo);
      cuerpo.appendChild(msg);
      li.appendChild(cuerpo);

      if (item.accion === "descargar_vbcable") {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-primary btn-sm diag-action";
        btn.textContent = "Descargar VB-Cable";
        btn.addEventListener("click", () => abrirWebVbCable());
        li.appendChild(btn);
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
      } else if (item.accion === "descargar_qwen_bat") {
        const filaBtns = document.createElement("div");
        filaBtns.className = "header-actions";
        const btnInst = document.createElement("button");
        btnInst.id = "btn-instalar-qwen";
        btnInst.type = "button";
        btnInst.className = instalandoQwenActivo
          ? "btn btn-danger btn-sm diag-action"
          : "btn btn-primary btn-sm diag-action";
        btnInst.textContent = instalandoQwenActivo ? "Cancelar instalación" : "Instalar Qwen3";
        btnInst.addEventListener("click", () => {
          if (instalandoQwenActivo) {
            cancelarInstalacionQwen();
          } else {
            iniciarInstalacionQwen();
          }
        });
        const btnBat = document.createElement("button");
        btnBat.id = "btn-guardar-qwen-bat";
        btnBat.type = "button";
        btnBat.className = "btn btn-secondary btn-sm diag-action";
        btnBat.textContent = "Guardar .bat";
        btnBat.disabled = instalandoQwenActivo;
        btnBat.addEventListener("click", () => descargarInstaladorQwen());
        filaBtns.appendChild(btnInst);
        filaBtns.appendChild(btnBat);
        li.appendChild(filaBtns);

        const barraWrap = document.createElement("div");
        barraWrap.id = "qwen-progreso-wrap";
        barraWrap.className = instalandoQwenActivo ? "qwen-progress" : "qwen-progress hidden";
        barraWrap.innerHTML =
          '<div class="qwen-progress-top">' +
          '<span id="qwen-progreso-texto" class="diag-msg">Preparando instalación...</span>' +
          '<span id="qwen-progreso-pct" class="qwen-progress-pct">0%</span>' +
          '</div>' +
          '<div class="meter-track"><div id="qwen-progreso-fill" class="meter-fill"></div></div>';
        li.appendChild(barraWrap);
      } else if (item.accion === "desinstalar_qwen") {
        const acciones = document.createElement("div");
        acciones.className = "diag-actions-row";

        const btnUpd = document.createElement("button");
        btnUpd.type = "button";
        const requiereUpd = Boolean(qwenActualizacion && qwenActualizacion.requiere_actualizacion);
        btnUpd.className = requiereUpd
          ? "btn btn-primary btn-sm"
          : "btn btn-secondary btn-sm";
        btnUpd.textContent = requiereUpd
          ? "Actualizar Qwen3 (recomendado)"
          : "Última versión";
        btnUpd.disabled = !requiereUpd;
        if (qwenActualizacion && qwenActualizacion.version_instalada) {
          btnUpd.title = `${qwenActualizacion.paquete || "Qwen3"} v${qwenActualizacion.version_instalada}`;
        }
        btnUpd.addEventListener("click", () => {
          btnUpd.disabled = true;
          btnUpd.textContent = "Actualizando...";
          actualizarQwen();
        });
        acciones.appendChild(btnUpd);

        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-secondary btn-sm";
        btn.textContent = "Desinstalar Qwen3";
        btn.addEventListener("click", () => desinstalarQwen());
        acciones.appendChild(btn);
        li.appendChild(acciones);

        const barraWrap = document.createElement("div");
        barraWrap.id = "qwen-progreso-wrap";
        barraWrap.className = "qwen-progress hidden";
        barraWrap.innerHTML =
          '<div class="meter-track"><div id="qwen-progreso-fill" class="meter-fill"></div></div>' +
          '<span id="qwen-progreso-texto" class="diag-msg"></span>';
        li.appendChild(barraWrap);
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

  function renderMicrofono(microfonos, microfonoId, silenciado) {
    selectMicrofono.innerHTML = "";
    const optOff = document.createElement("option");
    optOff.value = "";
    optOff.textContent = "Desactivado (solo texto)";
    selectMicrofono.appendChild(optOff);

    for (const dev of microfonos || []) {
      if (dev.es_vb_cable || dev.es_virtual) continue;
      const opt = document.createElement("option");
      opt.value = String(dev.indice);
      opt.textContent = dev.es_predeterminado
        ? `${dev.nombre} (Principal de Windows)`
        : dev.nombre;
      if (microfonoId !== null && microfonoId !== undefined && dev.indice === microfonoId) {
        opt.selected = true;
      }
      selectMicrofono.appendChild(opt);
    }

    microSilenciadoActual = Boolean(silenciado);
    const activo = microfonoId !== null && microfonoId !== undefined;
    microActivoActual = activo;
    btnSilenciarMicro.disabled = !activo || (vistaActual === "qwen" && !qwenDisponibleActual);
    btnSilenciarMicro.textContent = microSilenciadoActual
      ? "Micro silenciado"
      : "Silenciar micro";
    btnSilenciarMicro.classList.toggle("btn-mute-activo", activo && microSilenciadoActual);
    iniciarPollingMic(activo);
  }

  function actualizarMedidorMic(nivel, silenciado) {
    const pct = Math.max(0, Math.min(100, Math.round((nivel || 0) * 100)));
    micMeterFill.style.width = silenciado ? "0%" : `${pct}%`;
    micMeterFill.classList.toggle("nivel-alto", !silenciado && pct >= 60 && pct < 85);
    micMeterFill.classList.toggle("nivel-pico", !silenciado && pct >= 85);
    if (silenciado) {
      micMeterTexto.textContent = "Silenciado";
    } else if (pct >= 85) {
      micMeterTexto.textContent = `${pct}% ¡Alto!`;
    } else {
      micMeterTexto.textContent = `${pct}%`;
    }
  }

  function iniciarPollingMic(activo) {
    if (timerNivelMic !== null) {
      clearInterval(timerNivelMic);
      timerNivelMic = null;
    }
    micMeterWrap.classList.toggle("hidden", !activo);
    if (!activo) {
      actualizarMedidorMic(0, false);
      return;
    }
    if (microSilenciadoActual) {
      actualizarMedidorMic(0, true);
    }
    timerNivelMic = setInterval(async () => {
      try {
        const res = await api("/api/microfono/nivel");
        if (res.activo) {
          actualizarMedidorMic(res.nivel, Boolean(res.silenciado));
        }
      } catch {
        // Ignorar errores transitorios del medidor en vivo
      }
    }, 80);
  }

  function actualizarVistaRefQwen() {
    const nombre = selectQwen.value;
    selectQwen.classList.toggle("is-placeholder", !nombre);
    if (!qwenRefBloque) return;

    if (!nombre) {
      qwenRefBloque.classList.add("hidden");
      editandoRefQwen = false;
      return;
    }

    qwenRefBloque.classList.remove("hidden");
    if (editandoRefQwen) {
      qwenRefSinTxt.classList.add("hidden");
      qwenRefPreview.classList.add("hidden");
      qwenRefEditor.classList.remove("hidden");
      return;
    }

    const textoGuardado = (qwenRefTexts[nombre] || "").trim();
    qwenRefEditor.classList.add("hidden");
    if (textoGuardado) {
      qwenRefPreviewTexto.textContent = textoGuardado;
      qwenRefPreview.classList.remove("hidden");
      qwenRefSinTxt.classList.add("hidden");
    } else {
      qwenRefPreview.classList.add("hidden");
      qwenRefSinTxt.classList.remove("hidden");
    }
  }

  function renderVramPanel(qwenInfo, config) {
    if (!vramResumen || !vramBarFill) return;
    const gpu = (qwenInfo && qwenInfo.gpu) || {};
    const vram = Number(gpu.vram_gb || 0);
    const qwenOk = Boolean(qwenInfo && qwenInfo.disponible);

    vramResumen.textContent = gpu.disponible && gpu.nombre
      ? `${gpu.nombre} · ${vram.toFixed(1)} GB VRAM`
      : gpu.nombre
        ? `${gpu.nombre} (requiere NVIDIA CUDA)`
        : "Sin GPU NVIDIA · 0.0 GB VRAM";

    const pct = Math.max(0, Math.min(100, (vram / 12) * 100));
    vramBarFill.style.width = `${pct.toFixed(1)}%`;
    vramBarFill.classList.toggle("vram-bajo", vram < 4);
    vramBarFill.classList.toggle("vram-medio", vram >= 4 && vram < 6);

    const modoQwen = Boolean(config && config.modo_motor === "qwen");
    const qwenMotor = (config && config.qwen_motor) || "faster";
    qwenMotorActual = qwenMotor;

    if (cardMotorTts && badgeMotorTts) {
      const activoTts = !modoQwen;
      cardMotorTts.disabled = false;
      cardMotorTts.classList.toggle("active", activoTts);
      badgeMotorTts.textContent = activoTts ? "Activo" : "Disponible";
    }

    if (cardMotorQwenStd && badgeMotorQwenStd) {
      const permStd = vram >= 4;
      const habStd = permStd && qwenOk;
      const activoStd = habStd && modoQwen && qwenMotor === "standard";
      cardMotorQwenStd.disabled = !habStd;
      cardMotorQwenStd.classList.toggle("locked", !habStd);
      cardMotorQwenStd.classList.toggle("active", activoStd);
      badgeMotorQwenStd.textContent = !permStd
        ? "Requiere 4 GB"
        : activoStd
          ? "Activo"
          : !qwenOk
            ? "Sin instalar"
            : "Disponible";
    }

    if (cardMotorQwenFast && badgeMotorQwenFast) {
      const permFast = vram >= 6;
      const habFast = permFast && qwenOk;
      const activoFast = habFast && modoQwen && qwenMotor === "faster";
      cardMotorQwenFast.disabled = !habFast;
      cardMotorQwenFast.classList.toggle("locked", !habFast);
      cardMotorQwenFast.classList.toggle("active", activoFast);
      badgeMotorQwenFast.textContent = !permFast
        ? "Requiere 6 GB"
        : activoFast
          ? "Activo"
          : !qwenOk
            ? "Sin instalar"
            : "Disponible";
    }
  }

  function renderQwen(config, qwenInfo) {
    const qwenActivo = config.voz_qwen;
    const vocesQwen = (qwenInfo && qwenInfo.voces) || [];

    const prevQwen = selectQwen.value;
    selectQwen.innerHTML = "";
    const optOffQwen = document.createElement("option");
    optOffQwen.value = "";
    optOffQwen.textContent =
      vocesQwen.length === 0 ? "Sin clips en voces/" : "Seleccionar un clip";
    selectQwen.appendChild(optOffQwen);

    qwenRefTexts = {};
    for (const q of vocesQwen) {
      qwenRefTexts[q.nombre] = q.ref_text || "";
      const opt = document.createElement("option");
      opt.value = q.nombre;
      opt.textContent = q.tiene_txt ? `${q.nombre} (ICL)` : q.nombre;
      if (qwenActivo ? q.nombre === qwenActivo : q.nombre === prevQwen) {
        opt.selected = true;
      }
      selectQwen.appendChild(opt);
    }

    actualizarVistaRefQwen();

    const qwenOk = Boolean(qwenInfo && qwenInfo.disponible);
    qwenDisponibleActual = qwenOk;
    selectQwen.disabled = !qwenOk;
    if (btnAbrirVocesQwen) btnAbrirVocesQwen.disabled = !qwenOk;
    if (btnRecargarVocesQwen) btnRecargarVocesQwen.disabled = !qwenOk;
    if (qwenNoInstalado) qwenNoInstalado.classList.toggle("hidden", qwenOk);

    if (qwenHint) {
      const gpuMsg = qwenInfo && qwenInfo.gpu && qwenInfo.gpu.mensaje ? ` · ${qwenInfo.gpu.mensaje}` : "";
      qwenHint.textContent = qwenOk
        ? `Usa un clip limpio de 3–15 s (.wav o .mp3) en voces/${gpuMsg}.`
        : `Requiere instalación opcional desde la pestaña Estado${gpuMsg}.`;
    }

    selectVoz.disabled = false;
    selectVoz.title = "";

    if (!modoInicialSincronizado) {
      modoInicialSincronizado = true;
      if (qwenActivo || config.modo_motor === "qwen") {
        modoActual = "qwen";
        cambiarVista("qwen");
      } else {
        modoActual = "tts";
        cambiarVista("tts");
      }
    }
    actualizarBloqueoQwenEnVista();
  }

  async function abrirWebVbCable() {
    try {
      await api("/api/sistema/abrir-vbcable", { method: "POST" });
      mostrarFeedback("Abriendo vb-audio.com/Cable/ en tu navegador...");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function descargarInstaladorQwen() {
    try {
      mostrarFeedback("Elige dónde guardar instalar_qwen.bat...");
      const res = await api("/api/qwen/guardar-instalador", { method: "POST" });
      if (res.cancelado) {
        mostrarFeedback("Guardado cancelado.");
        return;
      }
      if (res.ruta) {
        mostrarFeedback(`Guardado en: ${res.ruta}`);
        return;
      }

      const resp = await fetch("/api/qwen/descargar-instalador", {
        headers: { "X-VozChat-Token": token },
      });
      if (!resp.ok) {
        throw new Error("No se pudo descargar instalar_qwen.bat.");
      }
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "instalar_qwen.bat";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      mostrarFeedback("Descargado instalar_qwen.bat. Ejecútalo junto a VozChat.exe.");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  let instalandoQwenActivo = false;
  let timerProgresoQwen = null;

  function actualizarControlesInstalacionQwen(activo) {
    instalandoQwenActivo = activo;
    const btnInst = document.getElementById("btn-instalar-qwen");
    const btnBat = document.getElementById("btn-guardar-qwen-bat");
    const wrap = document.getElementById("qwen-progreso-wrap");
    if (btnInst) {
      btnInst.textContent = activo ? "Cancelar instalación" : "Instalar Qwen3";
      btnInst.classList.toggle("btn-danger", activo);
      btnInst.classList.toggle("btn-primary", !activo);
    }
    if (btnBat) btnBat.disabled = activo;
    if (wrap) wrap.classList.toggle("hidden", !activo);
  }

  async function iniciarInstalacionQwen() {
    try {
      actualizarControlesInstalacionQwen(true);
      await api("/api/qwen/instalar", { method: "POST" });
      mostrarFeedback("Instalando Qwen3-TTS en .venv-qwen...");
      await sondearProgresoQwen();
    } catch (err) {
      actualizarControlesInstalacionQwen(false);
      mostrarFeedback(err.message, true);
    }
  }

  async function cancelarInstalacionQwen() {
    const ok = await confirmarCambioMotor(
      "¿Cancelar instalación de Qwen3?",
      "Se detendrá la descarga en curso y se eliminarán de inmediato los archivos preinstalados en .venv-qwen.",
      "Sí, cancelar",
      true
    );
    if (!ok) return;
    clearInterval(timerProgresoQwen);
    timerProgresoQwen = null;
    try {
      await api("/api/qwen/cancelar-instalacion", { method: "POST" });
      actualizarControlesInstalacionQwen(false);
      await cargarEstado(false);
      mostrarFeedback("Instalación cancelada y archivos eliminados.");
      mostrarDiagFeedback("Instalación de Qwen3 cancelada y eliminada.");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function sondearProgresoQwen() {
    clearInterval(timerProgresoQwen);
    actualizarControlesInstalacionQwen(true);

    timerProgresoQwen = setInterval(async () => {
      try {
        const p = await api("/api/qwen/progreso");
        const fill = document.getElementById("qwen-progreso-fill");
        const txt = document.getElementById("qwen-progreso-texto");
        const pctEl = document.getElementById("qwen-progreso-pct");
        const pct = Math.max(0, Math.min(100, Number(p.porcentaje || 0)));
        if (fill) fill.style.width = `${pct}%`;
        if (pctEl) pctEl.textContent = `${pct}%`;
        if (txt) txt.textContent = p.error || p.mensaje || "Instalando...";

        if (!p.activo) {
          clearInterval(timerProgresoQwen);
          timerProgresoQwen = null;
          actualizarControlesInstalacionQwen(false);
          if (p.error) {
            mostrarFeedback(p.error, true);
            mostrarDiagFeedback(p.error, true);
          } else if (pct === 100) {
            mostrarFeedback(p.mensaje || "¡Qwen3-TTS listo!");
            mostrarDiagFeedback(p.mensaje || "¡Qwen3-TTS listo!");
            await cargarEstado(false);
          }
        }
      } catch {
        clearInterval(timerProgresoQwen);
        timerProgresoQwen = null;
        actualizarControlesInstalacionQwen(false);
      }
    }, 800);
  }

  async function actualizarQwen() {
    try {
      await api("/api/qwen/actualizar", { method: "POST" });
      mostrarFeedback("Actualizando Qwen3-TTS en .venv-qwen...");
      await sondearProgresoQwen();
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function desinstalarQwen() {
    const ok = await confirmarCambioMotor(
      "¿Desinstalar Qwen3-TTS?",
      "Se eliminará la carpeta .venv-qwen de tu equipo. Podrás volver a instalarla cuando quieras.",
      "Sí, desinstalar",
      true
    );
    if (!ok) {
      return;
    }
    try {
      mostrarFeedback("Desinstalando Qwen3-TTS...");
      await api("/api/qwen/desinstalar", { method: "POST" });
      await cargarEstado(false);
      mostrarFeedback("Qwen3-TTS desinstalado correctamente.");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  const PAISES_POR_IDIOMA = {
    "es-AR": "Argentina",
    "es-BO": "Bolivia",
    "es-CL": "Chile",
    "es-CO": "Colombia",
    "es-CR": "Costa Rica",
    "es-CU": "Cuba",
    "es-DO": "Rep. Dominicana",
    "es-EC": "Ecuador",
    "es-ES": "España",
    "es-GQ": "Guinea Ecuatorial",
    "es-GT": "Guatemala",
    "es-HN": "Honduras",
    "es-MX": "México",
    "es-NI": "Nicaragua",
    "es-PA": "Panamá",
    "es-PE": "Perú",
    "es-PR": "Puerto Rico",
    "es-PY": "Paraguay",
    "es-SV": "El Salvador",
    "es-US": "EE. UU.",
    "es-UY": "Uruguay",
    "es-VE": "Venezuela",
  };

  function formatearNombreVoz(voz) {
    const idioma = voz.idioma || "";
    const pais = PAISES_POR_IDIOMA[idioma] || idioma || "Español";
    let nombreLimpio = (voz.nombre || "")
      .replace(/^[a-z]{2}-[A-Z]{2}-/, "")
      .replace(/(Multilingual)?Neural$/, "");
    if (!nombreLimpio) nombreLimpio = voz.nombre || "";
    return `${pais} · ${nombreLimpio} (${idioma})`;
  }

  async function cargarVoces(vozActual) {
    try {
      const data = await api("/api/voces");
      selectVoz.innerHTML = "";
      const ordenadas = [...(data.voces || [])].sort((a, b) =>
        formatearNombreVoz(a).localeCompare(formatearNombreVoz(b), "es")
      );
      for (const voz of ordenadas) {
        const opt = document.createElement("option");
        opt.value = voz.nombre;
        opt.textContent = formatearNombreVoz(voz);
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

  let qwenActualizacion = null;
  let actualizacionRemotaInfo = null;
  let ultimoDiagnostico = [];
  let urlActualizacionRemota = "";

  async function abrirDescargaConFeedback(btn) {
    const textoOrig = btn ? btn.textContent : "Descargar";
    if (btn) {
      btn.disabled = true;
      btn.textContent = "Abriendo...";
    }
    mostrarFeedback("Abriendo descarga en tu navegador...");
    mostrarDiagFeedback("Abriendo página de descarga en GitHub...");
    try {
      await api("/api/sistema/abrir-descarga", {
        method: "POST",
        body: JSON.stringify({ url: urlActualizacionRemota }),
      });
      if (btn) btn.textContent = "Abierto en navegador";
    } catch (err) {
      mostrarFeedback(err.message || "No se pudo abrir la descarga.", true);
      if (btn) btn.textContent = textoOrig;
    } finally {
      setTimeout(() => {
        if (btn) {
          btn.disabled = false;
          btn.textContent = textoOrig;
        }
      }, 2200);
    }
  }

  async function comprobarActualizaciones() {
    try {
      const info = await api("/api/sistema/actualizacion");
      actualizacionRemotaInfo = info || null;
      if (info && info.qwen_actualizacion) {
        qwenActualizacion = info.qwen_actualizacion;
      }
      if (info && info.hay_actualizacion && bannerActualizacion) {
        urlActualizacionRemota = info.url || "";
        if (textoActualizacion) {
          textoActualizacion.textContent =
            `Nueva versión ${info.version_remota} disponible en GitHub (tienes v${info.version_actual}).`;
        }
        bannerActualizacion.classList.remove("hidden");
        if (ultimoDiagnostico && ultimoDiagnostico.items) {
          renderDiagnostico(ultimoDiagnostico);
        }
      }
    } catch {
      // Silencioso si no hay conexión a internet.
    }
  }

  async function cargarEstado(revisarTts = false) {
    const data = await api(`/api/estado?revisar_tts=${revisarTts}`);
    if (cfgVersion && data.version) {
      cfgVersion.textContent = `v${data.version}`;
    }
    if (data.qwen_actualizacion) {
      qwenActualizacion = data.qwen_actualizacion;
    }
    maxCaracteres = data.config.max_text_length;
    textoInput.maxLength = maxCaracteres;
    actualizarContador();

    const volPct = Math.round(data.config.volumen * 100);
    rangeVolumen.value = String(volPct);
    valVolumen.textContent = `${volPct}%`;
    chkSiempreVisible.checked = Boolean(data.config.siempre_visible);
    badgeAtajo.classList.toggle("activo", Boolean(data.config.atajo_activo));

    frasesRapidas = data.frases_rapidas || [];
    renderFrases();

    if (data.cola) {
      actualizarColaBadge(data.cola.pendientes || 0);
    }

    renderMonitor(data.dispositivos, data.config.monitor_id);
    renderMicrofono(
      data.microfonos,
      data.config.microfono_id,
      data.config.microfono_silenciado
    );
    renderQwen(data.config, data.qwen);
    renderVramPanel(data.qwen, data.config);
    ultimoDiagnostico = data.diagnostico || [];
    renderDiagnostico(ultimoDiagnostico);
    renderHistorial(data.historial);
    if (selectVoz.options.length === 0) {
      await cargarVoces(data.config.voz);
    }
  }

  async function enviarTexto(textoOpcional = null) {
    if (modoActual === "qwen" && !qwenDisponibleActual) {
      mostrarFeedback("No tienes instalado Qwen3-TTS. Revisa Estado para instalarlo.", true);
      return;
    }
    if (modoActual === "qwen" && !selectQwen.value) {
      const sinClips = selectQwen.options.length <= 1;
      mostrarFeedback(
        sinClips
          ? "Agrega un clip (.wav o .mp3) de 3–15 s en voces/ usando el botón Abrir."
          : "Selecciona un clip de voz antes de hablar.",
        true
      );
      return;
    }
    const texto = (textoOpcional !== null ? textoOpcional : textoInput.value).trim();
    if (!texto) {
      mostrarFeedback("Escribe un mensaje antes de hablar.", true);
      return;
    }

    if (hablarAbortController) {
      hablarAbortController.abort();
    }
    const controller = new AbortController();
    hablarAbortController = controller;
    const inicioMs = performance.now();
    clearInterval(timerPollingCola);
    timerPollingCola = null;
    iniciarBarraProgreso();

    try {
      mostrarFeedback("Preparando voz...");
      const data = await api("/api/hablar", {
        method: "POST",
        body: JSON.stringify({ texto }),
        signal: controller.signal,
      });
      if (controller.signal.aborted || data.cancelado) {
        return;
      }
      if (textoOpcional === null) {
        textoInput.value = "";
        actualizarContador();
        ocultarOrtografia();
      }
      const tiempoS = typeof data.tiempo_s === "number"
        ? data.tiempo_s
        : (performance.now() - inicioMs) / 1000;
      if (!data.desde_cache && tiempoS > 0.05) {
        ultimoTiempoMotor[claveMotorEstimacion()] = tiempoS;
      }
      const tiempoTexto = tiempoS.toFixed(1);

      renderHistorial(data.historial);
      actualizarColaBadge(data.pendientes || 0);
      const origen = data.desde_cache ? " (caché)" : "";
      const motor = data.motor === "piper" ? " [Piper offline]" : "";
      mostrarFeedback(`Reproduciendo${motor}${origen} (${tiempoTexto} s)...`);
      finalizarBarraProgreso("Reproduciendo...", 100, `100% · ${tiempoTexto} s`, 0);
      iniciarPollingCola(tiempoTexto);
    } catch (err) {
      if (err && err.name === "AbortError") {
        return;
      }
      ocultarBarraProgreso();
      mostrarFeedback(err.message, true);
    } finally {
      if (hablarAbortController === controller) {
        hablarAbortController = null;
      }
      actualizarBloqueoQwenEnVista();
    }
  }

  textoInput.addEventListener("input", () => {
    actualizarContador();
    programarRevisionOrtografia();
  });
  textoInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      enviarTexto();
    }
  });

  btnHablar.addEventListener("click", () => enviarTexto());
  btnDetener.addEventListener("click", async () => {
    if (hablarAbortController) {
      hablarAbortController.abort();
      hablarAbortController = null;
    }
    clearInterval(timerPollingCola);
    timerPollingCola = null;
    try {
      const res = await api("/api/detener", { method: "POST" });
      actualizarColaBadge(0);
      if (res.cancelo_sintesis) {
        finalizarBarraProgreso("Generación cancelada", 0, "Cancelado", 1400);
        mostrarFeedback("Generación cancelada.");
      } else if (res.detenido) {
        ocultarBarraProgreso();
        mostrarFeedback("Reproducción y cola detenidas.");
      } else {
        ocultarBarraProgreso();
        mostrarFeedback("No hay audio reproduciéndose.");
      }
    } catch (err) {
      ocultarBarraProgreso();
      mostrarFeedback(err.message, true);
    }
  });

  btnEditarFrases.addEventListener("click", () => {
    editandoFrases = !editandoFrases;
    btnEditarFrases.textContent = editandoFrases ? "Listo" : "Editar";
    editorFrases.classList.toggle("hidden", !editandoFrases);
    renderFrases();
  });

  btnAgregarFrase.addEventListener("click", async () => {
    const nueva = inputNuevaFrase.value.trim();
    if (!nueva) return;
    await guardarFrases([...frasesRapidas, nueva]);
    inputNuevaFrase.value = "";
    listaFrases.scrollLeft = listaFrases.scrollWidth;
  });

  if (listaFrases) {
    listaFrases.addEventListener(
      "wheel",
      (ev) => {
        if (ev.deltaY !== 0 && listaFrases.scrollWidth > listaFrases.clientWidth) {
          ev.preventDefault();
          const paso = Math.sign(ev.deltaY) * Math.min(48, Math.max(24, Math.abs(ev.deltaY) * 0.35));
          listaFrases.scrollBy({ left: paso, behavior: "smooth" });
        }
      },
      { passive: false }
    );
  }

  inputNuevaFrase.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      btnAgregarFrase.click();
    }
  });

  chkSiempreVisible.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ siempre_visible: chkSiempreVisible.checked }),
    });
  });

  selectVoz.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ voz: selectVoz.value }),
    });
  });

  let ultimoEnvioVol = 0;
  let timerVolumen = null;
  const enviarVolumenEnVivo = () => {
    ultimoEnvioVol = Date.now();
    api("/api/config", {
      method: "POST",
      body: JSON.stringify({ volumen: Number(rangeVolumen.value) / 100 }),
    }).catch(() => {});
  };
  rangeVolumen.addEventListener("input", () => {
    valVolumen.textContent = `${rangeVolumen.value}%`;
    clearTimeout(timerVolumen);
    const transcurrido = Date.now() - ultimoEnvioVol;
    if (transcurrido >= 50) {
      enviarVolumenEnVivo();
    } else {
      timerVolumen = setTimeout(enviarVolumenEnVivo, 50 - transcurrido);
    }
  });
  rangeVolumen.addEventListener("change", async () => {
    clearTimeout(timerVolumen);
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

  selectMicrofono.addEventListener("change", async () => {
    const val = selectMicrofono.value;
    try {
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify(
          val === "" ? { desactivar_microfono: true } : { microfono_id: Number(val) }
        ),
      });
      await cargarEstado(false);
    } catch (err) {
      mostrarFeedback(err.message, true);
      await cargarEstado(false);
    }
  });

  btnSilenciarMicro.addEventListener("click", async () => {
    try {
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify({ microfono_silenciado: !microSilenciadoActual }),
      });
      await cargarEstado(false);
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  });

  selectQwen.addEventListener("change", async () => {
    const val = selectQwen.value;
    editandoRefQwen = false;
    actualizarVistaRefQwen();
    const payload = val ? { voz_qwen: val } : { desactivar_qwen: true };
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    await cargarEstado(false);
  });

  function abrirEditorRefQwen() {
    const nombre = selectQwen.value;
    if (!nombre) return;
    editandoRefQwen = true;
    inputQwenRefText.value = qwenRefTexts[nombre] || "";
    actualizarVistaRefQwen();
    inputQwenRefText.focus();
  }

  if (btnAgregarQwenTxt) {
    btnAgregarQwenTxt.addEventListener("click", abrirEditorRefQwen);
  }
  if (btnEditarQwenTxt) {
    btnEditarQwenTxt.addEventListener("click", abrirEditorRefQwen);
  }
  if (btnCancelarQwenTxt) {
    btnCancelarQwenTxt.addEventListener("click", () => {
      editandoRefQwen = false;
      actualizarVistaRefQwen();
    });
  }

  if (btnGuardarQwenTxt) {
    btnGuardarQwenTxt.addEventListener("click", async () => {
      const nombre = selectQwen.value;
      if (!nombre) {
        mostrarFeedback("Seleccione la voz clonada.", true);
        return;
      }
      const refText = inputQwenRefText ? inputQwenRefText.value.trim() : "";
      try {
        await api("/api/qwen/ref-text", {
          method: "POST",
          body: JSON.stringify({ nombre_voz: nombre, ref_text: refText }),
        });
        qwenRefTexts[nombre] = refText;
        editandoRefQwen = false;
        await cargarEstado(false);
        mostrarFeedback(
          refText
            ? "Texto del clip guardado (modo ICL activo)."
            : "Texto del clip borrado (modo solo audio)."
        );
      } catch (err) {
        mostrarFeedback(err.message, true);
      }
    });
  }

  async function abrirCarpetaVoces() {
    try {
      await api("/api/voces/abrir-carpeta", { method: "POST" });
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function recargarListaVoces() {
    await cargarEstado(false);
    mostrarFeedback("Lista de voces actualizada.");
  }

  btnAbrirVocesQwen.addEventListener("click", abrirCarpetaVoces);
  btnRecargarVocesQwen.addEventListener("click", recargarListaVoces);

  window.addEventListener("focus", () => {
    if (editandoRefQwen) return;
    cargarEstado(false).catch(() => {});
  });

  btnLimpiarHistorial.addEventListener("click", async () => {
    await api("/api/historial", { method: "DELETE" });
    renderHistorial([]);
  });

  function mostrarDiagFeedback(mensaje, esError = false) {
    diagFeedback.textContent = mensaje;
    diagFeedback.classList.toggle("error", esError);
    diagFeedback.classList.toggle("hidden", !mensaje);
  }

  btnRevisar.addEventListener("click", async () => {
    btnRevisar.disabled = true;
    btnRevisar.textContent = "Revisando...";
    mostrarDiagFeedback("Iniciando revisión de componentes...");
    try {
      await cargarEstado(true);
      const items = [...listaDiag.querySelectorAll(".diag-item")];
      for (const itemEl of items) {
        const titulo = itemEl.querySelector(".diag-title")?.textContent || "componente";
        itemEl.classList.add("is-scanning");
        mostrarDiagFeedback(`Revisando ${titulo}...`);
        await new Promise((resolve) => setTimeout(resolve, 145));
        itemEl.classList.remove("is-scanning");
      }
      const hora = new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
      const hayCriticos = estadoPillDot.classList.contains("dot-rojo");
      mostrarDiagFeedback(
        hayCriticos
          ? `Última revisión (${hora}): hay puntos críticos por revisar.`
          : `Última revisión (${hora}): diagnóstico actualizado.`,
        hayCriticos
      );
    } catch (err) {
      mostrarDiagFeedback(err.message, true);
    } finally {
      btnRevisar.disabled = false;
      btnRevisar.textContent = "Revisar de nuevo";
    }
  });
  async function seleccionarMotorDesdePanel(modo, qwenMotor = null) {
    if (cambiandoMotor) {
      return;
    }
    if (modo === "tts" && modoActual === "tts") {
      return;
    }
    if (modo === "qwen" && modoActual === "qwen" && qwenMotor === qwenMotorActual) {
      return;
    }

    const titulos = {
      tts: "¿Cambiar a TTS?",
      standard: "¿Cambiar a Qwen3 Estándar?",
      faster: "¿Cambiar a Qwen3 Rápido?",
    };
    const mensajes = {
      tts: "Se detendrá el motor Qwen3 actual y se liberará la VRAM ocupada en tu GPU.",
      standard: "Esto detendrá el motor actual y cargará Qwen3 Estándar en tu GPU (puede tardar ~15 s).",
      faster: "Esto detendrá el motor actual y cargará Qwen3 Rápido con CUDA Graphs en tu GPU (puede tardar ~20 s).",
    };
    const clave = qwenMotor || modo;
    const confirmado = await confirmarCambioMotor(
      titulos[clave] || "¿Cambiar de motor?",
      mensajes[clave] || "¿Estás seguro de que quieres cambiar el motor de voz?"
    );
    if (!confirmado) {
      return;
    }

    cambiandoMotor = true;
    for (const card of [cardMotorTts, cardMotorQwenStd, cardMotorQwenFast]) {
      if (card) card.disabled = true;
    }
    mostrarDiagFeedback("Cambiando motor...");

    try {
      if (qwenMotor) {
        await api("/api/config", {
          method: "POST",
          body: JSON.stringify({ qwen_motor: qwenMotor }),
        });
      }
      await api("/api/motor/modo", {
        method: "POST",
        body: JSON.stringify({ modo }),
      });
      modoActual = modo;
      if (qwenMotor) {
        qwenMotorActual = qwenMotor;
      }
      if (modo === "qwen" && selectQwen.value) {
        await api("/api/config", {
          method: "POST",
          body: JSON.stringify({ voz_qwen: selectQwen.value }),
        });
      }
      const etiquetas = {
        tts: "Motor activo: TTS (sin GPU).",
        standard: "Motor activo: Qwen3 Estándar (mín. 4 GB VRAM).",
        faster: "Motor activo: Qwen3 Rápido (CUDA Graphs, mín. 6 GB VRAM).",
      };
      mostrarDiagFeedback(etiquetas[clave] || "Motor actualizado.");
    } catch (err) {
      mostrarDiagFeedback(err.message, true);
    } finally {
      cambiandoMotor = false;
      await cargarEstado(false).catch(() => {});
    }
  }

  if (cardMotorTts) {
    cardMotorTts.addEventListener("click", () => seleccionarMotorDesdePanel("tts"));
  }
  if (cardMotorQwenStd) {
    cardMotorQwenStd.addEventListener("click", () => seleccionarMotorDesdePanel("qwen", "standard"));
  }
  if (cardMotorQwenFast) {
    cardMotorQwenFast.addEventListener("click", () => seleccionarMotorDesdePanel("qwen", "faster"));
  }

  if (btnFrasesIzq && listaFrases) {
    btnFrasesIzq.addEventListener("click", () => {
      listaFrases.scrollBy({ left: -140, behavior: "smooth" });
    });
  }
  if (btnFrasesDer && listaFrases) {
    btnFrasesDer.addEventListener("click", () => {
      listaFrases.scrollBy({ left: 140, behavior: "smooth" });
    });
  }
  if (listaFrases) {
    listaFrases.addEventListener("scroll", actualizarFlechasFrases, { passive: true });
    window.addEventListener("resize", actualizarFlechasFrases, { passive: true });
  }
  if (inputQwenRefText && btnGuardarQwenTxt) {
    inputQwenRefText.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" && (ev.ctrlKey || ev.metaKey)) {
        ev.preventDefault();
        btnGuardarQwenTxt.click();
      }
    });
  }

  const tabsNav = [tabTts, tabQwen, tabEstado].filter(Boolean);
  for (let idx = 0; idx < tabsNav.length; idx++) {
    tabsNav[idx].addEventListener("keydown", (ev) => {
      if (ev.key !== "ArrowRight" && ev.key !== "ArrowLeft") return;
      ev.preventDefault();
      const dir = ev.key === "ArrowRight" ? 1 : -1;
      const sig = tabsNav[(idx + dir + tabsNav.length) % tabsNav.length];
      sig.focus();
      sig.click();
    });
  }

  tabTts.addEventListener("click", () => seleccionarModo("tts"));
  tabQwen.addEventListener("click", () => seleccionarModo("qwen"));
  tabEstado.addEventListener("click", () => cambiarVista("estado"));
  btnIrDiagnostico.addEventListener("click", () => cambiarVista("estado"));
  btnDescargarVbCableAlerta.addEventListener("click", () => abrirWebVbCable());

  async function minimizarVentana() {
    await api("/api/sistema/minimizar", { method: "POST" }).catch(() => {});
  }

  let focoAntesConfig = null;
  function abrirModalConfig() {
    if (!modalConfig) return;
    focoAntesConfig = document.activeElement;
    if (cfgFeedback) cfgFeedback.classList.add("hidden");
    modalConfig.classList.remove("hidden");
    if (chkSiempreVisible) chkSiempreVisible.focus();
  }

  function cerrarModalConfig() {
    if (!modalConfig) return;
    modalConfig.classList.add("hidden");
    if (focoAntesConfig && typeof focoAntesConfig.focus === "function") {
      focoAntesConfig.focus();
      focoAntesConfig = null;
    }
  }

  let focoAntesAyuda = null;
  function abrirModalAyuda() {
    if (!modalAyuda) return;
    focoAntesAyuda = document.activeElement;
    modalAyuda.classList.remove("hidden");
    if (btnAyudaCerrar) btnAyudaCerrar.focus();
  }

  function cerrarModalAyuda() {
    if (!modalAyuda) return;
    modalAyuda.classList.add("hidden");
    if (focoAntesAyuda && typeof focoAntesAyuda.focus === "function") {
      focoAntesAyuda.focus();
      focoAntesAyuda = null;
    }
  }

  if (btnMinimizar) btnMinimizar.addEventListener("click", minimizarVentana);
  if (btnCfgMinimizar) {
    btnCfgMinimizar.addEventListener("click", () => {
      cerrarModalConfig();
      minimizarVentana();
    });
  }
  if (btnConfig) btnConfig.addEventListener("click", abrirModalConfig);
  if (btnCfgCerrar) btnCfgCerrar.addEventListener("click", cerrarModalConfig);
  if (modalConfig) {
    modalConfig.addEventListener("click", (ev) => {
      if (ev.target === modalConfig) cerrarModalConfig();
    });
  }
  if (btnAyuda) btnAyuda.addEventListener("click", abrirModalAyuda);
  if (btnAyudaCerrar) btnAyudaCerrar.addEventListener("click", cerrarModalAyuda);
  if (modalAyuda) {
    modalAyuda.addEventListener("click", (ev) => {
      if (ev.target === modalAyuda) cerrarModalAyuda();
    });
  }
  async function restablecerFrasesPorDefecto() {
    try {
      const data = await api("/api/frases/restablecer", { method: "POST" });
      frasesRapidas = data.frases || [];
      renderFrases();
      mostrarFeedback("Frases rápidas restablecidas a las predeterminadas.");
      if (cfgFeedback) {
        cfgFeedback.textContent = "Frases rápidas restablecidas.";
        cfgFeedback.classList.remove("error", "hidden");
      }
    } catch (err) {
      mostrarFeedback(err.message, true);
      if (cfgFeedback) {
        cfgFeedback.textContent = err.message;
        cfgFeedback.classList.add("error");
        cfgFeedback.classList.remove("hidden");
      }
    }
  }

  if (btnRestablecerFrases) {
    btnRestablecerFrases.addEventListener("click", restablecerFrasesPorDefecto);
  }
  if (btnCfgRestablecerFrases) {
    btnCfgRestablecerFrases.addEventListener("click", restablecerFrasesPorDefecto);
  }

  if (btnCfgVoces) btnCfgVoces.addEventListener("click", abrirCarpetaVoces);
  if (btnLimpiarCache) {
    btnLimpiarCache.addEventListener("click", async () => {
      try {
        const res = await api("/api/cache/limpiar", { method: "POST" });
        if (cfgFeedback) {
          cfgFeedback.textContent = `Caché limpiada (${res.eliminados || 0} archivos eliminados).`;
          cfgFeedback.classList.remove("error", "hidden");
        }
      } catch (err) {
        if (cfgFeedback) {
          cfgFeedback.textContent = err.message;
          cfgFeedback.classList.add("error");
          cfgFeedback.classList.remove("hidden");
        }
      }
    });
  }
  if (btnSalirApp) {
    btnSalirApp.addEventListener("click", async () => {
      await api("/api/sistema/salir", { method: "POST" }).catch(() => {});
      window.close();
    });
  }
  if (btnCerrarApp) {
    btnCerrarApp.addEventListener("click", async () => {
      const ok = await confirmarCambioMotor(
        "¿Cerrar VozChat?",
        "Se detendrá el puente de voz y se cerrará la aplicación.",
        "Sí, cerrar",
        true
      );
      if (!ok) return;
      await api("/api/sistema/salir", { method: "POST" }).catch(() => {});
      window.close();
    });
  }
  if (btnQwenIrEstado) {
    btnQwenIrEstado.addEventListener("click", () => cambiarVista("estado"));
  }
  document.addEventListener("keydown", (ev) => {
    if (modalConfig && !modalConfig.classList.contains("hidden")) {
      if (ev.key === "Escape") {
        ev.preventDefault();
        cerrarModalConfig();
        return;
      }
      atraparFocoEnModal(modalConfig, ev);
      return;
    }
    if (modalAyuda && !modalAyuda.classList.contains("hidden")) {
      if (ev.key === "Escape") {
        ev.preventDefault();
        cerrarModalAyuda();
        return;
      }
      atraparFocoEnModal(modalAyuda, ev);
      return;
    }
    if (
      ev.key === "Escape"
      && modalMotor
      && modalMotor.classList.contains("hidden")
      && btnDetener
      && !btnDetener.disabled
    ) {
      ev.preventDefault();
      btnDetener.click();
    }
  });

  btnProbar.addEventListener("click", async () => {
    try {
      mostrarFeedback("Enviando audio de prueba...");
      mostrarDiagFeedback("Enviando audio de prueba por VB-Cable...");
      const data = await api("/api/probar", { method: "POST" });
      const pct = Math.round((data.nivel || 0) * 100);
      meterFill.style.width = `${pct}%`;
      meterValor.textContent = `${pct}%`;
      mostrarFeedback("Prueba enviada por VB-Cable.");
      mostrarDiagFeedback("Prueba de sonido enviada por VB-Cable.");
      setTimeout(() => {
        meterFill.style.width = "0%";
        meterValor.textContent = "0%";
      }, 2200);
    } catch (err) {
      mostrarFeedback(err.message, true);
      mostrarDiagFeedback(err.message, true);
    }
  });

  if (btnDescargarUpdate) {
    btnDescargarUpdate.addEventListener("click", () => abrirDescargaConFeedback(btnDescargarUpdate));
  }
  if (btnCerrarUpdate && bannerActualizacion) {
    btnCerrarUpdate.addEventListener("click", () => {
      bannerActualizacion.classList.add("hidden");
    });
  }

  cargarEstado(true)
    .then(() => comprobarActualizaciones())
    .catch((err) => mostrarFeedback(err.message, true));
})();
