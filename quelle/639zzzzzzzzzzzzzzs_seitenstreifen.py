#@ MoveEye – Teil 639zzzzzzzzzzzzzzs: «Seitenstreifen im Vollbild» (Besitzer 23.12.2026) – die schwarzen Streifen links / rechts (hoch und iPad: oben / unten) neben dem Live-Bild nehmen eigene Tasten und Anzeigen auf: Uhr, Akku, Radio ab Werk, dazu «＋»; lange drücken = ordnen / ✕. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: SS_JS (window.mwStreifen: items, slots, edit …), SS_CSS, _pf_ss() (PAGE_FILTERS, Reiter «live»), _ss_routes() (ROUTE_HOOKS: GET /api/voll/wetter), ss_weather(); Programmtext in der ZIP (SS_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/seitenstreifen_test.py, ss_selftest
#@ Entscheide: (Besitzer 23.12.2026, Codewort 15:38, wörtlich in docs/seitenstreifen/AUFTRAG.md) Am Anfang Radio, Akku, Uhrzeit und «＋», alles löschbar;
#@   «Immer, nach 3 s blasser»; alles gelöscht: «＋ erscheint beim Tippen» (4 s); «Lange drücken, dann ziehen oder ✕»; Radio «Kleines Fenster öffnen»;
#@   «Pro Gerät»; dazu Temperatur und Wetter, Schutz-Zustand, letzter Alarm, Pi-Wärme und CPU; Anzeige antippen «Kleines Fenster mit Einzelheiten»;
#@   kein Streifen «Durchsichtig am Bildrand»; «Nachfrage vor dem Schalten» (Schutz ausschalten, Sirene, Relais)
# ----------------------------------------------------------------------------
# Wie es geht:
#   * Nur im Vollbild (body.videoonly, 530). #ss liegt IN der Bildfläche (.vwrap, wie #vo-exit) und nimmt selbst keine Berührung an, nur die
#     Tasten darin: Tippen aufs Bild, Doppeltipp, zwei Finger (Lupe) und Stick gehen durch wie vorher.
#   * Platz: aus dem gezeigten Bild (object-fit: contain) gerechnet. Seite ≥ 48 Punkte frei = Streifen links / rechts, sonst oben / unten
#     ≥ 52 = je eine Zeile, sonst durchsichtig am Bildrand. Plätze sind die freien Stücke zwischen allem, was schon da ist (HIND: ✕ ⇆ 🚜
#     Lupe, Stick, ◎ / 🎧, Mover-Stick, Richtungspfeil, LIVE / REC, Simulations-Streifen – auch wenn es gerade ausgeblendet ist) und der
#     Aussparung. Was auf der eigenen Seite keinen Platz hat, rückt auf die freie Seite.
#   * Aussparung: iOS meldet quer auf beiden Seiten denselben Rand – die Drehung sagt, wo sie ist (window.orientation 90 = links).
#   * viewport-fit=cover nur im Vollbild: ohne das endet die Seite auf dem iPhone quer an der Aussparung (47 Punkte je Seite), der Streifen
#     wäre nur 28 statt 75 Punkte breit. Der Stick bleibt dabei, wo er war (body.ss-cover).
#   * Gemerkt pro Gerät: localStorage «mw-vo-leisten» {"v": 1, "a": [links / oben], "b": [rechts / unten]} (WEB_UI_LOCAL).
#   * Nichts doppelt: Schalter = qsList / qsSteady / qsWhy (530) und mwFav.find (639zzzi: gleiche Aufrufe wie die ★-Kacheln, «Aus» mit PIN),
#     Radio = /api/radio (639zzzzd), Werte = letzte Antwort von /api/state (MAINJ, keine eigene Abfrage), Fenster = MWFX.panel (639zzzzx,
#     immer «Mitte» und klein: Entscheid «Kleines Fenster»). Einzige neue Adresse: /api/voll/wetter liest das schon geholte Wetter von
#     der Karte (kein Internet), nur wenn die Anzeige «Temperatur» benutzt wird, alle 10 Min.
#   * Rechte prüft weiter der Server; «Nur ansehen» bekommt in der Auswahl nur Anzeigen, Radio und Favoriten.
#   * Pi-Fenster: unverändert (nur Webseite, bestätigt).
# ----------------------------------------------------------------------------

