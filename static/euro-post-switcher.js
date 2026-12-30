(function () {
  var COOKIE = "euro_post_edition";
  function setEdition(cc) {
    document.cookie = COOKIE + "=" + cc + "; Path=/; Max-Age=31536000; SameSite=Lax";
  }
  document.addEventListener("change", function (ev) {
    var sel = ev.target;
    if (!sel || !sel.matches("[data-edition-switcher]")) return;
    var cc = sel.value;
    if (!cc) {
      window.location.href = "/";
      return;
    }
    setEdition(cc);
    window.location.href = "/" + cc + "/";
  });
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest("[data-set-edition]");
    if (!a) return;
    setEdition(a.getAttribute("data-set-edition"));
  });
})();
