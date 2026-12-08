// Fallback for hosting without the server function: same order — cookie, then browser language.
(function () {
  var m = /(?:^|;\s*)lang=(ru|en)\b/.exec(document.cookie);
  var lang = m ? m[1] : (/^(ru|be|uk|kk)\b/i.test(navigator.language || "") ? "ru" : "en");
  location.replace("/" + lang + "/");
})();
