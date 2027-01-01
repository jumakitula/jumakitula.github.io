/* Progressive enhancement only. All academic content is present in initial HTML. */
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js-enabled");

  /* Theme toggle with localStorage persistence */
  var STORAGE_KEY = "jbk-theme";
  function getPreferredTheme() {
    try {
      var saved = localStorage.getItem(STORAGE_KEY);
      if (saved === "light" || saved === "dark") return saved;
    } catch (e) {}
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    var toggle = document.getElementById("theme-toggle");
    if (toggle) {
      var isDark = theme === "dark";
      toggle.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
      toggle.setAttribute("aria-pressed", String(isDark));
      var label = toggle.querySelector(".theme-label");
      if (label) label.textContent = isDark ? "Light" : "Dark";
    }
  }

  var initialSaved = null;
  try {
    initialSaved = localStorage.getItem(STORAGE_KEY);
  } catch (e) {}
  if (initialSaved === "light" || initialSaved === "dark") {
    applyTheme(initialSaved);
  } else {
    applyTheme(getPreferredTheme());
  }

  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(root.getAttribute("data-theme") || getPreferredTheme());

    var themeBtn = document.getElementById("theme-toggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", function () {
        var current = root.getAttribute("data-theme") || getPreferredTheme();
        var next = current === "dark" ? "light" : "dark";
        try {
          localStorage.setItem(STORAGE_KEY, next);
        } catch (e) {}
        applyTheme(next);
      });
    }

    /* Mobile navigation toggle */
    var menuBtn = document.getElementById("menu-toggle");
    var nav = document.getElementById("primary-nav");
    if (menuBtn && nav) {
      menuBtn.addEventListener("click", function () {
        var isOpen = nav.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(isOpen));
      });
    }

    /* Toast feedback */
    var toastEl = document.createElement("div");
    toastEl.className = "toast";
    toastEl.setAttribute("role", "status");
    toastEl.setAttribute("aria-live", "polite");
    document.body.appendChild(toastEl);

    var toastTimer = null;
    function showToast(msg) {
      toastEl.textContent = msg;
      toastEl.classList.add("visible");
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () {
        toastEl.classList.remove("visible");
      }, 2400);
    }

    function copyText(text, successMsg) {
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(
          function () { showToast(successMsg); },
          function () { fallbackCopy(text, successMsg); }
        );
      } else {
        fallbackCopy(text, successMsg);
      }
    }

    function fallbackCopy(text, successMsg) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy");
        showToast(successMsg);
      } catch (e) {
        showToast("Please copy the text manually.");
      }
      document.body.removeChild(ta);
    }

    /* Copy buttons ([data-copy-target] or [data-copy-text]) */
    document.querySelectorAll("[data-copy-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var targetId = btn.getAttribute("data-copy-target");
        var target = document.getElementById(targetId);
        if (!target) return;
        var label = btn.getAttribute("data-copy-label") || "Citation";
        copyText(target.textContent.trim(), label + " copied to clipboard.");
      });
    });

    document.querySelectorAll("[data-copy-text]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var text = btn.getAttribute("data-copy-text");
        var label = btn.getAttribute("data-copy-label") || "Text";
        copyText(text, label + " copied to clipboard.");
      });
    });

    /* Share publication button */
    document.querySelectorAll("[data-share-url]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var url = btn.getAttribute("data-share-url") || window.location.href;
        var title = btn.getAttribute("data-share-title") || document.title;
        if (navigator.share) {
          navigator.share({ title: title, url: url }).catch(function () {});
        } else {
          copyText(url, "Publication link copied to clipboard.");
        }
      });
    });

    /* Print CV button */
    document.querySelectorAll("[data-print]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        window.print();
      });
    });
  });
})();
