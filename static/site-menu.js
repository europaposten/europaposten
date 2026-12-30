/* Menu i sidehovedet: <details> virker uden JavaScript. Scriptet lukker menuen med Escape og ved klik udenfor. */
(function () {
  var menus = document.querySelectorAll("details[data-site-menu]");
  if (!menus.length) return;
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    menus.forEach(function (m) {
      if (!m.open) return;
      m.open = false;
      var s = m.querySelector("summary");
      if (s) s.focus();
    });
  });
  document.addEventListener("click", function (ev) {
    menus.forEach(function (m) {
      if (m.open && !m.contains(ev.target)) m.open = false;
    });
  });
})();
