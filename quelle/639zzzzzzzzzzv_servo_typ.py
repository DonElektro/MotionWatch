#@ MoveEye – Teil 639zzzzzzzzzzv: Servo-Typ pro Achse (Besitzer 13.12.2026) – Vorlagen «MG90S / SG90 180°» (Standard, wie bisher), «FeeTech FT90M 280°» (1000–2000 µs) und «eigener» (Drehbereich + Puls min / max); Einstellungen im Unterabschnitt «Servo-Typ ▸» von Kamera / Servos (Web und Fenster), Hilfe, Anleitung, Prüfung beim Laden. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: servo_spec() / servo_half() (290, die Umrechnung), Hardware._us() (080), _tcp_639zzzzzzzzzzv() (TEXT_CHOICE_HOOKS),
#@   _um_639zzzzzzzzzzv() (CFG_MIGRATIONS), servo_typ_clean(), _svt_tk_hide() (TK_HIDE_IF, 570), SVT_WEB_JS (Felder nur bei «eigener»),
#@   SVT_PY (Einstellungen, Texte, Anleitung – in der Zusatz-ZIP); 4.90.1: SETTING_MOVED["pan_servo_range"] (altes Feld nur als Hinweis, 540)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/servo_typ_test.py, servo_typ_selftest
#@ Entscheide: «Software: Drehwinkel 280° einstellbar» (Einstellung Servo-Typ / Winkelbereich), «MoveEye und Simulator»
#@   (Besitzer, Fragebogen 13.12.2026 14:46–14:48); Standard = wie bisher, bestehende Geräte unverändert; «Bei 270° und 360° wird
#@   «eigener» angezeigt, und die Felder dafür erscheinen nur, wenn «eigener» gewählt ist» (Besitzer 13.12.2026 23:06);
#@   altes Feld «Schwenk-Servo: Drehbereich» ausblenden, Hinweis «→ jetzt unter Servo-Typ»: «Ja» (Besitzer 14.12.2026 13:47)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 13.12.2026 14:46–14:48, wörtlich): «Software: Drehwinkel 280° einstellbar» (Einstellung
# Servo-Typ / Winkelbereich) · Wo: «MoveEye und Simulator». Echte Hardware: Drehen (Pan) FeeTech FT90M, 280° bei 1000–2000 µs;
# Neigen (Tilt) SG90.
#   * Die logischen Stellungen bleiben (0 … 100 % = −Hälfte … +Hälfte, 50 % = Mitte = 1500 µs bei allen Vorlagen); nur die Umrechnung
#     in µs und der Drehbereich hängen am Typ (servo_spec, Teil 290; Hardware._us, Teil 080 – PCA9685, pigpio und gpiozero).
#   * «std» = genau wie bisher: Drehbereich aus «Schwenk-Servo: Drehbereich» (pan_servo_range, auch 270 / 360°) bzw. servo_range,
#     Pulse servo_min_us … servo_max_us (500–2500 µs). Darum braucht ein altes Gerät keinen Umzug; der Eintrag in CFG_MIGRATIONS
#     prüft nur die Werte (unbekannter Typ -> «std», Puls-Bereich zu klein -> sicherer Bereich 1000–2000 µs, im Protokoll).
#   * Der grössere Bereich ist nur eine Möglichkeit: «Schwenk-Grenze» bleibt ab Werk 90°, bei 280° geht sie bis 140°.
#   * Nur der Administrator ändert den Typ (ein falscher Typ fährt den Servo an den Anschlag).
# ----------------------------------------------------------------------------
SERVO_TYPES = ("std", "ft90m", "custom")
SERVO_TYPE_NAMES = {"std": "MG90S / SG90 180° (standard, as before)", "ft90m": "FeeTech FT90M 280° (1000–2000 µs)",
                    "custom": "own (turning range and pulses below)"}
SERVO_TYP_KEYS = ("pan_servo_type", "tilt_servo_type", "pan_servo_deg", "pan_servo_min_us", "pan_servo_max_us",
                  "tilt_servo_deg", "tilt_servo_min_us", "tilt_servo_max_us")
USER_SETTINGS_DENY.update(SERVO_TYP_KEYS); APPKEY_DENY_KEYS.update(SERVO_TYP_KEYS); LOCK_DENY_KEYS.update(SERVO_TYP_KEYS)

