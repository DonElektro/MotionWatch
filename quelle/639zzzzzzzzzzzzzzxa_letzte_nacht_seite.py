#@ MoveEye – Teil 639zzzzzzzzzzzzzzxa: «Letzte Nacht» (Besitzer 25.12.2026): Texte in fünf Sprachen, Webseite /lastnight und Anleitung. Daten: …x, Pi-Fenster: …xb. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm, web
#@ Einstieg: LN_PAGE, ln_page_html(), LN_ART (Tier mit Artikel), LN_LAB (feste Wörter der Seite und des Fensters)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/letzte_nacht_test.py, letzte_nacht_selftest
#@ Entscheide: Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort)
# ----------------------------------------------------------------------------
# Aufbau wie die Skizze: Titel mit Mond und ×, oben das Bild (oder das Feld mit Symbol), das Zeitband, drei kleine Felder, «Alles ansehen».
# Alle Wörter kommen vom Server (ln_build, LN_LAB) in der Sprache der Seite; das Skript baut nur mit textContent.
# × führt auf «Live». Im Rahmen der Hülle (639zzzzx) fällt der eigene Titel weg (.fx-hide): dort steht er in der Titelzeile.
# ----------------------------------------------------------------------------
# all words (en, de, fr, it, rm) in one table, so that it goes into the data zip as a whole (from 4 KiB, bauen.py). Without the zip: no page
# (LN_PAGE says «Zusatzdaten fehlen»), an animal shows its name without the article (ln_one)
LN_WORT = {
    # with the article
    "art": {
        "person": ("a person", "eine Person", "une personne", "una persona", "ina persuna"),
        "warm": ("something warm", "etwas Warmes", "quelque chose de chaud", "qualcosa di caldo", "insatge chaud"),
        "noise": ("a noise", "ein Geräusch", "un bruit", "un rumore", "ina canera"),
        "animal": ("an animal", "ein Tier", "un animal", "un animale", "in animal"),
        "fox": ("a fox", "ein Fuchs", "un renard", "una volpe", "ina vulp"),
        "deer": ("a deer", "ein Reh", "un chevreuil", "un capriolo", "in chavriel"),
        "boar": ("a boar", "ein Wildschwein", "un sanglier", "un cinghiale", "in portg selvadi"),
        "hedgehog": ("a hedgehog", "ein Igel", "un hérisson", "un riccio", "in ritsch"),
        "badger": ("a badger", "ein Dachs", "un blaireau", "un tasso", "in tais"),
        "hare": ("a hare", "ein Hase", "un lièvre", "una lepre", "ina lieur"),
        "bird": ("a bird", "ein Vogel", "un oiseau", "un uccello", "in utschè"),
        "cat": ("a cat", "eine Katze", "un chat", "un gatto", "in giat"),
        "dog": ("a dog", "ein Hund", "un chien", "un cane", "in chaun"),
        "horse": ("a horse", "ein Pferd", "un cheval", "un cavallo", "in chaval"),
        "sheep": ("a sheep", "ein Schaf", "un mouton", "una pecora", "ina nursa"),
        "cow": ("a cow", "eine Kuh", "une vache", "una mucca", "ina vatga"),
        "elephant": ("an elephant", "ein Elefant", "un éléphant", "un elefante", "in elefant"),
        "bear": ("a bear", "ein Bär", "un ours", "un orso", "in urs"),
        "zebra": ("a zebra", "ein Zebra", "un zèbre", "una zebra", "in zebra"),
        "giraffe": ("a giraffe", "eine Giraffe", "une girafe", "una giraffa", "ina giraffa"),
        "marten": ("a marten", "ein Marder", "une martre", "una martora", "ina fiergna"),
        "squirrel": ("a squirrel", "ein Eichhörnchen", "un écureuil", "uno scoiattolo", "in stgilat"),
        "wolf": ("a wolf", "ein Wolf", "un loup", "un lupo", "in luf"),
        "chamois": ("a chamois", "eine Gämse", "un chamois", "un camoscio", "in chamutsch"),
        "ibex": ("an ibex", "ein Steinbock", "un bouquetin", "uno stambecco", "in capricorn"),
        "lynx": ("a lynx", "ein Luchs", "un lynx", "una lince", "in luf-tscherver"),
    },
    # fixed words
    "lab": {
        "title": ("Last night", "Letzte Nacht", "La nuit dernière", "La notte scorsa", "La notg passada"),
        "close": ("Close", "Schliessen", "Fermer", "Chiudi", "Serrar"),
        "load": ("loading …", "lade …", "chargement …", "caricamento …", "chargiar …"),
        "err": ("No connection to MoveEye", "Keine Verbindung zu MoveEye", "Pas de connexion à MoveEye", "Nessuna connessione a MoveEye", "Nagina connexiun cun MoveEye"),
        "all": ("See everything", "Alles ansehen", "Tout voir", "Vedi tutto", "Guardar tut"),
        "alarms": ("Alarms", "Alarme", "Alarmes", "Allarmi", "Alarms"),
        "bat": ("Battery", "Akku", "Batterie", "Batteria", "Accu"),
        "temp": ("Lowest", "Tiefste", "Minimum", "Minima", "Minimum"),
        "l_prot": ("Protection on", "Schutz an", "Protection active", "Protezione attiva", "Protecziun activa"),
        "l_animal": ("Animal", "Tier", "Animal", "Animale", "Animal"),
        "l_alarm": ("Alarm", "Alarm", "Alarme", "Allarme", "Alarm"),
        "l_person": ("Person", "Person", "Personne", "Persona", "Persuna"),
        "l_off": ("MoveEye off", "MoveEye aus", "MoveEye éteint", "MoveEye spento", "MoveEye stizzà"),
        "report": ("Night report", "Nachtbericht", "Rapport de nuit", "Rapporto notturno", "Rapport da notg"),
        "diary": ("Diary", "Tagebuch", "Journal", "Diario", "Diari"),
        "tl": ("Timeline", "Zeitleiste", "Chronologie", "Cronologia della notte", "Cronologia da la notg"),
        "log": ("Log", "Protokoll", "Protocole", "Registro", "Protocol"),
        "msgs": ("Messages", "Nachrichten", "Messages", "Messaggi", "Messadis"),
        "rec": ("Recordings", "Aufnahmen", "Enregistrements", "Registrazioni", "Registraziuns"),
        "watch": ("Watch the recording", "Aufnahme ansehen", "Voir l’enregistrement", "Guarda la registrazione", "Guardar la registraziun"),
        "d_on": ("Switch the diary on", "Tagebuch einschalten", "Activer le journal", "Attiva il diario", "Activar il diari"),
        "d_ok": ("The diary is on. From now on MoveEye notes who is there.", "Tagebuch ein. Ab jetzt merkt sich MoveEye, wer da ist.",
                 "Journal activé. MoveEye note désormais qui est là.", "Diario attivo. Da ora MoveEye annota chi c’è.", "Diari activà. Da qua davent noda MoveEye tgi ch’è qua."),
        "r_push": ("This went to the phone:", "So kam er aufs Handy:", "Envoyé au téléphone :", "Inviato al telefono:", "Tramess al telefonin:"),
        "r_set": ("Settings of the night report", "Einstellungen zum Nachtbericht", "Réglages du rapport de nuit", "Impostazioni del rapporto notturno", "Parameters dal rapport da notg"),
    },
}
LN_ART, LN_LAB = LN_WORT.get("art") or {}, LN_WORT.get("lab") or {}

