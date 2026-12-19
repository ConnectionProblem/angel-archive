/* ANGEL//ARCHIVE client-side search.
   Requires js/search-index.js (window.SEARCH_INDEX) loaded before this file.
   Implements the ARIA combobox pattern with full keyboard support. */
(function () {
  "use strict";

  var input = document.getElementById("site-search");
  var panel = document.getElementById("search-results");
  if (!input || !panel) return;

  // Resolve search-index paths relative to the current page depth.
  // Pages in /models/ load the index with a "../js/" src, so entries are
  // stored root-relative ("models/led.html"); here we prefix accordingly.
  var inSubdir = /\/models\//.test(location.pathname) || location.pathname.indexOf("models/") !== -1;
  var prefix = inSubdir ? "../" : "";

  // --- ARIA wiring (done in JS so no page markup changes are needed) ---
  panel.setAttribute("role", "listbox");
  panel.setAttribute("aria-label", "Search results");
  input.setAttribute("role", "combobox");
  input.setAttribute("aria-autocomplete", "list");
  input.setAttribute("aria-expanded", "false");
  input.setAttribute("aria-controls", "search-results");

  var status = document.createElement("div");
  status.className = "sr-only";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  input.parentNode.appendChild(status);

  var active = -1;      // index of the keyboard-highlighted option
  var options = [];     // current result anchors
  var timer = null;

  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function snippet(body, q) {
    var i = body.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return body.slice(0, 90) + (body.length > 90 ? "…" : "");
    var start = Math.max(0, i - 40);
    return (start > 0 ? "…" : "") + body.slice(start, i + q.length + 60) + "…";
  }

  function close() {
    panel.hidden = true;
    panel.innerHTML = "";
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
    options = [];
    active = -1;
  }

  function highlight(i) {
    if (!options.length) return;
    active = (i + options.length) % options.length;
    options.forEach(function (a, n) {
      a.classList.toggle("is-active", n === active);
      a.setAttribute("aria-selected", n === active ? "true" : "false");
    });
    var current = options[active];
    input.setAttribute("aria-activedescendant", current.id);
    current.scrollIntoView({ block: "nearest" });
  }

  function render(list, q) {
    if (!list.length) {
      panel.innerHTML = '<div class="sr-none">NO MATCHES FOR “' + esc(q.toUpperCase()) + '”</div>';
      panel.hidden = false;
      input.setAttribute("aria-expanded", "true");
      status.textContent = "No matches for " + q;
      options = [];
      active = -1;
      return;
    }

    panel.innerHTML = list
      .map(function (r, n) {
        return (
          '<a id="sr-opt-' + n + '" href="' + prefix + r.e.u + '" role="option" aria-selected="false">' +
          '<span class="sr-title">' + esc(r.e.t) + "</span>" +
          '<span class="sr-snip">' + esc(snippet(r.e.b, q.split(/\s+/)[0])) + "</span>" +
          "</a>"
        );
      })
      .join("");

    panel.hidden = false;
    input.setAttribute("aria-expanded", "true");
    options = Array.prototype.slice.call(panel.querySelectorAll("a"));
    active = -1;
    status.textContent = options.length + " result" + (options.length === 1 ? "" : "s") + " for " + q;
  }

  function search(q) {
    q = q.trim();
    if (q.length < 2) { close(); status.textContent = ""; return; }

    var lower = q.toLowerCase();
    var terms = lower.split(/\s+/);
    var scored = [];
    (window.SEARCH_INDEX || []).forEach(function (e) {
      var hay = (e.t + " " + e.tags + " " + e.b).toLowerCase();
      var score = 0;
      terms.forEach(function (term) {
        if (!hay.includes(term)) { score = -1; }
        else {
          score += 1;
          if (e.t.toLowerCase().includes(term)) score += 3;
          if (e.tags.toLowerCase().includes(term)) score += 2;
        }
      });
      if (score > 0) scored.push({ e: e, score: score });
    });

    scored.sort(function (a, b) { return b.score - a.score; });
    render(scored.slice(0, 8), q);
  }

  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () { search(input.value); }, 120);
  });

  input.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { close(); return; }
    if (panel.hidden) return;

    if (ev.key === "ArrowDown") { ev.preventDefault(); highlight(active + 1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); highlight(active - 1); }
    else if (ev.key === "Home") { ev.preventDefault(); highlight(0); }
    else if (ev.key === "End") { ev.preventDefault(); highlight(options.length - 1); }
    else if (ev.key === "Enter") {
      var target = options[active] || options[0];
      if (target) { ev.preventDefault(); location.href = target.href; }
    }
  });

  input.addEventListener("blur", function () {
    // let a click on a result land before closing
    setTimeout(function () { if (!panel.contains(document.activeElement)) close(); }, 120);
  });

  document.addEventListener("click", function (ev) {
    if (!panel.contains(ev.target) && ev.target !== input) close();
  });
})();