def servo_typ_clean():
    """unknown type -> «std»; «std» with another turning range than 180° (270 / 360° set before under «Pan servo: turning
    range») -> «own» with that range and the pulses of before (Besitzer 13.12.2026 23:06: «Bei 270° und 360° wird «eigener»
    angezeigt»); «own» with a pulse range under 100 µs -> 1000–2000 µs. Returns the list of changes (for the log)."""
    did = []
    for ax in ("pan", "tilt"):
        k = ax + "_servo_type"
        if CFG.get(k) not in SERVO_TYPES:
            did.append(f"{k}: «{CFG.get(k)}» -> std"); CFG[k] = "std"
        if CFG[k] == "std":
            try:
                r = float(CFG.get("pan_servo_range") or CFG["servo_range"]) if ax == "pan" else float(CFG["servo_range"])
                r = r if math.isfinite(r) else 180.0
            except (TypeError, ValueError, KeyError):
                r = 180.0
            if abs(r - 180.0) > 0.5:
                CFG[k] = "custom"; CFG[ax + "_servo_deg"] = int(round(max(10.0, min(360.0, r))))
                CFG[ax + "_servo_min_us"] = int(_servo_num("servo_min_us", 500.0, 300.0, 2700.0))
                CFG[ax + "_servo_max_us"] = int(_servo_num("servo_max_us", 2500.0, 300.0, 2700.0))
                did.append(f"{k}: {r:g}° -> own ({CFG[ax + '_servo_deg']}°, {CFG[ax + '_servo_min_us']}-{CFG[ax + '_servo_max_us']} µs)")
        try:
            mn, mx = float(CFG.get(ax + "_servo_min_us")), float(CFG.get(ax + "_servo_max_us"))
            bad = not (math.isfinite(mn) and math.isfinite(mx)) or mx - mn < 100.0
        except (TypeError, ValueError):
            bad = True
        if bad:
            CFG[ax + "_servo_min_us"], CFG[ax + "_servo_max_us"] = int(SERVO_US_SAFE[0]), int(SERVO_US_SAFE[1])
            did.append(f"{ax} servo, own pulses -> 1000-2000 µs")
    return did


# CFG_MIGRATIONS (P8c): old files with 180° need nothing (no key = «std» = as before); 270 / 360° become «own» (same range and
# pulses - the servo moves exactly as before), then the values are checked
def _um_639zzzzzzzzzzv(cfg_in):                           # + 639zzzzzzzzzzv: servo type per axis
    try:
        did = servo_typ_clean()
        if did:
            log_event("servo", "Servo type checked: " + "; ".join(did))
    except Exception as e:
        log_event("sys", f"Settings migration (servo type): {e}"[:150])


CFG_MIGRATIONS.append(_um_639zzzzzzzzzzv)

