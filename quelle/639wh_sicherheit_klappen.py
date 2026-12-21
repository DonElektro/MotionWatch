#@ MoveEye – Teil 639wh: Einstellungen › «Passwort & Benutzer» (Sicherheit, 573 / 547 / 530) mit einklappbaren Teilen – gleicher Baustein wie die Werkstatt (639wa: wkFold / wkBind / wkTitle, Titel mit Anzahl, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», beim Drucken / PDF alles offen) jetzt auch auf der Hauptseite (WEB_PAGE).
#@ Thema: rechte, web, programm
#@ Einstieg: WEB_PAGE (WK_JS + WK_CSS aus 639wa, /*WKFOLD*/), _HX_SECF (hx_register); die Klappen selbst: secExtras (530, «sec-conn»),
#@   secPanel (573: «sec-pw», «sec-users», «sec-trust», «sec-keys», «sec-check»), Titel mit Anzahl in usersLoad (547), trustLoad (530), akLoad (573);
#@   Programmtext in der ZIP (WH_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sicherheit_klappen_test.py, werkzeuge/sicherheit_klappen_fenster_test.py
#@ Entscheide: «Das neue Benutzermenü ist viel zu lange, bitte die einzelnen Unterteile einklappbar machen» (Besitzer 15.12.2026 09:49);
#@   Plan mit Codewort 09:51: jeder Unterteil einklappbar wie in der Werkstatt, Titel mit Anzahl, ab Werk alles zu, der Browser merkt
#@   sich auf / zu (Neuzeichnen, Neuladen, «Meine Ansicht»), beim Drucken / PDF alles offen; Simulator hat keine solche Seite
# ----------------------------------------------------------------------------
# Auftrag «real-benutzer-klappen» (Besitzer 15.12.2026): die Seite «Passwort & Benutzer» kürzer – nichts entfernen, nur einklappen.
#   * Die Teile (Verschlüsselte Verbindung, Web-Passwort, Benutzer (n), Vertrauenswürdige Geräte (n), App-Schlüssel (n),
#     Sicherheits-Check) sind <details class="wk secf"> aus wkFold (639wa) – ab Werk zu. Die Titel mit Anzahl setzen die Teile,
#     die die Listen laden (usersLoad 547, trustLoad 530, akLoad 573), mit wkTitle; jedes Neuzeichnen einer Liste lässt die Klappe
#     stehen (nur ihr Inhalt wird neu gezeichnet), der Zustand bleibt so beim Neuzeichnen und kommt beim Neuladen aus «mwbau-zu».
#   * Die Vertrauenswürdigen Geräte stehen jetzt als eigene Klappe neben den Benutzern (vorher als Karte am Ende der Benutzer):
#     sonst wären sie bei zugeklappten Benutzern unsichtbar. Der Inhalt ist derselbe (trustLoad, 530 / 042).
#   * Hier nur: der Baustein von 639wa auf der Hauptseite (Skript im Kopf, CSS), der neue Text «Encrypted connection» und ein
#     Satz in der Anleitung (Kapitel «Benutzer und Handys», alle 5 Sprachen). Ohne ZIP fehlt wkFold – die Teile stehen dann wie
#     früher offen untereinander (573 / 530 prüfen window.wkFold).
#   5.18.0: war der Titel «Verbindung» schon gezeichnet, bevor der deutsche Text da war, wird er beim Laden nachübersetzt (Wettlauf, CI rot).
# ----------------------------------------------------------------------------
WH_PY = r'''
_HX_SECF = {
    "Encrypted connection": ("Verschlüsselte Verbindung", "Connexion chiffrée", "Connessione cifrata", "Colliaziun criptada"),
}
hx_register(_HX_SECF)

# a fold here sits in a card (.blk of the settings group): a bit of air between the folds, the first without a line on top
WH_CSS = ("details.wk.secf{margin:0}details.wk.secf:first-child{border-top:0}details.wk.secf>summary{font-size:15px}"
          "details.wk.secf[open]{padding-bottom:8px}details.wk.secf>.sens-card,details.wk.secf>.auxbox{margin-top:0}\n")

if "/*WKFOLD*/" not in WEB_PAGE and "WK_JS" in globals():
    WEB_PAGE = WEB_PAGE.replace("</style>", WK_CSS + WK_CSS_PRINT + WH_CSS + "</style>", 1)
    # the German text: I18N (530) comes later in the page - added once the page is read (before the settings are drawn from /api/state)
    WEB_PAGE = WEB_PAGE.replace("</head>", "<script>/*WKFOLD*/" + WK_JS + "\naddEventListener('DOMContentLoaded',()=>{try{Object.assign(I18N.de,"
                                + json.dumps({k: v[0] for k, v in _HX_SECF.items()}, ensure_ascii=False) + ");if(typeof t=='function')document.querySelectorAll('details.wk summary').forEach(function(m){if(m.textContent.indexOf('Encrypted connection')>=0)(function f(n){if(n.nodeType===3)n.nodeValue=n.nodeValue.replace('Encrypted connection',t('Encrypted connection'));else n.childNodes.forEach(f)})(m)})}catch(e){}});</script>\n</head>", 1)

# the manual (HELP_PAGE 540 + HELP_X, chapter «users» from 611): one sentence, all 5 languages
_HELP_SECF = {
    "de": "<b>Einklappen:</b> in Einstellungen → Passwort &amp; Benutzer sind die Teile (Verschlüsselte Verbindung, Web-Passwort, Benutzer, "
          "Vertrauenswürdige Geräte, App-Schlüssel, Sicherheits-Check) zugeklappt – Titel mit ▸ antippen klappt auf, die Zahl in Klammern sagt, "
          "wie viele Einträge drin sind. Der Browser merkt sich, was offen ist; beim Drucken / PDF ist alles offen. Im Pi-Fenster (ab 4.95.1) "
          "genauso – dort ist nach einem Neustart wieder alles zu.",
    "en": "<b>Folding:</b> in Settings → Password &amp; users the parts (Encrypted connection, Web password, Users, Trusted devices, App keys, "
          "Security check) are folded – tap the title with ▸ to open it, the number in brackets tells how many entries are inside. The browser "
          "remembers what is open; when printing / PDF everything is open. In the window on the Pi (from 4.95.1) the same - "
          "there everything is folded again after a restart.",
    "fr": "<b>Replier :</b> dans Réglages → Mot de passe et utilisateurs, les parties (Connexion chiffrée, Mot de passe web, Utilisateurs, "
          "Appareils de confiance, Clés d'app, Contrôle de sécurité) sont repliées – toucher le titre avec ▸ pour l'ouvrir, le nombre entre "
          "parenthèses indique le nombre d'entrées. Le navigateur se souvient de ce qui est ouvert ; à l'impression / en PDF, tout est ouvert. "
          "Dans la fenêtre du Pi (dès 4.95.1) pareil – là, tout est de nouveau replié après un redémarrage.",
    "it": "<b>Comprimere:</b> in Impostazioni → Password e utenti le parti (Connessione cifrata, Password web, Utenti, Dispositivi fidati, "
          "Chiavi app, Controllo di sicurezza) sono chiuse – toccare il titolo con ▸ per aprirle, il numero tra parentesi dice quante voci "
          "contengono. Il browser ricorda cosa è aperto; in stampa / PDF è tutto aperto. Nella finestra del Pi (da 4.95.1) lo stesso – "
          "lì dopo un riavvio è tutto di nuovo chiuso.",
    "rm": "<b>Plegar:</b> en Parameters → Pled-clav ed utilisaders èn las parts (Colliaziun criptada, Pled-clav web, Utilisaders, Apparats "
          "fidads, Clavs d'app, Controlla da segirezza) plegadas – tutgar il titel cun ▸ l'avra, il dumber en parantesas di quantas "
          "endataziuns ch'èn en. Il navigatur sa regorda tge ch'è avert; cun stampar / PDF è tut avert. En la fanestra dal Pi (a partir da "
          "4.95.1) medem – là è tut puspè plegà suenter in reaviar.",
}


def _help_secf(doc, lang):
    i = doc.find('<section id="users"')
    if i < 0 or 'id="users-wk"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="users-wk">' + _HELP_SECF[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_secf = HELP_PAGE.find('<div lang="en">')
if _hp_en_secf > 0:
    HELP_PAGE = _help_secf(HELP_PAGE[:_hp_en_secf], "de") + _help_secf(HELP_PAGE[_hp_en_secf:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_secf(HELP_X[_L], _L)
'''
zd_exec(WH_PY and "\n" * 24 + WH_PY, "639wh_sicherheit_klappen.py")   # the first line of WH_PY = line 25: the line numbers are those of this file
