/* Sinkronisasi dropdown parameter saat pengguna mengganti CQ di /perbandingan (pemilik: Russell). */
(function () {
  var dataEl = document.getElementById("opsi-per-cq-data");
  var cqSelect = document.getElementById("pilih-cq");
  var paramSelect = document.getElementById("pilih-param");
  var paramLabel = document.getElementById("label-param");

  if (!dataEl || !cqSelect || !paramSelect) {
    return;
  }

  var opsiPerCq = JSON.parse(dataEl.textContent || "{}");

  cqSelect.addEventListener("change", function () {
    var cfg = opsiPerCq[cqSelect.value];
    if (!cfg) {
      return;
    }
    if (paramLabel && cfg.label_param) {
      paramLabel.textContent = cfg.label_param;
    }
    paramSelect.innerHTML = "";
    cfg.opsi.forEach(function (pair) {
      var opt = document.createElement("option");
      opt.value = pair[0];
      opt.textContent = pair[1] + " (" + pair[0] + ")";
      if (pair[0] === cfg.default) {
        opt.selected = true;
      }
      paramSelect.appendChild(opt);
    });
  });
})();
