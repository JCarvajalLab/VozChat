(() => {
  const tokenMeta = document.querySelector('meta[name="vozchat-token"]');
  const token = tokenMeta ? tokenMeta.getAttribute("content") : "";

  const textoInput = document.getElementById("texto-input");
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
  const grupoQwenControles = document.getElementById("grupo-qwen-controles");
  const grupoVozBase = document.getElementById("grupo-voz-base");
  const chkSiempreVisible = document.getElementById("chk-siempre-visible");
  const badgeAtajo = document.getElementById("badge-atajo");
  const listaFrases = document.getElementById("lista-frases");
  const btnEditarFrases = document.getElementById("btn-editar-frases");
  const editorFrases = document.getElementById("editor-frases");
  const inputNuevaFrase = document.getElementById("input-nueva-frase");
  const btnAgregarFrase = document.getElementById("btn-agregar-frase");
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
  const tabTts = document.getElementById("tab-tts");
  const tabQwen = document.getElementById("tab-qwen");
  const tabEstado = document.getElementById("tab-estado");
  const vistaEscribir = document.getElementById("vista-escribir");
  const estadoPillDot = document.getElementById("estado-pill-dot");
  const estadoPillTexto = document.getElementById("estado-pill-texto");
  const panelEstado = document.getElementById("panel-estado");

  let modoActual = "tts";
  let vistaActual = "tts";
  let modoInicialSincronizado = false;
  let qwenRefTexts = {};
  let editandoRefQwen = false;

  function cambiarVista(vista) {
    vistaActual = vista;
    const mostrarEstado = vista === "estado";
    vistaEscribir.classList.toggle("hidden", mostrarEstado);
    panelEstado.classList.toggle("hidden", !mostrarEstado);

    if (!mostrarEstado) {
      grupoVozBase.classList.toggle("hidden", vista === "qwen");
      grupoQwenControles.classList.toggle("hidden", vista !== "qwen");
    }

    const tabs = [
      [tabTts, vista === "tts"],
      [tabQwen, vista === "qwen"],
      [tabEstado, mostrarEstado],
    ];
    for (const [btn, activo] of tabs) {
      btn.classList.toggle("active", activo);
      btn.setAttribute("aria-pressed", String(activo));
    }
  }

  async function seleccionarModo(modo) {
    cambiarVista(modo);
    if (modo === modoActual) {
      return;
    }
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
        await cargarEstado(false);
      }
      const etiquetas = {
        tts: "Modo TTS activo (Qwen3 liberado de memoria).",
        qwen: "Modo Qwen3-TTS activo.",
      };
      mostrarFeedback(etiquetas[modo] || "");
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  let maxCaracteres = 500;
  let frasesRapidas = [];
  let editandoFrases = false;
  let microSilenciadoActual = false;
  let timerNivelMic = null;
  let timerOrtografia = null;
  let reqOrtografiaId = 0;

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
    feedback.classList.toggle("error", esError);
  }

  function actualizarContador() {
    contador.textContent = `${textoInput.value.length} / ${maxCaracteres}`;
  }

  let colaTimer = null;

  function actualizarColaBadge(pendientes) {
    if (colaTimer) {
      clearTimeout(colaTimer);
      colaTimer = null;
    }
    if (pendientes > 1) {
      badgeCola.textContent = `En cola: ${pendientes}`;
      badgeCola.classList.remove("hidden");
      colaTimer = setTimeout(() => {
        badgeCola.classList.add("hidden");
      }, 2500);
    } else {
      badgeCola.classList.add("hidden");
    }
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
        btn.appendChild(x);
        btn.title = "Quitar frase rápida";
        btn.addEventListener("click", async () => {
          const nuevas = frasesRapidas.filter((_, idx) => idx !== i);
          await guardarFrases(nuevas);
        });
      } else {
        btn.addEventListener("click", () => enviarTexto(frase));
      }
      listaFrases.appendChild(btn);
    }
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
        enviarTexto(item.texto);
      });
      li.appendChild(btn);
      listaHistorial.appendChild(li);
    }
  }

  function renderDiagnostico(diag) {
    listaDiag.innerHTML = "";
    const tieneAmarillo = diag.items.some((i) => i.estado === "amarillo");

    estadoPillDot.className = "dot";
    if (diag.tiene_criticos) {
      estadoPillDot.classList.add("dot-rojo");
      estadoPillTexto.textContent = "Estado (Revisar)";
      alertaCritica.classList.remove("hidden");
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
        btnInst.type = "button";
        btnInst.className = "btn btn-primary btn-sm diag-action";
        btnInst.textContent = "Instalar Qwen3";
        btnInst.addEventListener("click", () => iniciarInstalacionQwen(li));
        const btnBat = document.createElement("button");
        btnBat.type = "button";
        btnBat.className = "btn btn-secondary btn-sm diag-action";
        btnBat.textContent = "Guardar .bat";
        btnBat.addEventListener("click", () => descargarInstaladorQwen());
        filaBtns.appendChild(btnInst);
        filaBtns.appendChild(btnBat);
        li.appendChild(filaBtns);

        const barraWrap = document.createElement("div");
        barraWrap.id = "qwen-progreso-wrap";
        barraWrap.className = "qwen-progress hidden";
        barraWrap.innerHTML =
          '<div class="meter-track"><div id="qwen-progreso-fill" class="meter-fill"></div></div>' +
          '<span id="qwen-progreso-texto" class="diag-msg"></span>';
        li.appendChild(barraWrap);
      } else if (item.accion === "desinstalar_qwen") {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-secondary btn-sm diag-action";
        btn.textContent = "Desinstalar Qwen3";
        btn.addEventListener("click", () => desinstalarQwen());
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
    btnSilenciarMicro.disabled = !activo;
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

    if (qwenHint) {
      const qwenOk = Boolean(qwenInfo && qwenInfo.disponible);
      qwenHint.textContent = qwenOk
        ? "Usa un clip limpio de 3–15 s (.wav o .mp3) en voces/."
        : "Qwen3-TTS no está instalado (instálalo desde la pestaña Estado).";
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

  async function iniciarInstalacionQwen() {
    try {
      await api("/api/qwen/instalar", { method: "POST" });
      mostrarFeedback("Instalando Qwen3-TTS en .venv-qwen...");
      await sondearProgresoQwen();
    } catch (err) {
      mostrarFeedback(err.message, true);
    }
  }

  async function sondearProgresoQwen() {
    const wrap = document.getElementById("qwen-progreso-wrap");
    const fill = document.getElementById("qwen-progreso-fill");
    const txt = document.getElementById("qwen-progreso-texto");
    if (wrap) wrap.classList.remove("hidden");

    const timer = setInterval(async () => {
      try {
        const p = await api("/api/qwen/progreso");
        if (fill) fill.style.width = `${p.porcentaje || 0}%`;
        if (txt) txt.textContent = p.error || p.mensaje || "Instalando...";

        if (!p.activo) {
          clearInterval(timer);
          if (p.error) {
            mostrarFeedback(p.error, true);
          } else if (p.porcentaje === 100) {
            mostrarFeedback("¡Qwen3-TTS instalado correctamente!");
            await cargarEstado(false);
          }
        }
      } catch {
        clearInterval(timer);
      }
    }, 1500);
  }

  async function desinstalarQwen() {
    if (!window.confirm("¿Eliminar la carpeta .venv-qwen para desinstalar Qwen3-TTS?")) {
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
    renderDiagnostico(data.diagnostico);
    renderHistorial(data.historial);
    if (selectVoz.options.length === 0) {
      await cargarVoces(data.config.voz);
    }
  }

  async function enviarTexto(textoOpcional = null) {
    if (modoActual === "qwen" && !selectQwen.value) {
      mostrarFeedback("Seleccione la voz clonada.", true);
      return;
    }
    const texto = (textoOpcional !== null ? textoOpcional : textoInput.value).trim();
    if (!texto) {
      mostrarFeedback("Escribe un mensaje antes de hablar.", true);
      return;
    }
    try {
      mostrarFeedback("Preparando voz...");
      const data = await api("/api/hablar", {
        method: "POST",
        body: JSON.stringify({ texto }),
      });
      if (textoOpcional === null) {
        textoInput.value = "";
        actualizarContador();
        ocultarOrtografia();
      }
      renderHistorial(data.historial);
      actualizarColaBadge(data.pendientes || 0);
      const origen = data.desde_cache ? " (caché)" : "";
      const motor = data.motor === "piper" ? " [Piper offline]" : "";
      mostrarFeedback(`Reproduciendo${motor}${origen}.`);
    } catch (err) {
      mostrarFeedback(err.message, true);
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
    await api("/api/detener", { method: "POST" });
    actualizarColaBadge(0);
    mostrarFeedback("Reproducción y cola detenidas.");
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
  });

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
    mostrarDiagFeedback("Comprobando VB-Cable, audífonos, TTS y Qwen3...");
    try {
      await cargarEstado(true);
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
  tabTts.addEventListener("click", () => seleccionarModo("tts"));
  tabQwen.addEventListener("click", () => seleccionarModo("qwen"));
  tabEstado.addEventListener("click", () => cambiarVista("estado"));
  btnIrDiagnostico.addEventListener("click", () => cambiarVista("estado"));
  btnDescargarVbCableAlerta.addEventListener("click", () => abrirWebVbCable());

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

  cargarEstado(true).catch((err) => mostrarFeedback(err.message, true));
})();
