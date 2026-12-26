#@ MoveEye – Teil 639zzzzzzzzzzz: Seiten ruhig zeigen (Besitzer 17.12.2026 13:44) – jede Seite von render_page hält ihren Inhalt (body > main) unsichtbar, bis ihr Umbau fertig ist (Karten, Klappen, Mehr-Stil …), dann erscheint sie auf einmal ohne Flackern; Kopfzeile und × bleiben sofort sichtbar; Rückfall: spätestens 2 s nach dem Seitenanfang trotzdem zeigen (auch bei JS-Fehler). Drucken / PDF unverändert. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: _pf_rz() (PAGE_FILTERS: als erstes in <head>), RZ_HEAD (window.MWBAU: warte(name[, nach]) / fertig(name) / wartet(name));
#@   18.12.2026: offenes Untermenü-Fenster (body.fx-open) = Inhalt sofort sichtbar / antippbar; Wetter 639zzzzzzzzzzw meldet «seite»;
#@   melden: 530 («seite»: Einstellungen / Schutz gebaut + erster Zustand), 540 («seite»: Anleitung gebaut), 639zzzg («ms»: Mehr-Stil, nur wo er
#@   Zeilen baut), 639wl («lk»: Klappen / Karten), 639wm («km»: Karten Mehr)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/ruhig_zeigen_test.py, werkzeuge/untermenues_wie_radio_test.py, werkzeuge/direktlink_langsam_test.py
#@ Entscheide: «Einfachste Lösung, für alle Seiten» (Besitzer 17.12.2026 13:44, Codewort): im gemeinsamen Seitenkopf jede Seite unsichtbar,
#@   bis ihr Umbau fertig ist, Rückfall spätestens nach 2 s (auch bei JS-Fehler); die Umbau-Teile melden «fertig», Seiten ohne Umbau
#@   gleich nach dem Laden zeigen; nur den Inhalt verstecken, Kopfzeile / × sofort sichtbar; Drucken / PDF unverändert; kein Verhalten
#@   ändern, nichts entfernen; Pi-Fenster (Tk) nicht betroffen
# ----------------------------------------------------------------------------
# Ablauf im Browser (RZ_HEAD steht als erstes in <head>, vor jedem anderen Skript):
#   1. <html> bekommt die Klasse «mw-bau»: body > main ist unsichtbar (nur am Bildschirm, @media screen - Druck / PDF wie bisher).
#      Nur opacity:0 + pointer-events:none, NICHT visibility:hidden: sonst liefert innerText während des Wartens "" und Skripte
#      (und Tests), die beim Laden Text lesen, sähen eine leere Seite (CI 17.12.2026: GoPro, Radio, Pi-System, Bauen).
#   2. Ein Teil, der die Seite nach dem Laden umbaut, meldet sich mit MWBAU.warte("name") und danach mit MWBAU.fertig("name").
#      Nachzügler (ein MutationObserver, der nach einer Änderung noch einmal umbaut: Klappen 639wl, Karten 639wm) melden sich mit
#      MWBAU.warte("name", 1): sie zählen, solange ein Hauptteil wartet, und danach nur noch als Kette (gleich nach dem «fertig»
#      eines anderen Teils, im selben Schritt; je Teil höchstens ein Durchgang) - spätere Änderungen der Seite (Zustände alle 0,7 s …)
#      halten sie nicht mehr auf.
#   3. Gezeigt wird, sobald das HTML geladen ist (DOMContentLoaded, danach ein Schritt, damit alle Umbauten auf DOMContentLoaded
#      gelaufen sind) und kein Teil mehr wartet. Seiten ohne Umbau: gleich nach dem Laden.
#   1b. Ein Untermenü-Fenster ist offen (body.fx-open, MWFX 639zzzzx; z. B. ein Sprung /settings#s=… öffnet #ms-page in <main>): der Inhalt
#      ist sofort sichtbar und antippbar, auch wenn der Umbau noch läuft - das × des Fensters muss immer gleich antippbar sein
#      (CI-Nachtlauf 18.12.2026: «Von unten /more › Radio › ⚙ (neue Hülle): × antippbar» rot - das Fenster lag in der versteckten
#      <main>, pointer-events:none). Das Fenster deckt die Seite darunter ab (Ganze Seite) bzw. dunkelt sie ab.
#   4. Rückfall: 2 s nach dem Seitenanfang wird immer gezeigt (ein Teil meldet nie «fertig», JS-Fehler). Nur für Tests:
#      window.MW_BAU_MAX_MS (vor der Seite gesetzt, z. B. Playwright add_init_script) ändert die 2 s.
#      Ein Hauptteil, der sich erst nach dem Rückfall meldet (langsames Gerät: die Seite lädt länger als 2 s), hält nichts mehr auf, aber
#      wartet(name) sagt es richtig (5.38.0: Links ?open= / ?setting= / #s=… warten darauf, linkWarten in 530).
#   <html data-mw-bau="fertig|rueckfall" data-mw-bau-offen="wer noch wartete"> und MWBAU.ms (ms seit Seitenanfang) für Tests. Jedes fertig() schickt das Ereignis
#   «mwbau» (detail = name) an document: ist «seite» fertig, baut / malt der Mehr-Stil gleich, statt auf seinen Takt (0,7 / 1 s) zu warten.
# ----------------------------------------------------------------------------
RZ_WARTE_MS = 2000

RZ_HEAD = ("<style id=\"mw-bau-css\">@media screen{html.mw-bau body:not(.fx-open)>main{opacity:0!important;pointer-events:none!important}}</style>"
           "<script>(function(){var D=document,H=D.documentElement;if(window.MWBAU)return;"
           "var w={},nd={},dcl=0,an=0,t0=Date.now(),n=0,end=0,kt=0;"
           "function zeig(g){if(an)return;an=1;var o=[];for(var x in w)if(w[x])o.push(x);H.classList.remove('mw-bau');H.setAttribute('data-mw-bau',g);"
           "if(o.length)H.setAttribute('data-mw-bau-offen',o.join(' '));B.ms=Date.now()-t0;}"
           "function pr(){if(an||!dcl)return;var k=++n;setTimeout(function(){if(k!==n||an)return;var x;"
           "for(x in w)if(w[x]===1)return;end=1;for(x in w)if(w[x])return;zeig('fertig');},0);}"
           "var B=window.MWBAU={warte:function(x,nach){if((an&&nach)||(nach&&end&&(!kt||nd[x])))return;if(nach&&end)nd[x]=1;if(w[x]!==1)w[x]=nach?2:1;},"
           "fertig:function(x){w[x]=0;if(!an){kt=1;setTimeout(function(){kt=0;},0);try{D.dispatchEvent(new CustomEvent('mwbau',{detail:x}));}catch(e){}}pr();},"
           "wartet:function(x){return !!w[x];},ms:0};"
           "H.classList.add('mw-bau');"
           "D.addEventListener('DOMContentLoaded',function(){dcl=1;pr();});"
           "setTimeout(function(){zeig('rueckfall');},+window.MW_BAU_MAX_MS||" + str(RZ_WARTE_MS) + ");})();</script>")


# PAGE_FILTERS (P8b): every page of render_page - as the first thing in <head>, before every other script
def _pf_rz(out, active, page):
    if "<head>" in out and "id=\"mw-bau-css\"" not in out:
        out = out.replace("<head>", "<head>" + RZ_HEAD, 1)
    return out


PAGE_FILTERS.append(_pf_rz)
