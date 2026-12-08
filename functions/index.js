// Root page: pick a language. Order: the person's own choice (cookie) → browser language → country.
// Direct links to /ru/ and /en/ never redirect.
const RU_COUNTRIES = new Set(["RU", "BY", "KZ", "KG", "UZ", "TJ", "TM", "AM", "AZ", "MD", "UA", "GE"]);

export function onRequestGet({ request }) {
  const url = new URL(request.url);
  const cookie = /(?:^|;\s*)lang=(ru|en)\b/.exec(request.headers.get("Cookie") || "");
  let lang = cookie && cookie[1];
  if (!lang) {
    const first = (request.headers.get("Accept-Language") || "").split(",")[0].trim().toLowerCase();
    if (/^(ru|be|uk|kk)\b/.test(first)) lang = "ru";
    else if (first) lang = "en";
  }
  if (!lang) lang = RU_COUNTRIES.has((request.cf && request.cf.country) || "") ? "ru" : "en";
  url.pathname = "/" + lang + "/";
  return new Response(null, { status: 302, headers: { Location: url.toString(), Vary: "Cookie, Accept-Language", "Cache-Control": "no-store" } });
}