# ---- settings, texts, help and manual: program text in the additional ZIP (zd_exec) - the main file stays small; without the
# ZIP the servo type still works (servo_spec 290 reads CFG, the check above runs), only its settings rows are missing.
SVT_PY = r'''
# ---- the settings: Kamera / Servos › «Servo-Typ ▸» (ui_gemeinsam.json «subs» servotype) ----------------------------------------------
_SVT = "Camera / Servos"
TEXTS.extend([(_SVT, "pan_servo_type", "Pan servo: type", "enum", "servo_type"),
              (_SVT, "tilt_servo_type", "Tilt servo: type", "enum", "servo_type")])
for _k in ("pan_servo_type", "tilt_servo_type"):
    TEXT_SPECS[_k] = ("enum", "servo_type")
SLIDERS.extend([(_SVT, "pan_servo_deg", "Pan servo, own: turning range (degrees)", 90, 360, 10),
                (_SVT, "pan_servo_min_us", "Pan servo, own: pulse at one end (µs)", 400, 1500, 10),
                (_SVT, "pan_servo_max_us", "Pan servo, own: pulse at the other end (µs)", 1500, 2700, 10),
                (_SVT, "tilt_servo_deg", "Tilt servo, own: turning range (degrees)", 90, 360, 10),
                (_SVT, "tilt_servo_min_us", "Tilt servo, own: pulse at one end (µs)", 400, 1500, 10),
                (_SVT, "tilt_servo_max_us", "Tilt servo, own: pulse at the other end (µs)", 1500, 2700, 10)])


# TEXT_CHOICE_HOOKS (P8d): None = nicht meine Einstellung
def _tcp_639zzzzzzzzzzv(key):                            # + 639zzzzzzzzzzv: the servo types
    if (TEXT_SPECS.get(key) or (None, None))[1] == "servo_type":
        return [(t, tr(SERVO_TYPE_NAMES[t])) for t in SERVO_TYPES]
    return None


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzzzzzzzv)


# Besitzer 13.12.2026 23:06: «die Felder dafür erscheinen nur, wenn «eigener» gewählt ist» - window (TK_HIDE_IF, 570) and web page
def _svt_tk_hide(key):                                    # TK_HIDE_IF: the own values only with the type «own»
    if key in SERVO_TYP_KEYS[2:]:
        return CFG.get(key.split("_", 1)[0] + "_servo_type") != "custom"
    return False


TK_HIDE_IF.append(_svt_tk_hide)
TK_REBUILD_KEYS.update(("pan_servo_type", "tilt_servo_type"))
# 4.90.1 (Besitzer 14.12.2026 13:47, «Ausblenden mit Hinweis»): the old field «Schwenk-Servo: Drehbereich» (pan_servo_range) under
# «Grenzen & Richtung» shows only its name + «→ jetzt unter Servo-Typ» (web page and window, SETTING_MOVED 540). Its value stays in the
# settings file; a 270 / 360° set there becomes «eigener» when loading (servo_typ_clean). Without the ZIP the old field stays (no servo type rows then).
SETTING_MOVED["pan_servo_range"] = "→ now under Servo type"

SVT_WEB_JS = r"""<script>
(function () {                                            // 639zzzzzzzzzzv: own servo values only while the type is «own»
  function paint() {
    ["pan", "tilt"].forEach(ax => {
      const sel = document.querySelector('select[data-key="' + ax + '_servo_type"]'); if (!sel) return;
      const own = sel.value === "custom";
      ["deg", "min_us", "max_us"].forEach(k => document.querySelectorAll('[data-key="' + ax + '_servo_' + k + '"]:not(select)').forEach(w => {
        if (w.tagName === "INPUT") return; const want = own ? "" : "none"; if (w.style.display !== want) w.style.display = want; }));
    });
  }
  document.addEventListener("change", e => { if (e.target && /^(pan|tilt)_servo_type$/.test((e.target.dataset || {}).key || "")) paint(); }, true);
  setInterval(paint, 600); paint();
})();
</script>"""
WEB_PAGE = WEB_PAGE.replace("</body>", SVT_WEB_JS + "</body>", 1)

_SVT_H_TYPE = ("Which servo turns this axis. «MG90S / SG90 180°» = as before (180°, pulses 500–2500 µs). «FeeTech FT90M 280°» = "
               "280° at 1000–2000 µs: the head can turn up to ±140° - raise «Pan limit» to use it (factory 90°). Other servos (e.g. 270° "
               "or 360°): «own» - only then the fields for turning range and the two pulses from the data sheet appear. The middle "
               "(1500 µs) stays the middle; patrol, taught points, zones and the simulator follow.")
_SVT_H_OWN = ("Only for the type «own»: the values from the data sheet of the servo (turning range, pulse at both ends). A range "
              "smaller than 100 µs is not accepted - then 1000–2000 µs is used.")
for _k in ("pan_servo_type", "tilt_servo_type"):
    SET_HELP[_k] = (_SVT_H_TYPE, "MG90S / SG90: standard. FT90M: FeeTech FT90M 280°.")
for _k in SERVO_TYP_KEYS[2:]:
    SET_HELP[_k] = (_SVT_H_OWN, "")
if "mz_fill_sub" in globals():                            # the sub-section «Servo-Typ ▸» (ui_gemeinsam.json «subs» servotype)
    try:
        mz_fill_sub()
    except Exception:
        pass


# ---- translations ----------------------------------------------------------------------------------------------------------------------
_HX_SVT = {
    "→ now under Servo type": ("→ jetzt unter Servo-Typ", "→ maintenant sous Type de servo", "→ ora in Tipo di servo", "→ ussa sut Tip da servo"),
    "Pan servo: type": ("Schwenk-Servo: Typ", "Servo panoramique : type", "Servo panoramica: tipo", "Servo da sviar: tip"),
    "Tilt servo: type": ("Neige-Servo: Typ", "Servo d’inclinaison : type", "Servo d’inclinazione: tipo", "Servo da pender: tip"),
    "MG90S / SG90 180° (standard, as before)": ("MG90S / SG90 180° (Standard, wie bisher)", "MG90S / SG90 180° (standard, comme avant)",
                                                "MG90S / SG90 180° (standard, come prima)", "MG90S / SG90 180° (standard, sco fin ussa)"),
    "FeeTech FT90M 280° (1000–2000 µs)": ("FeeTech FT90M 280° (1000–2000 µs)", "FeeTech FT90M 280° (1000–2000 µs)",
                                          "FeeTech FT90M 280° (1000–2000 µs)", "FeeTech FT90M 280° (1000–2000 µs)"),
    "own (turning range and pulses below)": ("eigener (Drehbereich und Pulse unten)", "personnalisé (plage et impulsions ci-dessous)",
                                             "personalizzato (campo e impulsi qui sotto)", "agen (champ da rotaziun e pulsaziuns sutvart)"),
    "Pan servo, own: turning range (degrees)": ("Schwenk-Servo, eigener: Drehbereich (Grad)", "Servo panoramique, personnalisé : plage de rotation (degrés)",
                                                "Servo panoramica, personalizzato: campo di rotazione (gradi)", "Servo da sviar, agen: champ da rotaziun (grads)"),
    "Pan servo, own: pulse at one end (µs)": ("Schwenk-Servo, eigener: Puls am einen Ende (µs)", "Servo panoramique, personnalisé : impulsion à une extrémité (µs)",
                                              "Servo panoramica, personalizzato: impulso a un’estremità (µs)", "Servo da sviar, agen: pulsaziun a la fin d’ina vart (µs)"),
    "Pan servo, own: pulse at the other end (µs)": ("Schwenk-Servo, eigener: Puls am anderen Ende (µs)", "Servo panoramique, personnalisé : impulsion à l’autre extrémité (µs)",
                                                    "Servo panoramica, personalizzato: impulso all’altra estremità (µs)", "Servo da sviar, agen: pulsaziun a la fin da l’autra vart (µs)"),
    "Tilt servo, own: turning range (degrees)": ("Neige-Servo, eigener: Drehbereich (Grad)", "Servo d’inclinaison, personnalisé : plage de rotation (degrés)",
                                                 "Servo d’inclinazione, personalizzato: campo di rotazione (gradi)", "Servo da pender, agen: champ da rotaziun (grads)"),
    "Tilt servo, own: pulse at one end (µs)": ("Neige-Servo, eigener: Puls am einen Ende (µs)", "Servo d’inclinaison, personnalisé : impulsion à une extrémité (µs)",
                                               "Servo d’inclinazione, personalizzato: impulso a un’estremità (µs)", "Servo da pender, agen: pulsaziun a la fin d’ina vart (µs)"),
    "Tilt servo, own: pulse at the other end (µs)": ("Neige-Servo, eigener: Puls am anderen Ende (µs)", "Servo d’inclinaison, personnalisé : impulsion à l’autre extrémité (µs)",
                                                     "Servo d’inclinazione, personalizzato: impulso all’altra estremità (µs)", "Servo da pender, agen: pulsaziun a la fin da l’autra vart (µs)"),
    _SVT_H_TYPE: (
        "Welcher Servo diese Achse dreht. «MG90S / SG90 180°» = wie bisher (180°, Pulse 500–2500 µs). «FeeTech FT90M 280°» = 280° bei "
        "1000–2000 µs: der Kopf kann bis ±140° drehen – dazu «Schwenk-Grenze» hochstellen (ab Werk 90°). Andere Servos (z. B. 270° oder "
        "360°): «eigener» – nur dann erscheinen die Felder für Drehbereich und die beiden Pulse aus dem Datenblatt. Die Mitte (1500 µs) "
        "bleibt die Mitte; Patrouille, gespeicherte Punkte, Zonen und Simulator gehen mit.",
        "Quel servo tourne cet axe. « MG90S / SG90 180° » = comme avant (180°, impulsions 500–2500 µs). « FeeTech FT90M 280° » = 280° à "
        "1000–2000 µs : la tête peut tourner jusqu’à ±140° – pour cela augmenter la « limite panoramique » (90° d’usine). Autres servos "
        "(p. ex. 270° ou 360°) : « personnalisé » – seulement alors apparaissent les champs pour la plage et les deux impulsions de la "
        "fiche technique. Le milieu (1500 µs) reste le milieu ; patrouille, points enregistrés, zones et simulateur suivent.",
        "Quale servo gira questo asse. «MG90S / SG90 180°» = come prima (180°, impulsi 500–2500 µs). «FeeTech FT90M 280°» = 280° a "
        "1000–2000 µs: la testa può girare fino a ±140° – per questo alzare il «limite di rotazione» (90° di fabbrica). Altri servo (p. es. "
        "270° o 360°): «personalizzato» – solo allora compaiono i campi per il campo di rotazione e i due impulsi dalla scheda tecnica. Il "
        "centro (1500 µs) resta il centro; pattuglia, punti salvati, zone e simulatore seguono.",
        "Tge servo che volva quest’axa. «MG90S / SG90 180°» = sco fin ussa (180°, pulsaziuns 500–2500 µs). «FeeTech FT90M 280°» = 280° tar "
        "1000–2000 µs: il chau po sa volver fin ±140° – per quai auzar il «cunfin da girar» (da fabrica 90°). Auters servos (p. ex. 270° u "
        "360°): «agen» – mo lura cumparan ils champs per il champ da rotaziun e las duas pulsaziuns dal fegl da datas. Il center (1500 µs) "
        "resta il center; patrulgia, puncts memorisads, zonas e simulatur van cun."),
    _SVT_H_OWN: (
        "Nur für den Typ «eigener»: die Werte aus dem Datenblatt des Servos (Drehbereich, Puls an beiden Enden). Ein Bereich unter 100 µs "
        "gilt nicht – dann gelten 1000–2000 µs.",
        "Seulement pour le type « personnalisé » : les valeurs de la fiche technique du servo (plage, impulsion aux deux extrémités). Une "
        "plage de moins de 100 µs n’est pas acceptée – alors 1000–2000 µs s’appliquent.",
        "Solo per il tipo «personalizzato»: i valori della scheda tecnica del servo (campo, impulso alle due estremità). Un intervallo "
        "inferiore a 100 µs non vale – allora valgono 1000–2000 µs.",
        "Mo per il tip «agen»: las valurs dal fegl da datas dal servo (champ da rotaziun, pulsaziun a omaduas fins). In interval sut "
        "100 µs na vala betg – lura valan 1000–2000 µs."),
    "MG90S / SG90: standard. FT90M: FeeTech FT90M 280°.": ("MG90S / SG90: Standard. FT90M: FeeTech FT90M 280°.",
                                                           "MG90S / SG90 : standard. FT90M : FeeTech FT90M 280°.",
                                                           "MG90S / SG90: standard. FT90M: FeeTech FT90M 280°.",
                                                           "MG90S / SG90: standard. FT90M: FeeTech FT90M 280°."),
}
hx_register(_HX_SVT)

# ---- the manual: one paragraph at the end of «Kamera / Servos» (section «camera», 5 languages) ----------------------------------------
HELP_SVT = {
    "de": '<p id="servotyp-help"><b>⚙️ Servo-Typ (ab 4.89.0):</b> Einstellungen → Kameras &amp; Kopf → Kopf (Servos) → «Servo-Typ», je für Schwenken '
          'und Neigen: «MG90S / SG90 180°» (Standard, wie bisher), «FeeTech FT90M 280°» (1000–2000 µs) oder «eigener» (z. B. 270° oder 360°: '
          'Drehbereich und Pulse aus dem Datenblatt – die Felder erscheinen nur bei «eigener»). Die Mitte bleibt die Mitte. Mit dem FT90M kann der Kopf bis ±140° schwenken – dazu «Schwenk-Grenze» '
          'hochstellen (ab Werk 90°, schont die Kabel). Nur der Administrator ändert den Typ.</p>',
    "en": '<p id="servotyp-help"><b>⚙️ Servo type (from 4.89.0):</b> Settings → Cameras &amp; head → Head (servos) → «Servo type», for pan and tilt '
          'each: «MG90S / SG90 180°» (standard, as before), «FeeTech FT90M 280°» (1000–2000 µs) or «own» (e.g. 270° or 360°: turning range and pulses from the '
          'data sheet – the fields only appear with «own»). The middle stays the middle. With the FT90M the head can pan up to ±140° – raise «Pan limit» for it (factory 90°, '
          'protects the cables). Only the administrator changes the type.</p>',
    "fr": '<p id="servotyp-help"><b>⚙️ Type de servo (dès 4.89.0) :</b> Réglages → Caméras et tête → Tête (servos) → « Type de servo », pour le '
          'panoramique et l’inclinaison : « MG90S / SG90 180° » (standard, comme avant), « FeeTech FT90M 280° » (1000–2000 µs) ou '
          '« personnalisé » (p. ex. 270° ou 360° : plage et impulsions de la fiche technique – les champs n’apparaissent qu’avec « personnalisé »). Le milieu reste le milieu. Avec le FT90M la tête peut tourner '
          'jusqu’à ±140° – augmenter pour cela la « limite panoramique » (90° d’usine, ménage les câbles). Seul l’administrateur change le '
          'type.</p>',
    "it": '<p id="servotyp-help"><b>⚙️ Tipo di servo (da 4.89.0):</b> Impostazioni → Telecamere e testa → Testa (servo) → «Tipo di servo», per '
          'rotazione e inclinazione: «MG90S / SG90 180°» (standard, come prima), «FeeTech FT90M 280°» (1000–2000 µs) o «personalizzato» '
          '(p. es. 270° o 360°: campo e impulsi dalla scheda tecnica – i campi compaiono solo con «personalizzato»). Il centro resta il centro. Con l’FT90M la testa può girare fino a ±140° – per questo '
          'alzare il «limite di rotazione» (90° di fabbrica, protegge i cavi). Solo l’amministratore cambia il tipo.</p>',
    "rm": '<p id="servotyp-help"><b>⚙️ Tip da servo (a partir da 4.89.0):</b> Parameters → Cameras e chau → Chau (servos) → «Tip da servo», per '
          'sviar e pender: «MG90S / SG90 180°» (standard, sco fin ussa), «FeeTech FT90M 280°» (1000–2000 µs) u «agen» (p. ex. 270° u 360°: champ da rotaziun '
          'e pulsaziuns dal fegl da datas – ils champs cumparan mo cun «agen»). Il center resta il center. Cun il FT90M po il chau sa volver fin ±140° – per quai auzar il '
          '«cunfin da girar» (da fabrica 90°, schanegia ils cabels). Mo l’administratur mida il tip.</p>',
}


def _help_svt(doc, lang):
    i = doc.find('<section id="camera"')
    if i < 0 or 'id="servotyp-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_SVT[lang] + doc[j:] if j >= 0 else doc


_hp_en_svt = HELP_PAGE.find('<div lang="en">')
if _hp_en_svt > 0:
    HELP_PAGE = _help_svt(HELP_PAGE[:_hp_en_svt], "de") + _help_svt(HELP_PAGE[_hp_en_svt:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_svt(HELP_X[_L], _L)
'''
zd_exec(SVT_PY and "\n" * 76 + SVT_PY, "639zzzzzzzzzzv_servo_typ.py")   # line 1 of SVT_PY = the line of «SVT_PY = r'''»