# the sentences of ln_satz() / ln_build(): English -> (de, fr, it, rm)
_HX_LN = {
    "Last night": ("Letzte Nacht", "La nuit dernière", "La notte scorsa", "La notg passada"),
    "{a} to {b} (night)": ("{a} auf {b}", "De {a} à {b}", "Da {a} a {b}", "Da {a} a {b}"),
    "{a} to {b} o'clock": ("{a} bis {b} Uhr", "De {a} h à {b} h", "Dalle {a} alle {b}", "Da las {a} a las {b}"),
    "{a} to {b}": ("{a} bis {b}", "{a} à {b}", "{a} – {b}", "{a} – {b}"),
    "{what} at {t}": ("{what} um\u00a0{t}", "{what} à\u00a0{t}", "{what} alle\u00a0{t}", "{what} a\u00a0las\u00a0{t}"),
    "{n} × something warm": ("{n} × etwas Warmes", "{n} × quelque chose de chaud", "{n} × qualcosa di caldo", "{n} × insatge chaud"),
    "{n} noises": ("{n} Geräusche", "{n} bruits", "{n} rumori", "{n} caneras"),
    "{n} things": ("{n} Dinge", "{n} objets", "{n} oggetti", "{n} chaussas"),
    "nothing seen": ("nichts gesehen", "rien vu", "nessun avvistamento", "vis nagut"),
    "Nobody seen.": ("Niemand gesehen.", "Personne en vue.", "Nessuno avvistato.", "Vis nagin."),
    "Seen: {s}.": ("Gesehen: {s}.", "Vu : {s}.", "Visto: {s}.", "Vis: {s}."),
    "No alarm. Seen: {s}.": ("Kein Alarm. Gesehen: {s}.", "Pas d’alarme. Vu : {s}.", "Nessun allarme. Visto: {s}.", "Nagin alarm. Vis: {s}."),
    "Seen without protection: {s}.": ("Ohne Schutz gesehen: {s}.", "Vu sans protection : {s}.", "Visto senza protezione: {s}.", "Vis senza protecziun: {s}."),
    "Quiet night, nothing seen": ("Ruhige Nacht, nichts gesehen", "Nuit calme, rien vu", "Notte tranquilla, nessun avvistamento", "Notg quieta, vis nagut"),
    "Quiet night": ("Ruhige Nacht", "Nuit calme", "Notte tranquilla", "Notg quieta"),
    "Quiet so far": ("Bisher ruhig", "Calme jusqu’ici", "Finora tranquillo", "Fin ussa quiet"),
    "No alarm, {s}": ("Kein Alarm, {s}", "Pas d’alarme, {s}", "Nessun allarme, {s}", "Nagin alarm, {s}"),
    "Protection was on from {r}.": ("Schutz war an von {r}.", "Protection active de {r}.", "Protezione attiva: {r}.", "Protecziun activa: {r}."),
    "As of {t}.": ("Stand {t}.", "État à {t}.", "Stato alle {t}.", "Stadi da las {t}."),
    "Protection is on.": ("Schutz ist an.", "La protection est active.", "La protezione è attiva.", "La protecziun è activa."),
    "Protection is just starting.": ("Schutz geht gleich an.", "La protection démarre.", "La protezione si sta avviando.", "La protecziun s’activescha gist."),
    "Protection is not on.": ("Schutz ist nicht an.", "La protection n’est pas active.", "La protezione non è attiva.", "La protecziun n’è betg activa."),
    "Protection is not on": ("Schutz ist nicht an", "La protection n’est pas active", "La protezione non è attiva", "La protecziun n’è betg activa"),
    "Protection was not on": ("Schutz war nicht an", "La protection n’était pas active", "La protezione non era attiva", "La protecziun n’era betg activa"),
    "Protection was not on.": ("Schutz war nicht an.", "La protection n’était pas active.", "La protezione non era attiva.", "La protecziun n’era betg activa."),
    "There was no alarm.": ("Es gab keinen Alarm.", "Il n’y a pas eu d’alarme.", "Non c’è stato alcun allarme.", "I n’ha dà nagin alarm."),
    "Not watched all night": ("Nicht die ganze Nacht bewacht", "Pas surveillé toute la nuit", "Non sorvegliato tutta la notte", "Betg surveglià l’entira notg"),
    "MoveEye was off for {dur}": ("MoveEye war {dur} aus", "MoveEye éteint pendant {dur}", "MoveEye spento per {dur}", "MoveEye stizzà durant {dur}"),
    "switched off.": ("ausgeschaltet.", "éteint.", "spento.", "stizzà."),
    "power gone or crash.": ("Strom weg oder Absturz.", "coupure de courant ou plantage.", "corrente mancata o arresto anomalo.", "senza current u collaps."),
    "What happened then is missing.": ("Was da war, fehlt.", "Ce qui s’est passé alors manque.", "Quello che è successo allora manca.", "Quai ch’è capità lura manca."),
    "Otherwise quiet, {s}.": ("Sonst ruhig, {s}.", "Sinon calme, {s}.", "Per il resto tranquillo, {s}.", "Uschiglio quiet, {s}."),
    "Nothing known about this night": ("Keine Angaben zu dieser Nacht", "Aucune information sur cette nuit", "Nessun dato su questa notte", "Naginas infurmaziuns davart questa notg"),
    "The diary is off. So MoveEye does not know who was there.": ("Das Tagebuch ist aus. Darum weiss MoveEye nicht, wer da war.", "Le journal est désactivé. MoveEye ne sait donc pas qui était là.",
                                                                "Il diario è spento. Perciò MoveEye non sa chi c’era.", "Il diari è deactivà. Perquai na sa MoveEye betg tgi ch’era qua."),
    "The diary was off. So MoveEye does not know who was there.": ("Das Tagebuch war aus. Darum weiss MoveEye nicht, wer da war.", "Le journal était désactivé. MoveEye ne sait donc pas qui était là.",
                                                                 "Il diario era spento. Perciò MoveEye non sa chi c’era.", "Il diari era deactivà. Perquai na sa MoveEye betg tgi ch’era qua."),
    "The camera or the detection was off. So MoveEye does not know who was there.": (
        "Die Kamera oder die Erkennung war aus. Darum weiss MoveEye nicht, wer da war.", "La caméra ou la détection était arrêtée. MoveEye ne sait donc pas qui était là.",
        "La telecamera o il rilevamento era spento. Perciò MoveEye non sa chi c’era.", "La camera u la detecziun era deactivada. Perquai na sa MoveEye betg tgi ch’era qua."),
    "The diary was off ({r}).": ("Das Tagebuch war aus ({r}).", "Le journal était désactivé ({r}).", "Il diario era spento ({r}).", "Il diari era deactivà ({r})."),
    "The camera or the detection was off ({r}).": ("Die Kamera oder die Erkennung war aus ({r}).", "La caméra ou la détection était arrêtée ({r}).",
                                                   "La telecamera o il rilevamento era spento ({r}).", "La camera u la detecziun era deactivada ({r})."),
    "Alarm at {t}": ("Alarm um {t}", "Alarme à {t}", "Allarme alle {t}", "Alarm a las {t}"),
    "{n} s in the picture.": ("{n} s im Bild.", "{n} s à l’image.", "{n} s nell’immagine.", "{n} s en il maletg."),
    "Message sent.": ("Nachricht gesendet.", "Message envoyé.", "Messaggio inviato.", "Messadi tramess."),
    "No message sent.": ("Keine Nachricht gesendet.", "Aucun message envoyé.", "Nessun messaggio inviato.", "Tramess nagin messadi."),
    "The message did not go out at once.": ("Nachricht nicht gleich gesendet.", "Message pas envoyé tout de suite.", "Messaggio non inviato subito.", "Messadi betg tramess immediat."),
    "Then one more alarm.": ("Danach noch ein Alarm.", "Puis encore une alarme.", "Poi un altro allarme.", "Suenter anc in alarm."),
    "Then {n} more alarms.": ("Danach noch {n} Alarme.", "Puis encore {n} alarmes.", "Poi altri {n} allarmi.", "Suenter anc {n} alarms."),
    "Alarm": ("Alarm", "Alarme", "Allarme", "Alarm"),
    "came at {t}": ("kam um {t}", "arrivé à {t}", "arrivato alle {t}", "arrivà a las {t}"),
    "comes at {t}": ("kommt um {t}", "arrive à {t}", "arriva alle {t}", "arriva a las {t}"),
    "is switched off": ("ausgeschaltet", "désactivé", "disattivato", "deactivà"),
    "no animal": ("kein Tier", "aucun animal", "nessun animale", "nagin animal"),
    "everything in order": ("alles der Reihe nach", "tout dans l’ordre", "tutto in ordine di tempo", "tut en successiun"),
    "all entries": ("alle Einträge", "toutes les entrées", "tutte le voci", "tut las endataziuns"),
    "Messages to the phone": ("Meldungen aufs Handy", "envoyés au téléphone", "inviati al telefono", "tramess al telefonin"),
    "{n} video": ("{n} Video", "{n} vidéo", "{n} video", "{n} video"),
    "{n} videos": ("{n} Videos", "{n} vidéos", "{n} video", "{n} videos"),
    "{n} picture": ("{n} Bild", "{n} image", "{n} immagine", "{n} maletg"),
    "{n} pictures": ("{n} Bilder", "{n} images", "{n} immagini", "{n} maletgs"),
    "none this night": ("keine in dieser Nacht", "aucun cette nuit", "nessuna questa notte", "naginas questa notg"),
}
hx_register(_HX_LN)
ST_PAGES = tuple(ST_PAGES) + ("LN_PAGE",)                      # the page follows the styles «Liste» and «Kacheln»


