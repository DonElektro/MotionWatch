#@ MoveEye – Teil 639wf: «Platte zusammenstellen» in der Werkstatt «Bauen» → Drucken (/build, 639w): Teile anhaken (alle Druckteile des Gehäuses v6 + Spezialteile), Menge, «Auf Platte verteilen» = 3MF für den Bambu X2D (mehrere Platten als ZIP), «An DruckStudio senden» nur wenn DruckStudio auf diesem Rechner antwortet, «💾 DruckStudio herunterladen» (Link auf die neueste .exe auf GitHub, immer sichtbar). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: gehaeuse, programm
#@ Einstieg: wp_teile(), wp_bauen() (/build/platte), _639wf_routes() (in ROUTE_HOOKS), WPB_JS (#wp-box, #wp-dl, window.WP_API); Verteilen + 3MF:
#@   WP_PACKEN_PY (639ve, aus werkzeuge/platte_packen.py) mit zd_exec; Programmtext in der ZIP (WPB_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_unterlagen_test.py, werkzeuge/werkstatt_unterlagen_test.gd, werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_klappen_test.py, wpb_selftest
#@ Entscheide: «Ich möchte ausserdem noch eine Funktion haben, bei der ich verschiedene Teile auswählen kann und mir dann diese auf eine
#@   Druckplatte zu verteilen» – Wo «Werkstatt in MoveEye + Simulator», «DruckStudio (Laptop)»; Umfang «Alle Druckteile des Gehäuses +
#@   Spezialteile»; Drucker «x2D» (256 × 256 × 260, beide Düsen 235,5 × 256 × 256) (Besitzer 13.12.2026 14:46–17:55);
#@   «💾 DruckStudio herunterladen» = Link auf die neueste .exe auf GitHub, MoveEye speichert sie nicht, Hinweis Windows-Warnung,
#@   nur Windows, braucht Internet (Besitzer 14.12.2026 12:07 «Ja», 4.90.0); v7-Beta-Teile wählbar, wenn v7 gewählt ist (Fragebogen 14.12.2026 21:44)
#@   Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; Baustein wkFold in 639wa)
# ----------------------------------------------------------------------------
# Auftrag «real-spezialteile» (MoveEye 4.86.0, Gehäuse 6.3.6).
#   * Liste: die Druckteile des Gehäuses v6 (GEH6_BETA «teile», 639vd; STL aus dem geprüften v6-ZIP) und die Spezialteile aus
#     bau.json «nachruesten» (GEH_BAU, 639v; STL aus 639ve bzw. von GitHub mit Grösse + SHA-256, 639we wu_datei). K1–K4 stehen
#     als v6-Teile 38–41 nur einmal in der Liste; «Alle Zusatzteile» hakt Spezialteile + K1–K4 an (= Platte «Zusatzteile»).
#   * /build/platte?t=v6:01:1,sp:kopf_sg90:2 – liest die STL, verteilt sie mit werkzeuge/platte_packen.py (EIN Text, in 639ve als
#     WP_PACKEN_PY; Bett X2D 235,5 × 256 mm für beide Düsen, Rand 5 mm, Abstand 4 mm) und liefert eine 3MF bzw. ein ZIP mit je einer
#     3MF pro Platte. Höchstens 60 Stück. Fehlt das v6-ZIP: Hinweis «zuerst laden» (Knopf in Drucken, 639wd).
#   * «An DruckStudio senden»: nur sichtbar, wenn http://localhost:5180/api/info aus dem Browser antwortet – gefragt erst, wenn Teile
#     angehakt werden (eine abgelehnte Verbindung schreibt der Browser selbst in die Konsole; die Seitentests prüfen sie) (DruckStudio ab 0.2.2 erlaubt
#     die Adresse von MoveEye in seinen Einstellungen, Kopfzeile X-DruckStudio bleibt Pflicht); geschickt wird die Teileliste
#     (STL base64 + Menge), DruckStudio verteilt selbst und druckt nie ohne Klick des Besitzers.
#   * Simulator (werkstatt_unterlagen.gd): gleiche Auswahl, «An DruckStudio senden» direkt, «3MF über MoveEye» öffnet diese Adresse.
# Hier (nach 639we) weil wu_datei, GEH6_BETA, geh6_datei und die Seite GEH_PAGE vorher kommen.
# ----------------------------------------------------------------------------
WPB_PY = r'''
# 4.90.0 «💾 DruckStudio herunterladen» (Besitzer 14.12.2026 «Ja»): a link to the newest DruckStudio.exe on GitHub - MoveEye never
# stores the .exe. The DruckStudio releases are never «latest» (druckstudio.yml), so releases/latest/download does not reach them:
# the link starts on the release page filtered «druckstudio» (new tab); once the user moves to the link / chooses parts, the browser
# asks the GitHub API for the newest release «druckstudio-*» and points the link straight at its DruckStudio.exe.
WPB_DS_SEITE = "https://github.com/DonElektro/MotionWatch/releases?q=druckstudio&expanded=true"
WPB_DS_API = "https://api.github.com/repos/DonElektro/MotionWatch/releases?per_page=100"
WPB_DS_HINT = ("Windows only, needs internet. Windows warns the first time («Unknown publisher», SmartScreen): «More info» → «Run anyway». "
               "MoveEye does not store the program – the link always leads to the newest version on GitHub.")
_HX_WPB = {
    "Put together a print plate": ("Platte zusammenstellen", "Composer un plateau", "Comporre un piatto", "Cumponer ina platta"),
    "Tick parts and choose the quantity – MoveEye spreads them on the bed of the Bambu X2D (235.5 × 256 mm, 5 mm margin). If not everything fits on one plate, there are several (ZIP).": (
        "Teile anhaken und die Menge wählen – MoveEye verteilt sie auf das Bett des Bambu X2D (235,5 × 256 mm, 5 mm Rand). Passt nicht alles auf eine Platte, gibt es mehrere (ZIP).",
        "Cocher les pièces et choisir la quantité – MoveEye les répartit sur le plateau de la Bambu X2D (235,5 × 256 mm, marge de 5 mm). Si tout ne tient pas sur un plateau, il y en a plusieurs (ZIP).",
        "Spuntare i pezzi e scegliere la quantità – MoveEye li distribuisce sul piatto della Bambu X2D (235,5 × 256 mm, margine 5 mm). Se non entra tutto in un piatto, ce ne sono diversi (ZIP).",
        "Marcar las parts e tscherner la quantitad – MoveEye las distribuescha sin la platta da la Bambu X2D (235,5 × 256 mm, ur da 5 mm). Sche betg tut va sin ina platta, dat i pliras (ZIP)."),
    "All extra parts": ("Alle Zusatzteile", "Toutes les pièces supplémentaires", "Tutti i pezzi aggiuntivi", "Tuttas parts supplementaras"),
    "All case parts": ("Alle Gehäuseteile", "Toutes les pièces du boîtier", "Tutti i pezzi della custodia", "Tuttas parts da la chascha"),
    "Select none": ("Keine", "Aucune", "Nessuno", "Nagina"),
    "Spread on plate": ("Auf Platte verteilen", "Répartir sur le plateau", "Distribuire sul piatto", "Distribuir sin la platta"),
    "Send to DruckStudio": ("An DruckStudio senden", "Envoyer à DruckStudio", "Invia a DruckStudio", "Trametter a DruckStudio"),
    "Case v6": ("Gehäuse v6", "Boîtier v6", "Custodia v6", "Chascha v6"),
    "Nothing selected.": ("Nichts ausgewählt.", "Rien de sélectionné.", "Nulla selezionato.", "Nagut tschernì."),
    "Sent to DruckStudio.": ("An DruckStudio übergeben.", "Transmis à DruckStudio.", "Trasmesso a DruckStudio.", "Transmess a DruckStudio."),
    "DruckStudio did not answer.": ("DruckStudio hat nicht geantwortet.", "DruckStudio n'a pas répondu.", "DruckStudio non ha risposto.", "DruckStudio n'ha betg respundì."),
    "Spreading … (up to half a minute)": ("Wird verteilt … (bis eine halbe Minute)", "Répartition … (jusqu'à une demi-minute)", "Distribuzione … (fino a mezzo minuto)",
                                          "Vegn distribuì … (fin ina mesa minuta)"),
    "The v6 print data are missing – load them first (Printing, v6 ZIP).": ("Die Druckdaten v6 fehlen – zuerst laden (Drucken, v6-ZIP).",
        "Les données d'impression v6 manquent – les charger d'abord (Impression, ZIP v6).", "Mancano i dati di stampa v6 – caricarli prima (Stampa, ZIP v6).",
        "Las datas da stampa v6 mancan – l'emprim chargiar (Stampar, ZIP v6)."),
    "Ready: %s": ("Bereit: %s", "Prêt : %s", "Pronto: %s", "Pront: %s"),
    "Too big for the bed: %s": ("Zu gross fürs Bett: %s", "Trop grand pour le plateau : %s", "Troppo grande per il piatto: %s", "Memia grond per la platta: %s"),
    "At most 60 pieces.": ("Höchstens 60 Stück.", "60 pièces au plus.", "Al massimo 60 pezzi.", "Maximalmain 60 tocs."),
    "Download DruckStudio": ("DruckStudio herunterladen", "Télécharger DruckStudio", "Scarica DruckStudio", "Telechargiar DruckStudio"),
    WPB_DS_HINT: (
        "Nur Windows, braucht Internet. Windows warnt beim ersten Start («Unbekannter Herausgeber», SmartScreen): «Weitere Informationen» → «Trotzdem ausführen». MoveEye speichert das Programm nicht – der Link führt immer zur neuesten Version auf GitHub.",
        "Windows uniquement, nécessite Internet. Windows avertit au premier lancement («Éditeur inconnu», SmartScreen) : «Informations complémentaires» → «Exécuter quand même». MoveEye n'enregistre pas le programme – le lien mène toujours à la dernière version sur GitHub.",
        "Solo Windows, serve Internet. Al primo avvio Windows avvisa («Autore sconosciuto», SmartScreen): «Ulteriori informazioni» → «Esegui comunque». MoveEye non salva il programma – il link porta sempre all'ultima versione su GitHub.",
        "Mo Windows, basegna internet. Windows avertescha a l'emprima aviada («Unbekannter Herausgeber», SmartScreen): «Weitere Informationen» → «Trotzdem ausführen». MoveEye na memorisescha betg il program – la colliaziun maina adina a la versiun la pli nova sin GitHub."),
}
hx_register(_HX_WPB)
GEH_KEYS = sorted(set(GEH_KEYS) | set(_HX_WPB) | {"pcs"})
zd_exec(WP_PACKEN_PY, "platte_packen.py")                # wp_stl_lesen, wp_verteilen, wp_3mf, wp_paket (werkzeuge/platte_packen.py)
WPB_MAX = 60


def wp_teile():
    """the list of the plate builder: [{id, name (5 languages), datei, quelle (v6 | sp), stueck, zusatz}] – v6 print parts + special parts"""
    out = []
    kl = {"38", "39", "40", "41"}                         # K1–K4: v6 parts and special parts («Alle Zusatzteile»)
    for t in GEH6_BETA.get("teile", []):
        out.append({"id": "v6:" + str(t["nr"]), "nr": str(t["nr"]), "name": t["name"], "datei": t["datei"], "quelle": "v6",
                    "stueck": int(t.get("stueck", 1) or 1), "zusatz": str(t["nr"]) in kl})
    # real-v7-beta1 (Fragebogen 21:44 «Platte: Ja, wenn v7 gewählt»): the print parts of the v7 beta (639vg), shown when v7 is chosen
    for t in (globals().get("GEH7_BETA") or {}).get("teile", []):
        out.append({"id": "v7:" + str(t["nr"]), "nr": str(t["nr"]), "name": t["name"], "datei": t["datei"], "quelle": "v7",
                    "stueck": int(t.get("stueck_platte", t.get("stueck", 1)) or 1), "zusatz": False})
    for g in (GEH_BAU.get("nachruesten") or {}).get("gruppen", []):
        for t in g.get("teile", []):
            if t.get("quelle", "repo") == "repo":
                out.append({"id": "sp:" + t["id"], "nr": "", "name": t["name"], "datei": t["datei"], "quelle": "sp",
                            "stueck": int(t.get("stueck", 1) or 1), "zusatz": True})
    return out


def wp_bauen(auswahl):
    """auswahl = [(id, menge)] -> (bytes, file name, info) or (None, reason, {}): reason «leer» | «zu viele» | «v6 fehlt» | «datei <id>»"""
    T = {t["id"]: t for t in wp_teile()}
    sel = [(i, max(1, int(m))) for i, m in auswahl if i in T]
    if not sel:
        return None, "leer", {}
    if sum(m for _i, m in sel) > WPB_MAX:
        return None, "zu viele", {}
    teile = []
    for i, m in sel:
        t = T[i]
        if t["quelle"] in ("v6", "v7"):
            b, _fn = (geh7_datei if t["quelle"] == "v7" else geh6_datei)(t["datei"])
            if b is None:
                return None, t["quelle"] + " fehlt", {}
        else:
            b = wu_datei(t["datei"])
            if b is None:
                return None, "datei " + i, {}
        try:
            tri = wp_stl_lesen(b)
        except Exception:
            return None, "datei " + i, {}
        teile.append({"name": (t["nr"] + " " if t["nr"] else "") + str((t["name"] or {}).get("de", i)), "tri": tri, "menge": m})
    b, fn, info = wp_paket(teile, "MoveEye_Platte")
    return (b, fn, info) if b else (None, "leer", info)


WPB_HTML = ('<div class="gc g6 nr6" id="wp-box" hidden><details class="wk wkh" id="wp-fold"><summary><h2>🧩 <span data-i18n="Put together a print plate">'
            'Put together a print plate</span> <span id="wp-n"></span></h2></summary>'
            '<div class="mut" data-i18n="Tick parts and choose the quantity – MoveEye spreads them on the bed of the Bambu X2D (235.5 × 256 mm, 5 mm margin). If not everything fits on one plate, there are several (ZIP).">'
            'Tick parts and choose the quantity – MoveEye spreads them on the bed of the Bambu X2D (235.5 × 256 mm, 5 mm margin). If not everything fits on one plate, there are several (ZIP).</div>'
            '<div class="wp-sel noprint"><button type="button" class="sec" id="wp-zusatz" data-i18n="All extra parts">All extra parts</button>'
            '<button type="button" class="sec" id="wp-alle" data-i18n="All case parts">All case parts</button>'
            '<button type="button" class="sec" id="wp-keine" data-i18n="Select none">Select none</button></div>'
            '<div id="wp-liste"></div><div class="wp-go noprint"><button type="button" id="wp-bauen">🖨 <span data-i18n="Spread on plate">Spread on plate</span></button>'
            '<button type="button" class="sec" id="wp-ds" hidden>📤 <span data-i18n="Send to DruckStudio">Send to DruckStudio</span></button></div>'
            '<div class="mut" id="wp-msg" role="status"></div>'
            '<div class="wp-dl noprint"><a id="wp-dl" class="wp-dlb" href="' + WPB_DS_SEITE + '" target="_blank" rel="noopener">💾 '
            '<span data-i18n="Download DruckStudio">Download DruckStudio</span></a>'
            '<div class="mut" data-i18n="' + WPB_DS_HINT + '">' + WPB_DS_HINT + '</div></div></details></div>')
WPB_CSS = ("#wp-box .wp-sel,#wp-box .wp-go{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}#wp-box .wp-go button{min-height:42px}"
           "#wp-liste .wpg{margin:10px 0 4px;font-weight:700;font-size:14px}#wp-liste label{display:flex;align-items:center;gap:8px;padding:5px 2px;"
           "border-top:1px solid var(--line);font-size:13px;min-width:0}#wp-liste label span{flex:1;min-width:0;overflow-wrap:anywhere}"
           "#wp-liste input[type=checkbox]{width:20px;height:20px;flex:0 0 auto;accent-color:var(--acc)}"
           "#wp-liste input[type=number]{width:58px;flex:0 0 auto;padding:4px}#wp-msg{min-height:18px;margin-top:4px}"
           "#wp-box .wp-dl{margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}#wp-box .wp-dl .mut{margin-top:6px}"
           "#wp-dl{display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:0 14px;border:1px solid var(--line);border-radius:10px;"
           "font-weight:600;text-decoration:none;color:inherit}"
           "#wp-liste .wpq[hidden]{display:none}"
           "#p-drucken.on{display:flex;flex-direction:column}#p-drucken>#wu-nr,#p-drucken>#wp-box{order:9}\n")   # always at the end of Drucken (v6 cards come later)
WPB_JS = r"""
(function () {
const W = /*WPBDATA*/null, box = document.getElementById("wp-box"); if (!W || !box) return;
const $ = id => document.getElementById(id), tt = k => (typeof t === "function" ? t(k) : k);
const X = v => (typeof gx === "function" ? gx(v) : (v && (v.de || v.en)) || "");
const E = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
box.hidden = false;
const L = $("wp-liste"), msg = $("wp-msg"), say = s => { msg.textContent = s || ""; };
// real-v7-beta1: one group per line of the case (v6, v7 beta) – only the group of the chosen line is shown (event «g6line», 639wd)
const GR = {};
[["v6", tt("Case v6")], ["v7", tt("Case v7 beta")], ["sp", X(W.titel)]].forEach(([q, h]) => {
  if (!W.teile.some(p => p.quelle === q)) return;
  const L = GR[q] = E("div", "wpq"); L.dataset.q = q; $("wp-liste").appendChild(L);
  L.appendChild(E("div", "wpg", h));
  W.teile.filter(p => p.quelle === q).forEach(p => {
    const lb = E("label"), ck = E("input"), n = E("input");
    ck.type = "checkbox"; ck.dataset.id = p.id; n.type = "number"; n.min = "1"; n.max = "50"; n.value = String(p.stueck || 1); n.dataset.id = p.id;
    n.setAttribute("aria-label", tt("pcs")); lb.append(ck, E("span", "", (p.nr ? p.nr + " · " : "") + X(p.name)), n, E("small", "mut", tt("pcs"))); L.appendChild(lb); }); });
const linie = () => (window.G6L && window.G6L.k) || "v6";
function zeigen() {                                       // the group of the chosen line (5.4: v6 as before); a hidden group is unticked
  const k = linie() === "v7" ? "v7" : "v6";
  ["v6", "v7"].forEach(q => { if (!GR[q]) return; GR[q].hidden = q !== k; if (q !== k) GR[q].querySelectorAll("input[type=checkbox]").forEach(c => { c.checked = false; }); });
}
zeigen(); document.addEventListener("g6line", zeigen);
const boxes = () => [...L.querySelectorAll("input[type=checkbox]")];
// real-werkstatt-klappen (Besitzer 14.12.2026 22:00): the whole section folded (639wa wkBind), the title with the number of parts
const wpN = () => { const k = linie() === "v7" ? "v7" : "v6"; $("wp-n").textContent = "(" + W.teile.filter(p => p.quelle === k || p.quelle === "sp").length + ")"; };
wpN(); document.addEventListener("g6line", wpN); if (window.wkBind) wkBind($("wp-fold"), "wp-box", false); else $("wp-fold").open = true;
const pick = f => boxes().forEach(c => { const p = W.teile.find(x => x.id === c.dataset.id); c.checked = !!(p && f(p)); });
$("wp-zusatz").onclick = () => pick(p => p.zusatz);
$("wp-alle").onclick = () => pick(p => p.quelle === (linie() === "v7" ? "v7" : "v6"));
$("wp-keine").onclick = () => pick(() => false);
const sel = () => boxes().filter(c => c.checked).map(c => [c.dataset.id, Math.max(1, Math.min(50, parseInt(L.querySelector('input[type=number][data-id="' + c.dataset.id + '"]').value, 10) || 1))]);
async function bauen() {
  const s = sel(); if (!s.length) { say(tt("Nothing selected.")); return null; }
  if (s.reduce((a, x) => a + x[1], 0) > 60) { say(tt("At most 60 pieces.")); return null; }
  say(tt("Spreading … (up to half a minute)")); $("wp-bauen").disabled = true;
  try {
    const r = await fetch("/build/platte?t=" + encodeURIComponent(s.map(x => x.join(":")).join(",")));
    if (!r.ok) { say(await r.text()); return null; }
    const cd = r.headers.get("Content-Disposition") || "", fn = (/filename="([^"]+)"/.exec(cd) || [])[1] || "MoveEye_Platte_X2D.3mf";
    const b = await r.blob(), a = E("a"); a.href = URL.createObjectURL(b); a.download = fn; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 4000);
    const zg = r.headers.get("X-Zu-Gross") || "";
    say(fmt(tt("Ready: %s"), fn) + (zg ? " · " + fmt(tt("Too big for the bed: %s"), zg) : "")); window.WP_LAST = {fn, size: b.size};
    return fn;
  } catch (e) { say(String(e)); return null; } finally { $("wp-bauen").disabled = false; }
}
$("wp-bauen").onclick = bauen;
// DruckStudio on this computer (only if it answers; DruckStudio 0.2.2 allows the address of MoveEye in its settings)
const DS = "http://localhost:5180";
const zeit = (p, ms) => Promise.race([p, new Promise((_, j) => setTimeout(() => j(new Error("timeout")), ms))]);
// asked only once the user starts choosing parts: a refused connection is written to the browser console by the browser itself
// (every page test checks the console), so not when the page opens
let gefragt = false;
const dsFragen = () => { if (gefragt || window.MW_OFFLINE) return; gefragt = true;
  zeit(fetch(DS + "/api/info", {mode: "cors"}).then(r => r.json()), 1500).then(j => { if (j && j.ok) $("wp-ds").hidden = false; }).catch(() => {}); };
box.addEventListener("change", dsFragen); ["wp-zusatz", "wp-alle", "wp-keine"].forEach(i => $(i).addEventListener("click", dsFragen));
const b64 = buf => { let s = "", u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
$("wp-ds").onclick = async () => {
  const s = sel(); if (!s.length) { say(tt("Nothing selected.")); return; }
  say(tt("Spreading … (up to half a minute)"));
  try {
    const teile = [];
    for (const [id, m] of s) { const p = W.teile.find(x => x.id === id);
      const r = await fetch(p.quelle === "v6" ? "/build/v6beta/datei/" + p.datei : p.quelle === "v7" ? "/build/v7beta/datei/" + p.datei : "/build/nachruesten/" + p.datei);
      if (!r.ok) { say(await r.text()); return; }
      teile.push({name: (p.nr ? p.nr + " " : "") + X(p.name), stl: b64(await r.arrayBuffer()), menge: m}); }
    const r = await fetch(DS + "/api/auftrag", {method: "POST", mode: "cors", headers: {"Content-Type": "application/json", "X-DruckStudio": "1"},
                                                body: JSON.stringify({name: "MoveEye " + tt("Put together a print plate"), teile, herkunft: "werkstatt", oeffnen: true})});
    const j = await r.json(); say(j && j.ok ? tt("Sent to DruckStudio.") : (j && j.fehler) || tt("DruckStudio did not answer."));
  } catch (e) { say(tt("DruckStudio did not answer.")); }
};
// 4.90.0: «Download DruckStudio» - the newest release «druckstudio-*» straight from GitHub (asked once, only when the user comes near)
const DL = $("wp-dl");
let dlGefragt = false;
const dlFragen = () => { if (dlGefragt || !DL) return; dlGefragt = true;
  zeit(fetch(W.ds_api, {headers: {Accept: "application/vnd.github+json"}}).then(r => r.ok ? r.json() : []), 5000).then(L => {
    const rel = (Array.isArray(L) ? L : []).find(x => /^druckstudio-/.test(x.tag_name || "") && !x.draft && (x.assets || []).some(a => /\.exe$/i.test(a.name)));
    const a = rel && rel.assets.find(x => /\.exe$/i.test(x.name));
    if (a && /^https:\/\/github\.com\//.test(a.browser_download_url)) { DL.href = a.browser_download_url; DL.removeAttribute("target"); DL.dataset.tag = rel.tag_name; DL.title = rel.tag_name; }
  }).catch(() => {}); };
if (DL) ["pointerenter", "focus", "touchstart"].forEach(n => DL.addEventListener(n, dlFragen, {passive: true}));
box.addEventListener("change", dlFragen);
window.WP_API = {sel, pick, bauen, dlFragen, zeigen, teile: () => W.teile.map(p => p.id)};
})();
"""


def _wpb_data():
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return J({"teile": wp_teile(), "titel": (GEH_BAU.get("nachruesten") or {}).get("titel", {}), "ds_api": WPB_DS_API})


if "#wp-box" not in GEH_PAGE:
    GEH_PAGE = GEH_PAGE.replace('<div class="gc g6 nr6" id="wu-nr" hidden></div>', '<div class="gc g6 nr6" id="wu-nr" hidden></div>' + WPB_HTML, 1)
    GEH_PAGE = GEH_PAGE.replace("</style></head>", WPB_CSS + "</style></head>", 1)
    GEH_PAGE = GEH_PAGE.replace("</body></html>", "<script>" + WPB_JS.replace("/*WPBDATA*/null", _wpb_data(), 1) + "</script>\n</body></html>", 1)

# the manual (HELP_PAGE 540 + HELP_X, chapter «Bauen» 639w): one sentence after the documents (639we), all 5 languages
_HELP_WPB = {
    "de": "<b>💾 DruckStudio herunterladen</b> (unter «Platte zusammenstellen», auch wenn DruckStudio nicht läuft): der Link führt zur neuesten "
          "DruckStudio.exe auf GitHub; MoveEye speichert sie nicht. Nur Windows, braucht Internet. Windows warnt beim ersten Start "
          "(«Unbekannter Herausgeber», SmartScreen): «Weitere Informationen» → «Trotzdem ausführen».",
    "en": "<b>💾 Download DruckStudio</b> (below «Put together a print plate», also when DruckStudio is not running): the link leads to the newest "
          "DruckStudio.exe on GitHub; MoveEye does not store it. Windows only, needs internet. Windows warns the first time "
          "(«Unknown publisher», SmartScreen): «More info» → «Run anyway».",
    "fr": "<b>💾 Télécharger DruckStudio</b> (sous «Composer un plateau», même si DruckStudio ne tourne pas) : le lien mène au dernier "
          "DruckStudio.exe sur GitHub ; MoveEye ne l'enregistre pas. Windows uniquement, nécessite Internet. Windows avertit au premier lancement "
          "(«Éditeur inconnu», SmartScreen) : «Informations complémentaires» → «Exécuter quand même».",
    "it": "<b>💾 Scarica DruckStudio</b> (sotto «Comporre un piatto», anche se DruckStudio non è avviato): il link porta all'ultimo "
          "DruckStudio.exe su GitHub; MoveEye non lo salva. Solo Windows, serve Internet. Al primo avvio Windows avvisa "
          "(«Autore sconosciuto», SmartScreen): «Ulteriori informazioni» → «Esegui comunque».",
    "rm": "<b>💾 Telechargiar DruckStudio</b> (sut «Cumponer ina platta», era sche DruckStudio na gira betg): la colliaziun maina a la pli nova "
          "DruckStudio.exe sin GitHub; MoveEye na la memorisescha betg. Mo Windows, basegna internet. Windows avertescha a l'emprima aviada "
          "(«Unbekannter Herausgeber», SmartScreen): «Weitere Informationen» → «Trotzdem ausführen».",
}


def _help_wpb(doc, lang):
    i = doc.find('<section id="case"')
    if i < 0 or 'id="case-ds"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="case-ds">' + _HELP_WPB[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_wpb = HELP_PAGE.find('<div lang="en">')
if _hp_en_wpb > 0:
    HELP_PAGE = _help_wpb(HELP_PAGE[:_hp_en_wpb], "de") + _help_wpb(HELP_PAGE[_hp_en_wpb:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wpb(HELP_X[_L], _L)


def _639wf_routes(app, reply, body):                      # + 639wf: /build/platte (the plate builder of «Bauen» → Drucken)
    from flask import Response, request

    @app.route("/build/platte")
    def wpb_platte_():
        aus = []
        for x in (request.args.get("t") or "").split(",")[:WPB_MAX]:
            p = x.rsplit(":", 1)
            if len(p) == 2 and p[1].isdigit() and re.fullmatch(r"(v6|v7|sp):[A-Za-z0-9_]{1,40}", p[0]):
                aus.append((p[0], int(p[1])))
        b, fn, info = wp_bauen(aus)
        if b is None:
            txt = {"leer": tr("Nothing selected."), "zu viele": tr("At most 60 pieces."),
                   "v6 fehlt": tr("The v6 print data are missing – load them first (Printing, v6 ZIP)."),
                   "v7 fehlt": tr("The v7 beta print data are missing – load them first (Printing, v7 beta ZIP).")}.get(fn) or tr(
                   "This file comes from GitHub the first time – no connection?")
            return Response(txt, 400 if fn in ("leer", "zu viele") else 503, mimetype="text/plain")
        return Response(b, mimetype="model/3mf" if fn.endswith(".3mf") else "application/zip",
                        headers={"Content-Disposition": 'attachment; filename="%s"' % fn, "X-Zu-Gross": ", ".join(info.get("zu_gross") or []),
                                 "X-Platten": str(info.get("platten", 0))})


ROUTE_HOOKS.append(_639wf_routes)                         # Phase 2 (P8a): the web routes of this part, in part order (550)


def wpb_selftest():
    T = wp_teile()
    ids = [t["id"] for t in T]
    assert len(ids) == len(set(ids)) and len([t for t in T if t["quelle"] == "v6"]) == len(GEH6_BETA.get("teile", [])), "list: every v6 part once"
    assert {"sp:taster_fuehrung", "sp:kopf_sg90", "sp:dreh_adapter"} <= set(ids) and {"v6:38", "v6:41"} <= {t["id"] for t in T if t["zusatz"]}, "extra parts"
    tri = wp_stl_lesen(wu_datei("Taster_Stopfen.stl"))
    r = wp_verteilen([{"name": "a", "tri": tri, "menge": 3}])
    assert len(r["platten"]) == 1 and len(r["platten"][0]) == 3 and not r["zu_gross"], "spread"
    xs = sorted((s["x"], s["y"]) for s in r["platten"][0])
    assert len(set(xs)) == 3 and all(5 <= s["x"] and s["x"] + s["w"] <= 230.5 + 1e-6 for s in r["platten"][0]), "on the bed"
    b, fn, info = wp_bauen([("sp:taster_stopfen", 2), ("sp:taster_fuehrung", 1)])
    assert b and fn.endswith(".3mf") and info["teile"] == 3, "3MF"
    import zipfile
    import io
    m = zipfile.ZipFile(io.BytesIO(b)).read("3D/3dmodel.model").decode()
    assert m.count("<item ") == 3 and m.count("<object ") == 2, "3MF items"
    assert wp_bauen([])[1] == "leer" and wp_bauen([("sp:taster_stopfen", 61)])[1] == "zu viele", "limits"
    html = geh_page()
    assert 'id="wp-box"' in html and html.index('id="wu-nr"') < html.index('id="wp-box"') < html.index('id="p-montage"') and "/*WPBDATA*/" not in html, "page"
    assert 'id="wp-dl"' in html and WPB_DS_SEITE in html and WPB_DS_API in html and html.index('id="wp-dl"') < html.index('id="p-montage"'), "DruckStudio link"
    assert all('id="case-ds"' in d_ for d_ in [HELP_PAGE] + [HELP_X.get(L_, "") for L_ in ("fr", "it", "rm")]) and HELP_PAGE.count('id="case-ds"') == 2, "manual"
    return "Build: plate builder (%d parts to choose, X2D bed %g × %g mm)" % (len(T), WP_BETT[0], WP_BETT[1])


SELFTEST_EXTRA.append(("Build: plate builder (parts → X2D plate, 3MF)", wpb_selftest))
'''
zd_exec(WPB_PY and "\n" * 26 + WPB_PY, "639wf_platte_bauen.py")   # the first line of WPB_PY = line 28: the line numbers are those of this file
