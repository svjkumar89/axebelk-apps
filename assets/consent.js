/* Axebelk — consent banner + consent-gated Meta Pixel.
   The Meta Pixel is NOT loaded until the visitor presses "Accept". */
(function () {
  var PIXEL_ID = "3167719023571898", KEY = "axebelk_consent_v1";
  function loadPixel() {
    if (window.fbq) return;
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments) }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s) }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    fbq("init", PIXEL_ID); fbq("track", "PageView");
  }
  function get() { try { return localStorage.getItem(KEY); } catch (_) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (_) {} }
  function css() {
    if (document.getElementById("cb-css")) return;
    var s = document.createElement("style"); s.id = "cb-css";
    s.textContent = ".cb{position:fixed;left:16px;bottom:16px;z-index:90;max-width:380px;background:var(--card,#151c33);color:var(--text,#e9ecf5);border:1px solid var(--line,rgba(255,255,255,.12));border-radius:18px;padding:18px 18px 16px;box-shadow:0 20px 60px -20px rgba(0,0,0,.6);font:500 13.5px/1.5 'Plus Jakarta Sans',system-ui,sans-serif}" +
      ".cb b{display:block;font-size:15px;margin-bottom:4px}.cb p{color:var(--muted,#9aa3bd);margin:0 0 12px}.cb a{color:inherit;text-decoration:underline}" +
      ".cb .r{display:flex;gap:8px}.cb button{flex:1;padding:10px 12px;border-radius:10px;font:700 13.5px 'Plus Jakarta Sans',system-ui,sans-serif;cursor:pointer;border:1px solid var(--line,rgba(255,255,255,.18));background:transparent;color:inherit}" +
      ".cb button.y{background:#5b4ce0;border-color:#5b4ce0;color:#fff}@media(max-width:760px){.cb{left:10px;right:10px;bottom:84px;max-width:none}}";
    document.head.appendChild(s);
  }
  function banner() {
    css();
    var d = document.createElement("div"); d.className = "cb"; d.setAttribute("role", "dialog"); d.setAttribute("aria-label", "Cookie consent");
    d.innerHTML = "<b>Cookies &amp; ad measurement</b><p>We use the Meta (Facebook) Pixel only if you agree, to measure which ads bring enquiries. Nothing is loaded until you choose. <a href=\"/privacy/\">Privacy policy</a></p><div class=\"r\"><button type=\"button\" data-n>Decline</button><button type=\"button\" class=\"y\" data-y>Accept</button></div>";
    d.querySelector("[data-y]").onclick = function () { set("granted"); loadPixel(); d.remove(); };
    d.querySelector("[data-n]").onclick = function () { set("denied"); try { window.fbq && fbq("consent", "revoke"); } catch (_) {} d.remove(); };
    document.body.appendChild(d);
  }
  function init() {
    var c = get();
    if (c === "granted") loadPixel();
    else if (!c) banner();
    document.addEventListener("click", function (e) {
      if (e.target.closest("[data-consent-open]")) { e.preventDefault(); var old = document.querySelector(".cb"); if (old) old.remove(); banner(); }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
