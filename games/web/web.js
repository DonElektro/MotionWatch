/* MoveEye – Spiele auf der Homepage: dieses kleine Skript steht als Erstes in jeder Spielseite (werkzeuge/spiele_web_paket.py).
   Lizenz: MIT (MoveEye). Es sendet nichts und lädt nichts.
   1. Speicher: jedes Spiel hat seinen eigenen Bereich («mw.sp.<Spiel>.») – alle Spiele liegen unter derselben Adresse, und
      zwei brauchen denselben Namen (2048 und A Dark Room: «gameState»). Liefert der Webspace die Seite in einer Sandbox ohne
      «allow-same-origin» (Herkunft «null»), wirft schon das Lesen von localStorage: dann hält der Speicher bis zum Schliessen.
   2. Keine Cookies.
   3. Zurück zur Spieleseite (data-zurueck = Platz: ol, om, or, ul, um, ur oder «leiste» = Zeile oben im Seitenfluss);
      Spiele mit eigenem Link «../» brauchen das nicht. */
(function () {
  "use strict";
  var me = document.currentScript, id = me.getAttribute("data-spiel") || "x", pre = "mw.sp." + id + ".", W = window, D = document;
  var echt = null, mem = {};
  try { echt = W.localStorage; echt.getItem(pre); } catch (e) { echt = null; }
  function alle() {
    if (!echt) return Object.keys(mem);
    var r = []; for (var i = 0; i < echt.length; i++) { var k = echt.key(i); if (k && k.indexOf(pre) === 0) r.push(k.slice(pre.length)); } return r;
  }
  var hat = Object.prototype.hasOwnProperty;
  var S = {
    getItem: function (k) { k = String(k); return echt ? echt.getItem(pre + k) : hat.call(mem, k) ? mem[k] : null; },
    setItem: function (k, v) { k = String(k); if (echt) echt.setItem(pre + k, String(v)); else mem[k] = String(v); },
    removeItem: function (k) { k = String(k); if (echt) echt.removeItem(pre + k); else delete mem[k]; },
    clear: function () { alle().forEach(S.removeItem); },
    key: function (i) { var a = alle(); return i < a.length ? a[i] : null; }
  };
  var P = new Proxy(S, {
    get: function (t, k) { if (k === "length") return alle().length; if (hat.call(t, k)) return t[k]; if (typeof k !== "string") return undefined;
      var v = t.getItem(k); return v === null ? undefined : v; },
    set: function (t, k, v) { t.setItem(k, v); return true; },
    deleteProperty: function (t, k) { t.removeItem(k); return true; },
    has: function (t, k) { return hat.call(t, k) || t.getItem(k) !== null; }
  });
  try { Object.defineProperty(W, "localStorage", { configurable: true, get: function () { return P; } }); } catch (e) {}
  try { Object.defineProperty(D, "cookie", { configurable: true, get: function () { return ""; }, set: function () {} }); } catch (e) {}

  var LG = String(navigator.language || "de").slice(0, 2).toLowerCase();
  var T = { de: "Spiele", en: "Games", fr: "Jeux", it: "Giochi", rm: "Gieus" }[LG] || "Spiele";

  // in der Sandbox ohne «allow-modals» tun alert / confirm nichts: kurze Meldung in der Seite, confirm gilt als Ja
  if (String(self.origin) === "null") {
    W.confirm = function () { return true; };
    W.alert = function (t) {
      var e = D.createElement("div"); e.textContent = String(t); e.setAttribute("role", "status");
      e.style.cssText = "position:fixed;left:50%;top:40%;transform:translate(-50%,-50%);max-width:80vw;background:#1d2229;color:#fff;border:1px solid #e8a54b;"
        + "border-radius:14px;padding:16px 20px;font:600 17px system-ui,sans-serif;text-align:center;z-index:2147483647";
      D.body.appendChild(e); setTimeout(function () { e.remove(); }, 3500);
    };
  }

  var wo = me.getAttribute("data-zurueck");
  if (!wo) return;
  function zeig() {
    if (D.getElementById("mw-zur")) return;
    var a = D.createElement("a"), leiste = wo === "leiste";
    a.id = "mw-zur"; a.href = "../"; a.textContent = "‹ " + T;
    a.className = leiste ? "" : wo;
    var c = D.createElement("style");
    c.textContent = "#mw-zur{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;min-height:44px;min-width:44px;margin:0;padding:0 14px;"
      + "border-radius:12px;background:rgba(17,20,24,.82);color:#e8eaed;border:1px solid rgba(255,255,255,.28);font:600 15px/1 system-ui,sans-serif;text-decoration:none;"
      + "white-space:nowrap;-webkit-tap-highlight-color:transparent;letter-spacing:0;text-transform:none}"
      + "#mw-zur.ol,#mw-zur.om,#mw-zur.or,#mw-zur.ul,#mw-zur.um,#mw-zur.ur{position:fixed;z-index:2147483600}"
      + "#mw-zur.ol,#mw-zur.om,#mw-zur.or{top:calc(8px + env(safe-area-inset-top,0px))}#mw-zur.ul,#mw-zur.um,#mw-zur.ur{bottom:calc(8px + env(safe-area-inset-bottom,0px))}"
      + "#mw-zur.ol,#mw-zur.ul{left:calc(8px + env(safe-area-inset-left,0px))}#mw-zur.or,#mw-zur.ur{right:calc(8px + env(safe-area-inset-right,0px))}"
      + "#mw-zur.om,#mw-zur.um{left:50%;transform:translateX(-50%)}"
      + "#mw-leiste{display:flex;box-sizing:border-box;position:relative;z-index:2147483600;height:calc(52px + env(safe-area-inset-top,0px));padding:calc(6px + env(safe-area-inset-top,0px)) 10px 6px;"
      + "background:#111418;flex:none}#mw-leiste #mw-zur{min-height:40px}"
      // Handy quer: keine Zeile, der Knopf schwebt oben rechts (die Spiele lassen den Platz frei)
      + "@media (orientation:landscape) and (max-height:520px){#mw-leiste{position:fixed;top:0;right:0;height:auto;background:none;padding-right:calc(10px + env(safe-area-inset-right,0px))}}";
    D.head.appendChild(c);
    if (!leiste) { D.body.appendChild(a); return; }
    var z = D.createElement("div"); z.id = "mw-leiste"; z.appendChild(a); D.body.insertBefore(z, D.body.firstChild);
  }
  if (D.body) zeig(); else D.addEventListener("DOMContentLoaded", zeig);
})();
