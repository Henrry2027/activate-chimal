console.log("Activate + Chimal listo");

document.addEventListener("DOMContentLoaded", () => {
  const normalizarRuta = (ruta) => {
    if (!ruta) return "/";
    const limpia = ruta.replace(/\/+$/, "");
    return limpia === "" ? "/" : limpia;
  };

  // Marcar enlace activo en navegación y menú
  const rutaActual = normalizarRuta(window.location.pathname);
  document.querySelectorAll("header nav a, .menu-tres-rayitas-dropdown a").forEach((enlace) => {
    const href = enlace.getAttribute("href");
    if (href && normalizarRuta(href) === rutaActual) {
      enlace.classList.add("active");
    }
  });

  // Retirar suavemente el aviso de bienvenida a los 10 segundos
  const flashContenedor = document.getElementById("flash-mensajes-contenedor");
  if (flashContenedor) {
    setTimeout(() => {
      flashContenedor.classList.add("retirado-10s");
      setTimeout(() => {
        flashContenedor.hidden = true;
      }, 420);
    }, 10000);
  }

  // Modo Oscuro persistente (sincronizado entre el botón superior y el cajón)
  const btnToggleOscuro = document.getElementById("btn-toggle-oscuro");
  const btnToggleOscuroCajon = document.getElementById("btn-toggle-oscuro-cajon");

  const aplicarModoOscuro = (esOscuro) => {
    document.body.classList.toggle("tema-oscuro", esOscuro);
    if (btnToggleOscuro) {
      btnToggleOscuro.setAttribute("aria-pressed", String(esOscuro));
      btnToggleOscuro.textContent = esOscuro ? "Modo Claro" : "Modo Oscuro";
    }
    if (btnToggleOscuroCajon) {
      btnToggleOscuroCajon.textContent = esOscuro
        ? "Desactivar Modo Oscuro"
        : "Activar Modo Oscuro";
    }
  };

  const oscuroGuardado = localStorage.getItem("activate_chimal_tema") === "oscuro";
  aplicarModoOscuro(oscuroGuardado);

  const alternarTema = () => {
    const activarOscuro = !document.body.classList.contains("tema-oscuro");
    localStorage.setItem("activate_chimal_tema", activarOscuro ? "oscuro" : "claro");
    aplicarModoOscuro(activarOscuro);
  };

  if (btnToggleOscuro) {
    btnToggleOscuro.addEventListener("click", alternarTema);
  }
  if (btnToggleOscuroCajon) {
    btnToggleOscuroCajon.addEventListener("click", alternarTema);
  }

  // Modo Nocturno cálido mediante deslizador (línea con bolita)
  const sliderNocturno = document.getElementById("slider-modo-nocturno");
  const filtroNocturno = document.getElementById("filtro-modo-nocturno");
  const nocturnoTexto = document.getElementById("nocturno-valor-texto");
  const btnResetNocturno = document.getElementById("btn-reset-nocturno");

  const aplicarTonoCalido = (valorPorcentaje) => {
    const limpio = Math.max(0, Math.min(100, Number(valorPorcentaje) || 0));
    const opacidad = (limpio / 100) * 0.36;
    if (filtroNocturno) {
      filtroNocturno.style.backgroundColor = `rgba(255, 138, 36, ${opacidad.toFixed(3)})`;
    }
    if (sliderNocturno) {
      sliderNocturno.value = String(limpio);
    }
    if (nocturnoTexto) {
      nocturnoTexto.textContent = `${limpio}%`;
    }
    localStorage.setItem("activate_chimal_nocturno", String(limpio));
  };

  const tonoGuardado = localStorage.getItem("activate_chimal_nocturno") || "0";
  aplicarTonoCalido(tonoGuardado);

  if (sliderNocturno) {
    sliderNocturno.addEventListener("input", (e) => {
      aplicarTonoCalido(e.target.value);
    });
  }

  if (btnResetNocturno) {
    btnResetNocturno.addEventListener("click", () => {
      aplicarTonoCalido(0);
    });
  }

  // Catálogo Cecyto compartido
  const BASE_SPRITES = "/static/img/Carpeta Sprites Usuario";

  const CATALOGO_CECYTO = {
    skins: [
      { id: "cecyto0", nombre: "Cecyto 0", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO0.png` },
      { id: "cecyto1", nombre: "Cecyto 1", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO1.png` },
      { id: "cecyto2", nombre: "Cecyto 2", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO2.png` },
      { id: "cecyto3", nombre: "Cecyto 3", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO3.png` },
      { id: "cecyto4", nombre: "Cecyto 4", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO4.png` },
      { id: "cecyto5", nombre: "Cecyto 5", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO5.png` },
      { id: "cecyto6", nombre: "Cecyto 6", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO6.png` },
      { id: "cecyto7", nombre: "Cecyto 7", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO7.png` },
      { id: "cecyto67", nombre: "Cecyto 67", ruta: `${BASE_SPRITES}/Skins_Pieles/CECYTO67.png` },
    ],
    inferior: [
      { id: "falda1", nombre: "Falda 1", ruta: `${BASE_SPRITES}/Ropa Inferior/FALDA1.png` },
      { id: "falda2", nombre: "Falda 2", ruta: `${BASE_SPRITES}/Ropa Inferior/FALDA2.png` },
      { id: "pantalon1", nombre: "Pantalón 1", ruta: `${BASE_SPRITES}/Ropa Inferior/PANTALON1.png` },
      { id: "pantalon2", nombre: "Pantalón 2", ruta: `${BASE_SPRITES}/Ropa Inferior/PANTALON2.png` },
      { id: "pantalon3", nombre: "Pantalón 3", ruta: `${BASE_SPRITES}/Ropa Inferior/PANTALON3.png` },
      { id: "pantalon4", nombre: "Pantalón 4", ruta: `${BASE_SPRITES}/Ropa Inferior/PANTALON4.png` },
      { id: "pantalon5", nombre: "Pantalón 5", ruta: `${BASE_SPRITES}/Ropa Inferior/PANTALON5.png` },
    ],
    superior: [
      { id: "playera1", nombre: "Playera 1", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/Playera1.png` },
      { id: "playera2", nombre: "Playera 2", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA2.png` },
      { id: "playera3", nombre: "Playera 3", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA3.png` },
      { id: "playera4", nombre: "Playera 4", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA4.png` },
      { id: "playera5", nombre: "Playera 5", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA5.png` },
      { id: "playera6", nombre: "Playera 6", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA6.png` },
      { id: "playera7", nombre: "Playera 7", tipo: "playeras", ruta: `${BASE_SPRITES}/Ropa Superior/PLAYERA7.png` },
      { id: "sudadera0", nombre: "Sudadera 0", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA0.png` },
      { id: "sudadera1", nombre: "Sudadera 1", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA1.png` },
      { id: "sudadera2", nombre: "Sudadera 2", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA2.png` },
      { id: "sudadera3", nombre: "Sudadera 3", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA3.png` },
      { id: "sudadera4", nombre: "Sudadera 4", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA4.png` },
      { id: "sudadera5", nombre: "Sudadera 5", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA5.png` },
      { id: "sudadera6", nombre: "Sudadera 6", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA6.png` },
      { id: "sudadera7", nombre: "Sudadera 7", tipo: "sudaderas", ruta: `${BASE_SPRITES}/Ropa Superior/SUDADERA7.png` },
    ],
    accesorios: {
      cara: [
        { id: "gafas1", nombre: "Gafas 1", ruta: `${BASE_SPRITES}/Accesorios/Cara/GAFAS1.png` },
        { id: "gafas2", nombre: "Gafas 2", ruta: `${BASE_SPRITES}/Accesorios/Cara/GAFAS2.png` },
        { id: "gafas3", nombre: "Gafas 3", ruta: `${BASE_SPRITES}/Accesorios/Cara/GAFAS3.png` },
        { id: "gafas4", nombre: "Gafas 4", ruta: `${BASE_SPRITES}/Accesorios/Cara/GAFAS4.png` },
        { id: "gafas5", nombre: "Gafas 5", ruta: `${BASE_SPRITES}/Accesorios/Cara/GAFAS5.png` },
        { id: "mascara0", nombre: "Máscara 0", ruta: `${BASE_SPRITES}/Accesorios/Cara/MASCARA0.png` },
        { id: "mascara1", nombre: "Máscara 1", ruta: `${BASE_SPRITES}/Accesorios/Cara/MASCARA1.png` },
        { id: "otros1", nombre: "Otro 1", ruta: `${BASE_SPRITES}/Accesorios/Cara/OTROS1.png` },
      ],
      cuello: [
        { id: "bufanda1", nombre: "Bufanda 1", ruta: `${BASE_SPRITES}/Accesorios/Cuello/BUFANDA1.png` },
        { id: "bufanda2", nombre: "Bufanda 2", ruta: `${BASE_SPRITES}/Accesorios/Cuello/BUFANDA2.png` },
        { id: "bufanda3", nombre: "Bufanda 3", ruta: `${BASE_SPRITES}/Accesorios/Cuello/BUFANDA3.png` },
        { id: "bufanda4", nombre: "Bufanda 4", ruta: `${BASE_SPRITES}/Accesorios/Cuello/BUFANDA4.png` },
        { id: "bufanda5", nombre: "Bufanda 5", ruta: `${BASE_SPRITES}/Accesorios/Cuello/BUFANDA5.png` },
        { id: "dcuello2", nombre: "Cuello 2", ruta: `${BASE_SPRITES}/Accesorios/Cuello/DCUELLO2.png` },
      ],
      sombreros: [
        { id: "auriculares1", nombre: "Auriculares 1", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES1.png` },
        { id: "auriculares2", nombre: "Auriculares 2", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES2.png` },
        { id: "auriculares3", nombre: "Auriculares 3", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES3.png` },
        { id: "auriculares4", nombre: "Auriculares 4", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES4.png` },
        { id: "auriculares5", nombre: "Auriculares 5", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES5.png` },
        { id: "auriculares6", nombre: "Auriculares 6", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES6.png` },
        { id: "auriculares7", nombre: "Auriculares 7", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/AURICULARES7.png` },
        { id: "gorra0", nombre: "Gorra 0", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA0.png` },
        { id: "gorra1", nombre: "Gorra 1", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA1.png` },
        { id: "gorra2", nombre: "Gorra 2", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA2.png` },
        { id: "gorra3", nombre: "Gorra 3", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA3.png` },
        { id: "gorra4", nombre: "Gorra 4", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA4.png` },
        { id: "gorra5", nombre: "Gorra 5", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA5.png` },
        { id: "gorra6", nombre: "Gorra 6", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/GORRA6.png` },
        { id: "s_otro4", nombre: "Extra 4", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/S_OTRO4.png` },
        { id: "s_otros1", nombre: "Extra 1", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/S_OTROS1.png` },
        { id: "s_otros2", nombre: "Extra 2", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/S_OTROS2.png` },
        { id: "s_otros3", nombre: "Extra 3", ruta: `${BASE_SPRITES}/Accesorios/Sombreros/S_OTROS3.png` },
      ],
    },
  };

  // === CAJÓN DE PERFIL (USUARIO Y PERSONAL) ===
  const perfilCajonState = {
    rol: "",
    cecyto: {
      cecyto_skin: "",
      cecyto_inferior: "",
      cecyto_superior: "",
      cecyto_cara: "",
      cecyto_cuello: "",
      cecyto_sombrero: "",
    },
    catActual: "skins",
    subcatAccActual: "cara",
  };

  const perfilEstadoEl = document.getElementById("perfil-cajon-estado");
  const formEditarPerfil = document.getElementById("form-editar-perfil-cajon");
  const perfilRolEtiqueta = document.getElementById("perfil-cajon-rol-etiqueta");
  const perfilSubtitulo = document.getElementById("perfil-cajon-subtitulo");
  const perfilNombreInput = document.getElementById("perfil-edit-nombre");
  const perfilApellidoInput = document.getElementById("perfil-edit-apellido");
  const perfilCorreoInput = document.getElementById("perfil-edit-correo");
  const perfilNumeroInput = document.getElementById("perfil-edit-numero");
  const perfilBadgeCorreo = document.getElementById("perfil-badge-correo");
  const perfilAvisoCorreo = document.getElementById("perfil-aviso-correo");
  const perfilBadgeNumero = document.getElementById("perfil-badge-numero");
  const perfilAvisoNumero = document.getElementById("perfil-aviso-numero");
  const perfilBloquePersonal = document.getElementById("perfil-bloque-personal");
  const perfilFotoInput = document.getElementById("perfil-edit-foto");
  const perfilFotoPreview = document.getElementById("perfil-personal-preview-img");
  const perfilBloqueUsuarioFisico = document.getElementById("perfil-bloque-usuario-fisico");
  const perfilPesoInput = document.getElementById("perfil-edit-peso");
  const perfilEstaturaInput = document.getElementById("perfil-edit-estatura");
  const perfilBloqueUsuarioCecyto = document.getElementById("perfil-bloque-usuario-cecyto");
  const perfilSubcatsAcc = document.getElementById("perfil-cajon-subcats-acc");
  const perfilGridCajon = document.getElementById("perfil-cajon-grid");

  const capasPerfilCajon = {
    cecyto_skin: document.getElementById("perfil-cajon-capa-skin"),
    cecyto_inferior: document.getElementById("perfil-cajon-capa-inferior"),
    cecyto_superior: document.getElementById("perfil-cajon-capa-superior"),
    cecyto_cara: document.getElementById("perfil-cajon-capa-cara"),
    cecyto_cuello: document.getElementById("perfil-cajon-capa-cuello"),
    cecyto_sombrero: document.getElementById("perfil-cajon-capa-sombrero"),
  };

  const mostrarEstadoPerfil = (tipo, texto) => {
    if (!perfilEstadoEl) return;
    perfilEstadoEl.hidden = false;
    perfilEstadoEl.className = `perfil-estado-mensaje ${tipo === "ok" ? "ok" : "error"}`;
    perfilEstadoEl.textContent = texto;
  };

  const renderCapasPerfilCajon = () => {
    Object.entries(capasPerfilCajon).forEach(([campo, imgEl]) => {
      if (!imgEl) return;
      const ruta = perfilCajonState.cecyto[campo] || "";
      imgEl.src = ruta ? encodeURI(ruta) : "";
      imgEl.hidden = !ruta;
    });
  };

  const obtenerItemsPerfilCajon = () => {
    if (perfilCajonState.catActual === "skins") {
      return { campo: "cecyto_skin", items: CATALOGO_CECYTO.skins };
    }
    if (perfilCajonState.catActual === "inferior") {
      return { campo: "cecyto_inferior", items: CATALOGO_CECYTO.inferior };
    }
    if (perfilCajonState.catActual === "superior") {
      return { campo: "cecyto_superior", items: CATALOGO_CECYTO.superior };
    }
    const mapaSub = {
      cara: "cecyto_cara",
      cuello: "cecyto_cuello",
      sombreros: "cecyto_sombrero",
    };
    return {
      campo: mapaSub[perfilCajonState.subcatAccActual] || "cecyto_cara",
      items: CATALOGO_CECYTO.accesorios[perfilCajonState.subcatAccActual] || [],
    };
  };

  const renderGridPerfilCajon = () => {
    if (!perfilGridCajon) return;
    const { campo, items } = obtenerItemsPerfilCajon();
    perfilGridCajon.innerHTML = "";

    if (campo !== "cecyto_skin") {
      const btnNinguno = document.createElement("button");
      btnNinguno.type = "button";
      btnNinguno.className = `cecyto-item-card ${!perfilCajonState.cecyto[campo] ? "seleccionado" : ""}`;
      btnNinguno.innerHTML = `<span>Ninguno</span>`;
      btnNinguno.addEventListener("click", () => {
        perfilCajonState.cecyto[campo] = "";
        renderCapasPerfilCajon();
        renderGridPerfilCajon();
      });
      perfilGridCajon.appendChild(btnNinguno);
    }

    items.forEach((item) => {
      const btnItem = document.createElement("button");
      btnItem.type = "button";
      const activa = perfilCajonState.cecyto[campo] === item.ruta;
      btnItem.className = `cecyto-item-card ${activa ? "seleccionado" : ""}`;
      btnItem.innerHTML = `<img src="${encodeURI(item.ruta)}" alt="${item.nombre}"><span>${item.nombre}</span>`;
      btnItem.addEventListener("click", () => {
        perfilCajonState.cecyto[campo] = item.ruta;
        renderCapasPerfilCajon();
        renderGridPerfilCajon();
      });
      perfilGridCajon.appendChild(btnItem);
    });
  };

  const actualizarIndicadoresContacto = (correo, tieneCorreo, numero, tieneNumero, rol) => {
    if (perfilBadgeCorreo && perfilAvisoCorreo) {
      if (tieneCorreo && correo) {
        perfilBadgeCorreo.textContent = "Ya pusiste tu correo";
        perfilAvisoCorreo.textContent =
          rol === "personal"
            ? `Ya pusiste tu correo (${correo}). Puedes actualizarlo si lo necesitas.`
            : `Ya pusiste tu correo (${correo}).`;
      } else {
        perfilBadgeCorreo.textContent = "Sin correo aún";
        perfilAvisoCorreo.textContent = "Aún no has agregado un correo electrónico; puedes ponerlo aquí.";
      }
    }

    if (perfilBadgeNumero && perfilAvisoNumero) {
      if (tieneNumero && numero) {
        perfilBadgeNumero.textContent = "Número registrado";
        perfilAvisoNumero.textContent = `Este es tu número de teléfono: ${numero}. Puedes editarlo aquí.`;
      } else {
        perfilBadgeNumero.textContent = "Falta número";
        perfilAvisoNumero.textContent = "Te falta poner tu número de teléfono; escríbelo abajo para guardarlo.";
      }
    }
  };

  const sincronizarTopbarConPerfil = (data) => {
    const topbarNombre = document.getElementById("topbar-perfil-nombre-texto");
    if (topbarNombre && data.nombre_visualizacion) {
      topbarNombre.textContent = data.nombre_visualizacion;
    }

    const bolitaAvatar = document.querySelector("#perfil-topbar-badge .perfil-bolita-avatar");
    if (!bolitaAvatar) return;

    if (data.rol === "personal" && data.foto_url) {
      bolitaAvatar.innerHTML = `<img src="${data.foto_url}" alt="Foto de perfil" class="bolita-foto-normal">`;
    } else if (data.rol === "usuario" && data.cecyto) {
      const ordenCapas = [
        ["cecyto_skin", "b-capa-1"],
        ["cecyto_inferior", "b-capa-2"],
        ["cecyto_superior", "b-capa-3"],
        ["cecyto_cara", "b-capa-4"],
        ["cecyto_cuello", "b-capa-5"],
        ["cecyto_sombrero", "b-capa-6"],
      ];
      const imgsHtml = ordenCapas
        .filter(([campo]) => Boolean(data.cecyto[campo]))
        .map(([campo, clase]) => `<img src="${encodeURI(data.cecyto[campo])}" alt="" class="bolita-capa ${clase}">`)
        .join("");

      if (imgsHtml) {
        bolitaAvatar.innerHTML = `<div class="bolita-cecyto-capas">${imgsHtml}</div>`;
      }
    }
  };

  const cargarDatosPerfilEnCajon = async () => {
    if (perfilEstadoEl) perfilEstadoEl.hidden = true;
    try {
      const resp = await fetch("/api/perfil", { cache: "no-store" });
      if (!resp.ok) return;
      const data = await resp.json();

      perfilCajonState.rol = data.rol || "";
      if (perfilNombreInput) perfilNombreInput.value = data.nombre || "";
      if (perfilApellidoInput) perfilApellidoInput.value = data.apellido || "";
      if (perfilCorreoInput) perfilCorreoInput.value = data.correo || "";
      if (perfilNumeroInput) perfilNumeroInput.value = data.numero || "";

      actualizarIndicadoresContacto(
        data.correo || "",
        Boolean(data.tiene_correo),
        data.numero || "",
        Boolean(data.tiene_numero),
        data.rol || ""
      );

      if (data.rol === "personal") {
        if (perfilRolEtiqueta) perfilRolEtiqueta.textContent = "Perfil de Personal";
        if (perfilSubtitulo) {
          perfilSubtitulo.textContent =
            "Edita tu nombre de visualización, tu foto de perfil y verifica tu correo o teléfono.";
        }
        if (perfilBloquePersonal) perfilBloquePersonal.hidden = false;
        if (perfilBloqueUsuarioFisico) perfilBloqueUsuarioFisico.hidden = true;
        if (perfilBloqueUsuarioCecyto) perfilBloqueUsuarioCecyto.hidden = true;
        if (perfilPesoInput) perfilPesoInput.value = "";
        if (perfilEstaturaInput) perfilEstaturaInput.value = "";
        if (perfilFotoPreview) {
          if (data.foto_url) {
            perfilFotoPreview.src = data.foto_url;
            perfilFotoPreview.hidden = false;
          } else {
            perfilFotoPreview.src = "";
            perfilFotoPreview.hidden = true;
          }
        }
      } else {
        if (perfilRolEtiqueta) perfilRolEtiqueta.textContent = "Perfil de Usuario";
        if (perfilSubtitulo) {
          perfilSubtitulo.textContent =
            "Edita tu nombre de visualización, personaliza a Cecyto y revisa tu correo, teléfono o información física privada.";
        }
        if (perfilBloquePersonal) perfilBloquePersonal.hidden = true;
        if (perfilBloqueUsuarioFisico) perfilBloqueUsuarioFisico.hidden = false;
        if (perfilBloqueUsuarioCecyto) perfilBloqueUsuarioCecyto.hidden = false;

        const priv = data.privado_usuario || {};
        if (perfilPesoInput) {
          perfilPesoInput.value = priv.peso !== null && priv.peso !== undefined ? String(priv.peso) : "";
        }
        if (perfilEstaturaInput) {
          perfilEstaturaInput.value =
            priv.estatura !== null && priv.estatura !== undefined ? String(priv.estatura) : "";
        }

        perfilCajonState.cecyto = {
          cecyto_skin: data.cecyto?.cecyto_skin || "",
          cecyto_inferior: data.cecyto?.cecyto_inferior || "",
          cecyto_superior: data.cecyto?.cecyto_superior || "",
          cecyto_cara: data.cecyto?.cecyto_cara || "",
          cecyto_cuello: data.cecyto?.cecyto_cuello || "",
          cecyto_sombrero: data.cecyto?.cecyto_sombrero || "",
        };
        renderCapasPerfilCajon();
        renderGridPerfilCajon();
      }
    } catch (_err) {
      mostrarEstadoPerfil("error", "No se pudieron cargar los datos de tu perfil.");
    }
  };

  if (perfilFotoInput && perfilFotoPreview) {
    perfilFotoInput.addEventListener("change", () => {
      const archivo = perfilFotoInput.files && perfilFotoInput.files[0];
      if (!archivo) return;
      const lector = new FileReader();
      lector.onload = (ev) => {
        perfilFotoPreview.src = ev.target?.result || "";
        perfilFotoPreview.hidden = false;
      };
      lector.readAsDataURL(archivo);
    });
  }

  document.querySelectorAll("#perfil-cajon-cats .cecyto-cat-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      perfilCajonState.catActual = btn.dataset.pcat || "skins";
      document
        .querySelectorAll("#perfil-cajon-cats .cecyto-cat-btn")
        .forEach((b) => b.classList.remove("activo"));
      btn.classList.add("activo");
      if (perfilSubcatsAcc) {
        perfilSubcatsAcc.hidden = perfilCajonState.catActual !== "accesorios";
      }
      renderGridPerfilCajon();
    });
  });

  if (perfilSubcatsAcc) {
    perfilSubcatsAcc.querySelectorAll(".cecyto-subcat-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        perfilCajonState.subcatAccActual = btn.dataset.psubcat || "cara";
        perfilSubcatsAcc
          .querySelectorAll(".cecyto-subcat-btn")
          .forEach((b) => b.classList.remove("activo"));
        btn.classList.add("activo");
        renderGridPerfilCajon();
      });
    });
  }

  const obtenerCsrfToken = () => {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") || "" : "";
  };

  if (formEditarPerfil) {
    formEditarPerfil.addEventListener("submit", async (e) => {
      e.preventDefault();
      const btnGuardar = document.getElementById("btn-guardar-perfil-cajon");
      if (btnGuardar) btnGuardar.disabled = true;

      try {
        const formData = new FormData(formEditarPerfil);
        if (perfilCajonState.rol === "usuario") {
          Object.entries(perfilCajonState.cecyto).forEach(([campo, valor]) => {
            formData.set(campo, valor);
          });
        }

        const headers = {};
        const csrfToken = obtenerCsrfToken();
        if (csrfToken) headers["X-CSRFToken"] = csrfToken;

        const resp = await fetch("/api/perfil/actualizar", {
          method: "POST",
          headers,
          body: formData,
        });
        const data = await resp.json();

        if (!resp.ok || !data.ok) {
          mostrarEstadoPerfil("error", data.error || "No se pudo guardar el perfil.");
          return;
        }

        mostrarEstadoPerfil("ok", data.mensaje || "Perfil actualizado.");
        actualizarIndicadoresContacto(
          data.correo || "",
          Boolean(data.tiene_correo),
          data.numero || "",
          Boolean(data.tiene_numero),
          data.rol || perfilCajonState.rol
        );
        sincronizarTopbarConPerfil(data);
        if (perfilFotoInput) perfilFotoInput.value = "";
      } catch (_err) {
        mostrarEstadoPerfil("error", "Error de conexión al guardar el perfil.");
      } finally {
        if (btnGuardar) btnGuardar.disabled = false;
      }
    });
  }

  // Menú de tres rayitas + Cajón lateral + Bolita Chat IA + Perfil Topbar
  const btnTresRayitas = document.getElementById("btn-menu-tres-rayitas");
  const menuDropdown = document.getElementById("menu-opciones-panel");
  const cajonLateral = document.getElementById("cajon-lateral-medio");
  const cajonTitulo = document.getElementById("cajon-titulo");
  const cajonAvatarIa = document.getElementById("cajon-avatar-ia");
  const btnCerrarCajon = document.getElementById("btn-cerrar-cajon");
  const tabCajonPerfil = document.getElementById("tab-cajon-perfil");
  const tabCajonConfig = document.getElementById("tab-cajon-config");
  const tabCajonIa = document.getElementById("tab-cajon-ia");
  const btnBolitaChatIa = document.getElementById("btn-bolita-chat-ia");
  const btnPerfilTopbar = document.getElementById("perfil-topbar-badge");

  const titulosSeccion = {
    perfil: "Mi Perfil",
    configuracion: "Configuración",
    "chat-ia": "Chat de IA",
  };

  const abrirSeccionCajon = (seccion) => {
    if (rutaActual === "/") return;
    let seccionValidada = "configuracion";
    if (seccion === "chat-ia") seccionValidada = "chat-ia";
    else if (seccion === "perfil") seccionValidada = "perfil";

    if (menuDropdown) {
      menuDropdown.hidden = true;
    }
    if (btnTresRayitas) {
      btnTresRayitas.setAttribute("aria-expanded", "false");
    }
    if (!cajonLateral) return;

    cajonLateral.hidden = false;
    cajonLateral.style.display = "flex";

    if (cajonTitulo) {
      cajonTitulo.textContent = titulosSeccion[seccionValidada];
    }
    if (cajonAvatarIa) {
      cajonAvatarIa.hidden = seccionValidada !== "chat-ia";
    }
    if (tabCajonPerfil) {
      tabCajonPerfil.classList.toggle("activo", seccionValidada === "perfil");
    }
    if (tabCajonConfig) {
      tabCajonConfig.classList.toggle("activo", seccionValidada === "configuracion");
    }
    if (tabCajonIa) {
      tabCajonIa.classList.toggle("activo", seccionValidada === "chat-ia");
    }

    document.querySelectorAll(".cajon-seccion").forEach((sec) => {
      const esActiva = sec.id === `seccion-${seccionValidada}`;
      sec.hidden = !esActiva;
      sec.style.display = esActiva ? "flex" : "none";
    });

    if (seccionValidada === "perfil") {
      cargarDatosPerfilEnCajon();
    } else if (seccionValidada === "chat-ia") {
      const inputChat = document.getElementById("input-chat-ia");
      if (inputChat) inputChat.focus();
    }
  };

  const cerrarCajon = () => {
    if (!cajonLateral) return;
    cajonLateral.hidden = true;
    cajonLateral.style.display = "none";
  };

  if (btnPerfilTopbar) {
    btnPerfilTopbar.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      abrirSeccionCajon("perfil");
    });
  }

  if (btnTresRayitas && menuDropdown) {
    btnTresRayitas.addEventListener("click", (e) => {
      e.stopPropagation();
      const abrir = menuDropdown.hidden;
      menuDropdown.hidden = !abrir;
      btnTresRayitas.setAttribute("aria-expanded", String(abrir));
    });
  }

  if (btnBolitaChatIa) {
    btnBolitaChatIa.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      abrirSeccionCajon("chat-ia");
    });
  }

  document.addEventListener("click", (e) => {
    const objetivo = e.target;
    if (!(objetivo instanceof Element)) return;

    if (
      menuDropdown &&
      !menuDropdown.hidden &&
      !menuDropdown.contains(objetivo) &&
      (!btnTresRayitas || !btnTresRayitas.contains(objetivo))
    ) {
      menuDropdown.hidden = true;
      if (btnTresRayitas) {
        btnTresRayitas.setAttribute("aria-expanded", "false");
      }
    }

    if (
      dropdownBuscarPerfiles &&
      !dropdownBuscarPerfiles.hidden &&
      !dropdownBuscarPerfiles.contains(objetivo) &&
      objetivo !== inputBuscarPerfiles
    ) {
      dropdownBuscarPerfiles.hidden = true;
    }

    if (
      panelNotificaciones &&
      !panelNotificaciones.hidden &&
      !panelNotificaciones.contains(objetivo) &&
      (!btnNotificacionesFlotante || !btnNotificacionesFlotante.contains(objetivo))
    ) {
      panelNotificaciones.hidden = true;
    }

    const btnCajon = objetivo.closest('button.menu-opcion-item[data-accion="cajon"]');
    if (btnCajon) {
      e.preventDefault();
      abrirSeccionCajon(btnCajon.getAttribute("data-seccion") || "configuracion");
      return;
    }

    if (objetivo.closest("#perfil-topbar-badge")) {
      e.preventDefault();
      abrirSeccionCajon("perfil");
      return;
    }

    if (objetivo.closest("#tab-cajon-perfil")) {
      e.preventDefault();
      abrirSeccionCajon("perfil");
      return;
    }

    if (objetivo.closest("#btn-bolita-chat-ia, #btn-cecyto-flotante, .cecyto-flotante-btn")) {
      e.preventDefault();
      abrirSeccionCajon("chat-ia");
      return;
    }

    if (objetivo.closest("#tab-cajon-ia")) {
      e.preventDefault();
      abrirSeccionCajon("chat-ia");
      return;
    }

    if (objetivo.closest("#tab-cajon-config")) {
      e.preventDefault();
      abrirSeccionCajon("configuracion");
      return;
    }

    if (objetivo.closest("#btn-cerrar-cajon")) {
      e.preventDefault();
      cerrarCajon();
    }
  });

  if (btnCerrarCajon) {
    btnCerrarCajon.addEventListener("click", cerrarCajon);
  }

  // === BUSCADOR DE PERFILES ESTILO FACEBOOK + PERFIL VISITADO + NOTIFICACIONES ===
  const inputBuscarPerfiles = document.getElementById("input-buscar-perfiles");
  const dropdownBuscarPerfiles = document.getElementById("resultados-busqueda-perfiles");
  const seccionPerfilVisitado = document.getElementById("seccion-perfil-visitado");
  const btnCerrarPerfilVisitado = document.getElementById("btn-cerrar-perfil-visitado");
  const btnMandarSolicitudVisitado = document.getElementById("btn-mandar-solicitud-visitado");
  const btnMandarMsjVisitado = document.getElementById("btn-mandar-msj-visitado");
  const cajaMensajeVisitado = document.getElementById("visitado-caja-mensaje");
  const formEnviarMsjVisitado = document.getElementById("form-enviar-msj-visitado");
  const inputMsjVisitado = document.getElementById("input-msj-visitado");
  const btnNotificacionesFlotante = document.getElementById("btn-notificaciones-flotante");
  const panelNotificaciones = document.getElementById("panel-notificaciones-flotante");
  const btnCerrarNotificaciones = document.getElementById("btn-cerrar-notificaciones");

  let perfilVisitadoActual = null;
  let rolSesionActual = "";
  let timerBusqueda = null;

  const construirAvatarHtml = (p) => {
    if (p.rol === "personal" && p.foto_url) {
      return `<img src="${p.foto_url}" alt="${p.nombre_completo}" class="bolita-foto-normal">`;
    }
    if (p.rol === "usuario" && p.cecyto) {
      const orden = [
        ["cecyto_skin", "b-capa-1"],
        ["cecyto_inferior", "b-capa-2"],
        ["cecyto_superior", "b-capa-3"],
        ["cecyto_cara", "b-capa-4"],
        ["cecyto_cuello", "b-capa-5"],
        ["cecyto_sombrero", "b-capa-6"],
      ];
      const imgs = orden
        .filter(([k]) => Boolean(p.cecyto[k]))
        .map(([k, cls]) => `<img src="${encodeURI(p.cecyto[k])}" alt="" class="bolita-capa ${cls}">`)
        .join("");
      if (imgs) {
        return `<div class="bolita-cecyto-capas">${imgs}</div>`;
      }
    }
    return `<span class="bolita-inicial">${p.inicial || "U"}</span>`;
  };

  const renderConversacionVisitado = (mensajes) => {
    const lista = document.getElementById("visitado-historial-mensajes");
    if (!lista) return;
    if (!mensajes || !mensajes.length) {
      lista.innerHTML = `<p class="visitado-msj-vacio">Aún no hay mensajes con este perfil.</p>`;
      return;
    }
    lista.innerHTML = mensajes
      .map(
        (m) => `<div class="visitado-msj-burbuja ${m.mio ? "mio" : "suyo"}">${m.contenido}</div>`
      )
      .join("");
    lista.scrollTop = lista.scrollHeight;
  };

  const abrirPerfilVisitado = async (rolDestino, idDestino) => {
    if (dropdownBuscarPerfiles) dropdownBuscarPerfiles.hidden = true;
    try {
      const resp = await fetch(`/api/perfiles/${rolDestino}/${idDestino}`, { cache: "no-store" });
      if (!resp.ok) return;
      const data = await resp.json();
      const p = data.perfil;
      perfilVisitadoActual = p;
      rolSesionActual = data.rol_actual || "";

      const avatarBox = document.getElementById("visitado-avatar-box");
      const rolBadge = document.getElementById("visitado-rol-badge");
      const nombreTit = document.getElementById("visitado-nombre-titulo");
      const subTit = document.getElementById("visitado-subtitulo-info");
      const datosBox = document.getElementById("visitado-datos-detalle");
      const feedbackBox = document.getElementById("visitado-estado-feedback");

      if (avatarBox) avatarBox.innerHTML = construirAvatarHtml(p);
      if (rolBadge) rolBadge.textContent = p.rol === "personal" ? "Personal" : "Usuario";
      if (nombreTit) nombreTit.textContent = p.nombre_completo;
      if (subTit) {
        subTit.textContent =
          p.rol === "personal"
            ? `${p.cargo || "Personal Operativo"} · ${p.correo || ""}`
            : p.correo || p.numero || "Perfil de usuario";
      }

      if (datosBox) {
        const filas = [
          `<div><strong>Nombre:</strong> ${p.nombre_completo}</div>`,
          `<div><strong>Tipo de perfil:</strong> ${p.rol === "personal" ? "Personal" : "Usuario"}</div>`,
          p.correo ? `<div><strong>Correo:</strong> ${p.correo}</div>` : "",
          p.numero ? `<div><strong>Teléfono:</strong> ${p.numero}</div>` : "",
          p.cargo ? `<div><strong>Área / Cargo:</strong> ${p.cargo}</div>` : "",
        ]
          .filter(Boolean)
          .join("");
        datosBox.innerHTML = filas;
      }

      if (feedbackBox) feedbackBox.hidden = true;

      if (btnMandarSolicitudVisitado) {
        if (data.estado_solicitud === "pendiente") {
          btnMandarSolicitudVisitado.textContent = "Solicitud enviada";
          btnMandarSolicitudVisitado.disabled = true;
        } else if (data.estado_solicitud === "aceptada") {
          btnMandarSolicitudVisitado.textContent = "Conectados ✓";
          btnMandarSolicitudVisitado.disabled = true;
        } else {
          btnMandarSolicitudVisitado.textContent = "Mandar solicitud";
          btnMandarSolicitudVisitado.disabled = false;
        }
      }

      if (btnMandarMsjVisitado) {
        const mostrarMsj = rolSesionActual === "personal" && p.rol === "usuario";
        btnMandarMsjVisitado.hidden = !mostrarMsj;
      }

      if (cajaMensajeVisitado) {
        cajaMensajeVisitado.hidden = true;
      }
      renderConversacionVisitado(data.mensajes || []);

      if (seccionPerfilVisitado) {
        seccionPerfilVisitado.hidden = false;
      }
    } catch (_err) {
      // Sin bloqueo
    }
  };

  if (inputBuscarPerfiles && dropdownBuscarPerfiles) {
    inputBuscarPerfiles.addEventListener("input", () => {
      clearTimeout(timerBusqueda);
      const q = inputBuscarPerfiles.value.trim();
      if (!q) {
        dropdownBuscarPerfiles.hidden = true;
        dropdownBuscarPerfiles.innerHTML = "";
        return;
      }

      timerBusqueda = setTimeout(async () => {
        try {
          const resp = await fetch(`/api/perfiles/buscar?q=${encodeURIComponent(q)}`);
          if (!resp.ok) return;
          const data = await resp.json();
          const items = data.resultados || [];
          if (!items.length) {
            dropdownBuscarPerfiles.innerHTML = `<div class="buscador-perfil-vacio">No hay perfiles parecidos a "${q}".</div>`;
            dropdownBuscarPerfiles.hidden = false;
            return;
          }

          dropdownBuscarPerfiles.innerHTML = items
            .map(
              (item) => `
              <button type="button" class="buscador-perfil-opcion" data-rol="${item.rol}" data-id="${item.id}">
                <span class="buscador-opcion-avatar">${construirAvatarHtml(item)}</span>
                <span class="buscador-opcion-textos">
                  <strong>${item.nombre_completo}</strong>
                  <small>${item.subtitulo || (item.rol === "personal" ? "Personal" : "Usuario")}</small>
                </span>
              </button>
            `
            )
            .join("");
          dropdownBuscarPerfiles.hidden = false;

          dropdownBuscarPerfiles.querySelectorAll(".buscador-perfil-opcion").forEach((opBtn) => {
            opBtn.addEventListener("click", () => {
              abrirPerfilVisitado(opBtn.dataset.rol, Number(opBtn.dataset.id));
            });
          });
        } catch (_err) {
          dropdownBuscarPerfiles.hidden = true;
        }
      }, 180);
    });
  }

  if (btnCerrarPerfilVisitado && seccionPerfilVisitado) {
    btnCerrarPerfilVisitado.addEventListener("click", () => {
      seccionPerfilVisitado.hidden = true;
    });
  }

  if (btnMandarSolicitudVisitado) {
    btnMandarSolicitudVisitado.addEventListener("click", async () => {
      if (!perfilVisitadoActual) return;
      btnMandarSolicitudVisitado.disabled = true;
      try {
        const headers = { "Content-Type": "application/json" };
        const csrf = obtenerCsrfToken();
        if (csrf) headers["X-CSRFToken"] = csrf;

        const resp = await fetch("/api/solicitudes/enviar", {
          method: "POST",
          headers,
          body: JSON.stringify({
            destino_rol: perfilVisitadoActual.rol,
            destino_id: perfilVisitadoActual.id,
          }),
        });
        const data = await resp.json();
        const fb = document.getElementById("visitado-estado-feedback");
        if (resp.ok && data.ok) {
          btnMandarSolicitudVisitado.textContent = "Solicitud enviada";
          if (fb) {
            fb.hidden = false;
            fb.className = "perfil-estado-mensaje ok";
            fb.textContent = data.mensaje || "Solicitud enviada.";
          }
        } else {
          btnMandarSolicitudVisitado.disabled = false;
          if (fb) {
            fb.hidden = false;
            fb.className = "perfil-estado-mensaje error";
            fb.textContent = data.error || "No se pudo enviar la solicitud.";
          }
        }
      } catch (_err) {
        btnMandarSolicitudVisitado.disabled = false;
      }
    });
  }

  if (btnMandarMsjVisitado && cajaMensajeVisitado) {
    btnMandarMsjVisitado.addEventListener("click", () => {
      cajaMensajeVisitado.hidden = !cajaMensajeVisitado.hidden;
      if (!cajaMensajeVisitado.hidden && inputMsjVisitado) {
        inputMsjVisitado.focus();
      }
    });
  }

  if (formEnviarMsjVisitado && inputMsjVisitado) {
    formEnviarMsjVisitado.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!perfilVisitadoActual) return;
      const texto = inputMsjVisitado.value.trim();
      if (!texto) return;

      try {
        const headers = { "Content-Type": "application/json" };
        const csrf = obtenerCsrfToken();
        if (csrf) headers["X-CSRFToken"] = csrf;

        const resp = await fetch("/api/mensajes/enviar", {
          method: "POST",
          headers,
          body: JSON.stringify({
            destino_rol: perfilVisitadoActual.rol,
            destino_id: perfilVisitadoActual.id,
            contenido: texto,
          }),
        });
        const data = await resp.json();
        if (resp.ok && data.ok) {
          inputMsjVisitado.value = "";
          const lista = document.getElementById("visitado-historial-mensajes");
          if (lista) {
            const vacio = lista.querySelector(".visitado-msj-vacio");
            if (vacio) vacio.remove();
            const div = document.createElement("div");
            div.className = "visitado-msj-burbuja mio";
            div.textContent = data.contenido;
            lista.appendChild(div);
            lista.scrollTop = lista.scrollHeight;
          }
        }
      } catch (_err) {
        // Sin bloqueo
      }
    });
  }

  const cargarNotificaciones = async () => {
    const badge = document.getElementById("badge-notificaciones-count");
    const listaCont = document.getElementById("notificaciones-lista-contenido");
    if (!badge || !listaCont) return;

    try {
      const resp = await fetch("/api/notificaciones", { cache: "no-store" });
      if (!resp.ok) return;
      const data = await resp.json();
      const total = Number(data.total || 0);
      badge.textContent = String(total);
      badge.hidden = total <= 0;

      const sols = data.solicitudes || [];
      const msgs = data.mensajes || [];

      if (!sols.length && !msgs.length) {
        listaCont.innerHTML = `<p class="notificaciones-vacio">No tienes solicitudes ni mensajes nuevos.</p>`;
        return;
      }

      const solsHtml = sols
        .map(
          (s) => `
          <div class="notificacion-item">
            <div class="notificacion-texto">
              <strong>${s.nombre_completo}</strong>
              <small>Te mandó solicitud (${s.rol_etiqueta})</small>
            </div>
            <div class="notificacion-acciones">
              <button type="button" class="btn-cecyto btn-resp-sol" data-id="${s.id}" data-accion="aceptar">Aceptar</button>
              <button type="button" class="btn-cecyto btn-resp-sol" data-id="${s.id}" data-accion="rechazar">Rechazar</button>
            </div>
          </div>
        `
        )
        .join("");

      const msgsHtml = msgs
        .map(
          (m) => `
          <div class="notificacion-item">
            <div class="notificacion-texto">
              <strong>${m.remitente_nombre}</strong>
              <small>${m.contenido}</small>
            </div>
            <div class="notificacion-acciones">
              <button type="button" class="btn-cecyto btn-abrir-chat-notif" data-rol="${m.remitente_rol}" data-id="${m.remitente_id}">Responder</button>
            </div>
          </div>
        `
        )
        .join("");

      listaCont.innerHTML = solsHtml + msgsHtml;

      listaCont.querySelectorAll(".btn-resp-sol").forEach((b) => {
        b.addEventListener("click", async () => {
          const headers = { "Content-Type": "application/json" };
          const csrf = obtenerCsrfToken();
          if (csrf) headers["X-CSRFToken"] = csrf;
          await fetch(`/api/solicitudes/${b.dataset.id}/responder`, {
            method: "POST",
            headers,
            body: JSON.stringify({ accion: b.dataset.accion }),
          });
          cargarNotificaciones();
        });
      });

      listaCont.querySelectorAll(".btn-abrir-chat-notif").forEach((b) => {
        b.addEventListener("click", () => {
          if (panelNotificaciones) panelNotificaciones.hidden = true;
          abrirPerfilVisitado(b.dataset.rol, Number(b.dataset.id)).then(() => {
            if (cajaMensajeVisitado) {
              cajaMensajeVisitado.hidden = false;
              if (inputMsjVisitado) inputMsjVisitado.focus();
            }
          });
        });
      });
    } catch (_err) {
      // Sin bloqueo
    }
  };

  if (btnNotificacionesFlotante && panelNotificaciones) {
    btnNotificacionesFlotante.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const abrir = panelNotificaciones.hidden;
      panelNotificaciones.hidden = !abrir;
      if (abrir) cargarNotificaciones();
    });
  }

  if (btnCerrarNotificaciones && panelNotificaciones) {
    btnCerrarNotificaciones.addEventListener("click", () => {
      panelNotificaciones.hidden = true;
    });
  }

  if (rutaActual !== "/") {
    cargarNotificaciones();
  }

  // Chat de IA conectado a /api/chat-ia
  const formChatIa = document.getElementById("form-chat-ia");
  const inputChatIa = document.getElementById("input-chat-ia");
  const chatHistorial = document.getElementById("chat-ia-mensajes");
  const historialMensajesIa = [];

  const agregarBurbujaChat = (rol, texto) => {
    if (!chatHistorial) return null;
    const burbuja = document.createElement("div");
    burbuja.className = `chat-ia-burbuja ${rol}`;
    burbuja.textContent = texto;
    chatHistorial.appendChild(burbuja);
    chatHistorial.scrollTop = chatHistorial.scrollHeight;
    return burbuja;
  };

  if (formChatIa && inputChatIa && chatHistorial) {
    formChatIa.addEventListener("submit", async (e) => {
      e.preventDefault();
      const texto = inputChatIa.value.trim();
      if (!texto) return;

      agregarBurbujaChat("usuario", texto);
      historialMensajesIa.push({ rol: "usuario", texto });
      inputChatIa.value = "";
      inputChatIa.disabled = true;

      const burbujaEscribiendo = agregarBurbujaChat("bot", "Pensando...");

      try {
        const headers = { "Content-Type": "application/json" };
        const csrfToken = obtenerCsrfToken();
        if (csrfToken) {
          headers["X-CSRFToken"] = csrfToken;
        }

        const resp = await fetch("/api/chat-ia", {
          method: "POST",
          headers,
          body: JSON.stringify({
            mensaje: texto,
            historial: historialMensajesIa,
          }),
        });
        const data = await resp.json();
        const respuestaTexto =
          data.respuesta ||
          data.error ||
          "No pude responder en este momento. Intenta de nuevo.";

        if (burbujaEscribiendo) {
          burbujaEscribiendo.textContent = respuestaTexto;
        }
        historialMensajesIa.push({ rol: "bot", texto: respuestaTexto });
      } catch (_err) {
        if (burbujaEscribiendo) {
          burbujaEscribiendo.textContent =
            "Hubo un problema de conexión con el servicio de IA.";
        }
      } finally {
        inputChatIa.disabled = false;
        inputChatIa.focus();
      }
    });
  }

  // Selector superior larguito: Usuario vs Personal
  const tabUsuario = document.getElementById("tab-usuario");
  const tabPersonal = document.getElementById("tab-personal");
  const panelUsuario = document.getElementById("panel-usuario");
  const panelPersonal = document.getElementById("panel-personal");

  const activarPerfil = (perfil) => {
    const esUsuario = perfil === "usuario";
    if (tabUsuario) tabUsuario.classList.toggle("activo", esUsuario);
    if (tabPersonal) tabPersonal.classList.toggle("activo", !esUsuario);
    if (panelUsuario) panelUsuario.hidden = !esUsuario;
    if (panelPersonal) panelPersonal.hidden = esUsuario;
  };

  if (tabUsuario && tabPersonal) {
    tabUsuario.addEventListener("click", () => activarPerfil("usuario"));
    tabPersonal.addEventListener("click", () => activarPerfil("personal"));
  }

  // Sincronización de fecha en español (Día / Mes / Año -> YYYY-MM-DD)
  const configurarFechaEspanol = (diaId, mesId, anioId, hiddenId) => {
    const diaEl = document.getElementById(diaId);
    const mesEl = document.getElementById(mesId);
    const anioEl = document.getElementById(anioId);
    const hiddenEl = document.getElementById(hiddenId);

    const sincronizar = () => {
      if (!diaEl || !mesEl || !anioEl || !hiddenEl) return;
      const dia = diaEl.value;
      const mes = mesEl.value;
      const anio = (anioEl.value || "").trim();
      const anioNum = Number(anio);

      if (dia && mes && /^\d{4}$/.test(anio) && anioNum >= 1920 && anioNum <= 2026) {
        hiddenEl.value = `${anio}-${mes}-${dia}`;
      } else {
        hiddenEl.value = "";
      }
    };

    [diaEl, mesEl, anioEl].forEach((el) => {
      if (el) {
        el.addEventListener("change", sincronizar);
        el.addEventListener("input", sincronizar);
      }
    });

    return sincronizar;
  };

  const syncFechaUsuario = configurarFechaEspanol(
    "usr-fecha-dia",
    "usr-fecha-mes",
    "usr-fecha-anio",
    "usr-fecha"
  );
  const syncFechaPersonal = configurarFechaEspanol(
    "per-fecha-dia",
    "per-fecha-mes",
    "per-fecha-anio",
    "per-fecha"
  );

  // Ajustar campos visibles y requeridos según modo (crear vs login)
  const actualizarModoFormulario = (target, modo) => {
    const esCrear = modo === "crear";

    if (target === "usuario") {
      const inputModo = document.getElementById("modo-usuario");
      const submitBtn = document.getElementById("btn-submit-usuario");
      const loginExtra = document.getElementById("login-extra-usuario");
      const subtituloUsr = document.getElementById("subtitulo-usuario");
      const usrNombre = document.getElementById("usr-nombre");
      const usrApellido = document.getElementById("usr-apellido");
      const usrCorreo = document.getElementById("usr-correo");
      const usrNumero = document.getElementById("usr-numero");
      const labelCorreo = document.getElementById("label-usr-correo");
      const labelNumero = document.getElementById("label-usr-numero");

      if (inputModo) inputModo.value = modo;
      if (submitBtn) {
        submitBtn.textContent = esCrear
          ? "Crear cuenta de usuario"
          : "Iniciar sesión de usuario";
      }
      if (subtituloUsr) {
        subtituloUsr.textContent = esCrear
          ? "Crea tu cuenta con tus datos básicos o inicia sesión con tu correo o número."
          : "Inicia sesión ingresando tu correo electrónico o tu número registrado.";
      }
      if (loginExtra) loginExtra.hidden = esCrear;

      document.querySelectorAll(".campo-usr-crear").forEach((grupo) => {
        grupo.hidden = !esCrear;
      });

      if (usrNombre) usrNombre.required = esCrear;
      if (usrApellido) usrApellido.required = esCrear;

      if (labelCorreo) {
        labelCorreo.innerHTML = esCrear
          ? 'Correo electrónico <span class="etiqueta-opc">(opcional)</span>'
          : "Correo electrónico";
      }
      if (labelNumero) {
        labelNumero.innerHTML = esCrear
          ? 'Número <span class="etiqueta-opc">(opcional)</span>'
          : "Número";
      }

      if (!esCrear) {
        const tieneCorreo = Boolean(usrCorreo && usrCorreo.value.trim());
        const tieneNumero = Boolean(usrNumero && usrNumero.value.trim());
        if (usrCorreo) usrCorreo.required = !tieneNumero;
        if (usrNumero) usrNumero.required = !tieneCorreo;
      } else {
        if (usrCorreo) usrCorreo.required = false;
        if (usrNumero) usrNumero.required = false;
      }
    }

    if (target === "personal") {
      const inputModo = document.getElementById("modo-personal");
      const submitBtn = document.getElementById("btn-submit-personal");
      const subtituloPer = document.getElementById("subtitulo-personal");
      const perNombre = document.getElementById("per-nombre");
      const perApellido = document.getElementById("per-apellido");
      const perNumero = document.getElementById("per-numero");

      if (inputModo) inputModo.value = modo;
      if (submitBtn) {
        submitBtn.textContent = esCrear
          ? "Guardar datos de personal"
          : "Iniciar sesión como personal";
      }
      if (subtituloPer) {
        subtituloPer.textContent = esCrear
          ? "Registra los datos completos del personal (se conservará tu foto asociada al correo)."
          : "Ingresa tu correo y contraseña para iniciar sesión como personal.";
      }

      document.querySelectorAll(".campo-per-crear").forEach((grupo) => {
        grupo.hidden = !esCrear;
      });

      if (perNombre) perNombre.required = esCrear;
      if (perApellido) perApellido.required = esCrear;
      if (perNumero) perNumero.required = esCrear;
    }
  };

  const usrCorreoInput = document.getElementById("usr-correo");
  const usrNumeroInput = document.getElementById("usr-numero");
  [usrCorreoInput, usrNumeroInput].forEach((campo) => {
    if (campo) {
      campo.addEventListener("input", () => {
        const modoActual = document.getElementById("modo-usuario")?.value || "crear";
        if (modoActual === "login") {
          actualizarModoFormulario("usuario", "login");
        }
      });
    }
  });

  // Editor de Cecyto en portada por carpetas y capas
  const seleccionCecyto = {
    skin: CATALOGO_CECYTO.skins[0]?.ruta || "",
    inferior: "",
    superior: "",
    cara: "",
    cuello: "",
    sombrero: "",
  };

  let catActual = "skins";
  let subcatAccActual = "cara";
  let filtroSupActual = "todas";

  const capasMapa = {
    skin: { img: document.getElementById("capa-skin"), input: document.getElementById("input-cecyto-skin") },
    inferior: { img: document.getElementById("capa-inferior"), input: document.getElementById("input-cecyto-inferior") },
    superior: { img: document.getElementById("capa-superior"), input: document.getElementById("input-cecyto-superior") },
    cara: { img: document.getElementById("capa-cara"), input: document.getElementById("input-cecyto-cara") },
    cuello: { img: document.getElementById("capa-cuello"), input: document.getElementById("input-cecyto-cuello") },
    sombrero: { img: document.getElementById("capa-sombrero"), input: document.getElementById("input-cecyto-sombrero") },
  };

  const renderCapas = () => {
    Object.entries(capasMapa).forEach(([clave, ref]) => {
      const ruta = seleccionCecyto[clave] || "";
      const rutaCodificada = ruta ? encodeURI(ruta) : "";
      if (ref.img) {
        ref.img.src = rutaCodificada;
        ref.img.hidden = !rutaCodificada;
      }
      if (ref.input) {
        ref.input.value = rutaCodificada;
      }
    });
  };

  const formUsuario = document.getElementById("form-usuario");
  if (formUsuario) {
    formUsuario.addEventListener("submit", (e) => {
      renderCapas();
      const modo = document.getElementById("modo-usuario")?.value || "crear";

      if (modo === "crear") {
        syncFechaUsuario();
        const fechaVal = document.getElementById("usr-fecha")?.value || "";
        if (!fechaVal) {
          e.preventDefault();
          alert("Selecciona el día, el mes y escribe un año válido (1920-2026) para tu fecha de nacimiento.");
        }
      } else if (modo === "login") {
        const correoVal = (usrCorreoInput?.value || "").trim();
        const numeroVal = (usrNumeroInput?.value || "").trim();
        if (!correoVal && !numeroVal) {
          e.preventDefault();
          alert("Ingresa tu correo electrónico o número registrado para iniciar sesión.");
          (usrCorreoInput || usrNumeroInput)?.focus();
        }
      }
    });
  }

  const formPersonal = document.getElementById("form-personal");
  if (formPersonal) {
    formPersonal.addEventListener("submit", (e) => {
      const modo = document.getElementById("modo-personal")?.value || "login";
      if (modo === "crear") {
        syncFechaPersonal();
        const fechaVal = document.getElementById("per-fecha")?.value || "";
        if (!fechaVal) {
          e.preventDefault();
          alert("Selecciona el día, el mes y escribe un año válido (1920-2026) para la fecha de nacimiento.");
        }
      }
    });
  }

  document.querySelectorAll(".btn-modo").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.target;
      const modo = btn.dataset.modo;

      document
        .querySelectorAll(`.btn-modo[data-target="${target}"]`)
        .forEach((b) => b.classList.remove("activo"));
      btn.classList.add("activo");

      actualizarModoFormulario(target, modo);
    });
  });

  const obtenerItemsVisibles = () => {
    if (catActual === "skins") return { ranura: "skin", items: CATALOGO_CECYTO.skins };
    if (catActual === "inferior") return { ranura: "inferior", items: CATALOGO_CECYTO.inferior };
    if (catActual === "superior") {
      const base = CATALOGO_CECYTO.superior;
      const filtrados = filtroSupActual === "todas" ? base : base.filter((x) => x.tipo === filtroSupActual);
      return { ranura: "superior", items: filtrados };
    }
    const ranuraMap = { cara: "cara", cuello: "cuello", sombreros: "sombrero" };
    return {
      ranura: ranuraMap[subcatAccActual],
      items: CATALOGO_CECYTO.accesorios[subcatAccActual] || [],
    };
  };

  const renderOpcionesGrid = () => {
    const grid = document.getElementById("cecyto-opciones-grid");
    if (!grid) return;

    const { ranura, items } = obtenerItemsVisibles();
    grid.innerHTML = "";

    if (ranura !== "skin") {
      const btnNinguno = document.createElement("button");
      btnNinguno.type = "button";
      btnNinguno.className = `cecyto-item-card ${!seleccionCecyto[ranura] ? "seleccionado" : ""}`;
      btnNinguno.innerHTML = `<span>Ninguno</span>`;
      btnNinguno.addEventListener("click", () => {
        seleccionCecyto[ranura] = "";
        renderCapas();
        renderOpcionesGrid();
      });
      grid.appendChild(btnNinguno);
    }

    items.forEach((item) => {
      const card = document.createElement("button");
      card.type = "button";
      const activa = seleccionCecyto[ranura] === item.ruta;
      card.className = `cecyto-item-card ${activa ? "seleccionado" : ""}`;
      card.innerHTML = `<img src="${encodeURI(item.ruta)}" alt="${item.nombre}"><span>${item.nombre}</span>`;
      card.addEventListener("click", () => {
        seleccionCecyto[ranura] = item.ruta;
        renderCapas();
        renderOpcionesGrid();
      });
      grid.appendChild(card);
    });
  };

  const btnToggleEditor = document.getElementById("btn-toggle-editor");
  const panelEditor = document.getElementById("cecyto-editor-expandido");
  const subcatsAccBar = document.getElementById("cecyto-subcats-accesorios");
  const subcatsSupBar = document.getElementById("cecyto-subcats-superior");

  if (btnToggleEditor && panelEditor) {
    btnToggleEditor.addEventListener("click", () => {
      const abrir = panelEditor.hidden;
      panelEditor.hidden = !abrir;
      btnToggleEditor.textContent = abrir ? "Cerrar editor ▲" : "Personalizar ▼";
      if (abrir) renderOpcionesGrid();
    });
  }

  document.querySelectorAll(".cecyto-cat-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      catActual = btn.dataset.cat;
      document.querySelectorAll(".cecyto-cat-btn").forEach((b) => b.classList.remove("activo"));
      btn.classList.add("activo");
      if (subcatsAccBar) subcatsAccBar.hidden = catActual !== "accesorios";
      if (subcatsSupBar) subcatsSupBar.hidden = catActual !== "superior";
      renderOpcionesGrid();
    });
  });

  if (subcatsAccBar) {
    subcatsAccBar.querySelectorAll(".cecyto-subcat-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        subcatAccActual = btn.dataset.subcat;
        subcatsAccBar.querySelectorAll(".cecyto-subcat-btn").forEach((b) => b.classList.remove("activo"));
        btn.classList.add("activo");
        renderOpcionesGrid();
      });
    });
  }

  if (subcatsSupBar) {
    subcatsSupBar.querySelectorAll(".cecyto-subcat-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        filtroSupActual = btn.dataset.filtro;
        subcatsSupBar.querySelectorAll(".cecyto-subcat-btn").forEach((b) => b.classList.remove("activo"));
        btn.classList.add("activo");
        renderOpcionesGrid();
      });
    });
  }

  // Vista previa de foto normal en el panel de Personal
  const inputFotoPersonal = document.getElementById("per-foto");
  const imgFotoPersonal = document.getElementById("per-foto-img");
  const placeholderFotoPersonal = document.getElementById("per-foto-placeholder");
  const btnQuitarFotoPersonal = document.getElementById("btn-quitar-foto-personal");

  if (inputFotoPersonal && imgFotoPersonal && placeholderFotoPersonal) {
    inputFotoPersonal.addEventListener("change", () => {
      const archivo = inputFotoPersonal.files && inputFotoPersonal.files[0];
      if (!archivo) {
        imgFotoPersonal.src = "";
        imgFotoPersonal.hidden = true;
        placeholderFotoPersonal.hidden = false;
        if (btnQuitarFotoPersonal) btnQuitarFotoPersonal.hidden = true;
        return;
      }

      const lector = new FileReader();
      lector.onload = (evento) => {
        imgFotoPersonal.src = evento.target?.result || "";
        imgFotoPersonal.hidden = false;
        placeholderFotoPersonal.hidden = true;
        if (btnQuitarFotoPersonal) btnQuitarFotoPersonal.hidden = false;
      };
      lector.readAsDataURL(archivo);
    });
  }

  if (btnQuitarFotoPersonal && inputFotoPersonal && imgFotoPersonal && placeholderFotoPersonal) {
    btnQuitarFotoPersonal.addEventListener("click", () => {
      inputFotoPersonal.value = "";
      imgFotoPersonal.src = "";
      imgFotoPersonal.hidden = true;
      placeholderFotoPersonal.hidden = false;
      btnQuitarFotoPersonal.hidden = true;
    });
  }

  // === PANEL DE PERSONAL: ALTERNANCIA EXCLUSIVA DE LOS 3 MÓDULOS ===
  const tarjetasModulo = Array.from(document.querySelectorAll(".modulo-card[data-modulo]"));
  const panelesModulo = Array.from(document.querySelectorAll(".modulo-detalle-panel[data-modulo-panel]"));

  if (tarjetasModulo.length && panelesModulo.length) {
    const activarModuloPersonal = (nombreModulo) => {
      const destino = nombreModulo || "cartelera";
      tarjetasModulo.forEach((tarjeta) => {
        const esActivo = tarjeta.dataset.modulo === destino;
        tarjeta.classList.toggle("seleccionada", esActivo);
        tarjeta.setAttribute("aria-selected", esActivo ? "true" : "false");
      });

      panelesModulo.forEach((panel) => {
        const esActivo = panel.dataset.moduloPanel === destino;
        panel.hidden = !esActivo;
      });
    };

    tarjetasModulo.forEach((tarjeta) => {
      tarjeta.addEventListener("click", () => {
        activarModuloPersonal(tarjeta.dataset.modulo || "cartelera");
      });
    });

    activarModuloPersonal("cartelera");
  }

  // === VISTA NOVEDADES: DESPLEGABLES APILADOS A LA DERECHA + CARRUSEL SEMICIRCULAR ===
  const configurarMenuDesplegable = (btnId, listaId, flechaId) => {
    const btn = document.getElementById(btnId);
    const lista = document.getElementById(listaId);
    const flecha = document.getElementById(flechaId);
    if (!btn || !lista) return;

    btn.addEventListener("click", () => {
      const desplegado = btn.getAttribute("aria-expanded") === "true";
      const abrir = !desplegado;
      btn.setAttribute("aria-expanded", String(abrir));
      btn.classList.toggle("abierto", abrir);
      lista.hidden = !abrir;
      if (flecha) {
        flecha.textContent = abrir ? "▲" : "▼";
      }
    });
  };

  configurarMenuDesplegable("btn-toggle-secciones-der", "lista-secciones-der", "secciones-der-flecha");
  configurarMenuDesplegable("btn-toggle-deportes", "lista-deportes-tepalcate", "deportes-flecha");

  const detalleDeporteBox = document.getElementById("detalle-deporte-box");
  const deportesSelNombre = document.getElementById("deporte-sel-nombre");
  const deportesSelDescripcion = document.getElementById("deporte-sel-descripcion");
  const deportesSelHorario = document.getElementById("deporte-sel-horario");
  const deportesSelCategorias = document.getElementById("deporte-sel-categorias");
  const btnCerrarDeporte = document.getElementById("btn-cerrar-deporte");

  const detalleSeccionDerBox = document.getElementById("detalle-seccion-der-box");
  const seccionDerNombre = document.getElementById("seccion-der-nombre");
  const seccionDerSubtitulo = document.getElementById("seccion-der-subtitulo");
  const seccionDerDescripcion = document.getElementById("seccion-der-descripcion");
  const btnCerrarSeccionDer = document.getElementById("btn-cerrar-seccion-der");

  document.querySelectorAll(".deporte-item-btn:not(.seccion-der-btn)").forEach((btn) => {
    btn.addEventListener("click", () => {
      document
        .querySelectorAll(".deporte-item-btn:not(.seccion-der-btn)")
        .forEach((b) => b.classList.remove("activo"));
      btn.classList.add("activo");

      if (deportesSelNombre) deportesSelNombre.textContent = btn.dataset.nombre || "";
      if (deportesSelDescripcion) deportesSelDescripcion.textContent = btn.dataset.descripcion || "";
      if (deportesSelHorario) deportesSelHorario.textContent = btn.dataset.horario || "";
      if (deportesSelCategorias) deportesSelCategorias.textContent = btn.dataset.categorias || "";

      if (detalleDeporteBox) {
        detalleDeporteBox.hidden = false;
        detalleDeporteBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  });

  if (btnCerrarDeporte && detalleDeporteBox) {
    btnCerrarDeporte.addEventListener("click", () => {
      detalleDeporteBox.hidden = true;
      document
        .querySelectorAll(".deporte-item-btn:not(.seccion-der-btn)")
        .forEach((b) => b.classList.remove("activo"));
    });
  }

  document.querySelectorAll(".seccion-der-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document
        .querySelectorAll(".seccion-der-btn")
        .forEach((b) => b.classList.remove("activo"));
      btn.classList.add("activo");

      if (seccionDerNombre) seccionDerNombre.textContent = btn.dataset.nombre || "";
      if (seccionDerSubtitulo) seccionDerSubtitulo.textContent = btn.dataset.subtitulo || "";
      if (seccionDerDescripcion) seccionDerDescripcion.textContent = btn.dataset.descripcion || "";

      if (detalleSeccionDerBox) {
        detalleSeccionDerBox.hidden = false;
        detalleSeccionDerBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  });

  if (btnCerrarSeccionDer && detalleSeccionDerBox) {
    btnCerrarSeccionDer.addEventListener("click", () => {
      detalleSeccionDerBox.hidden = true;
      document
        .querySelectorAll(".seccion-der-btn")
        .forEach((b) => b.classList.remove("activo"));
    });
  }

  // Carrusel semicircular limpio de novedades con animación de transición
  const carruselLimpioEl = document.getElementById("carrusel-novedades-limpio");
  if (carruselLimpioEl && carruselLimpioEl.dataset.publicaciones) {
    let pubs = [];
    try {
      pubs = JSON.parse(carruselLimpioEl.dataset.publicaciones) || [];
    } catch (_err) {
      pubs = [];
    }

    if (pubs.length > 0) {
      const marcoEl = carruselLimpioEl.querySelector(".carrusel-nov-marco");
      const enlaceEl = document.getElementById("carrusel-nov-enlace");
      const tituloEl = document.getElementById("carrusel-nov-titulo");
      const imgEl = document.getElementById("carrusel-nov-imagen");
      const sinImgEl = document.getElementById("carrusel-nov-sin-imagen");
      const sinImgTextoEl = document.getElementById("carrusel-nov-sin-imagen-texto");
      const avisoClicEl = document.getElementById("carrusel-aviso-clic");
      const btnPrev = document.getElementById("btn-carrusel-nov-prev");
      const btnNext = document.getElementById("btn-carrusel-nov-next");
      const dots = Array.from(document.querySelectorAll("#carrusel-nov-dots .anuncio-dot"));

      let idxActual = 0;
      let animando = false;

      const aplicarDatosSlide = (nuevoIdx) => {
        idxActual = ((nuevoIdx % pubs.length) + pubs.length) % pubs.length;
        const item = pubs[idxActual];
        const titulo = item.titulo || "Novedad";

        if (enlaceEl) {
          enlaceEl.href = item.url_detalle || `/novedades/${item.id}`;
          enlaceEl.setAttribute("aria-label", `Abrir anuncio: ${titulo}`);
        }
        if (tituloEl) {
          tituloEl.textContent = titulo;
        }
        if (avisoClicEl) {
          avisoClicEl.textContent = item.archivo_pdf_nombre
            ? "Clic en la imagen para ver anuncio completo y PDF"
            : "Clic en la imagen para ver anuncio completo";
        }

        if (item.imagen_nombre) {
          if (imgEl) {
            imgEl.src = `/static/uploads/novedades/imagenes/${encodeURIComponent(item.imagen_nombre)}`;
            imgEl.alt = titulo;
            imgEl.hidden = false;
          }
          if (sinImgEl) {
            sinImgEl.hidden = true;
          }
        } else {
          if (imgEl) {
            imgEl.src = "";
            imgEl.hidden = true;
          }
          if (sinImgEl) {
            sinImgEl.hidden = false;
          }
          if (sinImgTextoEl) {
            sinImgTextoEl.textContent = titulo;
          }
        }

        dots.forEach((dot, dIdx) => {
          dot.classList.toggle("activa", dIdx === idxActual);
        });
      };

      const renderCarruselLimpio = (nuevoIdx) => {
        const normalizado = ((nuevoIdx % pubs.length) + pubs.length) % pubs.length;
        if (normalizado === idxActual || !marcoEl || animando) {
          aplicarDatosSlide(normalizado);
          return;
        }

        animando = true;
        marcoEl.classList.add("transicionando-salida");

        setTimeout(() => {
          aplicarDatosSlide(normalizado);
          marcoEl.classList.remove("transicionando-salida");
          marcoEl.classList.add("transicionando-entrada");

          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              marcoEl.classList.remove("transicionando-entrada");
              animando = false;
            });
          });
        }, 240);
      };

      if (btnPrev) {
        btnPrev.addEventListener("click", (e) => {
          e.preventDefault();
          renderCarruselLimpio(idxActual - 1);
        });
      }

      if (btnNext) {
        btnNext.addEventListener("click", (e) => {
          e.preventDefault();
          renderCarruselLimpio(idxActual + 1);
        });
      }

      dots.forEach((dot) => {
        dot.addEventListener("click", (e) => {
          e.preventDefault();
          const idx = Number(dot.dataset.index || 0);
          renderCarruselLimpio(idx);
        });
      });

      if (pubs.length > 1) {
        setInterval(() => {
          renderCarruselLimpio(idxActual + 1);
        }, 12000);
      }
    }
  }

  actualizarModoFormulario("usuario", "crear");
  actualizarModoFormulario("personal", "login");
  renderCapas();
});



document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".btn-editar-actividad").forEach((btn) => {
    btn.addEventListener("click", () => {
      const formId = btn.dataset.target;
      const formEl = formId ? document.getElementById(formId) : null;
      if (formEl) formEl.hidden = false;
    });
  });

  document.querySelectorAll(".btn-cancelar-edicion").forEach((btn) => {
    btn.addEventListener("click", () => {
      const formId = btn.dataset.target;
      const formEl = formId ? document.getElementById(formId) : null;
      if (formEl) formEl.hidden = true;
    });
  });
});