def ln_lab(lang):
    i = ("en", "de", "fr", "it", "rm").index(lang)
    return {k: v[i] for k, v in LN_LAB.items()}


LN_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Last night</title>
<style>
/*BASECSS*/
main.ln{--n-s:var(--panel);--n-t2:var(--mut);--n-f:var(--btn2);--n-sym:var(--org);--n-blau:#1f6feb;--n-tier:#c26a00;--n-rot:#c5281c;--n-per:#7d7d86;--n-r:22px;--n-g:var(--grn);--n-o:var(--org);--n-a:var(--red);--n-rand:1px solid var(--line);
  padding:4px 16px 28px;max-width:760px;margin:0 auto;font-size:16px;line-height:1.3}
body.light main.ln{--n-g:#17692f;--n-o:#b34a00;--n-a:#b3261e}
html.mw-apple main.ln{--n-rand:0 solid transparent;--n-f:var(--ap-ic)}
html.mw-apple.mw-kacheln:not(.sxnight) main.ln{--n-t2:var(--k-text2);--n-f:var(--k-feld);--n-sym:var(--k-sym-farbe)}
body:not(.light) main.ln{--n-tier:#ee9a3a;--n-rot:#ff6b5e;--n-per:#a9a9b2}
html.sxnight main.ln{--n-blau:#7a160e;--n-tier:#c0392b;--n-rot:#ff3b1f;--n-per:#7d1f1a;--n-sym:var(--txt)}
main.ln>.ap-lt{display:none!important}
.ln svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none;display:block}
.ln-h{display:flex;align-items:center;gap:12px;padding:12px 0 10px;color:var(--n-sym)}
.ln-h h2{flex:1;margin:0;font-size:20px;font-weight:700;letter-spacing:-.01em;color:var(--txt)}
.ln .ln-x{all:unset;box-sizing:border-box;width:44px;height:44px;border-radius:50%!important;background:var(--n-f);color:var(--txt);display:grid;place-items:center;cursor:pointer}
.ln :is(a,button):focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.ln-hero,.ln-band,.ln-d>div,.ln .ln-k{background:var(--n-s);border:var(--n-rand);border-radius:var(--n-r);overflow:hidden}
.ln-hero h3{margin:0;font-size:19px;line-height:1.2;font-weight:700;letter-spacing:-.015em;color:var(--txt)}
.ln-hero p{margin:3px 0 0;font-size:15px;line-height:1.35;color:color-mix(in srgb,var(--txt) 80%,var(--n-s));overflow-wrap:anywhere}
.ln-hero .t{padding:14px 16px 16px}.ln-hero p.dat{margin:0 0 3px;font-size:14px;color:var(--n-t2)}.ln-hero .t h3{font-size:23px}
.ln-karte{padding:14px 16px}.ln-ht{display:flex;gap:13px;align-items:center}.ln-ht>div{min-width:0;flex:1}
.ln-rund{width:50px;height:50px;border-radius:50%;display:grid;place-items:center;flex:none;background:var(--n-f);color:var(--n-t2)}
.ln-rund.grn{background:color-mix(in srgb,var(--grn) 16%,var(--n-s));color:var(--n-g)}
.ln-rund.org{background:color-mix(in srgb,var(--org) 16%,var(--n-s));color:var(--n-o)}
.ln-rund.red{background:color-mix(in srgb,var(--red) 16%,var(--n-s));color:var(--n-a)}
.ln-pic{position:relative;overflow:hidden;background:#10161c;display:block}
.ln-pic img{display:block;width:100%;aspect-ratio:334/176;object-fit:cover}
.ln-karte .ln-pic{border-radius:16px;margin-top:12px}.ln-karte .ln-pic img{aspect-ratio:334/176}
.ln-pic i{position:absolute;left:10px;bottom:10px;background:rgba(0,0,0,.72);color:#fff;font-style:normal;font-size:14px;font-weight:600;border-radius:9px;padding:4px 10px}
.ln .ln-b{all:unset;box-sizing:border-box;display:grid;place-items:center;width:100%;min-height:44px;margin-top:12px;border-radius:14px!important;background:var(--n-f);color:var(--txt);font-weight:600;font-size:15px;text-align:center;cursor:pointer}
.ln .ln-b.bl{background:#1f6feb;color:#fff}html.sxnight .ln .ln-b.bl{background:#3a0a08;color:var(--txt)}
.ln .ln-s{margin:16px 4px 7px;font-size:14px;font-weight:600;color:var(--n-t2);text-transform:none;letter-spacing:0}
.ln-band{padding:14px 16px 12px}
.ln-lbs,.ln-tk{position:relative;height:18px;font-size:12.5px;line-height:18px;white-space:nowrap}.ln-lbs{font-weight:600;color:var(--txt);margin-bottom:5px}.ln-tk{color:var(--n-t2);margin-top:9px}
.ln-lbs span,.ln-tk span{position:absolute;transform:translateX(-50%)}
.ln-bar{position:relative;height:14px;border-radius:7px;background:var(--n-f)}
.ln-bar b{position:absolute;top:0;height:14px;border-radius:7px;background:var(--n-blau)}
.ln-bar s{position:absolute;top:0;height:14px;background:repeating-linear-gradient(135deg,var(--n-per) 0 3px,var(--n-s) 3px 7px)}
.ln-bar i{position:absolute;top:50%;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;border:3px solid var(--n-s);background:var(--n-tier)}
.ln-bar em{position:absolute;top:-4px;width:2px;height:22px;margin-left:-1px;background:var(--txt)}
.ln-bar .alarm,.ln-leg .alarm{background:var(--n-rot)}.ln-bar .person,.ln-leg .person{background:var(--n-per)}.ln-leg .animal{background:var(--n-tier)}
.ln-leg{display:flex;gap:6px 16px;flex-wrap:wrap;font-size:13px;color:var(--n-t2);margin-top:8px}.ln-leg span{display:flex;gap:6px;align-items:center}
.ln-leg i{width:11px;height:11px;border-radius:4px;background:var(--n-blau)}.ln-leg i.off{background:repeating-linear-gradient(135deg,var(--n-per) 0 2px,var(--n-s) 2px 4px)}
.ln-d{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:10px;margin-top:12px}.ln-d>div{border-radius:18px;padding:11px 12px}
.ln-d small,.ln .ln-k small{display:block;font-size:13px;line-height:1.3;color:var(--n-t2)}.ln-d b{display:block;margin-top:1px;font-size:16px;font-weight:700;color:var(--txt)}
.ln-d b.grn{color:var(--n-g)}.ln-d b.red{color:var(--n-a)}
.ln-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ln .ln-k{box-sizing:border-box;display:block;width:100%;min-height:92px;margin:0;border-radius:20px!important;padding:12px 14px;text-align:left;text-decoration:none;color:var(--n-sym);font:inherit;font-weight:400!important;cursor:pointer;box-shadow:none!important}
.ln .ln-k b{display:block;margin-top:7px;font-weight:600;color:var(--txt);overflow-wrap:break-word}
@media(min-width:700px){.ln-g{grid-template-columns:repeat(3,minmax(0,1fr))}}
.ln-lade{padding:40px 8px;text-align:center;color:var(--n-t2)}
.ln-rep{padding:16px;font-size:16px;line-height:1.4}.ln-rep p{margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere}.ln-rep h3{margin:0 0 6px;font-size:19px}.ln-rep .mut{margin-bottom:4px}
.ln-rep a{display:inline-flex;align-items:center;min-height:44px;color:var(--acc)}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ln">
  <div class="ln-h fx-hide"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/></svg><h2 id="ln-t"></h2>
    <button type="button" class="ln-x" id="ln-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
  <div id="ln-c"><div class="ln-lade"></div></div>
</main>
<script>
/*COMMON*/
(function () {
  var LAB = __LNLAB__, D = null, box = document.getElementById("ln-c"), noPic = "", busy = false;
  var L = function (k) { return (LAB[LANG] || LAB.en)[k]; };
  var IC = {ok: "M5 12.5l4.500 4.500L19 7.500", alarm: "M12 4l9 16H3zM12 10v4.500M12 17.200v.1", power: "M12 3v8M7 6.500a8 8 0 1 0 10 0",
    shield: "M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6zM4 4l16 16", diary: "M5 4h13v16H7a2 2 0 0 1-2-2zM5 18a2 2 0 0 1 2-2h11", moon: "M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z",
    report: "M6 3h9l4 4v14H6zM9.500 11h6M9.500 15h6", tl: "M12 3.500a8.500 8.500 0 1 0 0 17 8.500 8.500 0 0 0 0-17zM12 7v5l3.500 2", log: "M9 6h11M9 12h11M9 18h11M4.500 6v.1M4.500 12v.1M4.500 18v.1",
    msgs: "M5.500 5.500h13a2.500 2.500 0 0 1 2.500 2.500v8a2.500 2.500 0 0 1-2.500 2.500h-13A2.500 2.500 0 0 1 3 16V8a2.500 2.500 0 0 1 2.500-2.500zM4 7.500l8 6 8-6",
    rec: "M5.500 6H13a2.500 2.500 0 0 1 2.500 2.500v7A2.500 2.500 0 0 1 13 18H5.500A2.500 2.500 0 0 1 3 15.500v-7A2.500 2.500 0 0 1 5.500 6zM15.500 11l5.500-3v8l-5.500-3z"};
  function svg(k) { var NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true");
    p.setAttribute("d", IC[k]); s.appendChild(p); return s; }
  function pic() { var p = el("div", "ln-pic"), im = document.createElement("img"); im.alt = D.st.title; im.onerror = function () { noPic = D.pic.src; paint(); };   // the picture is gone: the field with the symbol
    im.src = D.pic.src; p.append(im, el("i", "", D.pic.t)); return p; }
  function hero() {
    var s = D.st, h = el("section", "ln-hero"), P = D.pic && D.pic.src !== noPic; h.dataset.kind = s.kind;
    if (P && !D.pic.alarm) {                                    // the picture first (sketch B)
      var t = el("div", "t"); t.append(el("p", "dat", D.night + (D.part ? " · " + s.sub.split(/(?<=\.) /)[0].replace(/\.$/, "") : "")), el("h3", "", s.title));
      if (s.more) t.append(el("p", "", s.more)); else if (s.kind === "seen") t.append(el("p", "", s.sub));
      h.append(pic(), t); return h;
    }
    h.classList.add("ln-karte"); var r = el("div", "ln-ht"), ic = el("span", "ln-rund " + s.tone), x = el("div"); ic.append(svg(s.icon));
    x.append(el("h3", "", s.title), el("p", "", s.sub)); r.append(ic, x); h.append(r);
    if (P) h.append(pic());
    if (s.kind === "alarm" && D.rec) { var a = el("a", "ln-b bl", L("watch")); a.href = D.rec.href; h.append(a); }
    if (s.diary && D.admin) { var b = el("button", "ln-b", L("d_on")); b.type = "button"; b.id = "ln-dia";
      b.onclick = async function () { b.disabled = true; var q = await post("/api/set", {key: "diary_on", value: true}); toast(q.ok === false ? "⚠ " + (q.error || L("err")) : "✓ " + L("d_ok")); load(); }; h.append(b); }
    return h;
  }
  function band() {
    var B = D.band, h = el("section", "ln-band"), pc = function (x) { return (100 * x) + "%"; }, lb = el("div", "ln-lbs"), bar = el("div", "ln-bar"), tk = el("div", "ln-tk"), lg = el("div", "ln-leg");
    B.prot.forEach(function (p) { var e = el("b"); e.style.left = pc(p[0]); e.style.width = "max(4px," + pc(p[1] - p[0]) + ")"; bar.append(e); });
    B.off.forEach(function (p) { var e = el("s"); e.style.left = pc(p[0]); e.style.width = "max(4px," + pc(p[1] - p[0]) + ")"; bar.append(e); });
    if (B.now != null) { var n = el("em"); n.style.left = pc(B.now); bar.append(n); }
    var rang = {alarm: 0, animal: 1, person: 2};
    B.dots.slice().sort(function (a, b) { return rang[b.k] - rang[a.k]; }).forEach(function (d) { var e = el("i", d.k); e.style.left = pc(d.x); e.title = d.t + " " + d.n; bar.append(e); });
    B.dots.slice().sort(function (a, b) { return rang[a.k] - rang[b.k] || a.x - b.x; }).forEach(function (d) { var e = el("span", "", d.t + " " + d.n); e.dataset.x = d.x; lb.append(e); });
    B.ticks.forEach(function (t, i) { var e = el("span", "", t.h); e.style.left = pc(t.x); if (!i) e.style.transform = "none"; if (i === B.ticks.length - 1) e.style.transform = "translateX(-100%)"; tk.append(e); });
    var leg = function (c, k) { var s = el("span"); s.append(el("i", c), document.createTextNode(L(k))); lg.append(s); };
    leg("", "l_prot"); leg("animal", "l_animal"); leg("alarm", "l_alarm");
    if (B.dots.some(function (d) { return d.k === "person"; })) leg("person", "l_person");
    if (B.off.length) leg("off", "l_off");
    if (!B.dots.length) lb.hidden = true;
    h.append(lb, bar, tk, lg); return h;
  }
  function labels() {                                           // no word over another: alarms first, then animals; what has no room keeps its dot
    var lb = box.querySelector(".ln-lbs"); if (!lb || lb.hidden) return; var W = lb.clientWidth, da = [];
    [].forEach.call(lb.children, function (e) { e.hidden = false; var w = e.offsetWidth, x = Math.max(w / 2, Math.min(W - w / 2, W * e.dataset.x));
      if (da.some(function (r) { return x - w / 2 < r[1] + 8 && x + w / 2 > r[0] - 8; })) { e.hidden = true; return; } e.style.left = x + "px"; da.push([x - w / 2, x + w / 2]); });
  }
  function paint() {
    if (!D) return; var o = document.createDocumentFragment(), d = el("div", "ln-d"), g = el("div", "ln-g"), T = D.tiles;
    o.append(hero(), el("h3", "ln-s", D.span), band());
    var z = function (k, v, c) { var e = el("div"); e.append(el("small", "", L(k)), el("b", c || "", v)); d.append(e); };
    z("alarms", String(D.alarms), D.alarms ? "red" : "grn"); if (D.bat) z("bat", D.bat[0] + " → " + D.bat[1] + " %"); if (D.temp != null) z("temp", D.temp + " °C");
    o.append(d, el("h3", "ln-s", L("all")));
    [["report", ""], ["diary", "/diary"], ["tl", "/timeline"], ["log", "/log"], ["msgs", "/messages"], ["rec", "/recordings"]].forEach(function (x) {
      var e = el(x[1] ? "a" : "button", "ln-k"); if (x[1]) e.href = x[1]; else { e.type = "button"; e.id = "ln-rep"; e.onclick = report; }
      e.append(svg(x[0]), el("b", "", L(x[0])), el("small", "", T[x[0]])); g.append(e); });
    o.append(g); box.replaceChildren(o); labels();
  }
  function report() {                                           // the last night report in the window of the shell
    var P = window.MWFX && MWFX.panel ? MWFX.panel({ic: "🌙", title: L("report")}) : null; if (!P) { toast(D.report || D.st.title + " " + D.st.sub); return; }
    var b = el("div", "ln-rep"); b.append(el("p", "mut", D.night + " · " + D.tiles.report), el("h3", "", D.st.title), el("p", "", D.st.sub));
    if (D.report) b.append(el("p", "mut", L("r_push")), el("p", "", D.report));
    if (D.admin) { var a = el("a", "", L("r_set") + " ›"); a.href = "/settings?setting=report_on"; b.append(a); }
    P.body.append(b);
  }
  function head() { document.getElementById("ln-t").textContent = L("title"); document.title = "MoveEye - " + L("title"); var x = document.getElementById("ln-x"); x.title = L("close"); x.setAttribute("aria-label", L("close")); }
  async function load() {
    if (busy) return; busy = true; head();
    var r = await fetch("/api/lastnight?lang=" + LANG, {cache: "no-store"}).then(function (x) { return x.json(); }).catch(function () { return null; });
    busy = false; if (r && r.ok) { D = r; paint(); } else if (!D) box.replaceChildren(el("div", "ln-lade", "⚠ " + L("err")));
  }
  document.getElementById("ln-x").onclick = function () { location.href = "/"; };
  addEventListener("resize", labels);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
  (async function () { await initAppearance(); box.firstChild.textContent = L("load"); var la = LANG; await load();
    new MutationObserver(function () { if (LANG !== la) { la = LANG; load(); } }).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});   // another language: the sentences come from the device
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(labels);
    setInterval(function () { if (!document.hidden) load(); }, 60000); })();
})();
/*ALERTS*/
</script></body></html>
"""


def ln_page_html():
    if LN_PAGE == ZD_PAGE:                                       # without the data zip: the note as it is (a page filter needs parts of the zip)
        return ZD_PAGE
    return render_page(LN_PAGE, "ln").replace("__LNLAB__", json.dumps({x: ln_lab(x) for x in ("en", "de", "fr", "it", "rm")}, ensure_ascii=False).replace("</", "<\\/"), 1)


# the manual: in front of the chapter «Tagebuch, Nachtbericht & Gäste» (HELP_PAGE de / en, HELP_X fr / it / rm)
_HELP_LN = {
    "de": ("<p><b>🌙 Letzte Nacht:</b> Der Reiter «Verlauf» beginnt damit. Oben steht in einem Satz, was war, mit dem besten Bild. Das Band darunter zeigt die Nacht: blau = Schutz an, "
           "Punkte = Tiere, Personen und Alarme, schraffiert = MoveEye war aus. Mit «Alles ansehen» kommst du zu Nachtbericht, Tagebuch, Zeitleiste, Protokoll, Nachrichten und Aufnahmen. "
           "«Ruhige Nacht» steht nur da, wenn MoveEye es wissen kann: War das Tagebuch aus, der Schutz nicht an oder das Gerät zeitweise aus, steht das stattdessen dort. "
           "Bis Mitternacht siehst du die letzte Nacht, danach die laufende («Bisher»). Die Zeiten gelten wie beim Nachtbericht (Einstellungen → Nachtbericht).</p>"),
    "en": ("<p><b>🌙 Last night:</b> the tab «History» starts with it. At the top one sentence says what happened, with the best picture. The band below shows the night: blue = protection on, "
           "dots = animals, persons and alarms, hatched = MoveEye was off. «See everything» leads to the night report, diary, timeline, log, messages and recordings. "
           "«Quiet night» only stands there when MoveEye can know it: if the diary was off, the protection not on or the device off for a while, it says so instead. "
           "Until midnight you see the last night, then the running one («so far»). The hours are those of the night report (Settings → Night report).</p>"),
    "fr": ("<p><b>🌙 La nuit dernière :</b> l’onglet «Historique» commence par là. En haut, une phrase dit ce qui s’est passé, avec la meilleure image. La bande montre la nuit : bleu = protection active, "
           "points = animaux, personnes et alarmes, hachuré = MoveEye était éteint. «Tout voir» mène au rapport de nuit, au journal, à la chronologie, au protocole, aux messages et aux enregistrements. "
           "«Nuit calme» n’apparaît que si MoveEye peut le savoir : si le journal ou la protection n’était pas actif, ou si l’appareil était éteint un moment, c’est indiqué. "
           "Jusqu’à minuit tu vois la nuit dernière, ensuite celle en cours. Les heures sont celles du rapport de nuit.</p>"),
    "it": ("<p><b>🌙 La notte scorsa:</b> la scheda «Cronologia» comincia da qui. In alto una frase dice che cosa è successo, con l’immagine migliore. La fascia mostra la notte: blu = protezione attiva, "
           "punti = animali, persone e allarmi, tratteggiato = MoveEye era spento. «Vedi tutto» porta a rapporto notturno, diario, cronologia, registro, messaggi e registrazioni. "
           "«Notte tranquilla» appare solo se MoveEye può saperlo: se il diario o la protezione non era attivo, o se l’apparecchio è stato spento per un po’, lo dice. "
           "Fino a mezzanotte vedi la notte scorsa, poi quella in corso. Gli orari sono quelli del rapporto notturno.</p>"),
    "rm": ("<p><b>🌙 La notg passada:</b> il register «Cronologia» cumenza cun quai. Sisum di ina frasa tge ch’è capità, cun il meglier maletg. La strivla mussa la notg: blau = protecziun activa, "
           "puncts = animals, persunas ed alarms, strivlà = MoveEye era stizzà. «Guardar tut» maina al rapport da notg, diari, cronologia, protocol, messadis e registraziuns. "
           "«Notg quieta» stat là mo sche MoveEye po savair quai: sch’il diari u la protecziun n’era betg activ u sch’il apparat era stizzà in mument, vegn quai inditgà. "
           "Fin mesanotg vesas ti la notg passada, suenter quella che curra. Las uras èn quellas dal rapport da notg.</p>"),
}


def _help_ln(doc, lang):
    i = doc.find('<section id="diary"')
    j = doc.find("</h2>", i) if i >= 0 else -1
    return doc[:j + 5] + _HELP_LN[lang] + doc[j + 5:] if j > 0 else doc


_ln_en = HELP_PAGE.find('<div lang="en">')
if _ln_en > 0:
    HELP_PAGE = _help_ln(HELP_PAGE[:_ln_en], "de") + _help_ln(HELP_PAGE[_ln_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ln(HELP_X[_L], _L)
