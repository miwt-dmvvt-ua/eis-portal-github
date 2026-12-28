/**
 * Brand marks for ЄІС ДМВВТ — static PNG (cacheable), not inline base64.
 */
(function () {
  var EMBLEM = "./assets/emblem.png";
  var PICTO = "./assets/picto.png";
  function apply() {
    document.querySelectorAll("img[data-emblem]").forEach(function (img) {
      img.src = EMBLEM;
      img.decoding = "async";
      img.fetchPriority = "high";
    });
    document.querySelectorAll("img[data-picto]").forEach(function (img) {
      img.src = PICTO;
      img.decoding = "async";
      img.loading = "lazy";
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", apply);
  else apply();
})();