# ---- self-test ------------------------------------------------------------------------------------------------------------------------
def servo_typ_selftest():
    """180° as before, FT90M 280° (1000-2000 µs, ±140°, limits), own values, nonsense, gpiozero pulses, rights, texts"""
    keep = {k: CFG.get(k) for k in SERVO_TYP_KEYS + ("pan_servo_range", "servo_range", "servo_min_us", "servo_max_us", "pan_limit", "tilt_limit")}
    try:
        CFG.update(pan_servo_type="std", tilt_servo_type="std", pan_servo_range=180, servo_range=180, servo_min_us=500, servo_max_us=2500,
                   pan_limit=90, tilt_limit=60)
        h = Hardware.__new__(Hardware)
        assert servo_spec("pan") == (180.0, 500.0, 2500.0) and servo_half("pan") == 90.0
        assert h._us(0, "pan") == 500.0 and h._us(50, "pan") == 1500.0 and h._us(100, "tilt") == 2500.0
        CFG["pan_servo_range"] = 270
        assert servo_half("pan") == 135.0, "std keeps the old field (270°)"
        CFG.update(pan_servo_range=180, pan_servo_type="ft90m")
        assert servo_spec("pan") == (280.0, 1000.0, 2000.0) and servo_half("pan") == 140.0
        assert h._us(0, "pan") == 1000.0 and h._us(50, "pan") == 1500.0 and h._us(100, "pan") == 2000.0
        assert h._us(100, "tilt") == 2500.0, "tilt stays SG90"
        lo, hi = Hardware.limits()[0]
        assert abs(lo - (50 - 90 / 140 * 50)) < 1e-6 and abs(hi - (50 + 90 / 140 * 50)) < 1e-6, "factory pan limit 90° stays ±90°"
        CFG["pan_limit"] = 140
        assert Hardware.limits()[0] == (0.0, 100.0)
        CFG["pan_limit"] = 180
        assert Hardware.limits()[0] == (0.0, 100.0), "never past the end of the servo"
        CFG.update(tilt_servo_type="custom", tilt_servo_deg=200, tilt_servo_min_us=600, tilt_servo_max_us=2400)
        assert servo_spec("tilt") == (200.0, 600.0, 2400.0) and servo_half("tilt") == 100.0
        CFG.update(tilt_servo_min_us=1600, tilt_servo_max_us=1550)
        assert servo_spec("tilt")[1:] == SERVO_US_SAFE, "nonsense pulses -> 1000-2000 µs"
        CFG["pan_servo_type"] = "xyz"
        assert "pan_servo_type: «xyz» -> std" in servo_typ_clean() and CFG["pan_servo_type"] == "std"
        assert CFG["tilt_servo_min_us"] == 1000 and CFG["tilt_servo_max_us"] == 2000
        CFG.update(pan_servo_type="std", pan_servo_range=270, servo_min_us=500, servo_max_us=2500)
        servo_typ_clean()
        assert CFG["pan_servo_type"] == "custom" and servo_spec("pan") == (270.0, 500.0, 2500.0), "270° -> «own» (Besitzer 23:06)"
        if "tk_hidden_by" in globals() and "_svt_tk_hide" in globals():
            assert not tk_hidden_by("pan_servo_deg") and not tk_hidden_by("pan_servo_type"), "own fields shown with «own»"
            CFG["pan_servo_type"] = "ft90m"
            assert tk_hidden_by("pan_servo_deg") and tk_hidden_by("pan_servo_max_us"), "own fields only with «own»"
        assert [p[0] for p in text_choice_pairs("pan_servo_type")] == list(SERVO_TYPES)
        for k in SERVO_TYP_KEYS:
            assert k in USER_SETTINGS_DENY and k in APPKEY_DENY_KEYS and k in LOCK_DENY_KEYS, k
        assert tr("Pan servo: type", "de") == "Schwenk-Servo: Typ" and tr("Tilt servo: type", "rm") == "Servo da pender: tip"
        assert 'id="servotyp-help"' in HELP_PAGE
        if "SETTING_MOVED" in globals() and "_svt_tk_hide" in globals():    # 4.90.1: old field only as a hint
            assert SETTING_MOVED.get("pan_servo_range") == "→ now under Servo type"
            assert tr(SETTING_MOVED["pan_servo_range"], "de") == "→ jetzt unter Servo-Typ"
            sl = [x for s_ in web_schema("de") for x in s_.get("sliders") or [] if x["key"] == "pan_servo_range"]
            assert not sl or sl[0].get("moved") == "→ jetzt unter Servo-Typ", "web: hint instead of the slider"
    finally:
        CFG.update(keep)
    return "180° as before, FT90M 280° 1000-2000 µs ±140°, limits, own values, 270° -> own, fields only with own, nonsense -> safe, rights, texts"


SELFTEST_EXTRA.append(("Servo type per axis: MG90S / SG90 180°, FT90M 280°, own (639zzzzzzzzzzv)", servo_typ_selftest))
