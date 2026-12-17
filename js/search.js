/* ANGEL//ARCHIVE client-side search.
   Requires js/search-index.js (window.SEARCH_INDEX) loaded before this file. */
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

  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function snippet(body, q) {
    var i = body.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return body.slice(0, 90) + (body.length > 90 ? "…" : "");
    var start = Math.max(0, i - 40);
    return (start > 0 ? "…" : "") + body.slice(start, i + q.length + 60) + "…";
  }

  function search(q) {
    q = q.trim().toLowerCase();
    if (q.length < 2) { panel.hidden = true; panel.innerHTML = ""; return; }

    var terms = q.split(/\s+/);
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
    var top = scored.slice(0, 8);

    if (!top.length) {
      panel.innerHTML = '<div class="sr-none">NO MATCHES FOR “' + esc(q.toUpperCase()) + '”</div>';
      panel.hidden = false;
      return;
    }

    panel.innerHTML = top
      .map(function (r) {
        return (
          '<a href="' + prefix + r.e.u + '">' +
          '<span class="sr-title">' + esc(r.e.t) + "</span>" +
          '<span class="sr-snip">' + esc(snippet(r.e.b, terms[0])) + "</span>" +
          "</a>"
        );
      })
      .join("");
    panel.hidden = false;
  }

  input.addEventListener("input", function () { search(input.value); });

  input.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { panel.hidden = true; return; }
    if (ev.key === "Enter") {
      var first = panel.querySelector("a");
      if (first) location.href = first.href;
    }
  });

  document.addEventListener("click", function (ev) {
    if (!panel.contains(ev.target) && ev.target !== input) panel.hidden = true;
  });
})();