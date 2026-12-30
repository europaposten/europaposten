(function () {
  var COOKIE = "euro_post_edition";
  function setEdition(cc) {
    document.cookie = COOKIE + "=" + cc + "; Path=/; Max-Age=31536000; SameSite=Lax; Secure";
  }
  function clearEdition() {
    document.cookie = COOKIE + "=; Path=/; Max-Age=0; SameSite=Lax; Secure";
  }
  document.addEventListener("change", function (ev) {
    var sel = ev.target;
    if (!sel || !sel.matches("[data-edition-switcher]")) return;
    var cc = sel.value;
    if (!cc) {
      clearEdition();
      window.location.href = "/?edition=hub";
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
