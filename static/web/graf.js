/* Visualisasi graf interaktif vis-network untuk /graf (pemilik: Russell). */
(function () {
  var dataEl = document.getElementById("graf-data");
  var canvasEl = document.getElementById("graf-canvas");
  if (!dataEl || !canvasEl) {
    return;
  }

  var payload = JSON.parse(dataEl.textContent || "{}");
  var semuaSimpul = payload.nodes || [];
  var semuaTepi = payload.edges || [];
  var fokusId = payload.fokus_id || null;

  if (typeof window.vis === "undefined" || !window.vis.Network) {
    canvasEl.innerHTML =
      '<div class="graf-loading">' +
      "<strong>Pustaka vis-network tidak dapat dimuat dari CDN.</strong><br>" +
      '<span class="muted">Periksa koneksi internet, lalu muat ulang halaman ini.</span>' +
      "</div>";
    return;
  }

  var WARNA_KATEGORI = {
    Resep: { background: "#163a63", border: "#0f2947", font: "#ffffff" },
    BahanOlahan: { background: "#7c3aed", border: "#5b21b6", font: "#ffffff" },
    Bahan: { background: "#047857", border: "#065f46", font: "#ffffff" },
    TeknikMasak: { background: "#0369a1", border: "#075985", font: "#ffffff" },
    Daerah: { background: "#be123c", border: "#881337", font: "#ffffff" },
    Lainnya: { background: "#4b5563", border: "#1f2937", font: "#ffffff" },
  };

  var nodeById = {};
  semuaSimpul.forEach(function (n) {
    nodeById[n.id] = n;
  });

  var edgeById = {};
  semuaTepi.forEach(function (e) {
    edgeById[e.id] = e;
  });

  function formatNode(n) {
    var w = WARNA_KATEGORI[n.kategori] || WARNA_KATEGORI.Lainnya;
    return {
      id: n.id,
      label: n.label,
      title:
        n.label +
        " (" +
        n.kategori_label +
        ") — " +
        n.eks_count +
        " tepi eksplisit, " +
        n.inf_count +
        " tepi inferensi",
      shape: "box",
      margin: n.is_fokus ? 10 : 7,
      borderWidth: n.is_fokus ? 4 : 2,
      color: {
        background: w.background,
        border: n.is_fokus ? "#f59e0b" : w.border,
        highlight: { background: w.background, border: "#f59e0b" },
      },
      font: {
        color: w.font,
        size: n.is_fokus ? 15 : 13,
        bold: n.is_fokus,
      },
    };
  }

  function formatEdge(e) {
    var warna = e.inferensi ? "#b45309" : "#163a63";
    return {
      id: e.id,
      from: e.from,
      to: e.to,
      label: e.label,
      arrows: "to",
      dashes: e.inferensi ? [7, 5] : false,
      width: e.inferensi ? 2 : 2.2,
      color: {
        color: warna,
        highlight: e.inferensi ? "#d97706" : "#2563eb",
        hover: e.inferensi ? "#d97706" : "#2563eb",
      },
      font: {
        color: warna,
        size: 11,
        align: "middle",
        background: "rgba(255, 255, 255, 0.85)",
        strokeWidth: 0,
      },
      smooth: {
        enabled: true,
        type: "curvedCW",
        roundness: e.inferensi ? 0.22 : 0.14,
      },
      title:
        (nodeById[e.from] ? nodeById[e.from].label : e.from) +
        " —[" +
        e.label +
        "]→ " +
        (nodeById[e.to] ? nodeById[e.to].label : e.to) +
        " (" +
        (e.inferensi ? "inferensi OWL 2 RL" : "eksplisit .owl") +
        ")",
    };
  }

  var nodesDS = new window.vis.DataSet();
  var edgesDS = new window.vis.DataSet();

  var tampilInferensi = true;
  var filterProperti = "";
  var physicsAktif = true;

  var btnToggle = document.getElementById("btn-toggle-inferensi");
  var selectProperti = document.getElementById("filter-properti");
  var btnFit = document.getElementById("btn-fit");
  var btnPhysics = document.getElementById("btn-physics");
  var detailEl = document.getElementById("graf-detail");
  var statSimpul = document.getElementById("stat-simpul");
  var statEks = document.getElementById("stat-eks");
  var statInf = document.getElementById("stat-inf");

  function segarkanData() {
    var tepiTampil = semuaTepi.filter(function (e) {
      if (!tampilInferensi && e.inferensi) {
        return false;
      }
      if (filterProperti && e.predikat !== filterProperti) {
        return false;
      }
      return true;
    });

    var terhubung = {};
    if (fokusId) {
      terhubung[fokusId] = true;
    }
    tepiTampil.forEach(function (e) {
      terhubung[e.from] = true;
      terhubung[e.to] = true;
    });

    var simpulTampil = semuaSimpul.filter(function (n) {
      if (!filterProperti && tampilInferensi && !fokusId) {
        return true;
      }
      return Boolean(terhubung[n.id]);
    });

    nodesDS.clear();
    edgesDS.clear();
    nodesDS.add(simpulTampil.map(formatNode));
    edgesDS.add(tepiTampil.map(formatEdge));

    var jmlInf = 0;
    tepiTampil.forEach(function (e) {
      if (e.inferensi) {
        jmlInf += 1;
      }
    });
    if (statSimpul) statSimpul.textContent = String(simpulTampil.length);
    if (statEks) statEks.textContent = String(tepiTampil.length - jmlInf);
    if (statInf) statInf.textContent = String(jmlInf);
  }

  segarkanData();

  var isGrafBesar = semuaSimpul.length > 35;
  var options = {
    interaction: {
      hover: true,
      tooltipDelay: 120,
      navigationButtons: true,
      keyboard: false,
    },
    physics: {
      enabled: true,
      solver: "barnesHut",
      barnesHut: {
        gravitationalConstant: isGrafBesar ? -6500 : -4000,
        centralGravity: 0.28,
        springLength: isGrafBesar ? 175 : 155,
        springConstant: 0.04,
        damping: 0.14,
        avoidOverlap: 0.45,
      },
      stabilization: {
        enabled: true,
        iterations: isGrafBesar ? 180 : 120,
        fit: true,
      },
    },
  };

  var network = new window.vis.Network(canvasEl, { nodes: nodesDS, edges: edgesDS }, options);

  network.once("stabilizationIterationsDone", function () {
    network.fit({ animation: false });
  });

  function renderHtmlAman(teks) {
    var d = document.createElement("div");
    d.textContent = teks;
    return d.innerHTML;
  }

  network.on("click", function (params) {
    if (!detailEl) {
      return;
    }
    if (params.nodes && params.nodes.length > 0) {
      var n = nodeById[params.nodes[0]];
      if (!n) return;
      detailEl.innerHTML =
        "<div>" +
        "<strong>" + renderHtmlAman(n.label) + "</strong> " +
        "<code>" + renderHtmlAman(n.id) + "</code> &middot; " +
        '<span class="badge badge-eks">' + renderHtmlAman(n.kategori_label) + "</span> &middot; " +
        '<span class="muted">' + n.eks_count + " eksplisit, " + n.inf_count + " inferensi</span>" +
        "</div>" +
        '<div class="detail-aksi">' +
        '<a class="detail-link detail-link-alt" href="' + encodeURI(n.fokus_url) + '">Fokuskan di graf</a>' +
        '<a class="detail-link" href="' + encodeURI(n.url) + '">Buka detail entitas</a>' +
        "</div>";
      return;
    }

    if (params.edges && params.edges.length > 0) {
      var e = edgeById[params.edges[0]];
      if (!e) return;
      var sLabel = nodeById[e.from] ? nodeById[e.from].label : e.from;
      var oLabel = nodeById[e.to] ? nodeById[e.to].label : e.to;
      var badge = e.inferensi
        ? '<span class="badge badge-inf">inferensi</span>'
        : '<span class="badge badge-eks">eksplisit</span>';
      detailEl.innerHTML =
        "<div>" +
        "<strong>Triple:</strong> " +
        renderHtmlAman(sLabel) +
        " &mdash;[<code>" + renderHtmlAman(e.predikat) + "</code>]&rarr; " +
        renderHtmlAman(oLabel) +
        " " + badge +
        "</div>";
    }
  });

  network.on("doubleClick", function (params) {
    if (params.nodes && params.nodes.length > 0) {
      var n = nodeById[params.nodes[0]];
      if (n && n.url) {
        window.location.href = n.url;
      }
    }
  });

  if (btnToggle) {
    btnToggle.addEventListener("click", function () {
      tampilInferensi = !tampilInferensi;
      btnToggle.setAttribute("aria-pressed", tampilInferensi ? "true" : "false");
      btnToggle.textContent = tampilInferensi ? "Sembunyikan inferensi" : "Tampilkan inferensi";
      btnToggle.classList.toggle("btn-toggle-aktif", tampilInferensi);
      segarkanData();
    });
  }

  if (selectProperti) {
    selectProperti.addEventListener("change", function () {
      filterProperti = selectProperti.value;
      segarkanData();
      network.fit({ animation: true });
    });
  }

  if (btnFit) {
    btnFit.addEventListener("click", function () {
      network.fit({ animation: true });
    });
  }

  if (btnPhysics) {
    btnPhysics.addEventListener("click", function () {
      physicsAktif = !physicsAktif;
      network.setOptions({ physics: { enabled: physicsAktif } });
      btnPhysics.setAttribute("aria-pressed", physicsAktif ? "true" : "false");
      btnPhysics.textContent = physicsAktif ? "Bekukan tata letak" : "Jalankan tata letak";
    });
  }
})();
