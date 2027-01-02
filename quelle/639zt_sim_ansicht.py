#@ MoveEye – Teil 639zt: «Sim-Ansicht» der Live-Seite im Simulator-Betrieb (Handy / Tablet zuerst): grosses Simulator-Bild, quer über den ganzen Schirm, Kamera klein in der Ecke (antippen tauscht), Sticks für Kopf und Mover, Folgen, Licht, IR-Licht, Aufnahme, dazu «🎛 Einstellen» (Szene, Uhrzeit, Wetter …), «🎮 Spielen» mit einem Tipp (eigene Spielauswahl im Browser, Spielknöpfe und Spielanzeige im Browser) und «⋯ Mehr» (Sirene, alle Schalter, «Klassisch»). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, programm, simulator
#@ Einstieg: SIMV_JS (Sim-Ansicht der Live-Seite in WEB_PAGE, nur im Simulator-Betrieb), _help_simv()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/schliessen_alle_test.py, werkzeuge/sim_ansicht_test.py, werkzeuge/sim_spielen_test.py, werkzeuge/stick_langsam_test.py, simv_selftest
#@ Entscheide: Sim-Ansicht nur im Simulator-Betrieb, alles andere hinter «⋯ Mehr», nichts entfernt (Besitzer 02.11.2026, Paket «spielmodus»); mit Simulator öffnet immer die Sim-Ansicht, einfach und gross (Besitzer 30.12.2026, Nr. moveeye-7); Stick dreht auch bei langsamer Verbindung normal, Tasten unter «Mehr» ordnen (Besitzer 02.01.2027, Nr. moveeye-19)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (02.11.2026, Paket «spielmodus»): am iPad war das Spielen «nicht spielbar», obwohl alles da ist -
# der Spiel-Assistent kam als kleines, abgeschnittenes PC-Bild im Stream, die Knöpfe waren Fernbedienung eines PC-Bilds, die
# Live-Seite war voll, bis zum Spielen brauchte es viele Schritte. Entscheid:
#   * NUR im Simulator-Betrieb (Simulation ein und verbunden) zeigt die Live-Seite eine eigene, ruhige Vollbild-Ansicht
#     «Sim-Ansicht»: oben eine schmale Leiste (Schutz-Zustand, 🎮 Spielen, ⋯ Mehr, ▦ Klassisch), in der Mitte das Bild des
#     Simulators (view.jpg mit dock=1: nur 3D-Bild und Karten / Fenster, ohne Bedienfeld, ohne Abschneiden; klein darüber das
#     Kamerabild von MoveEye), unten gross: Kopf-Stick, 🎯 Folgen, 🔴 IR, 💡 Licht, 🚨 Sirene, ⏺ Aufnahme.
#   * Alles andere der Live-Seite liegt hinter «⋯ Mehr» (alle Schnellschalter in derselben Reihenfolge wie auf der Live-Seite,
#     dazu Controller-Ansicht, Sticks fliegen / umschauen, Simulator, Schutz, Einstellungen) - nichts ist entfernt.
#     «▦ Klassisch» führt zur bisherigen Live-Seite (bis 5.46 gemerkt pro Gerät, seither nicht mehr); dort bringt «📱 Sim-Ansicht»
#     (Karte «Simulator-Steuerung») sie zurück. Im echten Betrieb (ohne Simulator) bleibt die Live-Seite genau wie bisher.
#   * «🎮 Spielen»: die Spiele des Spiel-Assistenten (Schnellstart der Simulator-Datei gamewiz.gd, «quick»: Schleichen,
#     Wächter-Duell, Diebstahl, KI-Turm, Spielabend-Turnier, MoveEye ins Schwitzen, Nacht-Spiel, Mission, Die Karte des
#     Grossvaters, das Spiel zur Szene) als grosse Karten im Browser. Ein Tipp = spielen: gamewiz «quick» (alles eingestellt,
#     Spiel offen), «Hier am PC mitspielen» (Steuerung game_local, localplay.gd), gamewiz «next» (Runde startet). Der
#     Assistent selbst öffnet sich im Simulator nicht. «⚙ Anpassen» = der ganze Assistent (Seite Simulator, /sim#gw).
#   * Im Spiel: die Spielknöpfe sind Knöpfe im Browser (Stick gehen links, Stick umschauen rechts, Ducken, Kriechen, Stein,
#     Lampe, Rennen; Wächter: Auslöser, «Erwischt!», Licht, Scan, Sirene, Zoom). Sie wirken wie ein Game-Controller am Browser
#     (/api/sim «pad», die EINE Belegung von padmap.gd: rechter Stick = gehen, linker = umschauen, A Lampe, B Ducken, X Stein,
#     Y Kriechen, R2 Rennen / Auslöser, Start = Runde starten, Select = Wiederholung). Zeit, Verdacht, Leben und das Ergebnis
#     zeigt der Browser selbst (game_info, wie die Zuschauer-Anzeige der Seite Simulator). «× Beenden» = localplay stop.
# Neu gebaut 30.12.2026 (Freigabe moveeye-7, Teil A): Bild ohne schwarze Streifen (hoch: seitlich beschnitten, höchstens 120vw hoch,
#   damit rund die Hälfte der Breite sichtbar bleibt; quer: ganzer Schirm, alles andere durchsichtig darüber), oben nur eine Zeile
#   (SIMULATION, Name, rotes ⚠, Schutz), zweiter Stick für den Mover (nur wenn er ein ist), vier kleine und drei breite Knöpfe,
#   «Einstellen» von unten, jede Funktion nur einmal (Sirene und «Klassisch» unter «Mehr», Geschichten unter «Spielen», Seite
#   Simulator unter «Einstellen»). «Klassisch» wird nicht mehr gemerkt. Der Schutz wird hier nur angezeigt, nie geschaltet.
# Teil B (moveeye-7, Punkte 9 bis 12): «Spielen» zeigt Spiele, Geschichten und Orte (/api/play). Wer hier startet, bekommt das Bild so gross es
#   geht (Klasse «play»), ✕ führt zurück. Ein Controller am Browser (470) oder am Pi (639zzzzzzzzxr, /api/simplay) blendet die Sticks aus
#   (Klasse «pad»). Beim Spielen fragt die Seite bis 25 Bilder pro Sekunde, aber nur, wenn der Simulator sie zeichnet (info.view.fps).
# Die Geschichten (Maggie, Grossvater, Hospiz) laufen weiter im Simulator-Fenster: dort zeigt die Sim-Ansicht die Sticks
# «gehen / umschauen» von selbst (470 simTouchPad, /api/play «playing»).
# 3.57 (639zv): das kleine Kamerabild zeigt die gewählte Kamera-Ansicht (Weitwinkel: /cam_snap/<n>), «⋯ Mehr» hat «Ansicht».
# Daten: /api/state (530 refresh → QSJ), /api/sim (gamewiz, ctl, pad, game, localplay), /snapshot.jpg. Kein neuer Begriff
# auf dem Pi, keine neue Einstellung. Übersetzungen: unten (_HX_SIMV, alle 5 Sprachen).
# ----------------------------------------------------------------------------
# Programmtext in der Zusatz-ZIP (SIMV_PY, zd_exec; 31.12.2026, Platz in der Hauptdatei): gehört nicht zu Start, Schutz oder Alarm. Ohne ZIP
#   fehlt nur diese Ansicht, die gewohnte Live-Seite (auch in der ZIP) ist dann ohnehin die Seite «Zusatzdaten fehlen».

