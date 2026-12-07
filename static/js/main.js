/* DioSolve — interaksi halaman.
   Semua perhitungan matematika dikerjakan di server (Python). Skrip ini hanya
   menangani pratinjau, validasi awal, notifikasi, dan kenyamanan membaca. */
(function () {
  "use strict";

  var MINUS = "−";
  var SUBSCRIPT = "₀₁₂₃₄₅₆₇₈₉";
  var ICON_ALERT = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5 2.5 20h19L12 3.5z"/><path d="M12 10v4.5"/><path d="M12 17.4h.01"/></svg>';
  var ICON_OK = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/></svg>';

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }
  function sub(n) { return String(n).replace(/\d/g, function (d) { return SUBSCRIPT[+d]; }); }
  function v(name) { return "<var>" + esc(name) + "</var>"; }

  /* ---------- Notifikasi (toast) ---------- */
  var toastBox = $(".toasts");
  function toast(message, kind) {
    if (!toastBox) return;
    var el = document.createElement("div");
    el.className = "toast" + (kind === "ok" ? " is-ok" : "");
    el.setAttribute("role", kind === "ok" ? "status" : "alert");
    el.innerHTML = (kind === "ok" ? ICON_OK : ICON_ALERT) + "<div>" + esc(message) + "</div>";
    toastBox.appendChild(el);
    setTimeout(function () {
      el.classList.add("is-leaving");
      setTimeout(function () { el.remove(); }, 260);
    }, kind === "ok" ? 2600 : 5200);
  }

  /* ---------- Membaca bilangan bulat dari teks (tanpa kehilangan presisi) ---------- */
  function parseInteger(raw) {
    var text = String(raw || "").trim().replace(/−/g, "-").replace(/\s+/g, "");
    if (!/^[+-]?\d+$/.test(text)) return null;
    var negative = text.charAt(0) === "-";
    var digits = text.replace(/^[+-]/, "").replace(/^0+(?=\d)/, "");
    if (digits === "0") negative = false;
    return { negative: negative, digits: digits, text: (negative ? MINUS : "") + digits };
  }
  function isZero(n) { return n && n.digits === "0"; }

  /* ---------- Validasi input ---------- */
  function setFieldError(input, message) {
    var field = input.closest(".field");
    var old = field && field.querySelector(".field-error");
    if (old) old.remove();
    if (message) {
      input.setAttribute("aria-invalid", "true");
      if (field) {
        field.classList.add("has-error");
        var p = document.createElement("p");
        p.className = "field-error";
        p.id = (input.id || input.name + Math.random().toString(36).slice(2)) + "-err";
        p.textContent = message;
        field.appendChild(p);
      }
    } else {
      input.removeAttribute("aria-invalid");
      if (field) field.classList.remove("has-error");
    }
  }

  function checkInput(input) {
    var label = input.dataset.label || input.name;
    var raw = input.value;
    if (input.validity && input.validity.badInput) return label + " harus berupa bilangan bulat.";
    if (String(raw).trim() === "") return label + " wajib diisi.";
    var compact = String(raw).trim().replace(/−/g, "-");
    if (/^[+-]?[1-9]\d{0,2}([.,]\d{3})+$/.test(compact)) {
      // "1.000" di Indonesia berarti seribu: sarankan menulisnya tanpa pemisah.
      return label + " harus ditulis tanpa titik atau koma. Jika maksudnya ribuan, tulis " +
        compact.replace(/[.,]/g, "") + ".";
    }
    if (/[.,]/.test(raw)) return label + " harus bilangan bulat, bukan desimal.";
    var n = parseInteger(raw);
    if (!n) return label + " harus berupa bilangan bulat, misalnya 12 atau -5.";
    var maxDigits = +input.dataset.maxdigits || 18;
    if (n.digits.length > maxDigits) return label + " terlalu besar (maksimal " + maxDigits + " digit).";
    if (input.dataset.min) {
      var min = +input.dataset.min;
      if (n.negative || (n.digits.length < 4 && +n.digits < min)) return label + " harus bernilai minimal " + min + ".";
    }
    return "";
  }

  /* ---------- Formulir solver ---------- */
  function startLoading(form) {
    var button = $("button[type=submit]", form);
    form.classList.add("is-loading");
    form.setAttribute("aria-busy", "true");
    if (button) {
      var label = $(".btn-label", button);
      if (label) label.textContent = "Menghitung…";
      button.setAttribute("aria-disabled", "true");
    }
  }
  function stopLoading() {
    $all("form.is-loading").forEach(function (form) {
      form.classList.remove("is-loading");
      form.removeAttribute("aria-busy");
      var button = $("button[type=submit]", form);
      if (button) {
        var label = $(".btn-label", button);
        if (label) label.textContent = "Selesaikan";
        button.removeAttribute("aria-disabled");
      }
    });
  }
  window.addEventListener("pageshow", stopLoading);

  // Roda mouse tidak boleh mengubah angka secara tidak sengaja.
  document.addEventListener("wheel", function (e) {
    if (e.target instanceof HTMLInputElement && e.target.type === "number" && document.activeElement === e.target) {
      e.target.blur();
    }
  }, { passive: true });

  /* ---------- Persamaan Diophantine ---------- */
  var dioForm = $('form[data-solver="diophantine"]');
  if (dioForm) {
    var inA = $("#in-a"), inB = $("#in-b"), inC = $("#in-c");
    var out = $('[data-preview="diophantine"]', dioForm);

    var term = function (n, letter, variable, first) {
      if (!n) return (first ? "" : " + ") + v(letter) + v(variable);
      var body = n.digits === "1" ? v(variable) : esc(n.digits) + v(variable);
      if (first) return (n.negative ? MINUS : "") + body;
      return (n.negative ? " " + MINUS + " " : " + ") + body;
    };
    var renderPreview = function () {
      var a = parseInteger(inA.value), b = parseInteger(inB.value), c = parseInteger(inC.value);
      out.innerHTML = term(a, "a", "x", true) + term(b, "b", "y", false) + " = " + (c ? esc(c.text) : v("c"));
    };
    [inA, inB, inC].forEach(function (input) {
      input.addEventListener("input", function () {
        renderPreview();
        if (input.getAttribute("aria-invalid")) setFieldError(input, checkInput(input));
      });
    });
    renderPreview();

    dioForm.addEventListener("submit", function (e) {
      var firstBad = null, firstMsg = "";
      [inA, inB, inC].forEach(function (input) {
        var msg = checkInput(input);
        setFieldError(input, msg);
        if (msg && !firstBad) { firstBad = input; firstMsg = msg; }
      });
      if (!firstBad && isZero(parseInteger(inA.value)) && isZero(parseInteger(inB.value))) {
        firstBad = inA;
        firstMsg = "Koefisien a dan b tidak boleh keduanya 0 (FPB(0, 0) tidak terdefinisi).";
        setFieldError(inA, firstMsg);
        setFieldError(inB, "Ganti salah satu koefisien dengan bilangan bukan 0.");
      }
      if (firstBad) {
        e.preventDefault();
        toast(firstMsg);
        firstBad.focus();
        return;
      }
      startLoading(dioForm);
    });
  }

  /* ---------- Sistem kongruensi ---------- */
  var crtForm = $('form[data-solver="kongruensi"]');
  if (crtForm) {
    var list = $(".cong-rows", crtForm);
    var addBtn = $('[data-action="add-row"]', crtForm);
    var minRows = +crtForm.dataset.min || 2;
    var maxRows = +crtForm.dataset.max || 8;
    var outSystem = $('[data-preview="kongruensi"]', crtForm);

    var rows = function () { return $all(".cong-row", list); };

    var refresh = function () {
      var all = rows();
      all.forEach(function (row, idx) {
        var i = idx + 1;
        $(".row-num", row).textContent = i;
        var a = $('input[name="a"]', row), m = $('input[name="m"]', row);
        a.setAttribute("aria-label", "Sisa a kongruensi ke-" + i);
        a.dataset.label = "Sisa a pada kongruensi ke-" + i;
        m.setAttribute("aria-label", "Modulus m kongruensi ke-" + i);
        m.dataset.label = "Modulus m pada kongruensi ke-" + i;
        var del = $('[data-action="remove-row"]', row);
        del.setAttribute("aria-label", "Hapus kongruensi ke-" + i);
        del.disabled = all.length <= minRows;
      });
      addBtn.disabled = all.length >= maxRows;
      addBtn.title = addBtn.disabled ? "Maksimal " + maxRows + " kongruensi" : "";

      var parts = all.map(function (row, idx) {
        var a = parseInteger($('input[name="a"]', row).value);
        var m = parseInteger($('input[name="m"]', row).value);
        return '<span class="nowrap">' + v("x") + " ≡ " + (a ? esc(a.text) : v("a") + sub(idx + 1)) +
          " (mod " + (m ? esc(m.text) : v("m") + sub(idx + 1)) + ")</span>";
      });
      outSystem.innerHTML = parts.join(";&ensp; ");
    };

    list.addEventListener("input", function (e) {
      refresh();
      if (e.target.getAttribute("aria-invalid")) setFieldError(e.target, checkInput(e.target));
    });

    list.addEventListener("click", function (e) {
      var btn = e.target.closest('[data-action="remove-row"]');
      if (!btn || btn.disabled) return;
      var row = btn.closest(".cong-row");
      var next = row.nextElementSibling || row.previousElementSibling;
      row.remove();
      refresh();
      if (next) $('input[name="a"]', next).focus();
    });

    addBtn.addEventListener("click", function () {
      if (rows().length >= maxRows) {
        toast("Maksimal " + maxRows + " kongruensi dalam satu sistem.");
        return;
      }
      var clone = rows()[0].cloneNode(true);
      $all("input", clone).forEach(function (input) {
        input.value = "";
        input.placeholder = "";
        setFieldError(input, "");
      });
      clone.classList.add("is-new");
      list.appendChild(clone);
      refresh();
      $('input[name="a"]', clone).focus();
    });

    crtForm.addEventListener("submit", function (e) {
      var firstBad = null, firstMsg = "", filled = 0;
      rows().forEach(function (row) {
        var inputs = $all("input", row);
        var empty = inputs.every(function (input) { return input.value.trim() === "" && !(input.validity && input.validity.badInput); });
        if (empty) { inputs.forEach(function (input) { setFieldError(input, ""); }); return; }
        filled += 1;
        inputs.forEach(function (input) {
          var msg = checkInput(input);
          setFieldError(input, msg);
          if (msg && !firstBad) { firstBad = input; firstMsg = msg; }
        });
      });
      if (!firstBad && filled < minRows) {
        firstBad = $('input[name="a"]', rows()[filled] || rows()[0]);
        firstMsg = "Masukkan minimal " + minRows + " kongruensi agar menjadi sebuah sistem.";
      }
      if (firstBad) {
        e.preventDefault();
        toast(firstMsg);
        firstBad.focus();
        return;
      }
      startLoading(crtForm);
    });

    refresh();
  }

  /* ---------- Pesan galat dari server ---------- */
  var serverErrors = $("#server-errors");
  if (serverErrors && serverErrors.dataset.toast) {
    toast(serverErrors.dataset.toast);
    var firstInvalid = $('input[aria-invalid="true"]');
    if (firstInvalid) firstInvalid.focus({ preventScroll: true });
  }

  /* ---------- Hasil: salin, cetak, ringkas ---------- */
  function openAllSteps() { $all("details.step").forEach(function (d) { d.open = true; }); }
  window.addEventListener("beforeprint", openAllSteps);

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-action]");
    if (!btn) return;
    var action = btn.dataset.action;

    if (action === "print") {
      openAllSteps();
      window.print();
    } else if (action === "copy") {
      var card = btn.closest("[data-copy]");
      var text = card ? card.dataset.copy : "";
      var done = function () { toast("Jawaban disalin ke clipboard.", "ok"); };
      var fallback = function () {
        var area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        try { document.execCommand("copy"); done(); } catch (err) { toast("Gagal menyalin. Salin teks secara manual."); }
        area.remove();
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else {
        fallback();
      }
    } else if (action === "toggle-steps") {
      var collapse = btn.getAttribute("aria-pressed") !== "true";
      $all("details.step").forEach(function (d) { d.open = !collapse; });
      btn.setAttribute("aria-pressed", collapse ? "true" : "false");
      btn.textContent = collapse ? "Buka semua" : "Ringkas semua";
    }
  });

  // Membuka langkah yang sedang tertutup saat dituju dari daftar langkah atau tautan.
  function revealHash() {
    if (!location.hash) return;
    var target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (target && target.tagName === "DETAILS") target.open = true;
  }
  window.addEventListener("hashchange", revealHash);
  revealHash();

  /* ---------- Penanda posisi baca (daftar langkah & daftar isi) ---------- */
  function scrollSpy(linkSelector) {
    var links = $all(linkSelector);
    if (!links.length || !("IntersectionObserver" in window)) return;
    var map = new Map();
    links.forEach(function (link) {
      var id = decodeURIComponent(link.getAttribute("href").slice(1));
      var el = document.getElementById(id);
      if (el) map.set(el, link);
    });
    var visible = new Set();
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) visible.add(entry.target); else visible.delete(entry.target);
      });
      var current = null;
      map.forEach(function (link, el) {
        if (visible.has(el) && (!current || el.getBoundingClientRect().top < current.getBoundingClientRect().top)) current = el;
      });
      if (!current) return;
      links.forEach(function (l) { l.classList.remove("is-active"); l.removeAttribute("aria-current"); });
      var active = map.get(current);
      active.classList.add("is-active");
      active.setAttribute("aria-current", "step");
    }, { rootMargin: "-15% 0px -55% 0px" });
    map.forEach(function (_link, el) { observer.observe(el); });
  }
  scrollSpy(".step-index a");
  scrollSpy(".doc-toc a");
})();
