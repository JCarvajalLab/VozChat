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
  const btnDictar = document.getElementById("btn-dictar");
  const btnPrevisualizar = document.getElementById("btn-previsualizar");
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
  const btnAutoQwenTxt = document.getElementById("btn-auto-qwen-txt");
  const btnAutoQwenEditor = document.getElementById("btn-auto-qwen-editor");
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
  const chkHablarAlDictar = document.getElementById("chk-hablar-al-dictar");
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
  const selectIdioma = document.getElementById("select-idioma");
  const selectFiltroVoces = document.getElementById("select-filtro-voces");
  const btnCfgDiccionario = document.getElementById("btn-cfg-diccionario");
  const modalDiccionario = document.getElementById("modal-diccionario");
  const btnDicCerrar = document.getElementById("btn-dic-cerrar");
  const inputDicClave = document.getElementById("input-dic-clave");
  const inputDicValor = document.getElementById("input-dic-valor");
  const btnDicAgregar = document.getElementById("btn-dic-agregar");
  const listaDiccionario = document.getElementById("lista-diccionario");
  const btnDicRestablecer = document.getElementById("btn-dic-restablecer");
  const dicFeedback = document.getElementById("dic-feedback");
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
    textoConfirmar = t("btnSwitchConfirm"),
    esPeligro = false
  ) {
    if (!modalMotor || !modalMotorTitulo || !modalMotorTexto || !btnModalCancelar || !btnModalConfirmar) {
      return Promise.resolve(true);
    }
    return new Promise((resolve) => {
      const focoPrevio = document.activeElement;
      modalMotorTitulo.textContent = titulo;
      modalMotorTexto.textContent = mensaje;
      btnModalCancelar.textContent = t("btnCancelar");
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
    if (selectMicrofono) selectMicrofono.disabled = bloquear || !vbCableDisponibleActual;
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
        t("switchTtsTitle"),
        t("switchTtsMsg")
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
        tts: t("modoTts"),
        qwen: t("modoQwen"),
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
    if (synthProgressLabel) synthProgressLabel.textContent = t("listoHablar");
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
    synthProgressWrap.classList.toggle("is-active", autoOcultarMs === 0 && pct === 100 && label === t("reproduciendo"));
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
          mostrarFeedback(`${t("listoSeg")} (${tiempoTexto} s).`);
          finalizarBarraProgreso(t("completado"), 100, `100% · ${tiempoTexto} s`, 1800);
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
      const textoVisible = (!editandoFrases && idiomaUiActual === "en")
        ? (FRASES_EN_TRADUCCION[frase] || frase)
        : frase;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quick-chip";
      btn.textContent = textoVisible;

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
        btn.title = idiomaUiActual === "en"
          ? "Click to speak now · Shift+Click to load into box"
          : "Clic para hablar al instante · Shift+Clic para cargar en la caja";
        btn.addEventListener("click", (ev) => {
          if (ev.shiftKey) {
            textoInput.value = textoVisible;
            actualizarContador();
            textoInput.focus();
            revisarOrtografia();
            mostrarFeedback(idiomaUiActual === "en" ? "Phrase loaded into box." : "Frase cargada en la caja de texto.");
            return;
          }
          enviarTexto(textoVisible);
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
      li.textContent = t("historialVacio");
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
      estadoPillTexto.textContent = t("estadoRevisar");
      alertaCritica.classList.toggle("hidden", vistaActual === "estado");
      const rojo = diag.items.find((i) => i.estado === "rojo");
      alertaCriticaTexto.textContent = rojo ? rojo.mensaje : t("problemaAudio");
      const faltaCable = diag.items.some(
        (i) => i.id === "vb_cable" && i.estado === "rojo"
      );
      btnDescargarVbCableAlerta.classList.toggle("hidden", !faltaCable);
    } else if (tieneAmarillo) {
      estadoPillDot.classList.add("dot-amarillo");
      estadoPillTexto.textContent = t("estadoTab");
      alertaCritica.classList.add("hidden");
      btnDescargarVbCableAlerta.classList.add("hidden");
    } else {
      estadoPillDot.classList.add("dot-verde");
      estadoPillTexto.textContent = t("estadoOk");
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
        const btnInst = document.createElement("button");
        btnInst.id = "btn-instalar-qwen";
        btnInst.type = "button";
        btnInst.className = instalandoQwenActivo
          ? "btn btn-danger btn-sm diag-action"
          : "btn btn-primary btn-sm diag-action";
        btnInst.textContent = instalandoQwenActivo ? t("qwenCancelInstall") : t("qwenInstall");
        btnInst.addEventListener("click", () => {
          if (instalandoQwenActivo) {
            cancelarInstalacionQwen();
          } else {
            iniciarInstalacionQwen();
          }
        });
        li.appendChild(btnInst);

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
          ? t("qwenUpdateRec")
          : t("qwenUpToDate");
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
        btn.textContent = t("qwenUninstall");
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
      } else if (item.accion === "instalar_dictado") {
        const btnInst = document.createElement("button");
        btnInst.id = "btn-instalar-dictado";
        btnInst.type = "button";
        btnInst.className = instalandoDictadoActivo
          ? "btn btn-danger btn-sm diag-action"
          : "btn btn-primary btn-sm diag-action";
        btnInst.textContent = instalandoDictadoActivo ? t("dictadoCancelInstall") : t("dictadoInstall");
        btnInst.addEventListener("click", () => {
          if (instalandoDictadoActivo) {
            cancelarInstalacionDictado();
          } else {
            iniciarInstalacionDictado();
          }
        });
        li.appendChild(btnInst);

        const barraWrap = document.createElement("div");
        barraWrap.id = "dictado-progreso-wrap";
        barraWrap.className = instalandoDictadoActivo ? "qwen-progress" : "qwen-progress hidden";
        barraWrap.innerHTML =
          '<div class="qwen-progress-top">' +
          '<span id="dictado-progreso-texto" class="diag-msg">Preparando instalación...</span>' +
          '<span id="dictado-progreso-pct" class="qwen-progress-pct">0%</span>' +
          '</div>' +
          '<div class="meter-track"><div id="dictado-progreso-fill" class="meter-fill"></div></div>';
        li.appendChild(barraWrap);
      } else if (item.accion === "desinstalar_dictado") {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-secondary btn-sm diag-action";
        btn.textContent = t("dictadoUninstall");
        btn.addEventListener("click", () => desinstalarDictado());
        li.appendChild(btn);
      }

      listaDiag.appendChild(li);
    }
  }

  function renderMonitor(dispositivos, monitorId) {
    selectMonitor.innerHTML = "";
    const optOff = document.createElement("option");
    optOff.value = "";
    optOff.textContent = t("monitorOff");
    selectMonitor.appendChild(optOff);

    for (const dev of dispositivos) {
      if (dev.es_vb_cable || dev.es_virtual) continue;
      const opt = document.createElement("option");
      opt.value = String(dev.indice);
      opt.textContent = dev.es_predeterminado
        ? `${dev.nombre} (${t("winDefault")})`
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
    optOff.textContent = vbCableDisponibleActual
      ? t("micOff")
      : t("vbMissing");
    selectMicrofono.appendChild(optOff);

    if (vbCableDisponibleActual) {
      for (const dev of microfonos || []) {
        if (dev.es_vb_cable || dev.es_virtual) continue;
        const opt = document.createElement("option");
        opt.value = String(dev.indice);
        opt.textContent = dev.es_predeterminado
          ? `${dev.nombre} (${t("winDefault")})`
          : dev.nombre;
        if (microfonoId !== null && microfonoId !== undefined && dev.indice === microfonoId) {
          opt.selected = true;
        }
        selectMicrofono.appendChild(opt);
      }
      selectMicrofono.title = "";
    } else {
      selectMicrofono.title = t("vbMissingHint");
    }

    const bloquearPorModo = vistaActual === "qwen" && !qwenDisponibleActual;
    selectMicrofono.disabled = bloquearPorModo || !vbCableDisponibleActual;

    microSilenciadoActual = Boolean(silenciado);
    const activo = vbCableDisponibleActual && microfonoId !== null && microfonoId !== undefined;
    microActivoActual = activo;
    btnSilenciarMicro.disabled = !activo || bloquearPorModo;
    btnSilenciarMicro.textContent = microSilenciadoActual
      ? t("micMuted")
      : t("muteMic");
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
      badgeMotorTts.textContent = activoTts ? t("badgeActive") : t("badgeAvailable");
    }

    if (cardMotorQwenStd && badgeMotorQwenStd) {
      const permStd = vram >= 4;
      const habStd = permStd && qwenOk;
      const activoStd = habStd && modoQwen && qwenMotor === "standard";
      cardMotorQwenStd.disabled = !habStd;
      cardMotorQwenStd.classList.toggle("locked", !habStd);
      cardMotorQwenStd.classList.toggle("active", activoStd);
      badgeMotorQwenStd.textContent = !permStd
        ? t("badgeReq4")
        : activoStd
          ? t("badgeActive")
          : !qwenOk
            ? t("badgeNotInstalled")
            : t("badgeAvailable");
    }

    if (cardMotorQwenFast && badgeMotorQwenFast) {
      const permFast = vram >= 6;
      const habFast = permFast && qwenOk;
      const activoFast = habFast && modoQwen && qwenMotor === "faster";
      cardMotorQwenFast.disabled = !habFast;
      cardMotorQwenFast.classList.toggle("locked", !habFast);
      cardMotorQwenFast.classList.toggle("active", activoFast);
      badgeMotorQwenFast.textContent = !permFast
        ? t("badgeReq6")
        : activoFast
          ? t("badgeActive")
          : !qwenOk
            ? t("badgeNotInstalled")
            : t("badgeAvailable");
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
      vocesQwen.length === 0 ? t("qwenNoClips") : t("qwenSelectClip");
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
      const gpuTexto = formatearMensajeGpu(qwenInfo && qwenInfo.gpu);
      const gpuMsg = gpuTexto ? ` · ${gpuTexto}` : "";
      qwenHint.textContent = qwenOk
        ? `${t("qwenHintOk")}${gpuMsg}.`
        : `${t("qwenHintMissing")}${gpuMsg}.`;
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
    const wrap = document.getElementById("qwen-progreso-wrap");
    if (btnInst) {
      btnInst.textContent = activo ? t("qwenCancelInstall") : t("qwenInstall");
      btnInst.classList.toggle("btn-danger", activo);
      btnInst.classList.toggle("btn-primary", !activo);
    }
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
      t("qwenCancelTitle"),
      t("qwenCancelMsg"),
      t("qwenCancelBtn"),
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
      t("qwenUninstallTitle"),
      t("qwenUninstallMsg"),
      t("qwenUninstallBtn"),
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

  let dictadoDisponible = false;
  let dictadoActivo = false;
  let hablarAlDictar = false;
  let textoBaseDictado = "";
  let timerPollingDictado = null;
  let instalandoDictadoActivo = false;
  let timerProgresoDictado = null;

  function combinarTextoDictado(base, agregado) {
    const limpio = String(agregado || "").trim();
    let resultado = String(base || "");
    if (limpio) {
      if (!resultado.trim()) {
        resultado = limpio;
      } else {
        const sep = resultado.endsWith(" ") || resultado.endsWith("\n") ? "" : " ";
        resultado = `${resultado}${sep}${limpio}`;
      }
    }
    if (resultado.length > maxCaracteres) {
      resultado = resultado.slice(0, maxCaracteres);
    }
    return resultado;
  }

  function actualizarBotonDictado(activo, procesando = false) {
    dictadoActivo = Boolean(activo);
    if (!btnDictar) return;
    btnDictar.classList.toggle("is-recording", dictadoActivo);
    btnDictar.setAttribute("aria-pressed", dictadoActivo ? "true" : "false");
    btnDictar.disabled = Boolean(procesando);
    const span = btnDictar.querySelector("span");
    if (span) {
      if (procesando) {
        span.textContent = t("btnDictarProc");
      } else if (dictadoActivo) {
        span.textContent = t("btnDictarEscuchando");
      } else {
        span.textContent = t("btnDictar");
      }
    }
  }

  function agregarTextoDictado(fragmentos) {
    if (!Array.isArray(fragmentos) || fragmentos.length === 0 || !textoInput) return;
    let actual = textoInput.value;
    for (const frag of fragmentos) {
      const limpio = String(frag || "").trim();
      if (!limpio) continue;
      if (!actual.trim()) {
        actual = limpio;
      } else {
        const sep = actual.endsWith(" ") || actual.endsWith("\n") ? "" : " ";
        actual = `${actual}${sep}${limpio}`;
      }
    }
    if (actual.length > maxCaracteres) {
      actual = actual.slice(0, maxCaracteres);
    }
    textoInput.value = actual;
    actualizarContador();
    programarRevisionOrtografia();
  }

  function iniciarPollingDictado() {
    clearInterval(timerPollingDictado);
    timerPollingDictado = setInterval(async () => {
      try {
        const st = await api("/api/dictado/estado");
        dictadoDisponible = Boolean(st.disponible);
        if (st.error) {
          mostrarFeedback(st.error, true);
        }
        if (typeof st.texto_parcial === "string" && st.texto_parcial.trim() && textoInput) {
          textoInput.value = combinarTextoDictado(textoBaseDictado, st.texto_parcial);
          actualizarContador();
        }
        if (!st.escuchando && !st.procesando) {
          clearInterval(timerPollingDictado);
          timerPollingDictado = null;
          actualizarBotonDictado(false, false);
        }
      } catch {
        clearInterval(timerPollingDictado);
        timerPollingDictado = null;
        actualizarBotonDictado(false, false);
      }
    }, 400);
  }

  async function alternarDictado() {
    if (!dictadoActivo && !dictadoDisponible) {
      mostrarFeedback(t("dictadoMissingMsg"), true);
      if (typeof cambiarVista === "function") {
        cambiarVista("estado");
      }
      return;
    }
    if (dictadoActivo) {
      clearInterval(timerPollingDictado);
      timerPollingDictado = null;
      actualizarBotonDictado(false, true);
      mostrarFeedback(t("btnDictarProc"));
      try {
        const st = await api("/api/dictado/detener", { method: "POST" });
        if (st.error) {
          mostrarFeedback(st.error, true);
        } else {
          const finalTxt =
            st.texto || (Array.isArray(st.textos) ? st.textos.join(" ") : "");
          if (finalTxt && textoInput) {
            textoInput.value = combinarTextoDictado(textoBaseDictado, finalTxt);
            actualizarContador();
            programarRevisionOrtografia();
          }
          mostrarFeedback(t("dictadoStopped"));
          if (finalTxt && hablarAlDictar) {
            actualizarBotonDictado(false, false);
            await enviarTexto();
            return;
          }
          if (textoInput) textoInput.focus();
        }
      } catch (err) {
        mostrarFeedback(err.message, true);
      } finally {
        actualizarBotonDictado(false, false);
      }
      return;
    }
    try {
      textoBaseDictado = textoInput ? textoInput.value : "";
      await api("/api/dictado/iniciar", {
        method: "POST",
        body: JSON.stringify({ idioma: idiomaUiActual || "auto" }),
      });
      actualizarBotonDictado(true, false);
      mostrarFeedback(t("dictadoListeningMsg"));
      iniciarPollingDictado();
    } catch (err) {
      mostrarFeedback(err.message, true);
      actualizarBotonDictado(false, false);
    }
  }

  function actualizarControlesInstalacionDictado(activo) {
    instalandoDictadoActivo = activo;
    const btnInst = document.getElementById("btn-instalar-dictado");
    const wrap = document.getElementById("dictado-progreso-wrap");
    if (btnInst) {
      btnInst.textContent = activo ? t("dictadoCancelInstall") : t("dictadoInstall");
      btnInst.classList.toggle("btn-danger", activo);
      btnInst.classList.toggle("btn-primary", !activo);
    }
    if (wrap) wrap.classList.toggle("hidden", !activo);
  }

  async function iniciarInstalacionDictado() {
    try {
      actualizarControlesInstalacionDictado(true);
      await api("/api/dictado/instalar", { method: "POST" });
      mostrarFeedback(t("dictadoInstallingMsg"));
      await sondearProgresoDictado();
    } catch (err) {
      actualizarControlesInstalacionDictado(false);
      mostrarFeedback(err.message, true);
    }
  }

  async function cancelarInstalacionDictado() {
    const ok = await confirmarCambioMotor(
      t("dictadoCancelTitle"),
      t("dictadoCancelMsg"),
      t("qwenCancelBtn"),
      true
    );
    if (!ok) return;
    clearInterval(timerProgresoDictado);
    timerProgresoDictado = null;
    try {
      await api("/api/dictado/cancelar-instalacion", { method: "POST" });
      actualizarControlesInstalacionDictado(false);
      await cargarEstado(false);
      mostrarDiagFeedback(t("dictadoCancelledMsg"));
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function sondearProgresoDictado() {
    clearInterval(timerProgresoDictado);
    actualizarControlesInstalacionDictado(true);

    timerProgresoDictado = setInterval(async () => {
      try {
        const p = await api("/api/dictado/progreso");
        const fill = document.getElementById("dictado-progreso-fill");
        const txt = document.getElementById("dictado-progreso-texto");
        const pctEl = document.getElementById("dictado-progreso-pct");
        const pct = Math.max(0, Math.min(100, Number(p.porcentaje || 0)));
        if (fill) fill.style.width = `${pct}%`;
        if (pctEl) pctEl.textContent = `${pct}%`;
        if (txt) txt.textContent = p.error || p.mensaje || "Instalando...";

        if (!p.activo) {
          clearInterval(timerProgresoDictado);
          timerProgresoDictado = null;
          actualizarControlesInstalacionDictado(false);
          if (p.error) {
            mostrarFeedback(p.error, true);
            mostrarDiagFeedback(p.error, true);
          } else if (pct === 100) {
            mostrarFeedback(p.mensaje || t("dictadoReadyMsg"));
            mostrarDiagFeedback(p.mensaje || t("dictadoReadyMsg"));
            await cargarEstado(false);
          }
        }
      } catch {
        clearInterval(timerProgresoDictado);
        timerProgresoDictado = null;
        actualizarControlesInstalacionDictado(false);
      }
    }, 800);
  }

  async function desinstalarDictado() {
    const ok = await confirmarCambioMotor(
      t("dictadoUninstallTitle"),
      t("dictadoUninstallMsg"),
      t("qwenUninstallBtn"),
      true
    );
    if (!ok) return;
    try {
      await api("/api/dictado/desinstalar", { method: "POST" });
      dictadoDisponible = false;
      actualizarBotonDictado(false);
      await cargarEstado(false);
      mostrarFeedback(t("dictadoUninstalledMsg"));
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
    "en-US": "EE. UU.",
    "en-GB": "Reino Unido",
    "en-AU": "Australia",
    "en-CA": "Canadá",
    "en-IN": "India",
    "en-IE": "Irlanda",
    "en-NZ": "Nueva Zelanda",
    "en-ZA": "Sudáfrica",
    "ja-JP": "Japón",
    "pt-BR": "Brasil",
    "pt-PT": "Portugal",
    "fr-FR": "Francia",
    "fr-CA": "Canadá (FR)",
    "de-DE": "Alemania",
    "it-IT": "Italia",
    "ko-KR": "Corea",
    "zh-CN": "China",
  };

  let idiomaUiActual = "es";
  let filtroVocesActual = "es";
  let diccionarioReglas = {};

  const I18N_TEXTOS = {
    es: {
      subtitle: "Puente de voz local para VB-Cable",
      estadoTab: "Estado",
      estadoOk: "Estado (OK)",
      estadoRevisar: "Estado (Revisar)",
      problemaAudio: "Hay un problema de audio.",
      placeholderTexto: "Escribe tu mensaje y presiona Enter para hablar... (Shift+Enter para nueva línea)",
      listoHablar: "Listo para hablar",
      listoSeg: "Listo",
      reproduciendo: "Reproduciendo...",
      completado: "Completado",
      modoTts: "Modo TTS activo (Qwen3 liberado de memoria).",
      modoQwen: "Modo Qwen3-TTS activo.",
      btnHablar: "Hablar ↵",
      btnDetener: "Detener",
      btnProbarLocal: "Probar",
      previsualizandoPrefix: "Probando en PC",
      btnDictar: "Dictar",
      btnDictarEscuchando: "Escuchando...",
      btnDictarProc: "Transcribiendo...",
      dictadoInstall: "Instalar dictado",
      dictadoCancelInstall: "Cancelar instalación",
      dictadoUninstall: "Desinstalar",
      dictadoMissingMsg: "Dictado por voz (Whisper) no está instalado. Instálalo en la pestaña Estado.",
      dictadoListeningMsg: "Escuchando y transcribiendo en vivo... pulsa de nuevo para finalizar.",
      dictadoStopped: "Dictado detenido.",
      dictadoInstallingMsg: "Instalando dictado por voz (Whisper CPU) en .venv-whisper...",
      dictadoCancelTitle: "¿Cancelar instalación de Dictado?",
      dictadoCancelMsg: "Se detendrá la descarga en curso y se eliminarán los archivos de .venv-whisper.",
      dictadoCancelledMsg: "Instalación de dictado cancelada y eliminada.",
      dictadoReadyMsg: "¡Dictado por voz listo!",
      dictadoUninstallTitle: "¿Desinstalar Dictado (Whisper)?",
      dictadoUninstallMsg: "Se eliminará la carpeta .venv-whisper de tu equipo. Podrás volver a instalarla cuando quieras.",
      dictadoUninstalledMsg: "Dictado por voz desinstalado.",
      lblVozBase: "Voz base",
      lblMicro: "Mi micrófono (mezcla hacia VB-Cable)",
      micOff: "Desactivado (solo texto)",
      vbMissing: "VB-Cable no instalado",
      vbMissingHint: "Instala VB-Cable (CABLE Input) para usar el puente de micrófono",
      muteMic: "Silenciar micro",
      micMuted: "Micro silenciado",
      lblMonitor: "Escucharme (audífonos)",
      monitorOff: "Desactivado",
      winDefault: "Principal de Windows",
      lblVolumen: "Volumen",
      qwenLabel: "Voz clonada (Qwen3-TTS 0.6B)",
      qwenNoClips: "Sin clips en voces/",
      qwenSelectClip: "Seleccionar un clip",
      qwenAbrir: "Abrir",
      qwenHintOk: "Usa un clip limpio de 3–15 s (.wav o .mp3) en voces/",
      qwenHintMissing: "Requiere instalación opcional desde la pestaña Estado",
      qwenRefLbl: "Transcripción exacta del clip (opcional — mejora el acento)",
      qwenAgregarTxt: "Agregar texto del clip",
      qwenAutoTxt: "Auto-transcribir",
      qwenAutoProc: "Transcribiendo clip...",
      qwenAutoOk: "Clip transcrito y guardado (modo ICL activo).",
      qwenAutoVacio: "No se detectó voz clara en el clip.",
      qwenMissingBanner: "Qwen3-TTS no está instalado. Para habilitarlo debes instalar Qwen3 desde la pestaña Estado.",
      qwenIrEstado: "Ir a Estado",
      historialTitulo: "Historial",
      historialHint: "Clic para cargar en la caja de texto.",
      btnEditar: "Editar",
      btnListo: "Listo",
      btnLimpiar: "Limpiar",
      nuevaFrasePh: "Nueva frase rápida (ej. ya vuelvo)",
      cfgTitulo: "Configuración",
      cfgCerrar: "Cerrar",
      cfgSecComp: "Comportamiento",
      cfgTopLbl: "Siempre en primer plano",
      cfgTopDesc: "Mantiene la ventana visible encima de juegos u otras apps",
      cfgAutoSpeakLbl: "Hablar al terminar de dictar",
      cfgAutoSpeakDesc: "Envía automáticamente la frase al detener el dictado (Alt+D)",
      cfgLangLbl: "Idioma / Language",
      cfgLangDesc: "Cambia el idioma principal de la interfaz",
      cfgDicLbl: "Diccionario de pronunciación",
      cfgDicDesc: "Reemplaza abreviaturas o apodos antes de hablar",
      cfgAtajoLbl: "Atajo global",
      cfgAtajoDesc: "Enfoca VozChat desde cualquier juego o app",
      cfgSecFiles: "Archivos y mantenimiento",
      cfgVocesLbl: "Carpeta de voces",
      cfgVocesDesc: "Clips de Qwen3 (.wav/.mp3) y modelos offline",
      cfgVocesBtn: "Abrir voces/",
      cfgCacheLbl: "Caché de audio",
      cfgCacheDesc: "Libera audios guardados en disco y memoria",
      cfgCacheBtn: "Limpiar caché",
      cfgMin: "Minimizar",
      cfgSalir: "Salir de VozChat",
      ayudaTitulo: "Guía rápida de VozChat",
      ayuda1T: "Configura Discord o tu juego (una sola vez):",
      ayuda1D: "En los ajustes de voz, elige <code>CABLE Output</code> como tu micrófono de entrada.",
      ayuda2T: "Escribe y habla al instante:",
      ayuda2D: "Escribe y presiona <code>Enter</code> para hablar, o pulsa <code>Probar</code> para escucharlo solo en tus audífonos antes de enviarlo. En frases rápidas, clic habla al tiro y <code>Shift+Clic</code> solo la copia en la caja.",
      ayuda3T: "Atajos cómodos mientras juegas:",
      ayuda3D: "<code>Ctrl+Shift+Espacio</code> enfoca VozChat, <code>Alt+D</code> inicia/detiene el dictado por voz y <code>Esc</code> detiene el audio al momento.",
      estadoTitulo: "Panel de estado y diagnóstico",
      estadoDesc: "Verifica que VB-Cable, la salida de audio y los motores de voz funcionen bien.",
      btnProbar: "Probar sonido",
      btnRevisar: "Revisar de nuevo",
      lblNivelPrueba: "Nivel de prueba",
      vramTitulo: "GPU y selector de motor",
      dicTitulo: "Diccionario de pronunciación",
      dicDesc: "Palabras clave que se reemplazan automáticamente al hablar (sin alterar tu historial).",
      dicListTitulo: "Reglas activas",
      btnAgregar: "Agregar",
      btnRestablecer: "Restablecer",
      btnGuardar: "Guardar",
      btnCancelar: "Cancelar",
      filtroTodos: "Todos",
      vramTtsMeta: "No requiere GPU · ~0.5 s",
      vramQwenStdTitle: "Qwen3 Estándar",
      vramQwenStdMeta: "Mín. 4 GB VRAM · ~10–25 s",
      vramQwenFastTitle: "Qwen3 Rápido",
      vramQwenFastMeta: "Mín. 6 GB VRAM · ~1–3 s",
      badgeActive: "Activo",
      badgeAvailable: "Disponible",
      badgeNotInstalled: "Sin instalar",
      badgeReq4: "Requiere 4 GB",
      badgeReq6: "Requiere 6 GB",
      qwenInstall: "Instalar Qwen3",
      qwenCancelInstall: "Cancelar instalación",
      qwenUpdateRec: "Actualizar Qwen3 (recomendado)",
      qwenUpToDate: "Última versión",
      qwenUninstall: "Desinstalar Qwen3",
      qwenCancelTitle: "¿Cancelar instalación de Qwen3?",
      qwenCancelMsg: "Se detendrá la descarga en curso y se eliminarán de inmediato los archivos preinstalados en .venv-qwen.",
      qwenCancelBtn: "Sí, cancelar",
      qwenUninstallTitle: "¿Desinstalar Qwen3-TTS?",
      qwenUninstallMsg: "Se eliminará la carpeta .venv-qwen de tu equipo. Podrás volver a instalarla cuando quieras.",
      qwenUninstallBtn: "Sí, desinstalar",
      switchTtsTitle: "¿Cambiar a TTS?",
      switchTtsMsg: "Se detendrá el proceso de Qwen3-TTS y se liberará la memoria VRAM de la GPU.",
      switchTtsPanelMsg: "Se detendrá el motor Qwen3 actual y se liberará la VRAM ocupada en tu GPU.",
      switchStdTitle: "¿Cambiar a Qwen3 Estándar?",
      switchStdMsg: "Esto detendrá el motor actual y cargará Qwen3 Estándar en tu GPU (puede tardar ~15 s).",
      switchFastTitle: "¿Cambiar a Qwen3 Rápido?",
      switchFastMsg: "Esto detendrá el motor actual y cargará Qwen3 Rápido con CUDA Graphs en tu GPU (puede tardar ~20 s).",
      switchDefaultTitle: "¿Cambiar de motor?",
      switchDefaultMsg: "¿Estás seguro de que quieres cambiar el motor de voz?",
      switchFeedback: "Cambiando motor...",
      btnSwitchConfirm: "Sí, cambiar",
      closeAppTitle: "¿Cerrar VozChat?",
      closeAppMsg: "Se detendrá el puente de voz y se cerrará la aplicación.",
      closeAppBtn: "Sí, cerrar",
      historialVacio: "Aún no has enviado mensajes.",
      reproduciendoPrefix: "Reproduciendo",
      origenCache: " (caché)",
      btnChecking: "Revisando...",
      diagStartCheck: "Iniciando revisión de componentes...",
      diagCheckingItem: "Revisando {item}...",
      diagLastCheckCrit: "Última revisión ({hora}): hay puntos críticos por revisar.",
      diagLastCheckOk: "Última revisión ({hora}): diagnóstico actualizado.",
      cacheClearedMsg: "Caché limpiada ({n} archivos eliminados).",
    },
    en: {
      subtitle: "Local voice bridge for VB-Cable",
      estadoTab: "Status",
      estadoOk: "Status (OK)",
      estadoRevisar: "Status (Check)",
      problemaAudio: "Audio issue detected.",
      placeholderTexto: "Type your message and press Enter to speak... (Shift+Enter for new line)",
      listoHablar: "Ready to speak",
      listoSeg: "Done",
      reproduciendo: "Playing...",
      completado: "Completed",
      modoTts: "Standard TTS mode active (Qwen3 unloaded).",
      modoQwen: "Qwen3-TTS mode active.",
      btnHablar: "Speak ↵",
      btnDetener: "Stop",
      btnProbarLocal: "Preview",
      previsualizandoPrefix: "Previewing locally",
      btnDictar: "Dictate",
      btnDictarEscuchando: "Listening...",
      btnDictarProc: "Transcribing...",
      dictadoInstall: "Install dictation",
      dictadoCancelInstall: "Cancel installation",
      dictadoUninstall: "Uninstall",
      dictadoMissingMsg: "Voice dictation (Whisper) is not installed. Install it from the Status tab.",
      dictadoListeningMsg: "Listening and transcribing live... click again to finish.",
      dictadoStopped: "Dictation stopped.",
      dictadoInstallingMsg: "Installing voice dictation (Whisper CPU) in .venv-whisper...",
      dictadoCancelTitle: "Cancel Dictation installation?",
      dictadoCancelMsg: "The download will stop and temporary files in .venv-whisper will be removed.",
      dictadoCancelledMsg: "Dictation installation cancelled and removed.",
      dictadoReadyMsg: "Voice dictation ready!",
      dictadoUninstallTitle: "Uninstall Dictation (Whisper)?",
      dictadoUninstallMsg: "The .venv-whisper folder will be removed. You can reinstall it anytime.",
      dictadoUninstalledMsg: "Voice dictation uninstalled.",
      lblVozBase: "Base voice",
      lblMicro: "My microphone (mix to VB-Cable)",
      micOff: "Disabled (text only)",
      vbMissing: "VB-Cable not installed",
      vbMissingHint: "Install VB-Cable (CABLE Input) to mix your microphone",
      muteMic: "Mute mic",
      micMuted: "Mic muted",
      lblMonitor: "Monitor (headphones)",
      monitorOff: "Disabled",
      winDefault: "Windows Default",
      lblVolumen: "Volume",
      qwenLabel: "Cloned voice (Qwen3-TTS 0.6B)",
      qwenNoClips: "No clips in voces/",
      qwenSelectClip: "Select a clip",
      qwenAbrir: "Open",
      qwenHintOk: "Use a clean 3–15 s (.wav or .mp3) clip in voces/",
      qwenHintMissing: "Requires optional install from the Status tab",
      qwenRefLbl: "Exact clip transcript (optional — improves accent)",
      qwenAgregarTxt: "Add clip text",
      qwenAutoTxt: "Auto-transcribe",
      qwenAutoProc: "Transcribing clip...",
      qwenAutoOk: "Clip transcribed and saved (ICL mode active).",
      qwenAutoVacio: "No clear speech detected in clip.",
      qwenMissingBanner: "Qwen3-TTS is not installed. Install Qwen3 from the Status tab to enable it.",
      qwenIrEstado: "Go to Status",
      historialTitulo: "History",
      historialHint: "Click to load into the text box.",
      btnEditar: "Edit",
      btnListo: "Done",
      btnLimpiar: "Clear",
      nuevaFrasePh: "New quick phrase (e.g. brb)",
      cfgTitulo: "Settings",
      cfgCerrar: "Close",
      cfgSecComp: "Behavior",
      cfgTopLbl: "Always on top",
      cfgTopDesc: "Keep the window visible above games or other apps",
      cfgAutoSpeakLbl: "Speak when dictation finishes",
      cfgAutoSpeakDesc: "Automatically sends the phrase when dictation stops (Alt+D)",
      cfgLangLbl: "Language / Idioma",
      cfgLangDesc: "Change the main interface language",
      cfgDicLbl: "Pronunciation dictionary",
      cfgDicDesc: "Replace abbreviations or nicknames before speaking",
      cfgAtajoLbl: "Global shortcut",
      cfgAtajoDesc: "Focus VozChat from any game or app",
      cfgSecFiles: "Files & maintenance",
      cfgVocesLbl: "Voices folder",
      cfgVocesDesc: "Qwen3 clips (.wav/.mp3) and offline models",
      cfgVocesBtn: "Open voces/",
      cfgCacheLbl: "Audio cache",
      cfgCacheDesc: "Free saved audio from disk and memory",
      cfgCacheBtn: "Clear cache",
      cfgMin: "Minimize",
      cfgSalir: "Quit VozChat",
      ayudaTitulo: "VozChat Quick Guide",
      ayuda1T: "Set up Discord or your game (once):",
      ayuda1D: "In voice settings, choose <code>CABLE Output</code> as your input microphone.",
      ayuda2T: "Type and speak instantly:",
      ayuda2D: "Type and press <code>Enter</code> to speak, or click <code>Preview</code> to hear it only on your headphones before sending. Click quick phrases to speak, or <code>Shift+Click</code> to load.",
      ayuda3T: "Handy shortcuts while gaming:",
      ayuda3D: "<code>Ctrl+Shift+Space</code> focuses VozChat, <code>Alt+D</code> toggles voice dictation, and <code>Esc</code> stops audio immediately.",
      estadoTitulo: "Status & Diagnostics",
      estadoDesc: "Verify that VB-Cable, audio output, and voice engines work properly.",
      btnProbar: "Test sound",
      btnRevisar: "Check again",
      lblNivelPrueba: "Test level",
      vramTitulo: "GPU & Engine Selector",
      dicTitulo: "Pronunciation dictionary",
      dicDesc: "Keywords automatically replaced before speaking (your history stays unchanged).",
      dicListTitulo: "Active rules",
      btnAgregar: "Add",
      btnRestablecer: "Reset",
      btnGuardar: "Save",
      btnCancelar: "Cancel",
      filtroTodos: "All",
      vramTtsMeta: "No GPU required · ~0.5 s",
      vramQwenStdTitle: "Qwen3 Standard",
      vramQwenStdMeta: "Min. 4 GB VRAM · ~10–25 s",
      vramQwenFastTitle: "Qwen3 Fast",
      vramQwenFastMeta: "Min. 6 GB VRAM · ~1–3 s",
      badgeActive: "Active",
      badgeAvailable: "Available",
      badgeNotInstalled: "Not installed",
      badgeReq4: "Requires 4 GB",
      badgeReq6: "Requires 6 GB",
      qwenInstall: "Install Qwen3",
      qwenCancelInstall: "Cancel installation",
      qwenUpdateRec: "Update Qwen3 (recommended)",
      qwenUpToDate: "Up to date",
      qwenUninstall: "Uninstall Qwen3",
      qwenCancelTitle: "Cancel Qwen3 installation?",
      qwenCancelMsg: "The ongoing download will stop and preinstalled files in .venv-qwen will be removed immediately.",
      qwenCancelBtn: "Yes, cancel",
      qwenUninstallTitle: "Uninstall Qwen3-TTS?",
      qwenUninstallMsg: "The .venv-qwen folder will be removed from your computer. You can reinstall it anytime.",
      qwenUninstallBtn: "Yes, uninstall",
      switchTtsTitle: "Switch to TTS?",
      switchTtsMsg: "The Qwen3-TTS process will stop and GPU VRAM will be freed.",
      switchTtsPanelMsg: "The current Qwen3 engine will stop and GPU VRAM will be freed.",
      switchStdTitle: "Switch to Qwen3 Standard?",
      switchStdMsg: "This will stop the current engine and load Qwen3 Standard on your GPU (may take ~15 s).",
      switchFastTitle: "Switch to Qwen3 Fast?",
      switchFastMsg: "This will stop the current engine and load Qwen3 Fast with CUDA Graphs on your GPU (may take ~20 s).",
      switchDefaultTitle: "Switch engine?",
      switchDefaultMsg: "Are you sure you want to switch the voice engine?",
      switchFeedback: "Switching engine...",
      btnSwitchConfirm: "Yes, switch",
      closeAppTitle: "Quit VozChat?",
      closeAppMsg: "The voice bridge will stop and the app will close.",
      closeAppBtn: "Yes, quit",
      historialVacio: "You haven't sent any messages yet.",
      reproduciendoPrefix: "Playing",
      origenCache: " (cached)",
      btnChecking: "Checking...",
      diagStartCheck: "Starting component check...",
      diagCheckingItem: "Checking {item}...",
      diagLastCheckCrit: "Last check ({hora}): critical issues need attention.",
      diagLastCheckOk: "Last check ({hora}): diagnostics updated.",
      cacheClearedMsg: "Cache cleared ({n} files removed).",
    },
  };

  const FRASES_EN_TRADUCCION = {
    "Sí": "Yes",
    "No": "No",
    "Jajaja": "Hahaha",
    "Esperen": "Wait",
    "No puedo hablar, pero los escucho": "I can't talk, I'm listening",
    "Ya vuelvo": "BRB",
  };

  function t(clave) {
    const dic = I18N_TEXTOS[idiomaUiActual] || I18N_TEXTOS.es;
    return dic[clave] || I18N_TEXTOS.es[clave] || clave;
  }

  function formatearMensajeGpu(gpu) {
    if (!gpu) return "";
    if (idiomaUiActual !== "en") return gpu.mensaje || "";
    const nombre = String(gpu.nombre || "").trim();
    if (!gpu.disponible) {
      if (nombre) {
        return `${nombre} (not compatible: Qwen3 requires NVIDIA CUDA) — Use the TTS tab`;
      }
      return "No NVIDIA CUDA GPU detected — Recommended: TTS tab (Edge-TTS / Piper)";
    }
    const vram = Number(gpu.vram_gb || 0).toFixed(1);
    const rec = gpu.recomendacion || "tts";
    const sufijo = rec === "faster"
      ? "Recommended: Qwen3 Fast (CUDA Graphs)"
      : rec === "standard"
        ? "Recommended: Qwen3 Standard (less VRAM)"
        : "Recommended: Edge-TTS / Piper (VRAM < 4 GB)";
    return `${nombre} (${vram} GB VRAM) — ${sufijo}`;
  }

  function aplicarIdiomaUI(lang) {
    const clave = lang === "en" ? "en" : "es";
    idiomaUiActual = clave;
    const set = (sel, val) => {
      const el = typeof sel === "string" ? document.querySelector(sel) : sel;
      if (el) el.textContent = val;
    };
    set(".subtitle", t("subtitle"));
    if (textoInput) textoInput.placeholder = t("placeholderTexto");
    if (synthProgressWrap && !synthProgressWrap.classList.contains("is-active")) {
      set(synthProgressLabel, t("listoHablar"));
    }
    set(btnHablar?.querySelector("span"), t("btnHablar"));
    set(btnDetener?.querySelector("span"), t("btnDetener"));
    set(btnPrevisualizar?.querySelector("span"), t("btnProbarLocal"));
    actualizarBotonDictado(dictadoActivo, false);
    set("#lbl-voz-base", t("lblVozBase"));
    set('label[for="select-microfono"]', t("lblMicro"));
    set('label[for="select-monitor"]', t("lblMonitor"));
    const lblVol = document.querySelector('label[for="range-volumen"]');
    if (lblVol && lblVol.firstChild) {
      lblVol.firstChild.textContent = `${t("lblVolumen")} `;
    }
    set('label[for="select-qwen"]', t("qwenLabel"));
    set(btnAbrirVocesQwen, t("qwenAbrir"));
    set('label[for="input-qwen-ref-text"]', t("qwenRefLbl"));
    set(btnAgregarQwenTxt, t("qwenAgregarTxt"));
    set(btnAutoQwenTxt, t("qwenAutoTxt"));
    set(btnAutoQwenEditor, t("qwenAutoTxt"));
    set(btnEditarQwenTxt, t("btnEditar"));
    set(btnGuardarQwenTxt, t("btnGuardar"));
    set(btnCancelarQwenTxt, t("btnCancelar"));
    set("#qwen-no-instalado > span", t("qwenMissingBanner"));
    set(btnQwenIrEstado, t("qwenIrEstado"));

    set(".history-card h2", t("historialTitulo"));
    set(".history-card > .hint", t("historialHint"));
    if (btnEditarFrases) set(btnEditarFrases, editandoFrases ? t("btnListo") : t("btnEditar"));
    set(btnLimpiarHistorial, t("btnLimpiar"));
    if (inputNuevaFrase) inputNuevaFrase.placeholder = t("nuevaFrasePh");
    set(btnAgregarFrase, t("btnAgregar"));
    set(btnRestablecerFrases, t("btnRestablecer"));

    set("#modal-config-titulo", t("cfgTitulo"));
    set(btnCfgCerrar, t("cfgCerrar"));
    const secTitles = document.querySelectorAll("#modal-config .cfg-section-title");
    if (secTitles[0]) secTitles[0].textContent = t("cfgSecComp");
    if (secTitles[1]) secTitles[1].textContent = t("cfgSecFiles");
    set('label[for="chk-siempre-visible"]', t("cfgTopLbl"));
    set('label[for="chk-siempre-visible"] + .cfg-desc', t("cfgTopDesc"));
    set("#lbl-cfg-autospeak", t("cfgAutoSpeakLbl"));
    set("#desc-cfg-autospeak", t("cfgAutoSpeakDesc"));
    set("#lbl-cfg-idioma", t("cfgLangLbl"));
    set("#desc-cfg-idioma", t("cfgLangDesc"));
    set("#lbl-cfg-diccionario", t("cfgDicLbl"));
    set("#desc-cfg-diccionario", t("cfgDicDesc"));
    const nReglas = Object.keys(diccionarioReglas || {}).length;
    set(btnCfgDiccionario, `${t("btnEditar")} (${nReglas})`);
    set("#lbl-cfg-atajo", t("cfgAtajoLbl"));
    set("#desc-cfg-atajo", t("cfgAtajoDesc"));
    set("#lbl-cfg-voces", t("cfgVocesLbl"));
    set("#desc-cfg-voces", t("cfgVocesDesc"));
    set("#lbl-cfg-cache", t("cfgCacheLbl"));
    set("#desc-cfg-cache", t("cfgCacheDesc"));
    set(btnCfgVoces, t("cfgVocesBtn"));
    set(btnLimpiarCache, t("cfgCacheBtn"));
    set(btnCfgMinimizar, t("cfgMin"));
    set(btnSalirApp, t("cfgSalir"));

    set("#modal-ayuda-titulo", t("ayudaTitulo"));
    set(btnAyudaCerrar, t("cfgCerrar"));
    const helpSteps = document.querySelectorAll("#modal-ayuda .help-steps li");
    if (helpSteps[0]) {
      set(helpSteps[0].querySelector("strong"), t("ayuda1T"));
      const s = helpSteps[0].querySelector("span");
      if (s) s.innerHTML = t("ayuda1D");
    }
    if (helpSteps[1]) {
      set(helpSteps[1].querySelector("strong"), t("ayuda2T"));
      const s = helpSteps[1].querySelector("span");
      if (s) s.innerHTML = t("ayuda2D");
    }
    if (helpSteps[2]) {
      set(helpSteps[2].querySelector("strong"), t("ayuda3T"));
      const s = helpSteps[2].querySelector("span");
      if (s) s.innerHTML = t("ayuda3D");
    }

    set("#panel-estado h2", t("estadoTitulo"));
    set("#panel-estado .card-header .hint", t("estadoDesc"));
    set(btnProbar, t("btnProbar"));
    set(btnRevisar, t("btnRevisar"));
    set("#panel-estado .meter-label", t("lblNivelPrueba"));
    set("#vram-panel .vram-title", t("vramTitulo"));
    set("#select-filtro-voces option[value='todos']", t("filtroTodos"));
    set("#card-motor-tts .motor-card-meta", t("vramTtsMeta"));
    set("#card-motor-qwen-std .motor-card-title span:last-child", t("vramQwenStdTitle"));
    set("#card-motor-qwen-std .motor-card-meta", t("vramQwenStdMeta"));
    set("#card-motor-qwen-fast .motor-card-title span:last-child", t("vramQwenFastTitle"));
    set("#card-motor-qwen-fast .motor-card-meta", t("vramQwenFastMeta"));

    set("#modal-dic-titulo", t("dicTitulo"));
    set("#modal-dic-desc", t("dicDesc"));
    set(btnDicAgregar, t("btnAgregar"));
    set(btnDicRestablecer, t("btnRestablecer"));
    set(btnDicCerrar, t("cfgCerrar"));
    if (selectIdioma) selectIdioma.value = clave;

    renderFrases();
    renderDiccionario();
    if (ultimoDiagnostico && ultimoDiagnostico.items) {
      renderDiagnostico(ultimoDiagnostico);
    }
  }

  function formatearNombreVoz(voz) {
    const idioma = voz.idioma || "";
    const pais = PAISES_POR_IDIOMA[idioma] || idioma || "Voz";
    let nombreLimpio = (voz.nombre || "")
      .replace(/^[a-z]{2,3}-[A-Z]{2}-/, "")
      .replace(/(Multilingual)?Neural$/, "");
    if (!nombreLimpio) nombreLimpio = voz.nombre || "";
    const sufijo = voz.multilingue ? `${idioma} · Multi` : idioma;
    return `${pais} · ${nombreLimpio} (${sufijo})`;
  }

  async function cargarVoces(vozActual, filtro = filtroVocesActual) {
    const filtroEfectivo = filtro || "es";
    filtroVocesActual = filtroEfectivo;
    if (selectFiltroVoces) selectFiltroVoces.value = filtroEfectivo;
    try {
      const data = await api(`/api/voces?filtro=${encodeURIComponent(filtroEfectivo)}`);
      selectVoz.innerHTML = "";
      const ordenadas = [...(data.voces || [])].sort((a, b) =>
        formatearNombreVoz(a).localeCompare(formatearNombreVoz(b), "es")
      );
      let seleccionada = false;
      for (const voz of ordenadas) {
        const opt = document.createElement("option");
        opt.value = voz.nombre;
        opt.textContent = formatearNombreVoz(voz);
        if (voz.nombre === vozActual) {
          opt.selected = true;
          seleccionada = true;
        }
        selectVoz.appendChild(opt);
      }
      if (!seleccionada && selectVoz.options.length > 0) {
        selectVoz.selectedIndex = 0;
        await api("/api/config", {
          method: "POST",
          body: JSON.stringify({ voz: selectVoz.value }),
        }).catch(() => {});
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
  let vbCableDisponibleActual = true;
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
    if (data.dictado) {
      dictadoDisponible = Boolean(data.dictado.disponible);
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
    hablarAlDictar = Boolean(data.config.hablar_al_dictar);
    if (chkHablarAlDictar) chkHablarAlDictar.checked = hablarAlDictar;
    badgeAtajo.classList.toggle("activo", Boolean(data.config.atajo_activo));

    frasesRapidas = data.frases_rapidas || [];
    renderFrases();
    if (data.diccionario) {
      diccionarioReglas = data.diccionario;
      renderDiccionario();
    }
    if (data.config.idioma_ui && data.config.idioma_ui !== idiomaUiActual) {
      aplicarIdiomaUI(data.config.idioma_ui);
    }
    if (data.config.filtro_voces) {
      filtroVocesActual = data.config.filtro_voces;
      if (selectFiltroVoces) selectFiltroVoces.value = filtroVocesActual;
    }

    if (data.cola) {
      actualizarColaBadge(data.cola.pendientes || 0);
    }

    vbCableDisponibleActual = Boolean((data.dispositivos || []).some((d) => d.es_vb_cable));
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
      await cargarVoces(data.config.voz, filtroVocesActual);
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
      const origen = data.desde_cache ? t("origenCache") : "";
      const motor = data.motor === "piper" ? " [Piper offline]" : "";
      mostrarFeedback(`${t("reproduciendoPrefix")}${motor}${origen} (${tiempoTexto} s)...`);
      finalizarBarraProgreso(t("reproduciendo"), 100, `100% · ${tiempoTexto} s`, 0);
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

  async function previsualizarTexto() {
    if (modoActual === "qwen" && !qwenDisponibleActual) {
      mostrarFeedback("No tienes instalado Qwen3-TTS. Revisa Estado para instalarlo.", true);
      return;
    }
    if (modoActual === "qwen" && !selectQwen.value) {
      const sinClips = selectQwen.options.length <= 1;
      mostrarFeedback(
        sinClips
          ? "Agrega un clip (.wav o .mp3) de 3–15 s en voces/ usando el botón Abrir."
          : "Selecciona un clip de voz antes de probar.",
        true
      );
      return;
    }
    const texto = textoInput.value.trim();
    if (!texto) {
      mostrarFeedback("Escribe un mensaje antes de probar.", true);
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
    if (btnPrevisualizar) btnPrevisualizar.disabled = true;

    try {
      mostrarFeedback("Preparando vista previa...");
      const data = await api("/api/previsualizar", {
        method: "POST",
        body: JSON.stringify({ texto }),
        signal: controller.signal,
      });
      if (controller.signal.aborted || data.cancelado) {
        return;
      }
      const tiempoS = typeof data.tiempo_s === "number"
        ? data.tiempo_s
        : (performance.now() - inicioMs) / 1000;
      if (!data.desde_cache && tiempoS > 0.05) {
        ultimoTiempoMotor[claveMotorEstimacion()] = tiempoS;
      }
      const tiempoTexto = tiempoS.toFixed(1);
      const origen = data.desde_cache ? t("origenCache") : "";
      const motor = data.motor === "piper" ? " [Piper offline]" : "";
      const destino = data.dispositivo ? ` · ${data.dispositivo}` : "";
      mostrarFeedback(`${t("previsualizandoPrefix")}${motor}${origen}${destino} (${tiempoTexto} s)`);
      finalizarBarraProgreso(t("reproduciendo"), 100, `100% · ${tiempoTexto} s`, 0);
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
      if (btnPrevisualizar) btnPrevisualizar.disabled = false;
      actualizarBloqueoQwenEnVista();
    }
  }

  if (btnDictar) {
    btnDictar.addEventListener("click", () => alternarDictado());
  }
  if (btnPrevisualizar) {
    btnPrevisualizar.addEventListener("click", () => previsualizarTexto());
  }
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

  if (chkHablarAlDictar) {
    chkHablarAlDictar.addEventListener("change", async () => {
      hablarAlDictar = chkHablarAlDictar.checked;
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify({ hablar_al_dictar: hablarAlDictar }),
      });
    });
  }

  selectVoz.addEventListener("change", async () => {
    await api("/api/config", {
      method: "POST",
      body: JSON.stringify({ voz: selectVoz.value }),
    });
  });

  if (selectFiltroVoces) {
    selectFiltroVoces.addEventListener("change", async () => {
      const filtro = selectFiltroVoces.value || "es";
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify({ filtro_voces: filtro }),
      }).catch(() => {});
      await cargarVoces(selectVoz.value, filtro);
    });
  }

  if (selectIdioma) {
    selectIdioma.addEventListener("change", async () => {
      const lang = selectIdioma.value === "en" ? "en" : "es";
      aplicarIdiomaUI(lang);
      const cambioFiltroAuto =
        (lang === "en" && filtroVocesActual === "es")
        || (lang === "es" && filtroVocesActual === "en");
      const payload = cambioFiltroAuto
        ? { idioma_ui: lang, filtro_voces: lang }
        : { idioma_ui: lang };
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify(payload),
      }).catch(() => {});
      await cargarEstado(false);
      if (cambioFiltroAuto) {
        await cargarVoces(selectVoz.value, lang);
      }
    });
  }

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

  async function autoTranscribirClipQwen() {
    const nombre = selectQwen.value;
    if (!nombre) {
      mostrarFeedback("Seleccione la voz clonada.", true);
      return;
    }
    const botones = [btnAutoQwenTxt, btnAutoQwenEditor].filter(Boolean);
    for (const b of botones) {
      b.disabled = true;
      b.textContent = t("qwenAutoProc");
    }
    try {
      const res = await api("/api/qwen/auto-transcribir", {
        method: "POST",
        body: JSON.stringify({ nombre_voz: nombre }),
      });
      const texto = (res.ref_text || "").trim();
      if (texto) {
        qwenRefTexts[nombre] = texto;
        if (inputQwenRefText) inputQwenRefText.value = texto;
        editandoRefQwen = false;
        await cargarEstado(false);
        mostrarFeedback(t("qwenAutoOk"));
      } else {
        mostrarFeedback(t("qwenAutoVacio"), true);
      }
    } catch (err) {
      mostrarFeedback(err.message, true);
    } finally {
      for (const b of botones) {
        b.disabled = false;
        b.textContent = t("qwenAutoTxt");
      }
    }
  }

  if (btnAutoQwenTxt) {
    btnAutoQwenTxt.addEventListener("click", () => autoTranscribirClipQwen());
  }
  if (btnAutoQwenEditor) {
    btnAutoQwenEditor.addEventListener("click", () => autoTranscribirClipQwen());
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
    btnRevisar.textContent = t("btnChecking");
    mostrarDiagFeedback(t("diagStartCheck"));
    try {
      await cargarEstado(true);
      const items = [...listaDiag.querySelectorAll(".diag-item")];
      for (const itemEl of items) {
        const titulo = itemEl.querySelector(".diag-title")?.textContent || "component";
        itemEl.classList.add("is-scanning");
        mostrarDiagFeedback(t("diagCheckingItem").replace("{item}", titulo));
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
          ? t("diagLastCheckCrit").replace("{hora}", hora)
          : t("diagLastCheckOk").replace("{hora}", hora),
        hayCriticos
      );
    } catch (err) {
      mostrarDiagFeedback(err.message, true);
    } finally {
      btnRevisar.disabled = false;
      btnRevisar.textContent = t("btnRevisar");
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
      tts: t("switchTtsTitle"),
      standard: t("switchStdTitle"),
      faster: t("switchFastTitle"),
    };
    const mensajes = {
      tts: t("switchTtsPanelMsg"),
      standard: t("switchStdMsg"),
      faster: t("switchFastMsg"),
    };
    const clave = qwenMotor || modo;
    const confirmado = await confirmarCambioMotor(
      titulos[clave] || t("switchDefaultTitle"),
      mensajes[clave] || t("switchDefaultMsg")
    );
    if (!confirmado) {
      return;
    }

    cambiandoMotor = true;
    for (const card of [cardMotorTts, cardMotorQwenStd, cardMotorQwenFast]) {
      if (card) card.disabled = true;
    }
    mostrarDiagFeedback(t("switchFeedback"));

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

  let focoAntesDic = null;
  function renderDiccionario() {
    if (!listaDiccionario) return;
    listaDiccionario.innerHTML = "";
    const entradas = Object.entries(diccionarioReglas || {});
    const dicListTit = document.getElementById("dic-list-titulo");
    if (dicListTit) dicListTit.textContent = `${t("dicListTitulo")} (${entradas.length})`;
    if (btnCfgDiccionario) btnCfgDiccionario.textContent = `${t("btnEditar")} (${entradas.length})`;
    if (entradas.length === 0) {
      const li = document.createElement("li");
      li.className = "empty-state";
      li.textContent = "Sin reglas configuradas.";
      listaDiccionario.appendChild(li);
      return;
    }
    for (const [clave, valor] of entradas) {
      const li = document.createElement("li");
      li.className = "dict-row";
      const textoWrap = document.createElement("div");
      textoWrap.className = "dict-row-text";
      const keySpan = document.createElement("span");
      keySpan.className = "dict-row-key";
      keySpan.textContent = clave;
      const arrowSpan = document.createElement("span");
      arrowSpan.className = "dict-arrow";
      arrowSpan.textContent = "→";
      const valSpan = document.createElement("span");
      valSpan.className = "dict-row-val";
      valSpan.textContent = valor;
      textoWrap.appendChild(keySpan);
      textoWrap.appendChild(arrowSpan);
      textoWrap.appendChild(valSpan);

      const btnDel = document.createElement("button");
      btnDel.type = "button";
      btnDel.className = "btn btn-ghost btn-xs";
      btnDel.textContent = "×";
      btnDel.setAttribute("aria-label", `Eliminar regla ${clave}`);
      btnDel.addEventListener("click", async () => {
        const nuevas = { ...diccionarioReglas };
        delete nuevas[clave];
        await guardarDiccionario(nuevas);
      });
      li.appendChild(textoWrap);
      li.appendChild(btnDel);
      listaDiccionario.appendChild(li);
    }
  }

  async function guardarDiccionario(nuevas) {
    try {
      const res = await api("/api/diccionario", {
        method: "PUT",
        body: JSON.stringify({ reglas: nuevas }),
      });
      diccionarioReglas = res.reglas || {};
      renderDiccionario();
      if (dicFeedback) dicFeedback.textContent = "Diccionario guardado.";
    } catch (err) {
      if (dicFeedback) dicFeedback.textContent = err.message;
    }
  }

  function abrirModalDiccionario() {
    if (!modalDiccionario) return;
    cerrarModalConfig();
    focoAntesDic = btnConfig || document.activeElement;
    if (dicFeedback) dicFeedback.textContent = "";
    renderDiccionario();
    modalDiccionario.classList.remove("hidden");
    if (inputDicClave) inputDicClave.focus();
  }

  function cerrarModalDiccionario() {
    if (!modalDiccionario) return;
    modalDiccionario.classList.add("hidden");
    if (focoAntesDic && typeof focoAntesDic.focus === "function") {
      focoAntesDic.focus();
      focoAntesDic = null;
    }
  }

  if (btnCfgDiccionario) btnCfgDiccionario.addEventListener("click", abrirModalDiccionario);
  if (btnDicCerrar) btnDicCerrar.addEventListener("click", cerrarModalDiccionario);
  if (modalDiccionario) {
    modalDiccionario.addEventListener("click", (ev) => {
      if (ev.target === modalDiccionario) cerrarModalDiccionario();
    });
  }
  if (btnDicAgregar) {
    btnDicAgregar.addEventListener("click", async () => {
      const clave = (inputDicClave ? inputDicClave.value : "").trim().toLowerCase();
      const valor = (inputDicValor ? inputDicValor.value : "").trim();
      if (!clave || !valor) {
        if (dicFeedback) dicFeedback.textContent = "Completa ambos campos.";
        return;
      }
      const nuevas = { ...diccionarioReglas, [clave]: valor };
      await guardarDiccionario(nuevas);
      if (inputDicClave) inputDicClave.value = "";
      if (inputDicValor) inputDicValor.value = "";
      if (inputDicClave) inputDicClave.focus();
    });
  }
  if (btnDicRestablecer) {
    btnDicRestablecer.addEventListener("click", async () => {
      try {
        const res = await api("/api/diccionario/restablecer", { method: "POST" });
        diccionarioReglas = res.reglas || {};
        renderDiccionario();
        if (dicFeedback) dicFeedback.textContent = "Reglas predeterminadas restauradas.";
      } catch (err) {
        if (dicFeedback) dicFeedback.textContent = err.message;
      }
    });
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
          cfgFeedback.textContent = t("cacheClearedMsg").replace("{n}", String(res.eliminados || 0));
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
        t("closeAppTitle"),
        t("closeAppMsg"),
        t("closeAppBtn"),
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
    if (modalDiccionario && !modalDiccionario.classList.contains("hidden")) {
      if (ev.key === "Escape") {
        ev.preventDefault();
        cerrarModalDiccionario();
        return;
      }
      atraparFocoEnModal(modalDiccionario, ev);
      return;
    }
    if (
      ev.altKey
      && !ev.ctrlKey
      && !ev.metaKey
      && (ev.key === "d" || ev.key === "D")
      && modalConfig?.classList.contains("hidden")
      && modalAyuda?.classList.contains("hidden")
      && modalDiccionario?.classList.contains("hidden")
      && modalMotor?.classList.contains("hidden")
    ) {
      ev.preventDefault();
      alternarDictado();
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
