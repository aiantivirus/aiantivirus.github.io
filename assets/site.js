// Language switch: remember the person's choice for a year, so the root page stops guessing.
document.querySelectorAll(".lang a[data-lang]").forEach(function (a) {
  a.addEventListener("click", function () {
    document.cookie = "lang=" + a.dataset.lang + "; path=/; max-age=31536000; samesite=lax; secure";
  });
});