SS_PY = r'''
_HX_SS = {   # English (key): Deutsch, Français, Italiano, Rumantsch
    "Done arranging": ("Fertig", "Terminé", "Fatto", "Finì"),
    "Add a button": ("Taste hinzufügen", "Ajouter une touche", "Aggiungi un tasto", "Agiuntar ina tasta"),
    "Indicators": ("Anzeigen", "Affichages", "Indicatori", "Indicaziuns"),
    "Switches": ("Schalter", "Interrupteurs", "Interruttori", "Interrupturs"),
    "Clock time": ("Uhrzeit", "Heure", "Ora", "Ura"),
    "Temperature and weather": ("Temperatur und Wetter", "Température et météo", "Temperatura e meteo", "Temperatura ed aura"),
    "Protection state": ("Schutz-Zustand", "État de la protection", "Stato della protezione", "Stadi da la protecziun"),
    "Last alarm": ("Letzter Alarm", "Dernière alarme", "Ultimo allarme", "Ultim alarm"),
    "Pi heat and CPU": ("Pi-Wärme und CPU", "Chaleur du Pi et CPU", "Calore del Pi e CPU", "Chalur dal Pi e CPU"),
    "Tap adds or removes. Hold a button on the edge to move it or take it away.": (
        "Antippen fügt hinzu oder entfernt. Am Rand eine Taste lange drücken: verschieben oder wegnehmen.",
        "Toucher ajoute ou retire. Au bord, appuyer longtemps sur une touche : la déplacer ou l’enlever.",
        "Toccare aggiunge o toglie. Sul bordo tieni premuto un tasto: spostarlo o toglierlo.",
        "Tutgar agiunta u allontanescha. A l’ur smatgar ditg ina tasta: spustar u prender davent."),
    "No free place left – take a button away first": ("Kein Platz mehr frei – zuerst eine Taste wegnehmen", "Plus de place libre – enlève d’abord une touche",
        "Nessun posto libero – togli prima un tasto", "Nagin plaz liber pli – prenda l’emprim davent ina tasta"),
    "{n} have no place in this position of the screen": ("{n} haben in dieser Lage keinen Platz", "{n} n’ont pas de place dans cette position de l’écran",
        "{n} non hanno posto in questa posizione dello schermo", "{n} n’han nagin plaz en questa posiziun dal visur"),
    "Your own favourites show up here (★).": ("Hier erscheinen deine eigenen Favoriten (★).", "Tes propres favoris apparaissent ici (★).",
        "Qui appaiono i tuoi preferiti (★).", "Qua cumparan tes agens favurits (★)."),
    "Remove {name}": ("{name} entfernen", "Retirer {name}", "Rimuovi {name}", "Allontanar {name}"),
    "Next wake-up": ("Nächster Wecker", "Prochain réveil", "Prossima sveglia", "Proxim svegliarin"),
    "none set": ("keiner gestellt", "aucun réglé", "nessuna impostata", "nagin mess"),
    "Date": ("Datum", "Date", "Data", "Data"),
    "Charge": ("Ladung", "Charge", "Carica", "Chargia"),
    "Enough for about": ("Reicht noch etwa", "Suffit encore pour environ", "Basta ancora per circa", "Tanscha anc per var"),
    "Power draw": ("Verbrauch", "Consommation", "Consumo", "Consum"),
    "Power source": ("Strom", "Alimentation", "Alimentazione", "Current"),
    "charging ": ("lädt", "en charge", "in carica", "chargia"),
    "from the mains": ("vom Netz", "sur secteur", "dalla rete", "da la rait"),
    "from the battery": ("vom Akku", "sur batterie", "dalla batteria", "da l’accu"),
    "MoveEye knows no battery value yet (Settings → Battery).": ("MoveEye kennt noch keinen Akku-Wert (Einstellungen → Akku).",
        "MoveEye ne connaît pas encore de valeur de batterie (Réglages → Batterie).", "MoveEye non conosce ancora un valore della batteria (Impostazioni → Batteria).",
        "MoveEye n’enconuscha anc nagina valur da l’accu (Parameters → Accu)."),
    "Sensor outside": ("Fühler draussen", "Capteur extérieur", "Sensore esterno", "Sensur dadora"),
    "Forecast now": ("Vorhersage jetzt", "Prévision maintenant", "Previsione adesso", "Prognosa ussa"),
    "Today": ("Heute", "Aujourd’hui", "Oggi", "Oz"),
    "Strongest gusts": ("Stärkste Böen", "Rafales maximales", "Raffiche massime", "Pli fermas buffadas"),
    "Rain today": ("Regen heute", "Pluie aujourd’hui", "Pioggia oggi", "Plievgia oz"),
    "Air humidity": ("Luftfeuchtigkeit", "Humidité de l’air", "Umidità dell’aria", "Umiditad da l’aria"),
    "No temperature sensor and no weather yet (Settings: sensors, weather).": ("Noch kein Temperaturfühler und kein Wetter (Einstellungen: Sensoren, Wetter).",
        "Pas encore de capteur de température ni de météo (Réglages : capteurs, météo).", "Ancora nessun sensore di temperatura né meteo (Impostazioni: sensori, meteo).",
        "Anc nagin sensur da temperatura e nagina aura (Parameters: sensurs, aura)."),
    "State": ("Zustand", "État", "Stato", "Stadi"),
    "Device check": ("Geräteschutz", "Protection de l’appareil", "Protezione dispositivo", "Protecziun da l’apparat"),
    "Everything is ready.": ("Alles bereit.", "Tout est prêt.", "Tutto pronto.", "Tut è pront."),
    "Please check": ("Bitte ansehen", "À vérifier", "Da controllare", "Per plaschair controllar"),
    "When": ("Wann", "Quand", "Quando", "Cura"),
    "What": ("Was", "Quoi", "Cosa", "Tge"),
    "How long in the picture": ("So lange im Bild", "Durée à l’image", "Durata nell’immagine", "Quant ditg en il maletg"),
    "Before": ("Davor", "Avant", "Prima", "Avant"),
    "No alarm so far.": ("Bisher kein Alarm.", "Aucune alarme jusqu’ici.", "Finora nessun allarme.", "Fin ussa nagin alarm."),
    "Processor temperature": ("Prozessor-Temperatur", "Température du processeur", "Temperatura del processore", "Temperatura dal processur"),
    "Processor load": ("Prozessor-Auslastung", "Charge du processeur", "Carico del processore", "Chargia dal processur"),
    "Working memory": ("Arbeitsspeicher", "Mémoire vive", "Memoria di lavoro", "Memoria da lavur"),
    "Free on the card": ("Frei auf der Karte", "Libre sur la carte", "Libero sulla scheda", "Liber sin la carta"),
    "These values come from the simulator": ("Werte vom Simulator", "Valeurs du simulateur", "Valori dal simulatore", "Valurs dal simulatur"),
    "Radio on": ("Radio ein", "Allumer la radio", "Accendi la radio", "Radio en"),
    "Radio off": ("Radio aus", "Éteindre la radio", "Spegni la radio", "Radio ora"),
    "Station list": ("Sender", "Stations", "Stazioni", "Emetturs"),
    "Loudness": ("Lautstärke", "Volume", "Volume", "Volumen"),
    "Radio is off": ("Radio ist aus", "La radio est éteinte", "La radio è spenta", "Il radio è ora"),
    "This device plays": ("Dieses Gerät spielt", "Cet appareil joue", "Questo dispositivo suona", "Quest apparat suna"),
    "Stop on this device": ("Auf diesem Gerät stoppen", "Arrêter sur cet appareil", "Ferma su questo dispositivo", "Fermar sin quest apparat"),
    "Really switch the protection off?": ("Schutz wirklich ausschalten?", "Vraiment désactiver la protection ?", "Disattivare davvero la protezione?", "Propi deactivar la protecziun?"),
    "Sound the siren now?": ("Sirene jetzt auslösen?", "Déclencher la sirène maintenant ?", "Attivare la sirena adesso?", "Laschar tunar la sirena ussa?"),
    "Switch «{name}»?": ("«{name}» schalten?", "Commuter « {name} » ?", "Commutare «{name}»?", "Commutar «{name}»?"),
    "Yes, switch": ("Ja, schalten", "Oui, commuter", "Sì, commuta", "Gea, commutar"),
    "Yes, switch off": ("Ja, ausschalten", "Oui, désactiver", "Sì, disattiva", "Gea, deactivar"),
    "Yes, siren": ("Ja, Sirene", "Oui, sirène", "Sì, sirena", "Gea, sirena"),
    "Siren stopped": ("Sirene gestoppt", "Sirène arrêtée", "Sirena fermata", "Sirena fermada"),
    "Siren sounds": ("Sirene ertönt", "La sirène retentit", "La sirena suona", "La sirena tuna"),
    "Alarm siren": ("Sirene", "Sirène", "Sirena", "Sirena"),
}
hx_register(_HX_SS)
WEB_UI_LOCAL.add("mw-vo-leisten")                         # per device: the phone has other strips than the tablet
VIEW_GET = VIEW_GET + ("/api/voll/wetter",)               # as /api/state: temperature and weather, nothing about the place


def ss_weather(lang):
    """the weather MoveEye already has (060 weather_loop, one file per day; simulated scene: 285) - never asks the internet"""
    if simval_live():
        w = sim_weather_day(lang)
        return dict({k: w.get(k) for k in ("icon", "text", "tmax", "tmin", "rain", "gust")}, now=None, sim=True) if w else None
    if not CFG.get("weather_on"):
        return None
    d = datetime.now()
    w = weather_day(d.strftime("%Y-%m-%d"))
    if not w:
        return None
    dd, h = w.get("daily") or {}, (w.get("hourly") or {}).get(d.strftime("%H")) or [None] * 5
    icon, key = wmo_text(h[3] if h[3] is not None else dd.get("weather_code"))
    return {"icon": icon, "text": tr(key, lang) if key else "", "now": h[0], "tmax": dd.get("temperature_2m_max"), "tmin": dd.get("temperature_2m_min"),
            "rain": dd.get("precipitation_sum"), "gust": dd.get("wind_gusts_10m_max"), "sim": False}


def _ss_routes(app, reply, body):
    from flask import request

    @app.route("/api/voll/wetter")
    def api_voll_wetter():
        return reply({"ok": True, "w": ss_weather(norm_lang(request.args.get("lang") or CFG["lang"]))})


ROUTE_HOOKS.append(_ss_routes)

SS_CSS = r"""<style id="ss-css">
/* 639zzzzzzzzzzzzzzs: own buttons and displays in the black strips beside the picture (only full screen) */
#ss,#ss-in{display:none}
#ss-in{position:absolute;visibility:hidden;pointer-events:none;width:0;height:0;padding:var(--ss-t,env(safe-area-inset-top,0px)) var(--ss-r,env(safe-area-inset-right,0px)) var(--ss-b,env(safe-area-inset-bottom,0px)) var(--ss-l,env(safe-area-inset-left,0px))}
body.videoonly #ss-in{display:block}
body.videoonly #ss{display:block;position:absolute;inset:0;z-index:59;pointer-events:none;color:#fff;font:600 13px/1.15 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
#ss .ss-s{position:absolute;width:46px;height:46px;margin:-23px 0 0 -23px;transition:left .18s ease,top .18s ease}
#ss .ss-s.wide{width:var(--ss-w,61px);margin-left:calc(var(--ss-w,61px) / -2)}
#ss .ss-s[hidden]{display:none}
#ss .ss-t{all:unset;box-sizing:border-box;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;pointer-events:auto;cursor:pointer;
  touch-action:none;-webkit-touch-callout:none;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;color:#fff;text-align:center;border-radius:12px;transition:opacity .5s;overflow:hidden}
#ss .ss-t:focus-visible{outline:2px solid #ffd34d;outline-offset:1px}
#ss .ss-t.act{border-radius:50%;border:2px solid rgba(255,255,255,.6);background:rgba(8,12,20,.38);box-shadow:0 2px 10px rgba(0,0,0,.35);font-size:20px;line-height:1}
#ss .ss-t.act.on{background:#2c9a4c;border-color:#3fcf6b}#ss .ss-t.act.rec.on,#ss .ss-t.act.hot{background:#d43a3a;border-color:#ff8080}
#ss .ss-t.act.na{color:#9aa3b0;border-color:rgba(255,255,255,.3)}#ss .ss-t.act.na>span{filter:grayscale(1);opacity:.55}
#ss .ss-t.act svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#ss .ss-t .v{font-variant-numeric:tabular-nums;white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}
#ss .ss-t .v.big{font-size:20px;letter-spacing:-.02em}#ss .ss-t .i{font-size:16px;line-height:1}#ss .ss-t .v.s{font-size:12px}
#ss .ss-t .bat{width:26px;height:13px;border:1.5px solid #fff;border-radius:4px;position:relative;box-sizing:border-box}
#ss .ss-t .bat::after{content:"";position:absolute;right:-4px;top:3px;width:2px;height:4px;background:#fff;border-radius:0 1px 1px 0}
#ss .ss-t .bat i{position:absolute;left:1.5px;top:1.5px;bottom:1.5px;border-radius:1.5px;background:#fff}
#ss .grn{color:#63dc88}#ss .yel{color:#ffd34d}#ss .red{color:#ff7b7b}#ss .bat.grn i{background:#63dc88}#ss .bat.yel i{background:#ffd34d}#ss .bat.red i{background:#ff7b7b}
#ss.idle:not(.edit) .ss-t.act{opacity:.38}#ss.idle:not(.edit) .ss-t:not(.act){opacity:.72}
#ss.over .ss-t:not(.act){background:rgba(8,12,20,.38);text-shadow:0 1px 3px #000}
/* everything taken away: the strips are black, a tap on the picture brings ＋ for 4 s (639zzj: body.lvc-show) */
#ss.empty .ss-add{transition:opacity .2s ease}
body:not(.lvc-show) #ss.empty:not(.edit) .ss-add{opacity:0;pointer-events:none}
body:not(.lvc-show) #ss.empty:not(.edit) .ss-add .ss-t{pointer-events:none}
body.lupe-on #ss.over{display:none}
/* the camera tiles (639zzi, 639zv: bottom left after a tap) stay on the picture, not in the strip */
body.videoonly #kw-row,body.videoonly #v3-mini{transform:translate(var(--ss-kx,0px),var(--ss-ky,0px))}
body.videoonly #pl-offer{display:none}                   /* the offer «Platz einrichten» (537) waits until the full screen is over: it pushed the picture down */
/* arrange: like the home screen of the phone */
#ss .ss-f{position:absolute;width:46px;height:46px;margin:-23px 0 0 -23px;box-sizing:border-box;border:2px dashed rgba(255,255,255,.45);border-radius:50%;pointer-events:none}
#ss .ss-x{all:unset;box-sizing:border-box;display:none;position:absolute;left:-26px;top:-14px;width:44px;height:44px;z-index:1;pointer-events:auto;cursor:pointer;touch-action:none;-webkit-tap-highlight-color:transparent}
#ss .ss-x::before{content:"✕";position:absolute;left:15px;top:3px;width:22px;height:22px;border-radius:50%;background:#e8ebf0;color:#111;font:700 12px/22px system-ui,sans-serif;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,.6)}
/* the corner towards the picture; the middle of the button stays free for dragging */
#ss .ss-s.li .ss-x{left:auto;right:-26px}#ss .ss-s.li .ss-x::before{left:7px}
#ss[data-mode=row] .ss-s .ss-x{left:-14px;right:auto;top:-26px}#ss[data-mode=row] .ss-s .ss-x::before{left:3px;top:15px}
#ss .ss-x:focus-visible::before{outline:2px solid #ffd34d}
#ss.edit .ss-s:not(.ss-add) .ss-x{display:block}#ss.edit .ss-t{cursor:grab}
#ss.edit .ss-s:not(.ss-add):not(.drag) .ss-t{animation:ss-wob .28s ease-in-out infinite alternate}
#ss .ss-s.drag{transition:none;z-index:3}#ss .ss-s.drag .ss-t{transform:scale(1.14);cursor:grabbing}
@keyframes ss-wob{from{transform:rotate(-1.6deg)}to{transform:rotate(1.6deg)}}
@media(prefers-reduced-motion:reduce){#ss.edit .ss-s .ss-t{animation:none!important}#ss .ss-s{transition:none}}html.mwrm #ss.edit .ss-s .ss-t{animation:none!important}
#ss-ok{all:unset;display:none;position:absolute;transform:translate(-50%,0);pointer-events:auto;cursor:pointer;box-sizing:border-box;min-height:44px;padding:0 20px;border-radius:22px;background:rgba(255,255,255,.94);color:#111;font:700 15px/44px system-ui,-apple-system,sans-serif;white-space:nowrap;box-shadow:0 2px 12px rgba(0,0,0,.5)}
#ss.edit #ss-ok{display:block}
/* phone sideways with viewport-fit=cover: stick and head arrow stay where they were (before, the page ended at the cut-out) */
@media (orientation:landscape) and (max-height:520px){body.ss-cover.videoonly #vo-ctl,body.ss-cover.videoonly.mover #vo-mctl{bottom:64px}}
body.ss-cover.videoonly .lv-comp{right:calc(var(--ss-r,env(safe-area-inset-right,0px)) + 8px)}
@media (orientation:portrait){body.ss-cover.videoonly .lv-comp{bottom:calc(var(--ss-b,env(safe-area-inset-bottom,0px)) + 8px)}}
/* the small window: the shared shell (639zzzzx), always in the middle and only as big as its content */
.fx-win.fx-mid.ss-win{top:0;bottom:0;left:0;right:0;margin:auto!important;width:min(380px,calc(100vw - 28px));height:-moz-fit-content;height:fit-content;max-height:min(86vh,620px);max-height:min(86dvh,620px)}
.ss-win .ss-r{display:flex;gap:12px;justify-content:space-between;align-items:baseline;padding:9px 2px;border-bottom:1px solid var(--line);font-size:15px}
.ss-win .ss-r:last-child{border-bottom:0}.ss-win .ss-r>span{color:var(--mut);flex:none;max-width:52%}.ss-win .ss-r>b{text-align:right;font-weight:650;overflow-wrap:anywhere}
.ss-win .ss-n{color:var(--mut);font-size:14px;line-height:1.4;margin:6px 2px}.ss-win .ss-q{font-size:17px;font-weight:650;margin:8px 2px 16px}
.ss-win .ss-g{font-size:14px;font-weight:700;margin:14px 2px 6px}.ss-win .ss-g:first-child{margin-top:0}
.ss-win .ss-b2{display:flex;gap:10px}.ss-win .ss-b2 button{flex:1;min-height:48px}
.ss-win button.ss-l{display:flex;align-items:center;gap:12px;width:100%;min-height:48px;margin:0;padding:6px 10px;border:0;border-bottom:1px solid var(--line);border-radius:0;background:none;color:var(--txt);font:inherit;font-size:15px;text-align:left;box-shadow:none;cursor:pointer}
.ss-win button.ss-l>i{font-style:normal;font-size:20px;width:26px;text-align:center;flex:none}.ss-win button.ss-l>i svg{width:20px;height:20px}.ss-win button.ss-l>span{flex:1;min-width:0;overflow-wrap:anywhere}
.ss-win button.ss-l>em{font-style:normal;flex:none;width:26px;height:26px;line-height:26px;text-align:center;border-radius:50%;border:1px solid var(--line);color:var(--mut)}
.ss-win button.ss-l[aria-pressed=true]>em{background:var(--grn);border-color:var(--grn);color:#fff}.ss-win button.ss-l:disabled{opacity:.5;cursor:default}
.ss-win .ss-big{width:100%;min-height:52px;font-size:16px;margin:8px 0}.ss-win .ss-big.on{background:var(--grn);color:#fff}
.ss-win input[type=range]{width:100%;min-height:44px;margin:0}
.ss-win .ss-talk{width:100%;min-height:96px;font-size:32px;touch-action:none;-webkit-user-select:none;user-select:none}.ss-win .ss-talk.armed{background:#f59a4a;color:#111}.ss-win .ss-talk.talking{background:#d43a3a;color:#fff}
.ss-win .ss-talk small{display:block;font-size:14px}
</style>"""

SS_JS = r"""<script>
(function () {
  const vw = document.querySelector("#vcard .vwrap"), B = document.body;
  if (!vw || window.mwStreifen) return;
  try { const D = /*SSDE*/{}; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const T = (k, o) => { let x = typeof t === "function" ? t(k) : k; for (const n in o || {}) x = x.replace("{" + n + "}", o[n]); return x; };
  const E = (tag, cls, tx) => { const x = document.createElement(tag); if (cls) x.className = cls; if (tx != null) x.textContent = tx; return x; };
  const say = m => { try { toast(m); } catch (e) {} };
  const KEY = "mw-vo-leisten", DEF = {a: ["clock", "batt"], b: ["radio"]}, OK = /^(clock|batt|temp|prot|alarm|cpu|radio|siren|talk|(qs|pr|row|page|game):[\w:#./@~?\- ]{1,90})$/;
  const J = () => (typeof MAINJ !== "undefined" && MAINJ) || {}, ST = () => J().state || window.__lastState || {}, CF = () => J().cfg || {};
  const on = () => B.classList.contains("videoonly");
  // ---- the arrangement: only on this device ----
  function clean(o) {
    const seen = new Set(), one = l => (Array.isArray(l) ? l : []).filter(k => typeof k === "string" && OK.test(k) && !seen.has(k) && seen.add(k)).slice(0, 24);
    return {a: one(o && o.a), b: one(o && o.b)};
  }
  let L = null;
  function load() { L = null; try { const v = localStorage.getItem(KEY); if (v) { const o = JSON.parse(v); if (o && typeof o === "object" && (Array.isArray(o.a) || Array.isArray(o.b))) L = clean(o); } } catch (e) {} if (!L) L = clean(DEF); }
  function save() { try { localStorage.setItem(KEY, JSON.stringify({v: 1, a: L.a, b: L.b})); } catch (e) {} }
  load();
  const all = () => L.a.concat(L.b), has = k => all().includes(k);
  // ---- what can stand there ----
  const hm = d => String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  const loc = () => { const l = (typeof LANG !== "undefined" && LANG) || "de"; return l === "rm" ? ["rm-CH", "de-CH"] : l === "en" ? "en-GB" : l + "-CH"; };
  const dd = (d, o) => { try { return d.toLocaleDateString(loc(), o); } catch (e) { return d.toLocaleDateString(); } };
  const num = x => typeof x === "number" && isFinite(x), deg = x => Math.round(x) + "°";
  const fh = h => typeof fmtH === "function" ? fmtH(h) : h + " h";
  let WX = null, WXT = 0;                                        // the weather MoveEye has stored (no internet), only for the display «Temperatur»
  async function wx(force) { if (!force && Date.now() - WXT < 600000) return; WXT = Date.now();
    try { const j = await (await fetch("/api/voll/wetter?lang=" + ((typeof LANG !== "undefined" && LANG) || "de"), {cache: "no-store"})).json(); if (j && j.ok) { WX = j.w; tick(); } } catch (e) {} }
  const row = (k, v) => v == null || v === "" ? null : [k, v];
  const simRow = () => { const s = ST(); return s.sim && s.sim.on && s.sim.ok ? ["🧪", T("These values come from the simulator")] : null; };
  const KIND = () => ({person: T("Person"), animal: T("Animal")});
  const atx = a => { const d = new Date(a.t * 1000); return dd(d, {weekday: "short", day: "numeric", month: "numeric"}) + " " + hm(d); };
  const INFO = {
    clock: {ic: "🕐", n: "Clock time", face: () => [["v big", hm(new Date())]], rows: () => { const W = ST().wake || {}, d = new Date(), w = W.on && W.due ? new Date(W.due * 1000) : null;
      return [[T("Date"), dd(d, {weekday: "long", day: "numeric", month: "long", year: "numeric"})], [T("Clock time"), hm(d)],
              ["⏰ " + T("Next wake-up"), w ? dd(w, {weekday: "long"}) + " " + hm(w) : T("none set")]]; }},
    batt: {ic: "🔋", n: "Battery", face: () => { const b = ST().battery || {}, ok = !!b.on && num(b.pct), p = ok ? Math.round(b.pct) : 0, uc = ok && !!b.unclear, net = ok && !uc && ((b.src === "ups" && !b.on_battery) || b.charging);
        return [["bat " + (!ok || uc ? "" : net ? "grn" : p <= 15 ? "red" : p <= 30 ? "yel" : ""), p], ["v", ok ? (net ? "⚡" : "") + p + " %" + (uc ? " ?" : "") : "– %"]]; },
      rows: () => { const b = ST().battery || {}; if (!b.on || !num(b.pct)) return [[null, T("MoveEye knows no battery value yet (Settings → Battery).")]];
        const uc = !!b.unclear, net = b.src === "ups" && !b.on_battery && !uc;     // uc: mains or battery not readable (100)
        return [[T("Charge"), Math.round(b.pct) + " %" + (b.src === "estimate" ? " (" + T("estimated") + ")" : "")],
          b.charging || net || uc ? null : row(T("Enough for about"), num(b.hours) ? (b.est ? T("estimated") : fh(b.hours)) : null),
          [T("Power source"), uc ? "❔ " + T("Mains or battery? Unclear") : b.charging ? "🔌 " + T("charging ") : net ? "🔌 " + T("from the mains") : "🔋 " + T("from the battery")],
          b.charging && num(b.full_min) && b.full_min ? [T("full in"), fh(b.full_min / 60)] : null, row(T("Power draw"), num(b.watts) ? b.watts + " W" : null), simRow()]; }},
    temp: {ic: "🌤", n: "Temperature and weather", face: () => { const e = ST().env, x = e && num(e.t) ? e.t : WX && num(WX.now) ? WX.now : WX && num(WX.tmax) ? WX.tmax : null;
        return [["i", (WX && WX.icon && WX.icon !== "·" ? WX.icon : "🌡")], ["v", x === null ? "–°" : deg(x)]]; },
      rows: () => { const e = ST().env, o = ST().storm || {}, r = [];
        if (e && num(e.t)) r.push([T("Sensor outside"), e.t.toFixed(1) + " °C"], num(e.h) ? [T("Air humidity"), Math.round(e.h) + " %"] : null);
        if (WX) r.push([T("Forecast now"), (WX.icon || "") + " " + (WX.text || "") + (num(WX.now) ? " · " + deg(WX.now) : "")], num(WX.tmin) && num(WX.tmax) ? [T("Today"), deg(WX.tmin) + " – " + deg(WX.tmax)] : null,
          num(WX.rain) ? [T("Rain today"), WX.rain + " mm"] : null, num(WX.gust) ? [T("Strongest gusts"), Math.round(WX.gust) + " km/h"] : null);
        if (num(o.wind)) r.push([T("Wind"), Math.round(o.wind) + " km/h"]);
        return r.some(Boolean) ? r.concat([simRow()]) : [[null, T("No temperature sensor and no weather yet (Settings: sensors, weather).")]]; }},
    prot: {ic: "🛡", n: "Protection state", face: () => { const [x, c] = prText(ST()); return [["i " + (c || ""), "🛡"], ["v s " + (c || ""), x.replace(/^\S+\s+/, "")]]; },
      rows: () => { const s = ST(), P = s.protect || {}, bad = (P.items || []).filter(x => !x.ok); return [[T("State"), prText(s)[0]], row(T("Device check"), P.device),
        ...(bad.length ? [[null, "⚠ " + T("Please check") + ":"], ...bad.slice(0, 6).map(x => [null, "• " + x.text])] : s.arm_state && s.arm_state !== "disarmed" ? [[null, "✓ " + T("Everything is ready.")]] : [])]; }},
    alarm: {ic: "🔔", n: "Last alarm", face: () => { const a = (ST().alarm_tracks || [])[0], d = a && new Date(a.t * 1000); return [["i", "🔔"], ["v", !a ? "–" : d.toDateString() === new Date().toDateString() ? hm(d) : dd(d, {day: "numeric", month: "numeric"})]]; },
      rows: () => { const A = ST().alarm_tracks || [], a = A[0]; if (!a) return [[null, T("No alarm so far.")]];
        return [[T("When"), atx(a)], [T("What"), (KIND()[a.kind] || a.kind) + (a.sim ? " · 🧪" : "")], a.sec ? [T("How long in the picture"), Math.round(a.sec) + " s"] : null,
          ...A.slice(1, 4).map((x, i) => [i ? "" : T("Before"), atx(x) + (x.sim ? " · 🧪" : "")])]; }},
    cpu: {ic: "🔥", n: "Pi heat and CPU", face: () => { const s = ST(), c = s.cpu, h = s.cpu_temp; return [["v " + (num(h) ? h >= 80 ? "red" : h >= 70 ? "yel" : "" : ""), "Pi " + (num(h) ? deg(h) : "–")], ["v s " + (num(c) && c >= 85 ? "red" : ""), "CPU " + (num(c) ? Math.round(c) + "%" : "–")]]; },
      rows: () => { const s = ST(), m = s.mem, k = s.disk || {}; return [[T("Processor temperature"), num(s.cpu_temp) ? s.cpu_temp.toFixed(1) + " °C" : "–"], [T("Processor load"), num(s.cpu) ? Math.round(s.cpu) + " %" : "–"],
        m ? [T("Working memory"), Math.round(m.pct) + " %"] : null, k.free_mb ? [T("Free on the card"), (k.free_mb / 1024).toFixed(1) + " GB"] : null, simRow()]; }}
  };
  const PG = {settings: "/settings", protect: "/protect", cams: "/cams", sim: "/sim", history: "/recordings"};
  let CT = 0, CC = {};                                            // one look at the catalogue of the favourites per second at most
  function fav(k) {
    if (Date.now() - CT > 900) { CT = Date.now(); CC = {}; }
    if (k in CC) return CC[k];
    let x = null; try { x = window.mwFav && mwFav.find ? mwFav.find(k) : null; } catch (e) {}
    const f = window.mwFav ? mwFav.list().find(y => y.k === k) : null, m = /^row:(\w+):([^@].*)$/.exec(k);
    if (!x && f) x = {k: k, i: f.i || "★", l: f.l || k, h: m && PG[m[1]] ? PG[m[1]] + "#s=" + encodeURIComponent(m[2]) : "/fav"};      // (a row of another page: its name as saved)
    return CC[k] = x;
  }
  const qs = k => k.startsWith("qs:") && typeof qsList === "function" ? qsList(J()).find(q => q.id === k.slice(3)) : null;
  const tryit = (f, d) => { try { return f(); } catch (e) { return d; } };
  let RON = null, RONT = 0;                                       // the radio: what the window saw last, else 📻 of the header (its own check every 15 s)
  const radioOn = () => { if (RON !== null && Date.now() - RONT < 20000) return RON; const a = document.getElementById("mwk-radio"); return !!(a && !a.hidden); };
  // -> {n, ic, svg, on, na, cls, run, info, ask}
  function def(k) {
    const I = INFO[k]; if (I) return {n: T(I.n), ic: I.ic, info: I};
    if (k === "radio") return {n: T("Radio"), ic: "📻", on: radioOn(), run: radioWin};
    if (k === "siren") { const p = !!(ST().audio && ST().audio.playing); return {n: T("Alarm siren"), ic: "🚨", hot: p, run: siren, ask: p ? null : [T("Sound the siren now?"), T("Yes, siren")]}; }
    if (k === "talk") return {n: T("Talk"), ic: "🎙", na: !(ST().audio && ST().audio.spk), run: talkWin};
    const q = qs(k), x = fav(k);
    if (q) { const c = CF(), s = ST(), ok = tryit(() => q.ok ? !!q.ok(c, s) : true, true), n = q.raw ? q.lb : T(q.lb);
      return {n: n, ic: q.icf ? tryit(() => q.icf(c, s), q.ic) : q.ic, on: tryit(() => !!q.on(c, s), false), cls: q.cls || "", na: !ok, why: () => qsWhy(q), run: () => x && x.run(),
        ask: /^qs:rel\d+$/.test(k) ? [T("Switch «{name}»?", {name: n}), T("Yes, switch")] : null}; }
    if (x) return {n: k.startsWith("pr:") ? T("Protection") + ": " + x.l : x.l, ic: x.i, svg: x.svg, on: x.on ? tryit(() => !!x.on(), false) : false, h: x.h, na: x.ok ? !x.ok() : false,
      run: x.run ? (k === "pr:off" ? async () => { const pin = (ST().protect || {}).pin; const r = await x.run(); if (!pin && r !== false) setTimeout(() => { if (typeof refresh === "function") refresh(); }, 100); } : x.run) : null,
      ask: k === "pr:off" ? [T("Really switch the protection off?"), T("Yes, switch off")] : null};
    return {n: k.replace(/^\w+:/, ""), ic: "•", na: true, why: () => say("⚪ " + T("not connected"))};
  }
  function go(k, el) {
    const d = def(k);
    if (d.info) return infoWin(k, el);
    if (d.na && k !== "talk") return d.why ? d.why() : say("⚪ " + d.n + ": " + T("not connected"));
    if (d.ask) return askWin(d, el);
    if (d.h && !d.run) { location.href = d.h; return; }            // a favourite that opens a page: leaves the full screen
    return d.run && d.run(el);
  }
  async function siren() {
    const p = !!(ST().audio && ST().audio.playing), r = await post("/api/audio", {action: p ? "stop" : "siren", lang: LANG});
    say(r && r.ok ? (p ? "🔇 " + T("Siren stopped") : "🚨 " + T("Siren sounds")) : "⚠ " + ((r && r.error) || "error")); if (typeof refresh === "function") refresh();
  }
  // ---- the small windows: the shared shell (639zzzzx) in the middle, the full screen stays ----
  let W = null;
  function win(ic, title, ret, fill, ms) {
    if (W) W.close();
    const P = window.MWFX && MWFX.panel ? MWFX.panel({ic: ic, title: title, ret: ret, back: () => { if (W && W.P === P) { clearInterval(W.iv); W = null; } }}) : null;
    if (!P) return null;
    const w = P.body.parentNode; w.dataset.fxForce = "mid"; w.classList.remove("fx-full", "fx-bottom", "fx-side"); w.classList.add("fx-mid", "ss-win");
    ["click", "dblclick"].forEach(n => w.addEventListener(n, e => e.stopPropagation()));
    const me = W = {P: P, body: P.body, iv: 0, close: () => { clearInterval(me.iv); if (W === me) W = null; P.close(); }};
    if (fill) { fill(P.body); if (ms) me.iv = setInterval(() => { if (W === me && !document.hidden) fill(P.body); }, ms); }
    return me;
  }
  function infoWin(k, el) {
    const I = INFO[k]; let sig = ""; if (k === "temp") wx(true);
    win(I.ic, T(I.n), el, b => { const R = I.rows().filter(Boolean), s = JSON.stringify(R); if (s === sig) return; sig = s; b.textContent = "";
      R.forEach(([a, v]) => { if (a === null) return b.appendChild(E("div", "ss-n", v)); const r = E("div", "ss-r"); r.append(E("span", "", a), E("b", "", v)); b.appendChild(r); }); }, 1000);
  }
  function askWin(d, el) {
    const w = win(d.ic, d.n, el); if (!w) return;
    const y = E("button", "red", d.ask[1]), n = E("button", "sec", T("Cancel")), r = E("div", "ss-b2"); y.type = n.type = "button"; y.id = "ss-ja"; n.id = "ss-nein"; r.append(n, y);
    n.onclick = () => w.close(); y.onclick = () => { w.close(); setTimeout(() => d.run(el), 260); };                        // (after the window is gone: the PIN is asked next)
    w.body.append(E("div", "ss-q", d.ask[0]), r);
  }
  function talkWin(el) {
    const w = win("🎙", T("Talk"), el); if (!w) return;
    if (!(ST().audio && ST().audio.spk)) { w.body.appendChild(E("div", "ss-n", T("no loudspeaker selected"))); return; }
    const b = E("button", "sec ss-talk"); b.type = "button"; b.append(E("span", "", "🎙"), E("small", "", "")); talkTile(b); w.body.append(b, E("div", "ss-n", T("Talk through the loudspeaker: tap once to unlock, then hold the button while you talk")));
    const p = () => { const a = Date.now() < QTALK.until; b.classList.toggle("armed", a && !TK.on); b.classList.toggle("talking", TK.on); b.lastChild.textContent = T(TK.on ? "Talking …" : a ? "Hold now" : "Talk"); };
    p(); w.iv = setInterval(p, 150);
  }
  function radioWin(el) {
    let S = null, busy = false, volT = 0, err = "";
    const w = win("📻", T("Radio"), el); if (!w) return;
    const say1 = E("div", "ss-n"), pw = E("button", "ss-big"), dv = E("button", "sec ss-big"), lb = E("div", "ss-g", T("Loudness")), vol = E("input"), sh = E("div", "ss-g", T("Station list")), li = E("div");
    pw.type = dv.type = "button"; pw.id = "ss-ra-on"; vol.id = "ss-ra-vol"; li.id = "ss-ra-list"; vol.type = "range"; vol.min = 0; vol.max = 100; vol.step = 1; vol.setAttribute("aria-label", T("Loudness"));
    w.body.append(say1, pw, dv, lb, vol, sh, li);
    const own = () => tryit(() => { const P = mwRadioHost().mwRadioP; return P && P.S && P.S.on ? P : null; }, null);
    const paint = () => { const P = own(); dv.hidden = !P; if (P) dv.textContent = "📱 " + T("Stop on this device");
      if (!S) { pw.disabled = vol.disabled = true; pw.textContent = "…"; say1.textContent = err; return; }
      const may = S.may && S.may.play; RON = !!S.on || !!P; RONT = Date.now();
      pw.disabled = vol.disabled = !may; pw.textContent = S.on ? "⏻ " + T("Radio off") : "⏻ " + T("Radio on"); pw.classList.toggle("on", !S.on); pw.classList.toggle("sec", !!S.on);
      say1.textContent = err || (P ? "📱 " + T("This device plays") + " · " : "") + (S.on ? "🔊 " + [S.name, S.title, S.held, S.msg].filter(Boolean).join(" · ") : S.msg || T("Radio is off"));
      if (Date.now() - volT > 1500 && document.activeElement !== vol) vol.value = S.vol;
      const sg = JSON.stringify([S.stations, S.on, S.sid, S.last, may]); if (li.dataset.s === sg) return; li.dataset.s = sg; li.textContent = "";
      (S.stations || []).forEach(x => { const b = E("button", "ss-l"), cur = S.on && S.sid === x.id; b.type = "button"; b.disabled = !may; b.dataset.id = x.id; b.setAttribute("aria-pressed", cur ? "true" : "false");
        b.append(E("i", "", cur ? "🔊" : "📻"), E("span", "", x.name + (x.sub ? " · " + x.sub : "")), E("em", "", cur ? "✓" : "▶")); b.onclick = () => act({action: "play", id: x.id}); li.appendChild(b); }); };
    const get = async () => { if (busy) return; try { const j = await (await fetch("/api/radio?lang=" + LANG, {cache: "no-store"})).json(); if (busy) return; if (j && j.state) S = j.state; else err = "⚠ " + ((j && j.error) || "error"); } catch (e) { err = "⚠ " + T("No connection to MoveEye."); } if (W === w) paint(); };
    async function act(d) { busy = true; const r = await post("/api/radio", Object.assign({lang: LANG}, d)); busy = false; err = r && r.ok ? "" : "⚠ " + ((r && r.error) || "error"); if (r && r.state) S = r.state; if (W === w) paint(); tick(); }
    pw.onclick = () => act({action: S && S.on ? "stop" : "play"}); dv.onclick = () => { const P = own(); if (P) P.stop(); paint(); };
    vol.oninput = () => { volT = Date.now(); }; vol.onchange = () => { volT = Date.now(); act({action: "volume", v: +vol.value}); };
    paint(); get(); w.iv = setInterval(() => { if (!document.hidden) get(); }, 3000);
  }
  function pickWin(el) {
    const w = win("＋", T("Add a button"), el); if (!w) return;
    const view = B.classList.contains("role-view"), b = w.body;
    const grp = (title, keys, note) => { b.appendChild(E("div", "ss-g", title)); if (!keys.length && note) b.appendChild(E("div", "ss-n", note));
      keys.forEach(k => { const d = def(k), r = E("button", "ss-l"), i = E("i", "", d.svg ? "" : d.ic); if (d.svg) i.innerHTML = d.svg;           // (a symbol of this page, not stored text)
        r.type = "button"; r.dataset.k = k; const m = E("em", ""), p = () => { const h = has(k); r.setAttribute("aria-pressed", h ? "true" : "false"); m.textContent = h ? "✓" : "＋"; };
        r.append(i, E("span", "", d.n), m); r.onclick = () => { if (has(k)) del(k); else add(k); p(); }; p(); b.appendChild(r); }); };
    b.appendChild(E("div", "ss-n", T("Tap adds or removes. Hold a button on the edge to move it or take it away.")));
    if (rest.length) b.appendChild(E("div", "ss-n", "⚠ " + T("{n} have no place in this position of the screen", {n: rest.length})));
    grp(T("Indicators"), Object.keys(INFO));
    const c = CF(), s = ST(), Q = view || typeof qsList !== "function" ? [] : qsList(J()).filter(q => has("qs:" + q.id) || qsSteady(q.id, tryit(() => q.has ? !!q.has(c, s) : QS_GONE.includes(q.id) && q.ok ? !!q.ok(c, s) : true, true)));
    const sw = ["radio"].concat(Q.map(q => q.talk ? "talk" : "qs:" + q.id), view ? [] : ["siren"]); grp(T("Switches"), sw);
    const pr = view || !window.mwFav || !mwFav.catalog ? [] : ["pr:off", "pr:watch", "pr:full", "pr:night"]; if (pr.length) grp(T("Protection"), pr);
    grp("★ " + T("Favourites"), (window.mwFav ? mwFav.list().map(x => x.k) : []).filter(k => OK.test(k) && !sw.includes(k) && !pr.includes(k)), T("Your own favourites show up here (★)."));
  }
  // ---- places ----
  const box = E("div"), inp = E("div"), okb = E("button", "", ""), TILE = {}; box.id = "ss"; inp.id = "ss-in"; okb.id = "ss-ok"; okb.type = "button"; box.appendChild(okb); vw.append(inp, box);
  const HIND = "#vo-exit,#vo-side,#vo-mv,#vo-lupe,#vo-ctl .stick,#vo-mctl .stick,#vo-mgrip,#lv-comp,.vtag,#v3-tag,#kw-row,#v3-mini,.mwsimbar,#cgd-btn";
  const GAP = 8, SZ = 46; let edit = false, drag = null, G = null, rest = [], sig = "", shown = {a: [], b: []};
  function turn() { const o = window.orientation; if (num(o)) return o; const a = tryit(() => screen.orientation.angle, null); return a === 270 ? -90 : a; }
  function geo() {
    const R = vw.getBoundingClientRect(), v = document.getElementById("video"), Wd = R.width, H = R.height; if (!Wd || !H) return null;
    const cs = getComputedStyle(inp), I = {t: parseFloat(cs.paddingTop) || 0, r: parseFloat(cs.paddingRight) || 0, b: parseFloat(cs.paddingBottom) || 0, l: parseFloat(cs.paddingLeft) || 0};
    const q = v && v.naturalWidth ? v.naturalWidth / v.naturalHeight : 16 / 9, cw = Math.min(Wd, H * q), ch = Math.min(H, Wd / q), sx = (Wd - cw) / 2, sy = (H - ch) / 2;
    const mode = sx >= 48 ? "side" : sy >= 52 ? "row" : "over", hs = [];
    vw.style.setProperty("--ss-kx", (mode === "side" ? Math.round(sx) : 0) + "px"); vw.style.setProperty("--ss-ky", (mode === "row" && sy < 150 ? -Math.round(sy) : 0) + "px");
    const put = r => { if (r.width > 1 && r.height > 1) hs.push([r.left - R.left - 2, r.top - R.top - 2, r.right - R.left + 2, r.bottom - R.top + 2]); };
    document.querySelectorAll(HIND).forEach(e => { if (e.getClientRects().length && getComputedStyle(e).visibility !== "hidden") put(e.getBoundingClientRect()); });
    const c0 = [document.getElementById("vo-center"), document.getElementById("vo-listen")].filter(e => e && e.getClientRects().length)[0];
    if (c0) { const r = c0.getBoundingClientRect(), up = c0.id === "vo-center" ? 62 : 0; put({left: r.left, right: r.right, top: r.top - up, bottom: r.bottom, width: r.width, height: r.height + up}); }   // 🎧 comes and goes with the microphone: its place stays free
    const ang = turn(), notch = I.l >= 20 || I.r >= 20, nl = I.l >= 20 && !(I.r >= 20 && ang === -90), nr = I.r >= 20 && !(I.l >= 20 && ang === 90);
    // the free pieces between p0 and p1 along the strip -> the middles of the places
    const cut = (p0, p1, len, gap, blocks, tail) => { let P = [[p0, p1, 0]]; blocks.forEach(([a, b, n]) => { P = P.flatMap(([x, y, z]) => b <= x || a >= y ? [[x, y, z]] : [[x, a, z], [b, y, n ? 1 : z]].filter(q => q[1] > q[0])); });
      const o = []; P.sort((a, b) => a[0] - b[0]).forEach(([x, y, z]) => { const n = Math.floor((y - x + gap) / (len + gap)); for (let i = 0; i < n; i++) o.push((z ? y - n * (len + gap) + gap : x) + len / 2 + i * (len + gap)); }); return o; };
    const out = {mode, I, W: Wd, H, cw, ch, sx, sy, nl, nr};
    if (mode === "row") {
      const w = out.w = 61, x0 = Math.max(10, I.l + 4), x1 = Wd - Math.max(10, I.r + 4);
      const line = y => cut(x0, x1, w, GAP, hs.filter(h => h[1] < y + SZ / 2 && h[3] > y - SZ / 2).map(h => [h[0], h[2]])).map(x => [x, y]);
      const bar = Math.max(0, ...hs.filter(h => h[2] - h[0] > Wd * .6 && h[1] < 40 && h[3] < sy).map(h => h[3]));                  // the simulation stripe: the line stands below it
      out.a = line(Math.max(I.t + 2, Math.min(sy - SZ, Math.max(bar, sy - 6 - SZ))) + SZ / 2); out.b = line(Math.min(H - I.b - 2, H - sy + 6 + SZ) - SZ / 2);
    } else {
      const w = out.w = mode === "side" ? Math.min(64, Math.floor(sx) - 14) : 61, m = notch ? 45 : 12, w2 = Math.max(w, SZ);
      const col = (left, cutout, ins) => { const room = sx - (cutout ? ins : 0), beside = room >= w2 + 6;                    // beside the cut-out when the strip is wide enough
        const d = mode === "over" ? Math.max(8, ins + 4) + w2 / 2 : cutout && beside ? ins + room / 2 : sx / 2, x = left ? d : Wd - d;
        const bl = hs.filter(h => h[0] < x + w2 / 2 && h[2] > x - w2 / 2).map(h => [h[1], h[3]]);
        if (cutout && mode === "side" && !beside) bl.push([H / 2 - 81, H / 2 + 81, 1]);
        return cut(mode === "over" ? Math.max(m, sy + ch * .075 + 4) : m, H - m, SZ, GAP, bl).map(y => [x, y]); };       // (over the picture: below the line of text MoveEye writes into it)
      out.a = col(true, nl, I.l); out.b = col(false, nr, I.r);
    }
    return out;
  }
  function assign() {                                             // own side first, what does not fit goes to the free side, ＋ takes the last free place
    const a = L.a.slice(0, G.a.length), b = L.b.slice(0, G.b.length), more = L.a.slice(a.length).concat(L.b.slice(b.length)); rest = [];
    more.forEach(k => { if (b.length < G.b.length) b.push(k); else if (a.length < G.a.length) a.push(k); else rest.push(k); });
    shown = {a: a, b: b};
  }
  function tile(k) {
    if (TILE[k]) return TILE[k];
    const s = E("div", "ss-s" + (INFO[k] ? " wide" : "") + (k === "+" ? " ss-add" : "")), t_ = E("button", "ss-t" + (INFO[k] ? "" : " act")); t_.type = "button"; t_.dataset.k = k; s.appendChild(t_);
    if (k !== "+") { const x = E("button", "ss-x"); let mine = false; x.type = "button"; x.onpointerdown = e => { e.stopPropagation(); mine = true; };       // (only a tap that began on ✕: letting go after a long press never takes away)
      x.onclick = e => { e.stopPropagation(); if (!mine && e.detail) return; mine = false; if (!drag) del(k); }; s.appendChild(x); }
    let p = null, skip = false;
    t_.addEventListener("pointerdown", e => { if (e.button) return; skip = false; clearTimeout(p && p.t); p = {x: e.clientX, y: e.clientY, id: e.pointerId, arm: edit, t: 0};
      if (!edit) p.t = setTimeout(() => { if (!p) return; skip = true; p.arm = true; setEdit(true); try { navigator.vibrate && navigator.vibrate(25); } catch (x) {} }, 500);
      try { t_.setPointerCapture(e.pointerId); } catch (x) {} });
    t_.addEventListener("pointermove", e => { if (!p || e.pointerId !== p.id) return; const d = Math.hypot(e.clientX - p.x, e.clientY - p.y);
      if (!p.arm) { if (d > 12) { clearTimeout(p.t); skip = true; p = null; } return; }
      if (!drag && d > 6 && k !== "+") { drag = {k: k, dx: e.clientX - parseFloat(s.dataset.x), dy: e.clientY - parseFloat(s.dataset.y)}; s.classList.add("drag"); skip = true; }
      if (drag && drag.k === k) move(e.clientX - drag.dx, e.clientY - drag.dy, s); });
    const end = () => { if (!p) return; clearTimeout(p.t); p = null; if (drag && drag.k === k) { drag = null; s.classList.remove("drag"); save(); layout(true); } };
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(n => t_.addEventListener(n, end));
    t_.addEventListener("contextmenu", e => { e.preventDefault(); if (p) { clearTimeout(p.t); p.arm = true; } skip = true; if (!edit) setEdit(true); });      // PC: right click = arrange (Android sends this at a long press: dragging goes on)
    t_.addEventListener("click", e => { e.stopPropagation(); if (skip && e.detail) { skip = false; return; } wake(); if (k === "+") return pickWin(t_); if (!edit) go(k, t_); });
    t_.addEventListener("dblclick", e => e.stopPropagation());
    box.appendChild(s); return TILE[k] = s;
  }
  function pos(s, x, y) { s.style.left = x + "px"; s.style.top = y + "px"; s.dataset.x = x; s.dataset.y = y; s.classList.toggle("li", !!G && x < G.W / 2); }
  function move(x, y, s) {                                        // the held button follows the finger, the others make room
    pos(s, x, y); let best = null, bd = 1e9;
    ["a", "b"].forEach(c => G[c].forEach((q, i) => { const d = Math.hypot(q[0] - x, q[1] - y); if (d < bd) { bd = d; best = [c, i]; } })); if (!best || bd > 90) return;
    const k = drag.k, [c, i] = best; if (shown[c][i] === k) return;
    const A = {a: shown.a.filter(z => z !== k), b: shown.b.filter(z => z !== k)}; if (A[c].length >= G[c].length) return;      // that side is full
    A[c].splice(Math.min(i, A[c].length), 0, k); L = {a: A.a, b: A.b.concat(rest)}; layout(true);
  }
  function add(k) {
    if (has(k)) return; G = geo() || G; if (G) { assign(); if (shown.a.length + shown.b.length >= G.a.length + G.b.length) return say("⚠ " + T("No free place left – take a button away first")); }
    (INFO[k] && G && shown.a.length < G.a.length ? L.a : L.b).push(k); if (k === "temp") wx(true); save(); layout(true);          // displays left, buttons right - as at the start
  }
  function del(k) { L.a = L.a.filter(x => x !== k); L.b = L.b.filter(x => x !== k); save(); layout(true); }
  function setEdit(v) { edit = v; box.classList.toggle("edit", v); layout(true); wake(); }
  // ---- painting ----
  function face(k) {
    const t_ = TILE[k].firstChild, d = k === "+" ? {n: T("Add a button"), ic: "＋"} : def(k);
    const F = d.info ? d.info.face() : null, s = JSON.stringify([F, d.ic, d.svg, d.n, d.on, d.na, d.hot, d.cls]); if (t_.dataset.s === s) return; t_.dataset.s = s;
    t_.textContent = "";
    if (F) F.forEach(([c, v]) => { const x = E("span", c, c.startsWith("bat") ? null : v); if (c.startsWith("bat")) { const i = E("i"); i.style.width = Math.max(2, 20 * v / 100) + "px"; x.appendChild(i); } t_.appendChild(x); });
    else { const x = E("span", "", d.svg ? null : d.ic); if (d.svg) x.innerHTML = d.svg; t_.appendChild(x);
      t_.className = "ss-t act" + (d.cls ? " " + d.cls : "") + (d.on ? " on" : "") + (d.na ? " na" : "") + (d.hot ? " hot" : "");
      if (k !== "+" && d.on != null) t_.setAttribute("aria-pressed", d.on ? "true" : "false"); }
    const lab = d.n + (F ? ": " + F.filter(x => !/^(bat|i)\b/.test(x[0])).map(x => x[1]).join(" ") : ""); t_.setAttribute("aria-label", lab); t_.title = d.n;
    const x = TILE[k].querySelector(".ss-x"); if (x) { x.title = T("Remove {name}", {name: d.n}); x.setAttribute("aria-label", x.title); }
  }
  function layout(force) {
    if (!on()) return; const g = geo(); if (!g) return;
    const s = JSON.stringify([g.mode, g.w, g.a, g.b, L, edit]); if (!force && s === sig) return; sig = s; G = g; assign();
    box.classList.toggle("over", G.mode === "over"); box.dataset.mode = G.mode; box.classList.toggle("empty", !all().length); box.style.setProperty("--ss-w", G.w + "px");
    const use = new Set(), at = (k, q) => { use.add(k); const e = tile(k); e.hidden = false; if (!(drag && drag.k === k)) pos(e, q[0], q[1]); face(k); };
    shown.a.forEach((k, i) => at(k, G.a[i])); shown.b.forEach((k, i) => at(k, G.b[i]));
    const fb = G.b.slice(shown.b.length), fa = G.a.slice(shown.a.length), plus = fb.length ? (G.mode === "row" ? fb.shift() : fb.pop()) : fa.length ? (G.mode === "row" ? fa.shift() : fa.pop()) : null;
    if (plus) at("+", plus);
    Object.keys(TILE).forEach(k => { if (!use.has(k)) { if (k === "+") TILE[k].hidden = true; else if (!(drag && drag.k === k)) { TILE[k].remove(); delete TILE[k]; } } });
    box.querySelectorAll(".ss-f").forEach(e => e.remove());
    if (edit) fa.concat(fb).forEach(q => { const f = E("div", "ss-f"); f.style.left = q[0] + "px"; f.style.top = q[1] + "px"; box.prepend(f); });
    okb.textContent = "✓ " + T("Done arranging"); okb.style.left = G.W / 2 + "px"; okb.style.top = (G.mode === "row" ? G.sy : Math.max(0, G.sy)) + 10 + "px";
  }
  function tick() { if (!on() || document.hidden) return; if (has("temp")) wx(); if (!drag) layout(false); Object.keys(TILE).forEach(k => { if (!TILE[k].hidden) face(k); }); }
  // pale after 3 s like the stick; a touch anywhere on the picture wakes them
  let idT = 0; function wake() { box.classList.remove("idle"); clearTimeout(idT); idT = setTimeout(() => box.classList.add("idle"), 3000); }
  vw.addEventListener("pointerdown", () => { if (on()) wake(); }, true);
  vw.addEventListener("pointermove", e => { if (on() && e.pointerType === "mouse") wake(); });
  okb.onclick = e => { e.stopPropagation(); setEdit(false); }; okb.addEventListener("dblclick", e => e.stopPropagation());
  vw.addEventListener("click", e => { if (edit && !box.contains(e.target)) setEdit(false); });                                    // a tap on the picture ends arranging
  addEventListener("keydown", e => { if (e.key !== "Escape" || !on()) return; const pin = document.getElementById("fv-pin");     // Esc: first the window / arranging, the full screen stays
    if (pin) pin.remove(); else if (W) W.close(); else if (edit) setEdit(false); else return; e.preventDefault(); e.stopImmediatePropagation(); }, true);
  // the page up to the edge of the screen, only in the full screen (iPhone: else it ends at the cut-out)
  const mv = document.querySelector('meta[name="viewport"]'), mv0 = mv ? mv.getAttribute("content") || "" : "";
  let was = false;
  function mode() {
    const v = on(); if (v === was) return; was = v; B.classList.toggle("ss-cover", v && !!mv);
    if (mv && !/viewport-fit/.test(mv0)) mv.setAttribute("content", v ? mv0 + ",viewport-fit=cover" : mv0);
    if (v) { sig = ""; load(); wake(); tick(); [60, 300, 800].forEach(ms => setTimeout(tick, ms)); }
    else { edit = false; drag = null; box.classList.remove("edit"); if (W) W.close(); }
  }
  new MutationObserver(mode).observe(B, {attributes: true, attributeFilter: ["class"]});
  addEventListener("resize", () => layout(false)); addEventListener("orientationchange", () => [50, 300, 900].forEach(ms => setTimeout(() => layout(false), ms)));
  addEventListener("storage", e => { if (e.key === KEY || e.key === null) { load(); layout(true); } });
  setInterval(tick, 1000); mode();
  window.mwStreifen = {state: () => ({L: L, shown: shown, rest: rest, edit: edit, geo: G, win: !!W}), geo: geo, add: add, del: del, edit: setEdit, tick: tick, turn: turn};
})();
</script>"""

_HELP_SS = {
    "de": '<li id="ss-help"><b>Tasten neben dem Bild (Vollbild):</b> In den schwarzen Streifen links und rechts (hoch und auf dem iPad oben und unten) stehen Uhrzeit, Akku und 📻 Radio, dazu ＋. Ohne Streifen liegen sie durchsichtig am Bildrand. <b>＋</b> = Anzeigen, Schnellschalter, Schutz, Sirene und deine ★ Favoriten hinzufügen. <b>Lange drücken</b> = ordnen: ziehen verschiebt, ✕ nimmt weg, «Fertig» oder ein Tipp ins Bild beendet. Eine Anzeige antippen = kleines Fenster mit Einzelheiten. Schutz ausschalten, Sirene und Relais fragen zuerst nach. Ist alles weggenommen, bleibt der Rand schwarz; ein Tipp ins Bild zeigt ＋ für 4 Sekunden. Gilt nur auf diesem Gerät.</li>',
    "en": '<li id="ss-help"><b>Buttons beside the picture (full screen):</b> the black strips left and right (upright and on the iPad: top and bottom) hold the time, the battery and 📻 radio, plus ＋. Without strips they lie see-through on the edge of the picture. <b>＋</b> = add displays, quick switches, protection, the siren and your ★ favourites. <b>Hold</b> = arrange: drag to move, ✕ takes away, «Done» or a tap on the picture ends it. Tap a display = small window with details. Switching the protection off, the siren and relays ask first. With everything taken away the edge stays black; a tap on the picture shows ＋ for 4 seconds. Only on this device.</li>',
    "fr": '<li id="ss-help"><b>Touches à côté de l’image (plein écran) :</b> les bandes noires à gauche et à droite (en portrait et sur iPad : en haut et en bas) portent l’heure, la batterie et 📻 la radio, plus ＋. Sans bandes, elles sont transparentes au bord de l’image. <b>＋</b> = ajouter des affichages, interrupteurs rapides, protection, sirène et tes ★ favoris. <b>Appui long</b> = ranger : glisser déplace, ✕ enlève, « Terminé » ou un toucher sur l’image termine. Toucher un affichage = petite fenêtre avec les détails. Désactiver la protection, la sirène et les relais demandent d’abord confirmation. Si tout est enlevé, le bord reste noir ; toucher l’image montre ＋ pendant 4 secondes. Seulement sur cet appareil.</li>',
    "it": '<li id="ss-help"><b>Tasti accanto all’immagine (schermo intero):</b> le strisce nere a sinistra e a destra (in verticale e su iPad: sopra e sotto) contengono l’ora, la batteria e 📻 la radio, più ＋. Senza strisce stanno trasparenti sul bordo dell’immagine. <b>＋</b> = aggiungere indicatori, interruttori rapidi, protezione, sirena e i tuoi ★ preferiti. <b>Tenere premuto</b> = ordinare: trascinare sposta, ✕ toglie, «Fatto» o un tocco sull’immagine termina. Toccare un indicatore = piccola finestra con i dettagli. Disattivare la protezione, la sirena e i relè chiedono prima conferma. Se tutto è tolto il bordo resta nero; un tocco sull’immagine mostra ＋ per 4 secondi. Solo su questo dispositivo.</li>',
    "rm": '<li id="ss-help"><b>Tastas sper il maletg (entir visur):</b> en las strivlas nairas a sanestra ed a dretga (en autezza e sin l’iPad: sura e sut) stattan l’ura, l’accu e 📻 il radio, plinavant ＋. Senza strivlas èn ellas transparentas a l’ur dal maletg. <b>＋</b> = agiuntar indicaziuns, interrupturs svelts, protecziun, sirena e tes ★ favurits. <b>Smatgar ditg</b> = ordinar: trair spusta, ✕ prenda davent, «Finì» u in tip sin il maletg finescha. Tutgar in’indicaziun = pitschna fanestra cun detagls. Deactivar la protecziun, la sirena ed ils relais dumondan l’emprim. Sche tut è prendì davent resta l’ur nair; in tip sin il maletg mussa ＋ per 4 secundas. Mo sin quest apparat.</li>',
}


def _help_ss(doc, lang):
    i = doc.find('id="lvk-help"')                          # right after «Sauberes Live-Bild» (639zzj)
    j = doc.find("</li>", i) if i >= 0 else -1
    return doc if j < 0 or 'id="ss-help"' in doc else doc[:j + 5] + _HELP_SS[lang] + doc[j + 5:]


_ss_en = HELP_PAGE.find('<div lang="en">')
if _ss_en > 0:
    HELP_PAGE = _help_ss(HELP_PAGE[:_ss_en], "de") + _help_ss(HELP_PAGE[_ss_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ss(HELP_X[_L], _L)


def _pf_ss(out, active, page):                             # PAGE_FILTERS: only the page with the live picture
    if active != "live" or 'id="vo-exit"' not in out or 'id="ss-css"' in out:
        return out
    i = out.rfind("</body>")
    de = json.dumps({k: v[0] for k, v in _HX_SS.items()}, ensure_ascii=False).replace("</", "<\\/")
    return out if i < 0 else out[:i] + SS_CSS + SS_JS.replace("/*SSDE*/{}", de, 1) + out[i:]


PAGE_FILTERS.append(_pf_ss)


def ss_selftest():
    h = main_tab_page("live")
    assert h.count('id="ss-css"') == 1 and h.count("window.mwStreifen = ") == 1 and "/*SSDE*/" not in h, "strips: not (once) in the live page"
    assert 'id="ss-css"' not in main_tab_page("settings"), "strips: only on Live"
    for need in ('DEF = {a: ["clock", "batt"], b: ["radio"]}', "viewport-fit=cover", "body.lvc-show", "qsSteady", "mwFav.find", '"/api/radio"', "MWFX.panel", "#lv-comp"):
        assert need in SS_JS + SS_CSS or need.replace("body.lvc-show", "body:not(.lvc-show)") in SS_CSS, "strips: missing " + need
    assert "catalog, find" in FAV_JS, "strips: 639zzzi hands out its catalogue"
    assert "mw-vo-leisten" in WEB_UI_LOCAL, "strips: per device"
    for k, v in _HX_SS.items():
        assert len(v) == 4 and all(v) and "ß" not in v[0], k
        assert DE[k] == v[0] and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "strips: another part has this key with another text: " + k
    assert HELP_PAGE.count('id="ss-help"') == 2 and all('id="ss-help"' in HELP_X[L] for L in ("fr", "it", "rm") if HELP_X.get(L)), "strips: manual"
    assert role_allows("view", "/api/voll/wetter", "GET", {})
    keep = CFG.get("weather_on")
    try:
        CFG["weather_on"] = False
        assert simval_live() or ss_weather("de") is None
    finally:
        CFG["weather_on"] = keep
    return "clock, battery, radio, ＋ in the strips of the full screen; per device; five languages"


SELFTEST_EXTRA.append(("Full screen: own buttons beside the picture (639zzzzzzzzzzzzzzs)", ss_selftest))
'''
zd_exec(SS_PY and "\n" * 30 + SS_PY, "639zzzzzzzzzzzzzzs_seitenstreifen.py")   # same line numbers as this file