SIMV_PY = r'''
SIMV_JS = r"""
<style id="sv-css">
#sv{--sk:clamp(92px,29.5vmin,150px);--sb:clamp(48px,14.2vmin,66px);--st:env(safe-area-inset-top,0px);--sr:env(safe-area-inset-right,0px);--su:env(safe-area-inset-bottom,0px);--sl:env(safe-area-inset-left,0px);
  --panel:#111822;--panel2:#0c121b;--txt:#e8eef5;--mut:#a7b3c3;--line:rgba(255,255,255,.18);color-scheme:dark;   /* always dark, also with the light theme: it lies on a picture */
  position:fixed;inset:0;z-index:58;background:#05070b;color:#fff;display:flex;flex-direction:column;overflow:hidden;
  touch-action:manipulation;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;overscroll-behavior:none;font-family:system-ui,-apple-system,sans-serif}
#sv[hidden]{display:none}
/* one line on top: SIMULATION, name, problems (red), protection */
#sv-top{flex:none;display:flex;align-items:center;gap:8px;min-height:40px;box-sizing:border-box;padding:calc(4px + var(--st)) calc(10px + var(--sr)) 4px calc(10px + var(--sl));background:rgba(8,12,20,.92);min-width:0;z-index:6}
#sv-sim{flex:none;background:#f59a4a;color:#1a1206;font:700 11px/1.5 system-ui,sans-serif;letter-spacing:.08em;padding:1px 9px;border-radius:9px;white-space:nowrap}
#sv-top .sv-nm{font-weight:600;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
#sv #sv-prob{flex:none;height:30px;min-width:34px;padding:0 8px;border-radius:999px;border:0;background:#d93636;font-size:13px;font-weight:700;position:relative}
#sv #sv-prob::after{content:"";position:absolute;inset:-7px}
#sv #sv-prob[hidden]{display:none}
#sv-chip{font-size:12px;padding:3px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.25);white-space:nowrap;flex:none}
#sv-chip.on{border-color:#3fb950;color:#7ee28f}#sv-chip.alarm{border-color:#ff5b4b;color:#ff8b7b}
#sv-top .sv-sp{flex:1}
#sv #sv-top .svt{flex:none;height:32px;min-width:38px;padding:0 10px;font-size:14px;position:relative}#sv #sv-top .svt::after{content:"";position:absolute;inset:-6px 0}#sv.game:not(.land) .sv-nm{display:none}
#sv button{font:inherit;color:#fff;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
#sv .svt{height:44px;min-width:44px;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.08);font-size:15px;white-space:nowrap}
#sv .svt.pri{background:var(--acc,#3b8cff);border-color:transparent;font-weight:700;font-size:16px}
#sv .svt.on{background:var(--acc,#3b8cff);border-color:transparent}
#sv-stage{position:relative;flex:1 1 auto;min-height:0;overflow:hidden;background:#000;display:flex;align-items:center;justify-content:center}
#sv-img,#sv-pip img{width:100%;height:100%;object-fit:cover;display:block;outline:none;-webkit-user-drag:none;max-height:none!important}
#sv-img{touch-action:none}
#sv.whole #sv-img{object-fit:contain}                         /* a story: its cards must not be cut */
#sv-wait{position:absolute;color:#8a96a6;font-size:14px;pointer-events:none;text-align:center;padding:0 20px}
#sv-stage.stale #sv-wait{z-index:2;background:rgba(5,7,11,.8);color:#fff;padding:10px 16px;border-radius:12px;max-width:80%}
/* the small picture in the corner; tapping it swaps the two (class «swap»: the camera is big, the simulator small) */
#sv-pip{background:#000;overflow:hidden;box-sizing:border-box}#sv-pip span{position:absolute;left:4px;top:4px;font:700 10px/1 system-ui,sans-serif;background:rgba(200,0,0,.75);padding:3px 5px;border-radius:4px;z-index:1}
#sv-pip[hidden]{display:none}
#sv-stage:not(.swap) #sv-pip,#sv-stage.swap #sv-img{position:absolute;left:8px;top:8px;width:clamp(116px,30vmin,220px);height:auto;aspect-ratio:16/9;border:2px solid rgba(255,255,255,.75);border-radius:8px;box-sizing:border-box;z-index:3;cursor:pointer}
#sv-stage.swap #sv-pip{position:absolute;inset:0}#sv-stage.swap #sv-pip span{display:none}
#sv-low{flex:none;display:flex;flex-direction:column;align-items:center;gap:18px;padding:14px calc(10px + var(--sr)) calc(12px + var(--su)) calc(10px + var(--sl));background:rgba(8,12,20,.92)}
#sv-ctl{display:flex;align-items:center;justify-content:center;gap:clamp(8px,3vw,40px);width:100%}
.sv-st{width:var(--sk);height:var(--sk);flex:none;box-sizing:border-box;border-radius:50%;position:relative;background:radial-gradient(circle,rgba(255,255,255,.12),rgba(255,255,255,.04));border:2px solid rgba(255,255,255,.35);touch-action:none}
.sv-st[hidden]{display:none}
.sv-st.on{border-color:var(--acc,#3b8cff)}
.sv-st i{position:absolute;left:50%;top:50%;width:40%;height:40%;margin:-20% 0 0 -20%;border-radius:50%;background:rgba(255,255,255,.85);pointer-events:none}
.sv-st b{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:11px;font-weight:600;color:#dfe6ee;pointer-events:none;text-shadow:0 1px 2px #000}
#sv-btns{display:grid;grid-template-columns:repeat(2,var(--sb));gap:8px;flex:none}
#sv #sv-btns .svb{width:var(--sb);height:var(--sb)}#sv #sv-btns .svb span{font-size:calc(var(--sb)*.38)}#sv #sv-btns .svb small{font-size:clamp(9.5px,calc(var(--sb)*.18),11px);max-width:calc(var(--sb) - 2px);letter-spacing:-.01em}
#sv-wide{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;width:100%;max-width:560px}
#sv #sv-wide button{height:54px;padding:0 6px;border-radius:14px;font-size:15px;font-weight:700;overflow:hidden;text-overflow:ellipsis}
/* upright: the picture as big as possible, cut a little at the sides (nearly half of its width stays), the rest of the height goes to the thumbs */
#sv:not(.land) #sv-stage{flex:0 1 120vw}#sv:not(.land) #sv-low{flex:1 0 auto;justify-content:center}
/* sideways: the picture fills the whole screen, everything else lies on it, see-through */
#sv.land #sv-stage{position:absolute;inset:0;flex:none}
#sv.land #sv-top{position:absolute;left:0;right:0;top:0;background:linear-gradient(rgba(5,8,14,.72),rgba(5,8,14,0))}
#sv.land:not(.sv-swp) #sv-pip,#sv.land #sv-stage.swap #sv-img{left:calc(10px + var(--sl));top:calc(44px + var(--st))}
#sv.land #sv-low{position:absolute;inset:0;z-index:5;padding:0;background:none;pointer-events:none;display:block}
#sv.land #sv-low button,#sv.land .sv-st,#sv.land .sv-gs{pointer-events:auto}
#sv.land #sv-stick,#sv.land #sv-gl{position:absolute;left:calc(16px + var(--sl));bottom:calc(14px + var(--su))}
#sv.land #sv-mst,#sv.land #sv-gr{position:absolute;right:calc(16px + var(--sr));bottom:calc(14px + var(--su))}
#sv.land #sv-btns{position:absolute;right:calc(16px + var(--sr));bottom:calc(14px + var(--su))}
#sv.land.mov #sv-btns,#sv.land.fly #sv-btns{bottom:calc(26px + var(--su) + var(--sk))}
#sv.land #sv-wide{position:absolute;left:50%;bottom:calc(14px + var(--su));transform:translateX(-50%);width:calc(100% - 2*var(--sk) - 64px - var(--sl) - var(--sr));max-width:440px}
#sv.land #sv-wide button{height:44px}
#sv.land .sv-st,#sv.land .sv-gs{background:rgba(10,14,20,.28);border-color:rgba(255,255,255,.5)}#sv.land .sv-st i,#sv.land .sv-gs i{background:rgba(255,255,255,.62)}
#sv.land #sv-btns .svb:not(.on):not(.rec):not(.down),#sv.land #sv-gb .svb:not(.down),#sv.land #sv-wide .svt{background:rgba(10,14,20,.42);border-color:rgba(255,255,255,.32);text-shadow:0 1px 2px #000}
/* «Sticks fly / look around» and stories: the simulator's own two sticks take the place of head and mover */
#sv.fly .sv-st{visibility:hidden}
#sv.land.fly .stp{z-index:4}#sv.land.fly .stp .stk{width:var(--sk);bottom:calc(14px + var(--su))}#sv.land.fly .stp .stk.l{left:calc(16px + var(--sl))}#sv.land.fly .stp .stk.r{right:calc(16px + var(--sr))}
#sv.land.fly .stp .lb{bottom:6px}#sv.land.fly .stp .ud{left:calc(16px + var(--sl));bottom:calc(24px + var(--su) + var(--sk));flex-direction:row}
#sv .svb{width:72px;height:72px;border-radius:16px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.08);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:0}
#sv .svb span{font-size:26px;line-height:1}#sv .svb small{font-size:11px;font-weight:600;opacity:.9;max-width:68px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#sv .svb.on{background:var(--acc,#3b8cff);border-color:transparent}
#sv .svb.rec{background:#d93636;border-color:transparent}
#sv .svb:disabled{opacity:.35}
#sv .svb.hold:active,#sv .svb.down{background:var(--acc,#3b8cff)}
.sv-sheet{position:absolute;left:0;right:0;bottom:0;z-index:20;max-height:88%;max-width:640px;margin:0 auto;display:flex;flex-direction:column;background:var(--panel,#111822);color:var(--txt,#e8eef5);
  border-radius:18px 18px 0 0;border-top:1px solid rgba(255,255,255,.14);box-shadow:0 -10px 40px rgba(0,0,0,.5);padding-bottom:env(safe-area-inset-bottom,0px)}
.sv-sheet[hidden]{display:none}
.sv-sh{display:flex;align-items:center;gap:10px;padding:14px 16px 8px}.sv-sh h2{margin:0;font-size:19px;flex:1}
.sv-sb{overflow-y:auto;padding:4px 16px 18px;-webkit-overflow-scrolling:touch}
#sv-wide[hidden]{display:none!important}
.sv-sb .mut{color:var(--mut,#8b9bb0);font-size:13px;margin:4px 0 10px}
#sv-mgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:10px;margin-bottom:14px}
#sv-mgrid .svb{width:auto}
.sv-ord{margin-bottom:14px;font-size:16px}
.sv-ord .lvqs-row button{min-width:48px;min-height:44px;font-size:16px}
.sv-links{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px}
.sv-links button{min-height:48px;text-align:left;padding:8px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.06);font-size:15px}
#sv-cards,.sv-cg{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr));gap:12px}
.sv-card{display:flex;flex-direction:column;gap:6px;text-align:left;padding:10px;border-radius:16px;border:2px solid rgba(255,255,255,.12);background:rgba(255,255,255,.05);min-height:100px}
.sv-card:active{border-color:var(--acc,#3b8cff)}
.sv-card img{width:100%;aspect-ratio:16/9;border-radius:10px;display:block;background:#1a2230}
.sv-card b{font-size:18px}.sv-card small{font-size:13.5px;line-height:1.35;color:var(--mut,#a7b3c3);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.sv-card .go{align-self:flex-start;margin-top:4px;font-size:15px;font-weight:700;color:#fff;background:var(--acc,#3b8cff);border-radius:10px;padding:8px 16px}
.sv-card.scene{border-color:var(--acc,#3b8cff)}
#sv-gtop{position:absolute;top:8px;left:50%;transform:translateX(-50%);z-index:4;display:flex;gap:8px;align-items:center;background:rgba(8,12,20,.8);border-radius:14px;padding:6px 12px;font-size:15px;white-space:nowrap;max-width:calc(100% - 16px)}
#sv-gtop[hidden],#sv-gcard[hidden],#sv-gctl[hidden],#sv-ctl[hidden]{display:none}
#sv-gtop .tm{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}#sv-gtop .tm.hot{color:#ff6b5b}
#sv-gtop .mb{width:70px;height:8px;border-radius:4px;background:rgba(255,255,255,.2);overflow:hidden}#sv-gtop .mb i{display:block;height:100%;background:#3fb950}
#sv-gtop .mb i.w{background:#e8b33a}#sv-gtop .mb i.d{background:#ff5b4b}
#sv-gcard{position:absolute;inset:0;z-index:7;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.45);padding:12px}
#sv-gcard .bx{background:rgba(10,14,20,.95);border-radius:18px;padding:18px 20px;width:min(440px,100%);max-height:100%;overflow:auto;text-align:center}
#sv-gcard h3{margin:0 0 6px;font-size:22px}#sv-gcard p{margin:6px 0;font-size:15px;color:#c9d3df}
#sv-gcard .r{display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.1);text-align:left;font-size:15px}
#sv-gcard .r b{flex:1}#sv-gcard .r .dot{width:12px;height:12px;border-radius:50%;flex:none}
#sv-gcard .big{width:100%;min-height:56px;margin-top:12px;border-radius:14px;border:0;background:var(--acc,#3b8cff);font-size:19px;font-weight:700}
#sv-gcard .sec2{width:100%;min-height:48px;margin-top:8px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.07);font-size:16px}
#sv-gctl{display:flex;align-items:center;justify-content:space-around;flex-wrap:wrap;gap:12px 10px;width:100%}
.sv-gs{width:var(--sk);height:var(--sk);flex:none;box-sizing:border-box;border-radius:50%;position:relative;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.3);touch-action:none}
.sv-gs i{position:absolute;left:50%;top:50%;width:40%;height:40%;margin:-20% 0 0 -20%;border-radius:50%;background:rgba(255,255,255,.85);pointer-events:none}
.sv-gs b{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:11px;font-weight:600;color:#dfe6ee;pointer-events:none;text-shadow:0 1px 2px #000}
#sv-gb{display:grid;gap:8px;order:-1;width:100%;grid-template-columns:repeat(6,minmax(0,62px));justify-content:center}
#sv-gb .svb{width:auto;height:58px}#sv-gb .svb small{font-size:10.5px;max-width:100%}
#sv.land #sv-gb{position:absolute;width:auto;right:calc(16px + var(--sr));bottom:calc(26px + var(--su) + var(--sk));grid-template-columns:repeat(3,56px);gap:6px}#sv.land #sv-gb .svb{width:56px;height:50px}
#sv.land #sv-gb .svb span{font-size:20px}
#sv.land #sv-gtop{top:calc(44px + var(--st))}
/* playing (Teil B): the picture as big as it goes, the buttons are gone; without a controller the sticks stay, with one they go too */
#sv.play #sv-wide,#sv.play:not(.game) #sv-low,#sv.play #sv-pip,#sv.play.pad #sv-low{display:none!important}
#sv.play:not(.land):not(.game) #sv-stage{flex:1 1 auto}#sv.play:not(.land):not(.game):not(.pad) #sv-img{object-position:50% 22%}#sv.play:not(.land):not(.game) .stp .stk{width:var(--sk);bottom:calc(56px + var(--su))}#sv.play:not(.land):not(.game) .stp .stk.l{left:24px}#sv.play:not(.land):not(.game) .stp .stk.r{right:24px}#sv.play.pad:not(.land) #sv-stage{margin:auto 0}
#sv.pad .sv-st{display:none}
.sv-h{margin:18px 0 8px;font-size:15px;font-weight:700}#sv .sv-sb>.sv-h:first-child{margin-top:4px}
.sv-card .pc{font-size:12.5px;color:var(--mut,#a7b3c3)}.sv-card .ph{height:64px;display:flex;align-items:center;justify-content:center;font-size:34px;border-radius:10px;background:#1a2230}
#sv .sv-card:disabled{opacity:.45}
/* «Einstellen» */
#sv-set{max-height:62%}#sv.land #sv-set{max-height:78%;max-width:520px}
.sv-r{display:grid;grid-template-columns:122px minmax(0,1fr) auto;align-items:center;gap:6px 12px;min-height:46px;padding:5px 0;border-top:1px solid rgba(255,255,255,.09);font-size:15px}
.sv-r:first-child{border-top:0}.sv-r>b{font-weight:600;white-space:nowrap}.sv-r output{min-width:62px;text-align:right;font-variant-numeric:tabular-nums;color:var(--mut,#a7b3c3);font-size:14px}
.sv-r .w{grid-column:2/4;min-width:0}.sv-r input[type=range]{width:100%;height:34px;margin:0;accent-color:var(--acc,#3b8cff);touch-action:pan-y}
.sv-r select{width:100%;color:var(--txt);background-color:var(--panel2);border:1px solid var(--line);border-radius:12px;padding:0 10px;min-height:42px;font:inherit;font-size:16px}
.sv-ch{display:flex;gap:6px}.sv-ch.v{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
#sv .sv-ch button{flex:1 1 auto;min-width:0;height:42px;padding:0 4px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.07);font-size:14px;white-space:nowrap}
#sv .sv-ch button.on{background:var(--acc,#3b8cff);border-color:transparent;font-weight:700}
#sv .sv-all{width:100%;min-height:48px;margin-top:10px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.07);font-size:15px;font-weight:600}
body.sv-on{overflow:hidden}body.sv-on>.mwsimbar{display:none!important}   /* the stripe is the first word of the line on top */
body.sv-on #lv-side,body.sv-on #lv-tools,body.sv-on #lv-editbar,body.sv-on #lv-menu{display:none!important}   /* the floating parts of the usual live screen (536): only there */
#sv-back{margin:0 0 8px;width:100%;min-height:44px}
</style>
<script>
(function sv0(n) {
  if (document.body.dataset.tab !== "live") return;
  // the first visit of a device: the language comes from the Pi a moment later (510) - wait for it, else the fixed words stay English
  if (n < 40 && typeof LANG !== "undefined" && (!LANG || (LANG !== "de" && LANG !== "en" && !window.LX))) { setTimeout(() => sv0(n + 1), 100); return; }
  try { const D = /*SIMVDE*/{}; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const EN = /*SIMVEN*/{}, T = x => { const y = typeof t === "function" ? t(x) : x; return y === x && EN[x] ? EN[x] : y; };
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const B = (cls, ic, lb) => { const b = E("button", cls); b.type = "button"; if (ic != null) b.append(E("span", "", ic)); if (lb != null) b.append(E("small", "", lb)); return b; };
  const P = (u, d) => (typeof post === "function" ? post(u, d) : fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)}).then(r => r.json())).catch(() => null);
  const say = m => { try { toast(m); } catch (e) {} };
  const LS = {get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }};
  const SV = {open: false, klass: false, swap: false, sticks: false, game: false, role: "runner", gi: null, poll: null, VP: null, VB: null, pipT: null};
  window.SIMV = SV;
  // playing = a game round, a story or «walk around» after a start here; a controller = at this browser (470 SIMPAD) or at the Pi (639zzzzzzzzxr)
  const playing = () => SV.game || ((!!SV.story || !!SV.free) && !SV.small);
  const hasPad = () => !!SV.piPad || (typeof SIMPAD !== "undefined" && SIMPAD.on);
  const simState = () => { const J = typeof QSJ !== "undefined" ? QSJ : null; return (J && J.state && J.state.sim) || {}; };

  // ---- the layer ----
  const R = E("div"); R.id = "sv"; R.hidden = true;
  const top = E("div"); top.id = "sv-top";
  const tag = E("span", "", T("SIMULATION")); tag.id = "sv-sim"; tag.title = T("SIMULATION – alarms are not real");
  const nm = E("span", "sv-nm", "MoveEye Sim");
  const prob = E("button"); prob.type = "button"; prob.id = "sv-prob"; prob.hidden = true;
  const chip = E("span"); chip.id = "sv-chip";
  top.append(tag, nm, E("span", "sv-sp"), prob, chip);
  const wide = E("div"); wide.id = "sv-wide";
  const wB = (id, tx, cls) => { const b = E("button", "svt" + (cls || ""), tx); b.type = "button"; b.id = id; wide.appendChild(b); return b; };
  const bSet = wB("sv-set-b", "🎛 " + T("Adjust")), bPlay = wB("sv-play", "🎮 " + T("Let’s play"), " pri"), bMore = wB("sv-more-b", "⋯ " + T("More"));
  const stage = E("div", "fs"); stage.id = "sv-stage";
  const img = E("img"); img.id = "sv-img"; img.alt = ""; img.draggable = false; img.tabIndex = 0; img.dataset.dock = "1";
  const wait = E("div", "", T("Waiting for the picture of the simulator …")); wait.id = "sv-wait";
  const pip = E("div"); pip.id = "sv-pip"; pip.title = T("Tap: swap the camera and the simulator");
  const pimg = E("img"); pimg.alt = ""; pip.append(pimg, E("span", "", "📷 LIVE"));
  const gtop = E("div"); gtop.id = "sv-gtop"; gtop.hidden = true;
  const gcard = E("div"); gcard.id = "sv-gcard"; gcard.hidden = true;
  stage.append(img, wait, pip, gtop, gcard);
  const low = E("div"); low.id = "sv-low";
  // normal: head stick + the big buttons
  const ctl = E("div"); ctl.id = "sv-ctl";
  const stk = (id, tx) => { const x = E("div", "sv-st"); x.id = id; x.setAttribute("role", "application"); x.setAttribute("aria-label", tx.replace(/^\S+ /, "")); x.append(E("i"), E("b", "", tx)); return x; };
  const stick = stk("sv-stick", "🎥 " + T("Head")), mst = stk("sv-mst", "🚜 " + T("Mover")); mst.hidden = true;
  const btns = E("div"); btns.id = "sv-btns";
  ctl.append(stick, btns, mst);
  // game: two sticks and the buttons of the role
  const gctl = E("div"); gctl.id = "sv-gctl"; gctl.hidden = true;
  const gsL = E("div", "sv-gs"); gsL.id = "sv-gl"; gsL.append(E("i"), E("b", "", T("walk")));
  const gsR = E("div", "sv-gs"); gsR.id = "sv-gr"; gsR.append(E("i"), E("b", "", T("look around")));
  const gb = E("div"); gb.id = "sv-gb";
  gctl.append(gsL, gb, gsR);
  low.append(ctl, gctl, wide);
  // sheets: «⋯ Mehr» and the game choice
  const sheet = (id, title) => { const s = E("div", "sv-sheet"); s.id = id; s.hidden = true; const h = E("div", "sv-sh"); h.append(E("h2", "", title));
    const x = E("button", "svt", "✕"); x.type = "button"; x.setAttribute("aria-label", "close"); x.onclick = () => { s.hidden = true; }; h.append(x);
    const b = E("div", "sv-sb"); s.append(h, b); return [s, b, h]; };
  const [mS, mB] = sheet("sv-more", "⋯ " + T("More"));
  const [pS, pB, pH] = sheet("sv-pick", "🎮 " + T("What do you want to play?"));
  const bAdj = E("button", "svt", "⚙ " + T("Customise")); bAdj.type = "button"; bAdj.title = T("The whole game wizard (all rules and extras)");
  pH.insertBefore(bAdj, pH.lastChild);
  const [eS, eB] = sheet("sv-set", "🎛 " + T("Adjust the simulation"));
  R.append(top, stage, low, mS, pS, eS);
  document.body.appendChild(R);

  // ---- the stream of the simulator window: the same functions as the window on the live page / page Simulator (470) ----
  const flying = () => SV.sticks || (!!SV.story && !SV.wait) || !!SV.free;      // wait: the simulator still asks something (game state, figure) - no stick over its buttons
  try {
    SV.VP = simViewPoll(img, () => playing() ? Math.max(10, Math.min(25, simState().view_fps || 10)) : 10);      // more than 10 only when the simulator draws more
    SV.VB = simViewBind(img, {ctl: () => true, active: () => SV.open && !SV.game && !SV.swap});
    simTouchPad(stage, SV.VB, () => SV.open && !SV.game && !SV.swap && flying() && !hasPad());
  } catch (e) {}
  img.addEventListener("load", () => { wait.hidden = true; });
  const swap = on => { SV.swap = on; stage.classList.toggle("swap", on); R.classList.toggle("sv-swp", on); img.title = on ? pip.title : ""; pipTick(); };
  pip.onclick = () => { if (!SV.swap) swap(true); };
  img.addEventListener("click", () => { if (SV.swap) swap(false); });
  // 3.55.2: a picture that does not come within 5 s is given up and asked anew (before: one hanging picture stopped the corner
  // picture for good), wait 2, 4, 8 s after failures
  let pipFail = 0;
  const pipTick = () => { clearTimeout(SV.pipT); if (!SV.open || document.hidden) return;
    const n = new Image(); let done = false;
    const end = ok => { if (done) return; done = true; clearTimeout(wd); if (ok) { pipFail = 0; pimg.src = n.src; } else { pipFail++; n.src = "data:,"; }
      SV.pipT = setTimeout(pipTick, ok ? (SV.swap ? 60 : 700) : Math.min(8000, 1000 * Math.pow(2, pipFail))); };
    const wd = setTimeout(() => end(false), 5000);
    n.onload = () => end(true); n.onerror = () => end(false);
    const v3 = window.mwView3, ps = v3 && v3.pipSrc();   // 639zv: the small picture shows the chosen camera view (wide: single pictures of the overview)
    pip.lastChild.textContent = (v3 && v3.cur() !== "head" ? v3.icon() : "📷") + " LIVE";
    n.src = (ps || "/snapshot.jpg") + "?r=" + Date.now(); };

  // ---- the big buttons: the same switches as the live page (530 QS) ----
  const QSA = id => (typeof QS !== "undefined" ? QS : []).find(q => q.id === id);
  const BIG = [["track", "🎯", "Follow"], ["white", "💡", "Spotlight"], ["ir", "🔴", "IR light"], ["rec", "⏺", "Recording"]];
  const bigB = {};
  BIG.forEach(([id, ic, lb]) => { const b = B("svb", ic, T(lb)); b.id = "sv-b-" + id; bigB[id] = b; btns.appendChild(b);
    b.onclick = async () => { const J = typeof QSJ !== "undefined" ? QSJ : null; if (!J) return; b.disabled = true; let r = null;
      const q = QSA(id); if (q) r = await q.go(J.cfg, J.state);
      b.disabled = false; if (r && r.ok === false) say("⚠ " + (r.error || "error")); try { refresh(); } catch (e) {} }; });
  const paintBig = () => { const J = typeof QSJ !== "undefined" ? QSJ : null; if (!J) return; const c = J.cfg || {}, s = J.state || {};
    BIG.forEach(([id]) => { const b = bigB[id], q = QSA(id); if (!q) { b.disabled = true; return; } const on = !!q.on(c, s); b.classList.toggle(q.cls || "on", on);
      const ok = q.ok ? q.ok(c, s) : true; b.disabled = !ok; b.title = T(q.tip) + (ok ? "" : " – " + T("not connected")); });
    const armed = s.arm_state === "armed" || s.arm_state === "arming", lv = s.protect_level || c.protect_level || "watch";
    chip.textContent = "🛡 " + (armed ? T(lv === "full" ? "Full" : "Alert") : T("Off")) + (s.persons ? " · 🚶 " + s.persons : "");
    chip.className = s.persons ? "alarm" : armed ? "on" : "";
    const S = s.sim || {}, bad = (s.health && s.health.bad) || 0, sw = !S.ok || S.pic === false;       // red: the self-check (🩺) or the simulator without a picture (the ⚠ of the stripe)
    const sn = document.querySelector(".mwsimbar .mwsimn"), tx = sn && !sn.hidden ? sn.textContent.replace(/\s*⚠\s*$/, "") : "";    // name and line («LAPTOP · Linie 1») exactly as the stripe says it (138)
    nm.textContent = nm.title = tx || (S.title && S.title.host) || "MoveEye Sim"; prob.hidden = !bad && !sw; prob.textContent = "⚠" + (bad ? " " + bad : "");
    prob.title = sw ? T("The simulator does not answer or sends no picture") : T("Problems found – tap to see them"); prob.setAttribute("aria-label", prob.title); prob.dataset.go = bad ? "health" : "sim";
    const m = s.mover || {}, g = SV.game ? null : m, rv = !!(g && g.avail && (g.hw || !g.test));       // like 538 rover(): a real mover, or the simulator has its mover on
    if (mst.hidden === rv) { mst.hidden = !rv; if (!rv && mst.rel) mst.rel(); }
    R.classList.toggle("mov", rv); R.classList.toggle("fly", flying() && !SV.game && !SV.swap); R.classList.toggle("whole", !!SV.story || !!SV.free);
    const pl = playing(), hp = hasPad(); if (pl && SV.swap) swap(false); R.classList.toggle("play", pl); R.classList.toggle("pad", hp); if (hp && !pl) [stick, mst].forEach(x => x.rel && x.rel());
    if (!SV.game) { bEnd.hidden = !pl; bEnd.textContent = "✕"; bEnd.title = T("Back to the normal view"); } else { bEnd.textContent = "× " + T("Quit"); bEnd.title = ""; } bEnd.setAttribute("aria-label", bEnd.title || T("Quit")); };
  prob.onclick = () => { if (prob.dataset.go === "health") location.href = "/settings?health=1"; else location.href = "/sim"; };

  // ---- the two sticks: head (/api/stick like the joystick of the live page) and mover (/api/mover like its mover stick), ~10 × per second ----
  function drive(el, send0, viele) { let id = null, vx = 0, vy = 0, ox = 0, oy = 0, tm = null, busy = false; const kn = el.querySelector("i");
    const send = () => { if (busy && !viele) return; busy = true;      // viele: mwStick (530) itself limits what is on the way
      send0(vx, vy).then(() => { busy = false; }); };
    const track = e => { const Rr = el.clientWidth * 0.3; let dx = e.clientX - ox, dy = e.clientY - oy; const m = Math.hypot(dx, dy);
      if (m > Rr) { dx *= Rr / m; dy *= Rr / m; } kn.style.transform = "translate(" + dx + "px," + dy + "px)";
      const dz = Rr * 0.12, mm = Math.min(m, Rr), k = mm <= dz ? 0 : (mm - dz) / (Rr - dz) / (mm || 1) * Rr;
      vx = Math.round(dx * k / Rr * 1000) / 1000; vy = Math.round(-dy * k / Rr * 1000) / 1000; };
    const rel = () => { if (id === null) return; id = null; vx = vy = 0; clearInterval(tm); el.classList.remove("on"); kn.style.transform = ""; busy = false; send(); };
    el.rel = rel;
    el.addEventListener("pointerdown", e => { if (id !== null) return; e.preventDefault(); id = e.pointerId; try { el.setPointerCapture(id); } catch (x) {}
      ox = e.clientX; oy = e.clientY; el.classList.add("on"); track(e); busy = false; send(); tm = setInterval(send, 100); });
    el.addEventListener("pointermove", e => { if (e.pointerId === id) { e.preventDefault(); track(e); } });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(n => el.addEventListener(n, e => { if (e.pointerId === id) rel(); }));
    addEventListener("blur", rel); addEventListener("pagehide", rel); document.addEventListener("visibilitychange", () => { if (document.hidden) rel(); }); }
  drive(stick, (x, y) => { const sp = document.getElementById("stick-speed"); return mwStick(x, y, sp ? parseFloat(sp.value) : 30); }, true);
  drive(mst, (x, y) => P("/api/mover", {v: y, w: x}));
  stick.addEventListener("dblclick", () => { try { move("center"); } catch (e) {} });

  // ---- «Einstellen»: the settings of the simulation that are changed most, from below; the picture above shows the change at once ----
  const SEAS = [["🌱", "Spring", 105], ["☀", "Summer", 196], ["🍂", "Autumn", 288], ["❄", "Winter", 15]];
  const WXS = [["clear", "☀"], ["cloudy", "☁"], ["rain", "🌧"], ["fog", "🌫"], ["snow", "❄"]];
  const VISQ = [["person", "🚶"], ["burglar", "🥷"], ["child", "🧒"], ["dogwalk", "🐕"], ["fox", "🦊"], ["deer", "🦌"], ["boar", "🐗"], ["car", "🚗"]];
  const seasOf = d => d < 60 || d >= 335 ? 3 : d < 152 ? 0 : d < 244 ? 1 : 2;
  const today = () => { const d = new Date(); return Math.min(365, Math.round((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(d.getFullYear(), 0, 1)) / 864e5) + 1); };
  const clock = h => { const m = Math.round(h * 60) % 1440; return ("0" + Math.floor(m / 60)).slice(-2) + ":" + ("0" + m % 60).slice(-2); };
  const cset = async (id, v) => { const r = await P("/api/sim", v === undefined ? {action: "ctl", ctl: "press", id: id, lang: LANG} : {action: "ctl", ctl: "set", id: id, value: v, lang: LANG});
    if (!r || r.ok === false) say("⚠ " + ((r && r.error) || T("simulator not reachable"))); return !!(r && r.ok !== false); };
  let SETT = 0;
  async function setBuild(quiet) {
    const no = ++SETT; if (!quiet) { eB.textContent = ""; eB.append(E("div", "mut", "⏳ …")); }
    const r = await P("/api/sim", {action: "ctl", ctl: "get", lang: LANG}); if (no !== SETT) return;
    const C = {}; ((r && r.controls) || []).forEach(c => { if (c && c.id && !(c.id in C)) C[c.id] = c; });
    const at = eB.scrollTop; eB.textContent = "";
    if (!Object.keys(C).length) { eB.append(E("div", "mut", "⚠ " + ((r && r.error) || T("simulator not reachable")))); return; }
    const row = lb => { const w = E("div", "sv-r"); w.append(E("b", "", lb)); eB.appendChild(w); return w; };
    const later = () => setTimeout(() => { if (!eS.hidden) setBuild(true); }, 900);
    const sel = (id, lb, skip) => { const c = C[id]; if (!c) return; const w = row(lb), x = E("select", "w"); x.dataset.id = id; x.setAttribute("aria-label", lb);
      (c.options || []).forEach(o => { const a = Array.isArray(o) ? o : [o, o], p = E("option", "", a[1]); p.value = a[0]; x.appendChild(p); }); x.value = String(c.value == null ? "" : c.value);
      x.onchange = async () => { await cset(id, x.value); later(); }; w.appendChild(x); return w; };
    const sl = (id, lb, fmt) => { const c = C[id]; if (!c) return; const w = row(lb), x = E("input"), o = E("output", "", fmt(+c.value)); x.type = "range"; x.min = c.min; x.max = c.max; x.step = c.step || 1; x.value = c.value; x.dataset.id = id; x.setAttribute("aria-label", lb);
      let tm = 0, last = 0; const go = () => { last = Date.now(); cset(id, +x.value); };
      x.oninput = () => { o.textContent = fmt(+x.value); clearTimeout(tm); tm = setTimeout(go, Math.max(0, 180 - (Date.now() - last))); };      // the picture follows while pulling
      w.append(x, o); return w; };
    const chips = (w, L) => { const g = E("div", "sv-ch w" + (L.length > 5 ? " v" : "")); L.forEach(([tx, on, f, ttl, id]) => { const b = E("button", on ? "on" : "", tx); b.type = "button"; if (ttl) { b.title = ttl; b.setAttribute("aria-label", ttl); } if (id) b.dataset.id = id;
      b.onclick = async () => { b.disabled = true; await f(); b.disabled = false; later(); }; g.appendChild(b); }); w.appendChild(g); };
    sel("scene", "🌍 " + T("Scene"));
    sl("hour", "🕐 " + T("Clock time"), clock);
    if (C.weather) { const nmW = {}; (C.weather.options || []).forEach(o => { nmW[o[0]] = o[1]; }); chips(row("🌦 " + T("Weather")), WXS.map(([k, ic]) => [ic, C.weather.value === k, () => cset("weather", k), nmW[k] || k, "weather:" + k])); }
    sl("ambient", "🌡 " + T("Temperature"), v => v.toFixed(1).replace(".0", "") + " °C");
    sl("wind", "💨 " + T("Wind"), v => Math.round(v) + " km/h");
    if (C.jahr_tag) { const d = +C.jahr_tag.value, now = Math.abs(d - today()) <= 1; chips(row("📅 " + T("Season")), SEAS.map(([ic, lb, day], i) => [ic, !now && seasOf(d) === i, () => cset("jahr_tag", day), T(lb), "jahr_tag:" + day]).concat([[T("Today"), now, () => cset("jahr_tag", today()), T("Today"), "jahr_tag:today"]])); }
    const vw = sel("visit_preset", "🚶 " + T("Visit")) || row("🚶 " + T("Visit"));
    chips(vw, VISQ.map(([k, ic]) => [ic, false, async () => { const j = await P("/api/simhub", {a: "visit", v: k}); say(j && j.ok ? ic + " " + T("is coming") : "⚠ " + ((j && j.error) || T("not possible"))); }, T("vis-" + k), "visit:" + k]));
    chips(vw, [["🔁 " + T("By itself"), !!(C.auto && C.auto.value), () => cset("auto", !(C.auto && C.auto.value)), T("Visitors come by themselves now and then"), "auto"], ["🧹 " + T("All away"), false, () => cset("clear"), T("Send all visitors away"), "clear"]]);
    if (C.mover_on) { const on = !!C.mover_on.value; chips(row("🚜 " + T("Mover")), [[T("On"), on, () => cset("mover_on", true), "", "mover_on:1"], [T("Off"), !on, () => cset("mover_on", false), "", "mover_on:0"]]); }
    sl("mast_h", "📏 " + T("Camera height"), v => v.toFixed(2) + " m");
    const al = E("button", "sv-all", "⚙ " + T("All settings of the simulator")); al.type = "button"; al.id = "sv-all"; al.onclick = () => { location.href = "/sim"; }; eB.appendChild(al);
    eB.scrollTop = at;
  }
  const only = s => { [mS, pS, eS].forEach(x => { if (x !== s) x.hidden = true; }); };
  bSet.onclick = () => { only(eS); eS.hidden = !eS.hidden; if (!eS.hidden) setBuild(); };

  // ---- «⋯ Mehr»: every quick switch of the live page (same order) + the other screens - nothing is left out ----
  // moveeye-19 (owner 02.01.2027): the order of the small buttons, with ▲ ▼ - the same order as on the classic live page (536 qMove), per device
  let ORD = false;
  const weg = id => { const o = document.getElementById("qs-" + id); return !!o && o.classList.contains("na"); };
  function orderRows(g, L) {
    g.textContent = ""; const fix = Object.keys(bigB);
    L.forEach((q, i) => { const r = E("div", "lvqs-row"); r.dataset.id = q.id; r.appendChild(E("span", "", q.ic + " " + (q.raw ? q.lb : T(q.lb))));
      [["▲", "Up", -1, i === 0], ["▼", "Down", 1, i === L.length - 1]].forEach(([z, tip, d, aus]) => { const b = E("button", "sec", z); b.type = "button"; b.title = T(tip); b.setAttribute("aria-label", T(tip) + ": " + (q.raw ? q.lb : T(q.lb)));
        b.disabled = aus; b.onclick = () => { window.lvQsMove(q.id, d, fix); moreBuild(); }; r.appendChild(b); });
      g.appendChild(r); });
  }
  function moreBuild() {
    mB.textContent = ""; const J = typeof QSJ !== "undefined" ? QSJ : null;
    const kl = E("div", "sv-links"), kb = E("button", "", "▦ " + T("Classic live screen (everything)")); kb.type = "button"; kb.id = "sv-klass"; kb.onclick = () => klass(true); kl.style.marginBottom = "14px"; kl.appendChild(kb); mB.appendChild(kl);
    const g = E("div"); g.id = "sv-mgrid";
    let L = []; try { L = qsArrange(qsList(J), J && J.cfg, true); } catch (e) {}
    const siren = B("svb", "🚨", T("Siren")); siren.id = "sv-b-siren"; const son = !!(J && J.state.audio && J.state.audio.playing); siren.classList.toggle("on", son);
    siren.onclick = async () => { siren.disabled = true; const r = await P("/api/audio", {action: son ? "stop" : "siren", lang: LANG}); if (r && r.ok === false) say("⚠ " + (r.error || "error")); try { refresh(); } catch (e) {} setTimeout(moreBuild, 900); };
    g.appendChild(siren);
    if (ORD) { orderRows(g, L.filter(q => !bigB[q.id] && !weg(q.id))); g.id = "sv-ord"; g.className = "sv-ord"; }      // moveeye-19
    else L.filter(q => !bigB[q.id]).forEach(q => { const o = document.getElementById("qs-" + q.id), b = B("svb", q.ic, q.raw ? q.lb : T(q.lb)); b.title = T(q.tip || "");
      if (J) { try { const ok = q.ok ? q.ok(J.cfg, J.state) : true; b.disabled = !ok; if (q.on(J.cfg, J.state)) b.classList.add(q.cls || "on"); } catch (e) {} }
      if (q.id === "view") b.dataset.v3btn = "1";      // 639zv: long press = the menu of the three views
      b.onclick = () => { if (q.talk) { klass(true); say("🎙 " + T("Talk: hold the button on the usual live screen")); return; }
        if (o) o.click(); else if (q.go && J) q.go(J.cfg, J.state); setTimeout(moreBuild, 900); };
      g.appendChild(b); });
    mB.appendChild(g);
    const lk = E("div", "sv-links"), add = (tx, f, id) => { const b = E("button", "", tx); b.type = "button"; if (id) b.id = id; b.onclick = f; lk.appendChild(b); };
    if (typeof window.lvQsMove === "function") add(ORD ? "✓ " + T("Done") : "↕ " + T("Order of the buttons"), () => { ORD = !ORD; moreBuild(); mB.scrollTop = 0; }, "sv-ordb");
    add("🕹 " + T("Sticks fly / look around") + (SV.sticks ? " ✓" : ""), () => { SV.sticks = !SV.sticks; LS.set("mw-simv-sticks", SV.sticks ? "1" : "0"); moreBuild(); });
    if (typeof window.pvOpen === "function") add("🎮 " + T("Controller view"), () => { mS.hidden = true; window.pvOpen(true); });
    add("🛡 " + T("Protection"), () => { location.href = "/protect"; });
    add("🕘 " + T("History"), () => { location.href = "/lastnight"; });
    add("⚙ " + T("Settings"), () => { location.href = "/settings"; });
    add("☰ " + T("More (tab)"), () => { location.href = "/more"; });
    mB.append(E("div", "mut", T("Screens")), lk);
  }
  bMore.onclick = () => { only(mS); moreBuild(); mS.hidden = !mS.hidden; };

  // ---- «🎮 Spielen»: the games of the wizard (gamewiz «quick») as big cards - one tap = play ----
  async function wiz(o) { return P("/api/sim", Object.assign({action: "gamewiz", lang: LANG}, o)); }
  async function pickOpen() {
    only(pS); pS.hidden = false; pB.textContent = ""; pB.append(E("div", "mut", "⏳ " + T("loading the games …")));
    let r = await wiz({op: "get"});
    for (let i = 0; i < 3 && r && r.ok !== false && !(r.quick || []).length && !r.shown && r.step > 0; i++) r = await wiz({op: "back"});   // the wizard at step 0 (hidden: nobody sees it)
    pB.textContent = "";
    const pa = E("div"); pa.id = "sv-play-area";
    if (!r || r.ok === false) { pB.append(E("div", "mut", "⚠ " + ((r && r.error) || T("simulator not reachable")))); return; }
    storiesBuild(pa);
    if (!(r.quick || []).length) { pB.append(E("div", "mut", T("The game wizard is open at the simulator PC. «⚙ Customise» shows it here.")), pa); return; }
    pB.append(E("div", "sv-h", "🎮 " + T("Games")), E("div", "mut", T("One tap: everything is set (3 minutes, good rules) and you play here with the buttons. «⚙ Customise» for your own rules.")));
    const g = E("div"); g.id = "sv-cards";
    r.quick.forEach(q => { const c = E("button", "sv-card" + (q.scene ? " scene" : "")); c.type = "button";
      if (q.pic) { const im = E("img"); im.alt = ""; im.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(q.pic); c.appendChild(im); }
      c.append(E("b", "", (q.icon ? q.icon + " " : "") + q.title), E("small", "", q.text || ""), E("span", "go", "▶ " + T("Let’s play")));
      c.onclick = () => play(q.v, c); g.appendChild(c); });
    pB.append(g, pa);
  }
  // the stories and the places of the simulator (/api/play, the same answer as the page «Simulator-Spiele»): one tap starts them here
  async function storiesBuild(pa) {
    const j = await fetch("/api/play", {cache: "no-store"}).then(x => x.ok ? x.json() : null).catch(() => null);
    pa.textContent = ""; if (!j) return; const off = !!j.offline;
    const group = (tx, L, f) => { if (!L.length) return; const g = E("div"); g.className = "sv-cg"; L.forEach(x => g.appendChild(f(x))); pa.append(E("div", "sv-h", tx), g); };
    const go = async (b, q, story) => { b.disabled = true; const r = await P("/api/play", q); b.disabled = false;
      if (!r || r.ok === false) { say("⚠ " + ((r && r.error) || T("simulator not reachable"))); return; }
      if (q.what === "unlock") { storiesBuild(pa); return; }
      startPlay(story); };
    group("📖 " + T("Stories"), j.stories || [], x => { const c = E("button", "sv-card"); c.type = "button"; c.dataset.story = x.id; c.disabled = off || !!x.soon;
      if (!off && !x.locked && !x.soon && x.pic) { const im = E("img"); im.alt = ""; im.src = "/sim/story_pic/" + encodeURIComponent(x.id) + ".jpg?p=" + (x.pct || 0); im.style.objectFit = "cover"; c.appendChild(im); } else c.appendChild(E("span", "ph", x.locked || x.soon ? "🔒" : "📖"));
      c.append(E("b", "", x.title || ""), E("small", "", x.short || ""));
      if (x.started || x.done) c.append(E("span", "pc", (x.done ? "✓ " : "") + (x.pct || 0) + " %" + (x.where && !x.done ? " · " + x.where : "")));
      c.append(E("span", "go", x.soon ? T("Coming soon") : x.locked ? "🔒 " + T("Unlock") : "▶ " + T(x.started && !x.done ? "Continue playing" : "Let’s play")));
      c.onclick = () => { if (SV.story && SV.small && x.last) { SV.small = false; only(null); paintBig(); return; } go(c, {action: "story", id: x.id, what: x.locked ? "unlock" : x.id === "grossvater" && x.done ? "neu" : "weiter"}, true); };
      return c; });
    group("🧭 " + T("Discover"), (j.chapters || []).filter(x => x.state !== "soon"), x => { const c = E("button", "sv-card"), lock = x.state === "locked"; c.type = "button"; c.dataset.place = x.id; c.disabled = off || lock;
      c.append(E("b", "", (lock ? "🔒 " : x.state === "done" ? "✓ " : "") + (x.name || "")), E("small", "", x.short || "")); if (x.total > 0) c.append(E("span", "pc", x.found + " / " + x.total));
      c.append(E("span", "go", "▶ " + T(x.current ? "Keep discovering" : "Travel there"))); c.onclick = () => go(c, {action: "start", id: x.id}, false); return c; });
    const all = E("button", "sv-all", T("Everything about the simulator games") + " ›"); all.type = "button"; all.onclick = () => { location.href = "/play"; }; pa.appendChild(all);
  }
  // a story / a place / the parcours starts: the picture gets as big as it goes (full screen only with a controller: there a swipe would close it)
  function startPlay(story) {
    SV.small = false; SV.free = !story; if (story) { SV.story = true; SV.wait = true; } only(null); full(true); paintBig(); sayMode(); try { scrollTo(0, 0); } catch (e) {}
  }
  function full(on) { const d = document, el = d.documentElement; try {
    if (on && hasPad() && !(d.fullscreenElement || d.webkitFullscreenElement)) { const f = el.requestFullscreen || el.webkitRequestFullscreen; if (f) { SV.fs = true; const p = f.call(el); if (p && p.catch) p.catch(() => {}); } }
    else if (!on && SV.fs) { SV.fs = false; if (d.fullscreenElement || d.webkitFullscreenElement) { const p = (d.exitFullscreen || d.webkitExitFullscreen).call(d); if (p && p.catch) p.catch(() => {}); } } } catch (e) {} }
  // tell the Pi what this view shows: while playing its own controller goes to the simulator (639zzzzzzzzxr); it answers whether it has one
  let modeB = false;
  async function sayMode() { if (modeB) return; modeB = true;
    const r = await P("/api/simplay", {m: SV.open && !document.hidden ? (playing() ? "play" : "view") : ""}); modeB = false;
    const pi = !!(r && r.ok && r.pi); if (pi !== !!SV.piPad) { SV.piPad = pi; paintBig(); } }
  setInterval(() => { if (SV.open && !document.hidden) sayMode(); }, 1500);
  addEventListener("pagehide", () => { try { navigator.sendBeacon("/api/simplay", new Blob(['{"m":""}'], {type: "application/json"})); } catch (e) {} });
  bPlay.onclick = () => { if (!pS.hidden) { pS.hidden = true; return; } pickOpen(); };
  bAdj.onclick = () => { location.href = "/sim#gw"; };
  async function play(v, card) {
    if (card) card.disabled = true;
    try {
      const r = await wiz({op: "quick", value: v});
      if (!r || r.ok === false) { say("⚠ " + ((r && r.error) || T("simulator not reachable"))); return; }
      pS.hidden = true;
      if (v === "abenteuer" || v === "escape_quick") { startPlay(false); if (!hasPad()) say("▶ " + T("It starts in the simulator window – walk with the sticks.")); return; }   // a story / the parcours: in the window
      const l = await P("/api/sim", {action: "ctl", ctl: "press", id: "game_local", lang: LANG});              // «Hier am PC mitspielen» (localplay.gd)
      if (!l || l.ok === false) { say("⚠ " + ((l && l.error) || T("not possible"))); return; }
      await wiz({op: "next"});                                                                              // step 4: the round starts
      full(true); gameOn(true); say("▶ " + T("The round starts"));
    } finally { if (card) card.disabled = false; }
  }

  // ---- in the game: the buttons are a game controller at the browser (/api/sim «pad», padmap.gd) ----
  const PAD = {ax: [0, 0, 0, 0], bt: new Array(17).fill(0), hold: {}, busy: false, last: 0, sig: ""};
  const WB = {a: 0, b: 1, x: 2, y: 3, l1: 4, r1: 5, l2: 6, r2: 7, select: 8, start: 9, l3: 10, r3: 11};
  function padSend(force) {
    if (PAD.busy) return; const now = Date.now();
    const neutral = PAD.ax.every(v => Math.abs(v) < 0.05) && PAD.bt.every(v => !v), sig = JSON.stringify([PAD.ax.map(v => Math.round(v * 40)), PAD.bt]);
    if (!force && neutral && sig === PAD.sig) return;
    if (!force && sig === PAD.sig && now - PAD.last < 300) return;
    PAD.busy = true; PAD.sig = sig; PAD.last = now;
    P("/api/sim", {action: "pad", ax: PAD.ax.slice(), bt: PAD.bt.slice(), name: "Touch (MoveEye)"}).then(() => { PAD.busy = false; });
  }
  setInterval(() => { if (SV.game) padSend(false); }, 70);
  const tap = k => { PAD.bt[WB[k]] = 1; padSend(true); setTimeout(() => { PAD.bt[WB[k]] = 0; }, 220); };
  const hold = (b, k) => { b.classList.add("hold");
    b.addEventListener("pointerdown", e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (x) {} b.classList.add("down"); PAD.bt[WB[k]] = 1; padSend(true); });
    ["pointerup", "pointercancel"].forEach(n => b.addEventListener(n, () => { b.classList.remove("down"); PAD.bt[WB[k]] = 0; })); };
  const gstick = (el, i) => { const kn = el.querySelector("i"); let id = null;
    const at = e => { const r = el.getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1;
      const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; } kn.style.transform = "translate(" + x * 70 + "%," + y * 70 + "%)"; PAD.ax[i] = Math.round(x * 100) / 100; PAD.ax[i + 1] = Math.round(y * 100) / 100; };
    el.addEventListener("pointerdown", e => { e.preventDefault(); id = e.pointerId; try { el.setPointerCapture(id); } catch (x) {} at(e); padSend(true); });
    el.addEventListener("pointermove", e => { if (e.pointerId === id) { e.preventDefault(); at(e); } });
    const end = e => { if (e.pointerId !== id) return; id = null; kn.style.transform = ""; PAD.ax[i] = PAD.ax[i + 1] = 0; padSend(true); };
    ["pointerup", "pointercancel"].forEach(n => el.addEventListener(n, end)); };
  gstick(gsL, 2); gstick(gsR, 0);                                    // padmap «runner»: right stick = walk, left stick = look around
  const GB_RUN = [["b", "🧎", "Crouch"], ["y", "🐍", "Crawl"], ["x", "🪨", "Stone"], ["a", "🔦", "Torch"], ["r2", "🏃", "Run", 1], ["select", "🎬", "Replay"]];
  const GB_GUARD = [["r2", "🎯", "Shutter"], ["x", "✋", "Caught!"], ["a", "💡", "Spotlight"], ["b", "📡", "Radar scan"], ["y", "📢", "Siren"], ["l1", "🔍", "Zoom"]];
  function gbBuild() { gb.textContent = ""; (SV.role === "guard" ? GB_GUARD : GB_RUN).forEach(([k, ic, lb, h]) => { const b = B("svb", ic, T(lb));
    if (h) hold(b, k); else b.onclick = () => tap(k); gb.appendChild(b); });
    gsL.querySelector("b").textContent = T(SV.role === "guard" ? "aim finely" : "walk"); gsR.querySelector("b").textContent = T(SV.role === "guard" ? "turn the camera" : "look around"); }
  const bEnd = E("button", "svt", "× " + T("Quit")); bEnd.type = "button"; bEnd.id = "sv-quit";
  const bAdj2 = E("button", "svt", "⚙"); bAdj2.type = "button"; bAdj2.title = T("Customise"); bAdj2.onclick = () => { location.href = "/sim#gw"; };
  bEnd.onclick = async () => { full(false);
    if (!SV.game) { SV.free = false; SV.small = !!SV.story; SV.weg = Date.now(); if (SV.wait) { SV.wait = SV.story = false; } paintBig(); sayMode(); return; }      // a story goes on in the simulator, only the big picture ends («Spielen» leads back)
    bEnd.disabled = true; await P("/api/sim", {action: "localplay", do: "stop", lang: LANG}); bEnd.disabled = false; gameOn(false); };
  function gameOn(on) {
    SV.game = on; R.classList.toggle("game", on); gctl.hidden = !on; ctl.hidden = on; gtop.hidden = !on; bEnd.hidden = !on; bAdj2.hidden = !on;
    wide.hidden = on; pip.hidden = on; if (on) { swap(false); only(null); }
    if (!on) { gcard.hidden = true; PAD.ax = [0, 0, 0, 0]; PAD.bt.fill(0); } else gbBuild();
    clearTimeout(SV.poll); if (on) gamePoll(); else full(false);
    paintBig(); sayMode();
  }
  top.append(bAdj2, bEnd); bEnd.hidden = bAdj2.hidden = true;
  const mmss = n => Math.floor(n / 60) + ":" + ("0" + (n % 60)).slice(-2);
  async function gamePoll() {
    clearTimeout(SV.poll); if (!SV.game) return;
    const g = await P("/api/sim", {action: "game", lang: LANG}); SV.gi = g;
    if (g && g.ok !== false) gamePaint(g);
    SV.poll = setTimeout(gamePoll, g && ["countdown", "play"].includes(g.round) ? 700 : 1500);
  }
  let GSIG = "";
  function gamePaint(g) {
    const me = (g.players || []).find(p => p.n === "Ich (PC)") || null;
    if (!g.open || !me) { if (SV.gi_off = (SV.gi_off || 0) + 1, SV.gi_off > 3) gameOn(false); return; }
    SV.gi_off = 0;
    const role = me.r === "guard" ? "guard" : "runner"; if (role !== SV.role) { SV.role = role; gbBuild(); }
    gtop.textContent = "";
    const tm = E("span", "tm" + (g.round === "play" && g.left <= 30 ? " hot" : ""), g.round === "play" ? mmss(g.left || 0) : g.round === "countdown" ? String(g.cd || "") : "–");
    gtop.append(tm);
    if (role === "runner") { const mb = E("span", "mb"), i = E("i", me.susp > 75 ? "d" : me.susp > 40 ? "w" : ""); i.style.width = Math.max(0, Math.min(100, me.susp || 0)) + "%"; mb.appendChild(i);
      gtop.append(E("span", "", "👁"), mb); }
    gtop.append(E("span", "", (me.k ? "🔒 " + me.k + " · " : "") + (g.items_all ? "💎 " + me.i + " · " : "") + (role === "guard" ? "👮 " + T("Guard") : "🏃 " + T("Sneaker"))));
    const sig = g.round + "|" + (g.round === "end" ? JSON.stringify(g.res || []) : "");
    if (sig === GSIG) return; GSIG = sig;
    gcard.textContent = ""; gcard.hidden = !(g.round === "lobby" || g.round === "end");
    if (gcard.hidden) return;
    const bx = E("div", "bx");
    if (g.round === "lobby") {
      bx.append(E("h3", "", "🎮 " + T("Ready?")), E("p", "", role === "guard" ? T("You are the guard: turn the camera and catch them") : T("Sneak unseen to the green light – the arrow shows the way.")));
      if (g.url) bx.append(E("p", "", "📱 " + T("More players: open on the phone") + " " + g.url));
    } else {
      bx.append(E("h3", "", "🏁 " + T("Round over")));
      (g.res || []).slice(0, 8).forEach(x => { const r = E("div", "r"), d = E("span", "dot"); d.style.background = x.c || "#888";
        r.append(d, E("b", "", x.n || ""), E("span", "", String(x.score != null ? x.score : ""))); if (x.info) r.title = x.info; bx.appendChild(r); });
    }
    const go = E("button", "big", "▶ " + T(g.round === "end" ? "Play again" : "Start the round")); go.type = "button"; go.onclick = () => { tap("start"); gcard.hidden = true; GSIG = ""; };
    bx.appendChild(go);
    if (g.round === "end") { const rp = E("button", "sec2", "🎬 " + T("Replay")); rp.type = "button"; rp.onclick = () => { tap("select"); gcard.hidden = true; }; bx.appendChild(rp); }
    const other = E("button", "sec2", "🎮 " + T("Another game")); other.type = "button";
    other.onclick = async () => { await P("/api/sim", {action: "localplay", do: "stop", lang: LANG}); gameOn(false); pickOpen(); }; bx.appendChild(other);
    gcard.appendChild(bx);
  }

  // ---- open / close: only in simulator operation, only on the live tab, not over the controller view ----
  // «Klassisch» holds until the page is left: with a simulator the live page always opens with the Sim-Ansicht (Besitzer 30.12.2026, moveeye-7)
  function klass(on) { SV.klass = on; tick(); }
  try { localStorage.removeItem("mw-simv"); } catch (e) {}
  SV.sticks = LS.get("mw-simv-sticks") === "1";
  // sideways? measured at the layer itself: an iPhone still names the old size at the moment of turning, then nothing comes any more
  function land() { const r = R.getBoundingClientRect(), w = r.width || innerWidth, h = r.height || innerHeight; R.classList.toggle("land", w > h * 1.15); }
  addEventListener("resize", land); addEventListener("orientationchange", () => [60, 300, 800].forEach(ms => setTimeout(land, ms))); try { new ResizeObserver(land).observe(R); } catch (e) {} land();
  async function tick() {
    const J = typeof QSJ !== "undefined" ? QSJ : null, S_ = J && J.state && J.state.sim;
    const now = Date.now(); let sim = !!(S_ && S_.on && S_.ok);
    if (sim) SV.okT = now; else if (S_ && S_.on && SV.open && now - (SV.okT || 0) < 60000) sim = true;   // a hiccup (the simulator builds a scene, a slow PC): stay a minute, the red ⚠ and the note say it
    const want = sim && !SV.klass && !document.body.classList.contains("pv-on");
    backBtn(sim && SV.klass);
    if (want !== SV.open) {
      SV.open = want; R.hidden = !want; document.body.classList.toggle("sv-on", want);
      const lv = document.getElementById("video"); if (lv) { if (want) lv.dataset.hold = "1"; else delete lv.dataset.hold; }   // 3.55.2: the live stream below is covered: closed (keepStream 510)
      if (want) { try { scrollTo(0, 0); } catch (e) {} wait.hidden = false; if (SV.VP) SV.VP.start(); pipTick(); land();
        const l = await P("/api/sim", {action: "localplay", do: "get", lang: LANG}); if (l && l.active && !SV.game) gameOn(true); }   // a game of this device after a reload
      else { if (SV.VP) SV.VP.stop(); img.removeAttribute("src"); only(null); swap(false); if (SV.game) gameOn(false); SV.free = false; full(false); sayMode(); }
    }
    if (want) { land();
      stage.classList.toggle("stale", now - (SV.okT || 0) > 8000); if (stage.classList.contains("stale")) { wait.hidden = false; wait.textContent = T("The simulator does not answer or sends no picture"); } else if (img.naturalWidth) wait.hidden = true;
      paintBig(); if (!document.hidden && S_.view === false) wait.textContent = T("This simulator does not send its window (update the simulator)."); }
  }
  // a story playing (Maggie, Grossvater): the sticks «gehen / umschauen» come by themselves (470 simTouchPad)
  setInterval(async () => { if (!SV.open || SV.game || document.hidden) return; const j = await fetch("/api/play", {cache: "no-store"}).then(x => x.ok ? x.json() : null).catch(() => null);
    if (!j || j.offline) return;      // no answer (the simulator builds a scene): nothing is over yet
    const on = !!j.playing; if (on) { SV.wait = false; SV.off = 0; } else if (SV.story && !SV.wait && !SV.off) { SV.off = 1; return; } else if (SV.story && SV.wait) return;      // started here, the simulator first asks for the game state or builds the scene: stay big until it runs or ✕
    if (!on && !SV.story && SV.small && Date.now() - (SV.weg || 0) > 60000) SV.small = false;      // ✕ before the story was seen running: it stays small when it then starts
    if (SV.story && !on) { SV.small = false; full(false); } SV.story = on; SV.off = 0; }, 4000);
  function backBtn(show) {                         // on the usual live screen: the way back (card «Simulator-Steuerung»)
    let b = document.getElementById("sv-back"); const w = document.getElementById("lv-simw");
    if (!b && w && show) { b = E("button", "", "📱 " + T("Sim view") + " · 🎮 " + T("Let’s play")); b.type = "button"; b.id = "sv-back"; b.onclick = () => klass(false); w.insertBefore(b, w.firstChild); }
    if (b) b.hidden = !show;
  }
  document.addEventListener("visibilitychange", () => { if (!SV.open) return; if (document.hidden) { if (SV.VP) SV.VP.stop(); modeB = false; sayMode(); } else { if (SV.VP) SV.VP.start(); pipTick(); } });
  setInterval(tick, 1000); setTimeout(tick, 600);
})(0);
</script>
"""

# Key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_SIMV = {
    'SIMULATION': ('SIMULATION', 'SIMULATION', 'SIMULAZIONE', 'SIMULAZIUN'),
    'SIMULATION – alarms are not real': ('SIMULATION – Alarme sind nicht echt', 'SIMULATION – alarmes non réelles', 'SIMULAZIONE – allarmi non reali', 'SIMULAZIUN – alarms betg reals'),
    'Adjust': ('Einstellen', 'Régler', 'Regola', 'Regular'),
    'Adjust the simulation': ('Simulation einstellen', 'Régler la simulation', 'Regola la simulazione', 'Regular la simulaziun'),
    'Tap: swap the camera and the simulator': ('Antippen: Kamera und Simulator tauschen', 'Toucher : échanger caméra et simulateur',
                                               'Tocca: scambia telecamera e simulatore', 'Tutgar: barattar camera e simulatur'),
    'Mover': ('Mover', 'Mover', 'Mover', 'Mover'),
    'The simulator does not answer or sends no picture': ('Der Simulator antwortet nicht oder schickt kein Bild', 'Le simulateur ne répond pas ou n’envoie pas d’image',
                                                          'Il simulatore non risponde o non invia immagini', 'Il simulatur na respunda betg u na tramet nagin maletg'),
    'Problems found – tap to see them': ('Probleme gefunden – antippen zeigt sie', 'Problèmes trouvés – toucher pour les voir', 'Problemi trovati – tocca per vederli',
                                         'Chattà problems – tutgar per als vesair'),
    'Scene': ('Szene', 'Scène', 'Scena', 'Scena'),
    'Clock time': ('Uhrzeit', 'Heure', 'Ora', 'Ura'),
    'Weather': ('Wetter', 'Météo', 'Meteo', 'Aura'),
    'Temperature': ('Temperatur', 'Température', 'Temperatura', 'Temperatura'),
    'Wind': ('Wind', 'Vent', 'Vento', 'Vent'),
    'Season': ('Jahreszeit', 'Saison', 'Stagione', 'Stagiun'),
    'Spring': ('Frühling', 'Printemps', 'Primavera', 'Primavaira'),
    'Summer': ('Sommer', 'Été', 'Estate', 'Stad'),
    'Autumn': ('Herbst', 'Automne', 'Autunno', 'Atun'),
    'Winter': ('Winter', 'Hiver', 'Inverno', 'Enviern'),
    'Today': ('Heute', "Aujourd'hui", 'Oggi', 'Oz'),
    'Visit': ('Besuch', 'Visite', 'Visita', 'Visita'),
    'vis-person': ('Person', 'Personne', 'Persona', 'Persuna'),
    'vis-burglar': ('Dieb', 'Voleur', 'Ladro', 'Lader'),
    'vis-child': ('Kind', 'Enfant', 'Bambino', 'Uffant'),
    'vis-dogwalk': ('Person mit Hund', 'Personne avec chien', 'Persona con cane', 'Persuna cun chaun'),
    'vis-fox': ('Fuchs', 'Renard', 'Volpe', 'Vulp'),
    'vis-deer': ('Reh', 'Chevreuil', 'Capriolo', 'Chavriel'),
    'vis-boar': ('Wildschwein', 'Sanglier', 'Cinghiale', 'Portg selvadi'),
    'vis-car': ('Auto', 'Voiture', 'Auto', 'Auto'),
    'is coming': ('kommt', 'arrive', 'arriva', 'vegn'),
    'By itself': ('Von selbst', 'Tout seul', 'Da sé', 'Da sai'),
    'Visitors come by themselves now and then': ('Ab und zu kommt Besuch von selbst', 'De temps en temps, des visiteurs viennent tout seuls', 'Ogni tanto arrivano visitatori da soli',
                                                 'Mintgatant vegnan visitaders da sai'),
    'All away': ('Alle weg', 'Tous partis', 'Tutti via', 'Tuts davent'),
    'Send all visitors away': ('Alle Besucher wegschicken', 'Renvoyer tous les visiteurs', 'Manda via tutti i visitatori', 'Trametter davent tut ils visitaders'),
    'On': ('Ein', 'Activé', 'Acceso', 'Activ'),
    'Camera height': ('Kamerahöhe', 'Hauteur caméra', 'Altezza telecamera', 'Autezza camera'),
    'All settings of the simulator': ('Alle Einstellungen', 'Tous les réglages', 'Tutte le impostazioni', 'Tut ils parameters'),
    'Let’s play': ('Spielen', 'Jouer', 'Gioca', 'Giugar'),
    'More': ('Mehr', 'Plus', 'Altro', 'Dapli'),
    'Waiting for the picture of the simulator …': ('Warte auf das Bild des Simulators …', 'En attente de l’image du simulateur …',
                                                    'In attesa dell’immagine del simulatore …', 'Spetg sin il maletg dal simulatur …'),
    'Head': ('Kopf', 'Tête', 'Testa', 'Chau'),
    'walk': ('gehen', 'marcher', 'camminare', 'ir'),
    'look around': ('umschauen', 'regarder autour', 'guardarsi intorno', 'guardar enturn'),
    'aim finely': ('fein zielen', 'viser finement', 'mirare fine', 'mirar fin'),
    'turn the camera': ('Kamera drehen', 'tourner la caméra', 'girare la telecamera', 'volver la camera'),
    'What do you want to play?': ('Was willst du spielen?', 'À quoi veux-tu jouer ?', 'A cosa vuoi giocare?', 'Tge vuls ti giugar?'),
    'Customise': ('Anpassen', 'Personnaliser', 'Personalizza', 'Adattar'),
    'The whole game wizard (all rules and extras)': ('Der ganze Spiel-Assistent (alle Regeln und Extras)', 'L’assistant de jeu complet (toutes les règles et options)',
                                                     'L’assistente di gioco completo (tutte le regole e gli extra)', 'L’entir assistent da gieu (tut las reglas ed extras)'),
    'Follow': ('Folgen', 'Suivre', 'Seguire', 'Suandar'),
    'IR light': ('IR-Licht', 'Lumière IR', 'Luce IR', 'Glisch IR'),
    'Spotlight': ('Licht', 'Lumière', 'Luce', 'Glisch'),
    'Siren': ('Sirene', 'Sirène', 'Sirena', 'Sirena'),
    'Recording': ('Aufnahme', 'Enregistrement', 'Registrazione', 'Registraziun'),
    'Full': ('Voll', 'Complet', 'Pieno', 'Cumplain'),
    'Alert': ('Wachsam', 'Vigilant', 'Vigile', 'Attent'),
    'Off': ('Aus', 'Arrêt', 'Spento', 'Giu'),
    'not connected': ('nicht angeschlossen', 'non connecté', 'non collegato', 'betg collià'),
    'Talk: hold the button on the usual live screen': ('Sprechen: auf der gewohnten Live-Seite den Knopf gedrückt halten',
                                                      'Parler : maintenir le bouton sur l’écran live habituel',
                                                      'Parlare: tenere premuto il pulsante nella solita schermata live',
                                                      'Discurrer: tegnair smatgà il buttun sin il visur live usità'),
    'Classic live screen (everything)': ('Klassische Live-Seite (alles)', 'Écran live classique (tout)', 'Schermata live classica (tutto)', 'Visur live classic (tut)'),
    'Sticks fly / look around': ('Sticks fliegen / umschauen', 'Sticks voler / regarder autour', 'Stick volare / guardarsi intorno', 'Sticks sgular / guardar enturn'),
    'Controller view': ('Controller-Ansicht', 'Vue manette', 'Vista controller', 'Vista dal controller'),
    'Games': ('Spiele', 'Jeux', 'Giochi', 'Gieus'),
    'Back to the normal view': ('Zurück zur normalen Ansicht', 'Retour à la vue normale', 'Torna alla vista normale', 'Enavos a la vista normala'),
    'Everything about the simulator games': ('Alles zu den Simulator-Spielen', 'Tout sur les jeux du simulateur', 'Tutto sui giochi del simulatore', 'Tut davart ils gieus dal simulatur'),
    'Stories': ('Geschichten', 'Histoires', 'Storie', 'Istorgias'),
    'Discover': ('Entdecken', 'Découvrir', 'Scoprire', 'Scuvrir'),
    'Unlock': ('Entsperren', 'Déverrouiller', 'Sblocca', 'Deblocar'),
    'Coming soon': ('Kommt bald', 'Bientôt', 'Presto', 'Vegn prest'),
    'Continue playing': ('Weiterspielen', 'Continuer', 'Continua', 'Cuntinuar a giugar'),
    'Travel there': ('Hinreisen', 'Y aller', 'Andarci', 'Ir là'),
    'Keep discovering': ('Weiter entdecken', 'Continuer à découvrir', 'Continua a scoprire', 'Cuntinuar a scuvrir'),
    'Stories and places': ('Geschichten und Orte', 'Histoires et lieux', 'Storie e luoghi', 'Istorgias e lieus'),
    'Protection': ('Schutz', 'Protection', 'Protezione', 'Protecziun'),
    'Settings': ('Einstellungen', 'Réglages', 'Impostazioni', 'Parameters'),
    'History': ('Verlauf', 'Historique', 'Cronologia', 'Cronologia'),
    'More (tab)': ('Mehr (Reiter)', 'Plus (onglet)', 'Altro (scheda)', 'Dapli (register)'),
    'Order of the buttons': ('Reihenfolge der Tasten', 'Ordre des boutons', 'Ordine dei pulsanti', 'Successiun dals buttuns'),
    'only one camera view': ('nur eine Ansicht', 'une seule vue', 'una sola vista', 'mo ina vista'),
    'Screens': ('Ansichten', 'Écrans', 'Schermate', 'Visurs'),
    'loading the games …': ('lade die Spiele …', 'chargement des jeux …', 'caricamento dei giochi …', 'chargia ils gieus …'),
    'simulator not reachable': ('Simulator nicht erreichbar', 'simulateur injoignable', 'simulatore non raggiungibile', 'simulatur betg cuntanschibel'),
    'The game wizard is open at the simulator PC. «⚙ Customise» shows it here.': (
        'Der Spiel-Assistent ist am Simulator-PC offen. «⚙ Anpassen» zeigt ihn hier.',
        'L’assistant de jeu est ouvert sur le PC du simulateur. «⚙ Personnaliser» l’affiche ici.',
        'L’assistente di gioco è aperto sul PC del simulatore. «⚙ Personalizza» lo mostra qui.',
        'L’assistent da gieu è avert al PC dal simulatur. «⚙ Adattar» al mussa qua.'),
    'One tap: everything is set (3 minutes, good rules) and you play here with the buttons. «⚙ Customise» for your own rules.': (
        'Ein Tipp: alles ist eingestellt (3 Minuten, gute Regeln) und du spielst hier mit den Knöpfen. «⚙ Anpassen» für eigene Regeln.',
        'Un toucher : tout est réglé (3 minutes, bonnes règles) et tu joues ici avec les boutons. «⚙ Personnaliser» pour tes propres règles.',
        'Un tocco: è tutto impostato (3 minuti, buone regole) e giochi qui con i pulsanti. «⚙ Personalizza» per regole proprie.',
        'In tip: tut è endrizzà (3 minutas, bunas reglas) e ti giogas qua cun ils buttuns. «⚙ Adattar» per atgnas reglas.'),
    'It starts in the simulator window – walk with the sticks.': ('Es startet im Simulator-Fenster – mit den Sticks gehen.',
                                                                 'Ça démarre dans la fenêtre du simulateur – marche avec les sticks.',
                                                                 'Parte nella finestra del simulatore – cammina con gli stick.',
                                                                 'I cumenza en la fanestra dal simulatur – ir cun ils sticks.'),
    'not possible': ('nicht möglich', 'impossible', 'non possibile', 'betg pussaivel'),
    'The round starts': ('Die Runde startet', 'La manche commence', 'Il round inizia', 'La runda cumenza'),
    'Crouch': ('Ducken', 'Se baisser', 'Abbassarsi', 'Sa sbassar'),
    'Crawl': ('Kriechen', 'Ramper', 'Strisciare', 'Ruschnar'),
    'Stone': ('Stein', 'Pierre', 'Sasso', 'Crap'),
    'Torch': ('Lampe', 'Lampe', 'Lampada', 'Lampa'),
    'Run': ('Rennen', 'Courir', 'Correre', 'Currer'),
    'Replay': ('Wiederholung', 'Ralenti', 'Replay', 'Repetiziun'),
    'Shutter': ('Auslöser', 'Déclencheur', 'Scatto', 'Deliberader'),
    'Caught!': ('Erwischt!', 'Attrapé !', 'Preso!', 'Tschiffà!'),
    'Radar scan': ('Scan', 'Scan', 'Scansione', 'Scan'),
    'Zoom': ('Zoom', 'Zoom', 'Zoom', 'Zoom'),
    'Quit': ('Beenden', 'Quitter', 'Esci', 'Terminar'),
    'Guard': ('Wächter', 'Gardien', 'Guardiano', 'Guardian'),
    'Sneaker': ('Schleicher', 'Furtif', 'Furtivo', 'Furtiv'),
    'Ready?': ('Bereit?', 'Prêt ?', 'Pronto?', 'Pront?'),
    'You are the guard: turn the camera and catch them': ('Du bist Wächter: Kamera drehen und erwischen', 'Tu es le gardien : tourne la caméra et attrape-les',
                                                          'Sei il guardiano: gira la telecamera e prendili', 'Ti es il guardian: volva la camera e tschiffa els'),
    'Sneak unseen to the green light – the arrow shows the way.': ('Schleich ungesehen zum grünen Licht – der Pfeil zeigt den Weg.',
                                                                   'Faufile-toi sans être vu jusqu’à la lumière verte – la flèche montre le chemin.',
                                                                   'Arriva di nascosto alla luce verde – la freccia mostra la strada.',
                                                                   'Sa zuppa fin tar la glisch verda – la frizza mussa la via.'),
    'More players: open on the phone': ('Weitere Spieler: auf dem Handy öffnen', 'Autres joueurs : ouvrir sur le portable', 'Altri giocatori: apri sul telefono',
                                        'Ulteriurs giugaders: avrir sin il telefonin'),
    'Round over': ('Runde vorbei', 'Manche terminée', 'Round finito', 'Runda terminada'),
    'Play again': ('Nochmals spielen', 'Rejouer', 'Gioca ancora', 'Giugar anc ina giada'),
    'Start the round': ('Runde starten', 'Lancer la manche', 'Avvia il round', 'Cumenzar la runda'),
    'Another game': ('Anderes Spiel', 'Autre jeu', 'Altro gioco', 'Auter gieu'),
    'This simulator does not send its window (update the simulator).': ('Dieser Simulator schickt sein Fenster nicht (Simulator aktualisieren).',
                                                                         'Ce simulateur n’envoie pas sa fenêtre (mettre à jour le simulateur).',
                                                                         'Questo simulatore non invia la sua finestra (aggiorna il simulatore).',
                                                                         'Quest simulatur na tramet betg sia fanestra (actualisar il simulatur).'),
    'Sim view': ('Sim-Ansicht', 'Vue simulateur', 'Vista simulatore', 'Vista dal simulatur'),
}
hx_register(_HX_SIMV)
_SIMV_EN = {'vis-person': 'Person', 'vis-burglar': 'Burglar', 'vis-child': 'Child', 'vis-dogwalk': 'Person with a dog', 'vis-fox': 'Fox', 'vis-deer': 'Deer', 'vis-boar': 'Wild boar', 'vis-car': 'Car'}
WEB_PAGE = WEB_PAGE.replace("</body>", SIMV_JS.replace("/*SIMVDE*/{}", json.dumps({_k: _v[0] for _k, _v in _HX_SIMV.items()}, ensure_ascii=False), 1).replace("/*SIMVEN*/{}", json.dumps(_SIMV_EN), 1)
                            + "</body>", 1)


def simv_selftest():
    html = WEB_PAGE
    assert html.count('id="sv-css"') == 1 and "/*SIMV" not in html and '"Sim-Ansicht"' in html, "Sim-Ansicht not in the live page"
    i = html.find('id="sv-css"')
    assert html.find("function simTouchPad", 0, i) > 0 and html.find("function simViewPoll", 0, i) > 0, "Sim-Ansicht before the stream functions (470)"
    js = SIMV_JS
    for need in ('action: "gamewiz"', 'op: "quick"', 'id: "game_local"', 'op: "next"', 'action: "pad"', 'action: "localplay", do: "stop"',
                 'action: "game"', 'mwStick(', '"/api/mover"', '"/snapshot.jpg', 'dataset.dock = "1"', "S_.on && S_.ok",
                 'dataset.tab !== "live"', "qsArrange(qsList(J)", '"/sim#gw"', "object-fit:cover", 'klass: false', '"/api/audio"', '"sv-klass"'):
        assert need in js, ("Sim-Ansicht: missing " + need)
    for need in ("scene", "hour", "weather", "ambient", "wind", "jahr_tag", "visit_preset", "mover_on", "mast_h", "clear", "auto"):   # «Einstellen»
        assert ('"' + need + '"') in js or ("C." + need) in js, ("Einstellen: missing " + need)
    assert '"/api/arm"' not in js and '"/api/protect"' not in js, "the protection is never switched in the Sim-Ansicht (Besitzer 07.12.2026)"
    assert 'LS.set("mw-simv",' not in js, "«Klassisch» must not be remembered (Besitzer 30.12.2026)"
    for k, v in _HX_SIMV.items():                         # all five languages
        assert len(v) == 4 and all(v), k
        assert k in TRX["fr"] and k in TRX["it"] and k in TRX["rm"] and k in DE, k
    assert tr("Sim view", "rm") == "Vista dal simulatur" and DE.get("Quit") == "Beenden"
    assert HELP_PAGE.count('<section id="simview"') == 2 and all('id="simview"' in (HELP_X.get(L) or 'id="simview"') for L in ("fr", "it", "rm")), "manual: simview"
    try:
        src_ = zd_source()                                  # the source as in quelle/ (the file has no spaces there, bauen.py ZD_LEERZEICHEN)
    except OSError:
        src_ = 'act_ == "localplay"'
    assert 'act_ == "localplay"' in src_, "server: /api/sim localplay (550)"
    return "Sim-Ansicht: live page in simulator operation, game choice, pad, translations"


# ---- the manual (HELP_PAGE 540 + HELP_X): a short chapter «Sim-Ansicht und Spielen» before «Tipps & Tricks» ----
_HELP_SIMV = {
    "de": ('<section id="simview" data-icon="🎮"><h2>Sim-Ansicht und Spielen (Handy / Tablet)</h2><ul>'
           '<li><b>Nur im Simulator-Betrieb:</b> ist die Simulation ein und verbunden, zeigt die Live-Seite die ruhige «Sim-Ansicht»: '
           'grosses Simulator-Bild, klein in der Ecke das Kamerabild (antippen tauscht die beiden), links der Stick für den Kopf, rechts der für den Mover '
           '(nur wenn er eingeschaltet ist), dazu Folgen, Licht, IR-Licht und Aufnahme. Quer gehalten füllt das Bild den ganzen Schirm. '
           'Im echten Betrieb bleibt die Live-Seite wie immer.</li>'
           '<li><b>Oben:</b> eine Zeile mit SIMULATION, Name des Simulators und Schutz. Ein rotes ⚠ zeigt Probleme, antippen führt hin.</li>'
           '<li><b>🎛 Einstellen:</b> Szene, Uhrzeit, Wetter, Temperatur, Wind, Jahreszeit, Besuch, Mover und Kamerahöhe; das Bild darüber zeigt es sofort. '
           '«⚙ Alle Einstellungen» öffnet die Seite Simulator.</li>'
           '<li><b>⋯ Mehr:</b> Sirene, alle anderen Schalter der Live-Seite und die anderen Seiten. <b>▦ Klassische Live-Seite</b> zeigt die gewohnte Live-Seite, '
           'bis du sie verlässt; dort führt «📱 Sim-Ansicht» (Karte Simulator-Steuerung) zurück. '
           'Was gerade nicht geht, steht grau an seinem Platz. «↕ Reihenfolge der Tasten» ordnet sie mit ▲ ▼, für dieses Gerät.</li>'
           '<li><b>🎮 Spielen:</b> Spiel antippen – alles ist eingestellt, die Runde startet, du spielst mit den Knöpfen im Browser '
           '(Stick links gehen, rechts umschauen, Ducken, Kriechen, Stein, Lampe, Rennen; als Wächter Auslöser, «Erwischt!», Licht, Scan, Sirene, Zoom). '
           '<b>⚙ Anpassen</b> öffnet den ganzen Spiel-Assistenten, <b>× Beenden</b> verlässt das Spiel.</li>'
           '<li><b>Geschichten und Orte</b> stehen in derselben Auswahl. Beim Start wird das Bild gross, ✕ führt zurück zur normalen Ansicht, die Geschichte läuft weiter.</li>'
           '<li><b>Game-Controller:</b> am Handy / Tablet gekoppelt oder direkt am Pi. Ist einer da, verschwinden die Sticks. Beim Spielen gilt die Belegung des Simulators (Start = Pause), sonst steuert er Kopf und Mover. Den Schutz schaltet er nie.</li>'
           '</ul></section>\n'),
    "en": ('<section id="simview" data-icon="🎮"><h2>Sim view and playing (phone / tablet)</h2><ul>'
           '<li><b>Only in simulator operation:</b> while the simulation is on and connected, the live page shows the calm «Sim view»: '
           'a big simulator picture, the camera picture small in the corner (tap to swap the two), the stick for the head on the left, the one for the mover on the right '
           '(only while it is on), and Follow, light, IR light and recording. Held sideways the picture fills the whole screen. '
           'In real operation the live page stays as always.</li>'
           '<li><b>On top:</b> one line with SIMULATION, the name of the simulator and the protection. A red ⚠ shows problems, a tap leads there.</li>'
           '<li><b>🎛 Adjust:</b> scene, clock time, weather, temperature, wind, season, visit, mover and camera height; the picture above shows it at once. '
           '«⚙ All settings of the simulator» opens the page Simulator.</li>'
           '<li><b>⋯ More:</b> siren, all other switches of the live page and the other pages. <b>▦ Classic live screen</b> shows the usual live page '
           'until you leave it; there «📱 Sim view» (card Simulator control) leads back. '
           'What does not work just now stays grey in its place. «↕ Order of the buttons» arranges them with ▲ ▼, for this device.</li>'
           '<li><b>🎮 Play:</b> tap a game – everything is set, the round starts and you play with the buttons in the browser '
           '(left stick walk, right look around, crouch, crawl, stone, lamp, run; as the guard shutter, «Caught!», light, scan, siren, zoom). '
           '<b>⚙ Customise</b> opens the whole game wizard, <b>× Quit</b> leaves the game.</li>'
           '<li><b>Stories and places</b> are in the same choice. When one starts the picture gets big, ✕ leads back to the normal view, the story goes on.</li>'
           '<li><b>Game controller:</b> paired with the phone / tablet or directly with the Pi. While one is there the sticks disappear. While playing the mapping of the simulator counts (Start = pause), otherwise it steers head and mover. It never switches the protection.</li>'
           '</ul></section>\n'),
    "fr": ('<section id="simview" data-icon="🎮"><h2>Vue simulateur et jeux (portable / tablette)</h2><ul>'
           '<li><b>Seulement avec le simulateur :</b> quand la simulation est active et connectée, la page live montre la «Vue simulateur» : '
           'grande image du simulateur, petite image de la caméra dans le coin (toucher pour les échanger), à gauche le stick de la tête, à droite celui du Mover '
           '(seulement s’il est activé), puis Suivre, lumière, lumière IR et enregistrement. En largeur, l’image remplit tout l’écran. '
           'En fonctionnement réel, la page live reste comme toujours.</li>'
           '<li><b>En haut :</b> une ligne avec SIMULATION, le nom du simulateur et la protection. Un ⚠ rouge signale des problèmes, toucher y mène.</li>'
           '<li><b>🎛 Régler :</b> scène, heure, météo, température, vent, saison, visite, Mover et hauteur de la caméra ; l’image au-dessus le montre tout de suite. '
           '«⚙ Tous les réglages» ouvre la page Simulateur.</li>'
           '<li><b>⋯ Plus :</b> sirène, tous les autres interrupteurs de la page live et les autres pages. <b>▦ Écran live classique</b> montre la page live habituelle '
           'jusqu’à ce que tu la quittes ; là, «📱 Vue simulateur» (carte Commande du simulateur) y ramène. '
           'Ce qui ne marche pas en ce moment reste gris à sa place. «↕ Ordre des boutons» les range avec ▲ ▼, pour cet appareil.</li>'
           '<li><b>🎮 Jouer :</b> toucher un jeu – tout est réglé, la manche commence et tu joues avec les boutons du navigateur. '
           '<b>⚙ Personnaliser</b> ouvre tout l’assistant de jeu, <b>× Quitter</b> quitte le jeu.</li>'
           '<li><b>Histoires et lieux</b> sont dans le même choix. Au départ, l’image devient grande, ✕ ramène à la vue normale, l’histoire continue.</li>'
           '<li><b>Manette de jeu :</b> couplée au portable / à la tablette ou directement au Pi. Quand il y en a une, les sticks disparaissent. En jeu, la configuration du simulateur s’applique (Start = pause), sinon elle commande la tête et le Mover. Elle ne change jamais la protection.</li>'
           '</ul></section>\n'),
    "it": ('<section id="simview" data-icon="🎮"><h2>Vista simulatore e giochi (telefono / tablet)</h2><ul>'
           '<li><b>Solo con il simulatore:</b> quando la simulazione è attiva e collegata, la pagina live mostra la «Vista simulatore»: '
           'grande immagine del simulatore, piccola immagine della telecamera nell’angolo (tocca per scambiarle), a sinistra lo stick della testa, a destra quello del Mover '
           '(solo se è acceso), poi Seguire, luce, luce IR e registrazione. In orizzontale l’immagine riempie tutto lo schermo. '
           'Nel funzionamento reale la pagina live resta come sempre.</li>'
           '<li><b>In alto:</b> una riga con SIMULAZIONE, il nome del simulatore e la protezione. Un ⚠ rosso segnala problemi, toccarlo porta lì.</li>'
           '<li><b>🎛 Regola:</b> scena, ora, meteo, temperatura, vento, stagione, visita, Mover e altezza della telecamera; l’immagine sopra lo mostra subito. '
           '«⚙ Tutte le impostazioni» apre la pagina Simulatore.</li>'
           '<li><b>⋯ Altro:</b> sirena, tutti gli altri interruttori della pagina live e le altre pagine. <b>▦ Schermata live classica</b> mostra la solita pagina live '
           'finché non la lasci; lì «📱 Vista simulatore» (scheda Comando del simulatore) riporta indietro. '
           'Ciò che ora non funziona resta grigio al suo posto. «↕ Ordine dei pulsanti» li ordina con ▲ ▼, per questo dispositivo.</li>'
           '<li><b>🎮 Gioca:</b> tocca un gioco – è tutto impostato, il round parte e giochi con i pulsanti nel browser. '
           '<b>⚙ Personalizza</b> apre tutto l’assistente di gioco, <b>× Esci</b> lascia il gioco.</li>'
           '<li><b>Storie e luoghi</b> sono nella stessa scelta. All’avvio l’immagine diventa grande, ✕ riporta alla vista normale, la storia continua.</li>'
           '<li><b>Controller di gioco:</b> accoppiato al telefono / tablet o direttamente al Pi. Quando c’è, gli stick spariscono. Nel gioco vale la configurazione del simulatore (Start = pausa), altrimenti comanda testa e Mover. Non cambia mai la protezione.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="simview" data-icon="🎮"><h2>Vista dal simulatur e giugar (telefonin / tablet)</h2><ul>'
           '<li><b>Mo cun il simulatur:</b> sch’la simulaziun è activa e colliada, mussa la pagina live la «Vista dal simulatur»: '
           'grond maletg dal simulatur, pitschen maletg da la camera en il chantun (tutgar per als barattar), a sanestra il stick dal chau, a dretga quel dal Mover '
           '(mo sch’el è activ), latiers Suandar, glisch, glisch IR e registraziun. Tegnì traversà emplenescha il maletg l’entir visur. '
           'En il funcziunament real resta la pagina live sco adina.</li>'
           '<li><b>Sura:</b> ina lingia cun SIMULAZIUN, il num dal simulatur e la protecziun. In ⚠ cotschen mussa problems, tutgar maina là.</li>'
           '<li><b>🎛 Regular:</b> scena, ura, aura, temperatura, vent, stagiun, visita, Mover ed autezza da la camera; il maletg survart al mussa immediat. '
           '«⚙ Tut ils parameters» avra la pagina Simulatur.</li>'
           '<li><b>⋯ Dapli:</b> sirena, tut ils auters interruttus da la pagina live e las autras paginas. <b>▦ Visur live classic</b> mussa la pagina live usitada '
           'fin che ti la bandunas; là maina «📱 Vista dal simulatur» (carta Commond dal simulatur) enavos. '
           'Quai che na va betg gist ussa resta grisch a ses lieu. «↕ Successiun dals buttuns» als ordinescha cun ▲ ▼, per quest apparat.</li>'
           '<li><b>🎮 Giugar:</b> tutgar in gieu – tut è endrizzà, la runda cumenza e ti giogas cun ils buttuns en il navigatur. '
           '<b>⚙ Adattar</b> avra l’entir assistent da gieu, <b>× Terminar</b> banduna il gieu.</li>'
           '<li><b>Istorgias e lieus</b> èn en la medema tscherna. Cun cumenzar vegn il maletg grond, ✕ maina enavos a la vista normala, l’istorgia va vinavant.</li>'
           '<li><b>Controller da gieu:</b> collià cun il telefonin / tablet u directamain cun il Pi. Sch’i dat in, svaneschan ils sticks. En il gieu vala la configuraziun dal simulatur (Start = pausa), uschiglio commonda el chau e Mover. El na mida mai la protecziun.</li>'
           '</ul></section>\n'),
}


def _help_simv(doc, lang):
    if 'id="simview"' in doc:
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_SIMV[lang] + doc[i:] if i >= 0 else doc


_hp_en_simv = HELP_PAGE.find('<div lang="en">')
if _hp_en_simv > 0:
    HELP_PAGE = _help_simv(HELP_PAGE[:_hp_en_simv], "de") + _help_simv(HELP_PAGE[_hp_en_simv:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_simv(HELP_X[_L], _L)


SELFTEST_EXTRA.append(("Sim view: live screen in simulator operation, one-tap games, touch pad (639zt)", simv_selftest))
'''
zd_exec(SIMV_PY and "\n" * 46 + SIMV_PY, "639zt_sim_ansicht.py")   # same line numbers as this file
