#@ MoveEye – Teil 639zzzzw_host_testen: «Testen» auf der Homepage – Simulator und MoveEye in EINER Seite (/demo/testen), nur im Host-Modus: Ansichten Geteilt / Handy im Bild / Klein, «besetzt» mit Warten, Ausweg auf zwei Fenster. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: ht_page() (/testen), HT_TX (Texte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/host_demo_test.py, werkzeuge/host_testen_test.py
#@ Entscheide: Eine Seite statt zwei Fenster, startet immer mit «Geteilt», der Erste testet ungestört (Besitzer 24.12.2026, 10:42 / 11:08 / 11:35)
# ----------------------------------------------------------------------------
# Besitzer (24.12.2026): MoveEye and the browser simulator needed two visible windows (a covered simulator tab draws nothing). This page
#   shows both at once. MoveEye itself delivers it (/demo/testen): a fixed page of the web space may be sandboxed and could not frame
#   MoveEye (frame-ancestors 'self'); that protection stays as it is.
#   * The frames are never moved in the page or hidden (that would load them again / stop the simulator) - every view is only CSS;
#     the small ones are drawn at a normal size and scaled down.
#   * «Split»: the handle snaps in at the edge (Besitzer 24.12.2026, 18:34): one window is shut, the handle stays at the edge, dragging
#     or tapping opens «Split» again. The shut window goes on: it keeps half the stage and lies BEHIND the other one (a frame that is
#     hidden, empty or outside the page is stopped by the browser and MoveEye would get no picture).
#   * The seat (HOST_SEAT, 639zzzzw_host_demo): first «look», the simulator is loaded only with the seat.
#   * The × has the id mw-back: then 340 puts no «✕ Zurück» of its own over the simulator.
#   * Nothing hangs: a blocked frame, no line after HT_SLOW s, or a page the phone threw away for lack of memory (the mark in
#     sessionStorage is still there) -> a clear note with buttons: simulator alone, two windows (the way before), try again.
# ----------------------------------------------------------------------------
HT_TX = {
    "Test MoveEye": ("MoveEye testen", "Tester MoveEye", "Prova MoveEye", "Empruvar MoveEye"),
    "Split": ("Geteilt", "Partagé", "Diviso", "Dividì"),
    "Phone in picture": ("Handy im Bild", "Téléphone", "Telefono", "Telefonin"),
    "Small": ("Klein", "Petit", "Piccolo", "Pitschen"),
    "Simulator": ("Simulator", "Simulateur", "Simulatore", "Simulatur"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "View": ("Ansicht", "Affichage", "Vista", "Vista"),
    "Move the dividing line": ("Trennlinie verschieben", "Déplacer la séparation", "Sposta la linea divisoria", "Spustar la lingia da separaziun"),
    "Open both windows again": ("Beide Fenster wieder öffnen", "Rouvrir les deux fenêtres", "Riapri tutte e due le finestre", "Avrir puspè omaduas fanestras"),
    "Only MoveEye": ("Nur MoveEye", "MoveEye seul", "Solo MoveEye", "Mo MoveEye"),
    "Move the phone": ("Handy verschieben", "Déplacer le téléphone", "Sposta il telefono", "Spustar il telefonin"),
    "Phone larger / smaller": ("Handy grösser / kleiner", "Agrandir / réduire le téléphone", "Telefono più grande / più piccolo", "Telefonin pli grond / pli pitschen"),
    "Fold away": ("Wegklappen", "Replier", "Riduci", "Serrar ensemen"),
    "Show the phone": ("Handy zeigen", "Afficher le téléphone", "Mostra il telefono", "Mussar il telefonin"),
    "Swap": ("Tauschen", "Échanger", "Scambia", "Stgamiar"),
    "First step: open «Visit» in the simulator and let somebody come. MoveEye shows what it sees.": (
        "Erster Schritt: Öffne im Simulator «Besuch» und lass jemanden kommen. MoveEye zeigt, was es sieht.",
        "Premier pas : ouvre «Visite» dans le simulateur et fais venir quelqu’un. MoveEye montre ce qu’il voit.",
        "Primo passo: apri «Visita» nel simulatore e fai arrivare qualcuno. MoveEye mostra quello che vede.",
        "Emprim pass: avra «Visita» en il simulatur e lascha vegnir insatgi. MoveEye mussa tge ch’el vesa."),
    "OK": ("OK", "OK", "OK", "OK"),
    "The simulator is loading (about 80 MB) and connects by itself.": (
        "Der Simulator lädt (rund 80 MB) und verbindet sich von selbst.", "Le simulateur se charge (env. 80 Mo) et se connecte tout seul.",
        "Il simulatore si carica (circa 80 MB) e si collega da solo.", "Il simulatur vegn chargià (var 80 MB) e sa collia da sez."),
    "Somebody is testing": ("Besetzt", "Occupé", "Occupato", "Occupà"),
    "Somebody is testing right now. You can wait – at the latest after {m} minutes it is your turn.": (
        "Gerade testet jemand. Du kannst warten, spätestens nach {m} Minuten bist du dran.",
        "Quelqu’un teste en ce moment. Tu peux attendre : ton tour vient au plus tard après {m} minutes.",
        "In questo momento qualcuno sta provando. Puoi aspettare: tocca a te al più tardi dopo {m} minuti.",
        "Gist emprova insatgi. Ti pos spetgar, il pli tard suenter {m} minutas es ti vi da la retscha."),
    "Wait": ("Warten", "Attendre", "Aspetta", "Spetgar"),
    "Do not wait": ("Nicht warten", "Ne pas attendre", "Non aspettare", "Betg spetgar"),
    "You are waiting: place {n}, at most {m} more minutes. Leave this page open, it starts by itself.": (
        "Du wartest: Platz {n}, höchstens noch {m} Minuten. Lass diese Seite offen, es startet von selbst.",
        "Tu attends : place {n}, encore {m} minutes au plus. Laisse cette page ouverte, ça démarre tout seul.",
        "Stai aspettando: posto {n}, al massimo ancora {m} minuti. Lascia aperta questa pagina, parte da solo.",
        "Ti spetgas: plaz {n}, il pli bler anc {m} minutas. Lascha averta questa pagina, i cumenza da sez."),
    "Too many people are waiting. Please try again later.": (
        "Es warten schon zu viele. Bitte versuch es später nochmals.", "Trop de personnes attendent déjà. Réessaie plus tard.",
        "Troppe persone stanno già aspettando. Riprova più tardi.", "Memia blers spetgan gia. Emprova anc ina giada pli tard."),
    "Only {s} seconds left, then it is the next visitor’s turn.": (
        "Noch {s} Sekunden, dann ist der nächste Besucher dran.", "Encore {s} secondes, puis c’est au visiteur suivant.",
        "Ancora {s} secondi, poi tocca al prossimo visitatore.", "Anc {s} secundas, lura è il proxim visitader vi da la retscha."),
    "Thank you for testing": ("Danke fürs Testen", "Merci d’avoir testé", "Grazie per aver provato", "Grazia per empruvar"),
    "It is the next visitor’s turn now. You can queue again.": (
        "Jetzt ist der nächste Besucher dran. Du kannst dich wieder anstellen.", "C’est au visiteur suivant. Tu peux te remettre dans la file.",
        "Ora tocca al prossimo visitatore. Puoi rimetterti in fila.", "Ussa è il proxim visitader vi da la retscha. Ti pos turnar en la colonna."),
    "Queue again": ("Wieder anstellen", "Se remettre dans la file", "Rimettiti in fila", "Turnar en la colonna"),
    "Simulator only": ("Nur Simulator", "Simulateur seul", "Solo simulatore", "Mo simulatur"),
    "Two windows": ("Zwei Fenster", "Deux fenêtres", "Due finestre", "Duas fanestras"),
    "Try again": ("Nochmals versuchen", "Réessayer", "Riprova", "Empruvar anc ina giada"),
    "Keep waiting": ("Weiter warten", "Continuer d’attendre", "Continua ad aspettare", "Spetgar vinavant"),
    "Not enough memory": ("Zu wenig Speicher", "Mémoire insuffisante", "Memoria insufficiente", "Memia pauca memoria"),
    "Both together are too much for this device. Please test on a PC or iPad, or open only the simulator.": (
        "Beides zusammen ist für dieses Gerät zu viel. Bitte am PC oder iPad testen oder nur den Simulator öffnen.",
        "Les deux ensemble, c’est trop pour cet appareil. Teste sur un PC ou un iPad, ou ouvre seulement le simulateur.",
        "Tutti e due insieme sono troppo per questo dispositivo. Prova su un PC o iPad, oppure apri solo il simulatore.",
        "Tuts dus ensemen èn memia bler per quest apparat. Emprova sin in PC u iPad, u avra mo il simulatur."),
    "It does not work in one window": ("In einem Fenster geht es nicht", "Ça ne marche pas dans une seule fenêtre", "In una sola finestra non funziona",
                                       "En ina fanestra na vai betg"),
    "The web server does not allow showing both together. Use two windows side by side.": (
        "Der Webserver erlaubt nicht, beides zusammen zu zeigen. Nimm zwei Fenster nebeneinander.",
        "Le serveur web ne permet pas d’afficher les deux ensemble. Utilise deux fenêtres côte à côte.",
        "Il server web non permette di mostrare tutti e due insieme. Usa due finestre affiancate.",
        "Il server da web na permetta betg da mussar tuts dus ensemen. Dovra duas fanestras ina sper l’autra."),
    "The simulator does not connect": ("Der Simulator verbindet sich nicht", "Le simulateur ne se connecte pas", "Il simulatore non si collega",
                                       "Il simulatur na sa collia betg"),
    "It is taking longer than usual. With a slow line just keep waiting.": (
        "Es dauert länger als sonst. Bei langsamer Leitung einfach weiter warten.",
        "Ça prend plus de temps que d’habitude. Avec une connexion lente, continue simplement d’attendre.",
        "Ci vuole più tempo del solito. Con una linea lenta continua semplicemente ad aspettare.",
        "I dura pli ditg che normal. Cun ina lingia plauna simplamain spetgar vinavant."),
    "MoveEye does not answer": ("MoveEye antwortet nicht", "MoveEye ne répond pas", "MoveEye non risponde", "MoveEye na respunda betg"),
    "Please check your internet connection. This page keeps trying by itself.": (
        "Bitte prüf deine Internetverbindung. Die Seite versucht es von selbst weiter.",
        "Vérifie ta connexion internet. La page réessaie toute seule.",
        "Controlla la connessione a internet. La pagina continua a provare da sola.",
        "Controllescha tia colliaziun d’internet. La pagina emprova da sez vinavant."),
    "MoveEye opens in a second window. Put both side by side, the simulator must stay visible.": (
        "MoveEye öffnet sich in einem zweiten Fenster. Leg beide nebeneinander, der Simulator muss sichtbar bleiben.",
        "MoveEye s’ouvre dans une deuxième fenêtre. Place-les côte à côte, le simulateur doit rester visible.",
        "MoveEye si apre in una seconda finestra. Affiancale: il simulatore deve restare visibile.",
        "MoveEye s’avra en ina segunda fanestra. Metta omaduas ina sper l’autra, il simulatur sto restar visibel."),
}
hx_register(HT_TX)
HT_SLOW = 100                       # s without a line of the simulator until the page offers another way

HT_PAGE = r"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MoveEye</title><meta name="robots" content="noindex">
<style>
:root{--bg:#0a0e14;--card:#161d28;--line:#2a3443;--fg:#eef2f7;--mut:#a5b0be;--acc:#3b8cff;--ok:#38c172;--warn:#f0a030}
*{box-sizing:border-box}
[hidden]{display:none!important}
html,body{margin:0;height:100%;overflow:hidden;background:var(--bg);color:var(--fg);font:16px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-text-size-adjust:100%}
body{display:flex;flex-direction:column;height:100dvh;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
button{font:inherit;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
button:focus-visible,a:focus-visible,[tabindex]:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
#bar{flex:none;display:flex;align-items:center;gap:10px;padding:6px 10px}
#bar h1{margin:0;font-size:16px;font-weight:600;white-space:nowrap}
#seg{display:flex;gap:2px;padding:3px;margin:0 auto;border-radius:12px;background:var(--card)}
#seg button{display:flex;align-items:center;gap:7px;min-height:38px;padding:0 12px;border:0;border-radius:9px;background:none;color:var(--mut);font-size:14px;white-space:nowrap}
#seg button[aria-pressed=true]{background:#2b3648;color:var(--fg);font-weight:600}
#seg svg{width:20px;height:16px;fill:none;stroke:currentColor;stroke-width:1.7}
#seg svg .f{fill:currentColor;stroke:none}
.x{flex:none;display:grid;place-items:center;width:44px;height:44px;border:0;border-radius:50%;background:var(--card);color:var(--fg);font-size:24px;line-height:1;text-decoration:none}
#note{flex:none;display:flex;align-items:center;gap:12px;margin:0 10px 6px;padding:7px 8px 7px 14px;border-radius:12px;background:var(--card);font-size:14.5px}
#note p{margin:0;flex:1}
#note.w{background:#4a3208}
#note button{min-height:36px;padding:0 14px;border:0;border-radius:9px;background:#2b3648;font-size:14px}
#stage{position:relative;flex:1;min-height:0;overflow:hidden}
.pane{position:absolute;overflow:hidden;background:#05080c}
.pane iframe{position:absolute;left:0;top:0;border:0;transform-origin:0 0;background:#05080c}
.drag iframe{pointer-events:none}
#split{position:absolute;z-index:3;touch-action:none;display:grid;place-items:center;background:var(--bg)}
#split:before{content:"";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)}
#split.v:before{width:44px;height:110px}#split.h:before{width:110px;height:44px}
#split.shut.v:before{height:140px}#split.shut.h:before{width:140px}
#split.first.v:before{left:22px}#split.last.v:before{left:auto;right:0;transform:translateY(-50%)}
#split.first.h:before{top:22px}#split.last.h:before{top:auto;bottom:0;transform:translateX(-50%)}
#split i{position:relative;display:block;border-radius:3px;background:#55627a}
#split.v{cursor:col-resize}#split.v i{width:4px;height:44px}
#split.h{cursor:row-resize}#split.h i{width:44px;height:4px}
#split:hover i,#split:focus-visible i,#split.shut i{background:var(--acc)}
#split.shut.v i{width:8px;height:64px}#split.shut.h i{width:64px;height:8px}#split.shut i{border-radius:4px}
.up{z-index:4;border-radius:16px;box-shadow:0 0 0 1px #3a465a,0 12px 34px rgba(0,0,0,.55)}
#grip,#size{position:absolute;z-index:5;touch-action:none}
#grip{display:flex;align-items:center;height:44px;padding:0 0 0 12px;border-radius:16px 16px 0 0;background:var(--card);cursor:grab;font-size:13px;color:var(--mut)}
#grip span{flex:1;overflow:hidden;white-space:nowrap}
#fold{width:44px;height:44px;border:0;background:none;font-size:20px}
#size{width:44px;height:44px;cursor:nwse-resize;border:0;background:none;padding:0}
#size:after{content:"";position:absolute;right:7px;bottom:7px;width:16px;height:16px;border:solid #fff;border-width:0 3px 3px 0;border-radius:0 0 7px 0;filter:drop-shadow(0 0 2px #000)}
#pill,#swap{position:absolute;z-index:5;border:0}
#pill{right:12px;bottom:12px;min-height:46px;padding:0 18px;border-radius:23px;background:var(--acc);color:#04121f;font-weight:600;box-shadow:0 6px 20px rgba(0,0,0,.5)}
#swap{touch-action:none;border-radius:16px;background:none;padding:0}
#swap span{position:absolute;right:6px;bottom:6px;padding:4px 10px;border-radius:9px;background:rgba(5,8,12,.82);font-size:13px}
#card{position:absolute;inset:0;z-index:9;display:grid;place-items:center;padding:16px;overflow:auto;background:rgba(6,9,14,.88)}
#card div{width:100%;max-width:440px;padding:24px;border-radius:20px;background:var(--card)}
#card h2{margin:0 0 8px;font-size:21px;line-height:1.25}
#card p{margin:0;color:#ccd5e0}
#card nav{display:flex;flex-direction:column;gap:9px;margin-top:20px}
#card nav button{min-height:48px;border:0;border-radius:12px;background:#2b3648;font-weight:600}
#card nav button:first-child{background:var(--acc);color:#04121f}
@media (max-width:720px){#bar h1{display:none}#seg{margin:0;flex:1}#seg button{flex:1;justify-content:center;padding:0 4px;gap:5px;font-size:13px}}
@media (max-width:350px){#seg svg{display:none}}
@media (max-height:480px){#bar{padding:3px 8px}#note{margin-bottom:3px;padding-top:3px;padding-bottom:3px}}
</style></head><body>
<header id="bar"><h1 data-t="Test MoveEye"></h1>
<div id="seg" role="group" data-l="View">
<button type="button" data-v="split"><svg viewBox="0 0 20 16" aria-hidden="true"><rect x="1" y="1" width="18" height="14" rx="2.5"/><path d="M10 1v14"/></svg><span data-t="Split"></span></button>
<button type="button" data-v="phone"><svg viewBox="0 0 20 16" aria-hidden="true"><rect x="1" y="1" width="18" height="14" rx="2.5"/><rect x="11.5" y="4" width="5" height="9" rx="1.2" class="f"/></svg><span data-t="Phone in picture"></span></button>
<button type="button" data-v="small"><svg viewBox="0 0 20 16" aria-hidden="true"><rect x="1" y="1" width="18" height="14" rx="2.5"/><rect x="10.5" y="9" width="6.5" height="4" rx="1" class="f"/></svg><span data-t="Small"></span></button>
</div><a class="x" id="mw-back" href="../" onclick="window.__mwHome=1" data-l="Close">×</a></header>
<div id="note" role="status" hidden><p></p><button type="button" data-t="OK"></button></div>
<main id="stage">
<div class="pane" id="ps"><iframe id="sim" allow="autoplay; fullscreen; gamepad"></iframe></div>
<div class="pane" id="pm"><iframe id="me" title="MoveEye" allow="autoplay; fullscreen; gamepad; clipboard-write"></iframe></div>
<div id="split" role="separator" tabindex="0" data-l="Move the dividing line" hidden><i></i></div>
<div id="grip" data-l="Move the phone" hidden><span>MoveEye</span><button type="button" id="fold" data-l="Fold away">–</button></div>
<button type="button" id="size" data-l="Phone larger / smaller" hidden></button>
<button type="button" id="pill" data-t="Show the phone" hidden></button>
<button type="button" id="swap" data-l="Swap" hidden><span data-t="Swap"></span></button>
<section id="card" role="dialog" aria-modal="true" aria-labelledby="ch" hidden><div><h2 id="ch"></h2><p></p><nav></nav></div></section>
</main>
<script>
(function(){
"use strict";
var TX=/*TX*/{},SIM="/Sim/",SLOW=/*SLOW*/100;
var L=(new URLSearchParams(location.search).get("lang")||navigator.language||"de").slice(0,2).toLowerCase(),D=TX[L]||TX[L==="en"?"":"de"]||{};
function t(k,o){var s=D[k]||k;for(var n in o||{})s=s.replace("{"+n+"}",o[n]);return s;}
function $(i){return document.getElementById(i);}
document.documentElement.lang=TX[L]||L==="en"?L:"de";document.title=t("Test MoveEye");
document.querySelectorAll("[data-t]").forEach(function(e){e.textContent=t(e.dataset.t);});
document.querySelectorAll("[data-l]").forEach(function(e){e.setAttribute("aria-label",t(e.dataset.l));if(e.tagName!=="DIV"||e.id==="split")e.title=t(e.dataset.l);});
$("sim").title=t("Simulator");
var stage=$("stage"),ps=$("ps"),pm=$("pm"),sim=$("sim"),me=$("me"),split=$("split"),grip=$("grip"),size=$("size"),pill=$("pill"),swap=$("swap");

/* ---- the three views: only positions and scale, the frames are never moved or hidden ---- */
var view="split",ratio=.5,shut="",big="me",ph={x:null,y:null,s:0,fold:false},sm={x:null,y:null},PW=390,PH=780,BAR=44;
function put(p,f,x,y,w,h,s){s=s||1;p.style.cssText="left:"+x+"px;top:"+y+"px;width:"+w+"px;height:"+h+"px";
 f.style.width=w/s+"px";f.style.height=h/s+"px";f.style.transform=s===1?"none":"scale("+s+")";}
function at(e,x,y,w,h){e.style.left=x+"px";e.style.top=y+"px";if(w!=null){e.style.width=w+"px";e.style.height=h+"px";}}
function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
function draw(){
 var W=stage.clientWidth,H=stage.clientHeight,side=W>=H;if(!W||!H)return;PH=H<480?480:780;
 split.hidden=view!=="split";grip.hidden=size.hidden=view!=="phone"||ph.fold;pill.hidden=view!=="phone"||!ph.fold;swap.hidden=view!=="small";
 pm.classList.toggle("up",view==="phone"||view==="small"&&big==="sim");ps.classList.toggle("up",view==="small"&&big==="me");
 if(view==="split"){
  var g=shut?22:16,all=side?W:H,a=Math.round((shut?.5:clamp(ratio,.2,.8))*(all-g)),tip=t(shut?"Open both windows again":"Move the dividing line");
  split.className=(side?"v":"h")+(shut?" shut "+(shut==="sim"?"first":"last"):"");split.setAttribute("aria-orientation",side?"vertical":"horizontal");
  split.setAttribute("aria-valuenow",shut?(shut==="sim"?0:100):Math.round(ratio*100));split.setAttribute("aria-valuetext",shut?t(shut==="sim"?"Only MoveEye":"Simulator only"):Math.round(ratio*100)+" %");
  split.setAttribute("aria-label",tip);split.title=tip;
  if(shut){                                    // the shut one: half the stage, behind the other one, so it goes on
   var one=shut==="sim"?[pm,me]:[ps,sim],two_=shut==="sim"?[ps,sim]:[pm,me],e=shut==="sim"?g:0,h=all-g;
   if(side){put(two_[0],two_[1],shut==="sim"?g:W-g-a,0,a,H);put(one[0],one[1],e,0,h,H);at(split,shut==="sim"?0:W-g,0,g,H);}
   else{put(two_[0],two_[1],0,shut==="sim"?g:H-g-a,W,a);put(one[0],one[1],0,e,W,h);at(split,0,shut==="sim"?0:H-g,W,g);}
   two_[0].style.zIndex=0;one[0].style.zIndex=1;
  }else if(side){put(ps,sim,0,0,a,H);put(pm,me,a+g,0,W-a-g,H);at(split,a,0,g,H);}
  else{put(ps,sim,0,0,W,a);put(pm,me,0,a+g,W,H-a-g);at(split,0,a,W,g);}
 }else if(view==="phone"){
  put(ps,sim,0,0,W,H);
  var max=Math.min((W-16)/PW,(H-BAR-16)/PH),min=Math.min(max,.3);
  if(!ph.s)ph.s=side?max*.92:Math.min(max*.72,W*.56/PW);
  var s=clamp(ph.s,min,max),w=PW*s,h=PH*s;
  if(ph.x==null){ph.x=W-w-12;ph.y=side?(H-h-BAR)/2:H-h-BAR-12;}
  var x=clamp(ph.x,0,Math.max(0,W-w)),y=clamp(ph.y,0,Math.max(0,H-h-BAR));
  if(ph.fold){put(pm,me,W-3,H-3,w,h,s);pm.style.visibility="visible";}
  else{put(pm,me,x,y+BAR,w,h,s);pm.style.borderRadius="0 0 16px 16px";at(grip,x,y,w,BAR);at(size,x+w-44,y+BAR+h-44);}
 }else{
  var S=big==="me",lw=S?(side?800:640):PW,lh=S?(side?450:480):PH*.82,k=S?Math.min(W*(side?.32:.44)/lw,H*.42/lh):Math.min(W*.4/lw,H*(side?.62:.44)/lh),sw=lw*k,sh=lh*k;
  var sx=clamp(sm.x==null?W-sw-12:sm.x,0,W-sw),sy=clamp(sm.y==null?H-sh-12:sm.y,0,H-sh);
  put(S?pm:ps,S?me:sim,0,0,W,H);put(S?ps:pm,S?sim:me,sx,sy,sw,sh,k);at(swap,sx,sy,sw,sh);
 }
 ps.inert=view==="split"&&shut==="sim";pm.inert=view==="split"&&shut==="me";
 document.querySelectorAll("#seg button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.v===view?"true":"false");});
}
document.querySelectorAll("#seg button").forEach(function(b){b.onclick=function(){view=b.dataset.v;ph.fold=false;if(shut)open_();draw();};});
var moved=false;swap.onclick=function(){if(moved){moved=false;return;}big=big==="me"?"sim":"me";draw();};
$("fold").onclick=function(){ph.fold=true;draw();pill.focus();};pill.onclick=function(){ph.fold=false;draw();};
function drag(el,start,move){el.addEventListener("pointerdown",function(e){
 if(e.button||e.target.id==="fold")return;var o=start(e),x0=e.clientX,y0=e.clientY;
 try{el.setPointerCapture(e.pointerId);}catch(x){}
 stage.classList.add("drag");
 function m(v){if(v.pointerId===e.pointerId){move(o,v.clientX-x0,v.clientY-y0);draw();}}
 function u(v){if(v.pointerId!==e.pointerId)return;stage.classList.remove("drag");el.removeEventListener("pointermove",m);el.removeEventListener("pointerup",u);el.removeEventListener("pointercancel",u);}
 el.addEventListener("pointermove",m);el.addEventListener("pointerup",u);el.addEventListener("pointercancel",u);e.preventDefault();});}
function open_(){shut="";ratio=.5;}
function share(r){shut=r<.12?"sim":r>.88?"me":"";ratio=clamp(r,.2,.8);}             // near the edge the handle snaps in
var tap=false;
drag(split,function(){tap=true;return shut?(shut==="sim"?0:1):ratio;},function(o,dx,dy){if(tap&&Math.abs(dx)+Math.abs(dy)<8)return;tap=false;
 var s=stage.clientWidth>=stage.clientHeight;share(o+(s?dx/stage.clientWidth:dy/stage.clientHeight));});
split.addEventListener("pointerup",function(){if(tap&&shut){open_();draw();}tap=false;});
drag(grip,function(){return [grip.offsetLeft,grip.offsetTop];},function(o,dx,dy){ph.x=clamp(o[0]+dx,0,stage.clientWidth-grip.offsetWidth);ph.y=clamp(o[1]+dy,0,stage.clientHeight-pm.offsetHeight-BAR);});
drag(swap,function(){moved=false;return [swap.offsetLeft,swap.offsetTop];},function(o,dx,dy){if(!moved&&Math.abs(dx)+Math.abs(dy)<8)return;moved=true;sm.x=o[0]+dx;sm.y=o[1]+dy;});
drag(size,function(){return [pm.offsetWidth,grip.offsetLeft,grip.offsetTop];},function(o,dx,dy){ph.x=o[1];ph.y=o[2];
 var mx=Math.min((stage.clientWidth-o[1])/PW,(stage.clientHeight-o[2]-BAR)/PH);ph.s=clamp((o[0]+(dx+dy*PW/PH)/2)/PW,.3,Math.max(.3,mx));});
split.addEventListener("keydown",function(e){var d={ArrowLeft:-1,ArrowUp:-1,ArrowRight:1,ArrowDown:1}[e.key];
 if(d){if(shut){if((shut==="sim")===(d>0)){ratio=shut==="sim"?.2:.8;shut="";}}else if(d<0&&ratio<=.201)shut="sim";else if(d>0&&ratio>=.799)shut="me";else ratio=clamp(ratio+d*.05,.2,.8);}
 else if(e.key==="Home")shut="sim";else if(e.key==="End")shut="me";else if((e.key==="Enter"||e.key===" ")&&shut)open_();else return;draw();e.preventDefault();});
size.addEventListener("keydown",function(e){var d={ArrowLeft:-1,ArrowUp:1,ArrowRight:1,ArrowDown:-1}[e.key];if(d){ph.s=clamp(ph.s+d*.05,.3,3);draw();e.preventDefault();}});
new ResizeObserver(draw).observe(stage);draw();

/* ---- notes and cards ---- */
var note=$("note"),card=$("card"),shown="";
function say(txt,warn,ok){note.hidden=!txt;note.className=warn?"w":"";note.firstElementChild.textContent=txt||"";note.lastElementChild.hidden=!ok;}
note.lastElementChild.onclick=function(){say("");};
function ask(id,h,p,btn){if(!id){card.hidden=true;shown="";return;}
 card.querySelector("h2").textContent=t(h);card.querySelector("p").textContent=p;
 if(shown===id&&!card.hidden)return;shown=id;card.hidden=false;var n=card.querySelector("nav");n.textContent="";
 btn.forEach(function(b){var e=document.createElement("button");e.type="button";e.textContent=t(b[0]);e.onclick=b[1];n.appendChild(e);});
 n.firstElementChild.focus({preventScroll:true});}
function mark(v){try{v?sessionStorage.setItem("mw.testen.lauf","1"):sessionStorage.removeItem("mw.testen.lauf");}catch(e){}}
function only(){mark(0);window.__mwHome=1;location.href=SIM+"?moveeye=aus";}
function two(){mark(0);stop();ask("two","Two windows",t("MoveEye opens in a second window. Put both side by side, the simulator must stay visible."),
 [["Simulator",function(){window.open(SIM,"_blank");}],["MoveEye",function(){window.open("./","_blank");}],["Try again",again]]);}
function again(){mark(0);location.reload();}

/* ---- the seat ---- */
var id="",on=false,done=false,t0=0,fails=0,timer=0,slowOff=false,state="",blocked=false;
try{id=sessionStorage.getItem("mw.testen.id")||"";}catch(e){}
if(!/^[a-z0-9]{24,}$/.test(id)){id="";var r=new Uint8Array(16);crypto.getRandomValues(r);r.forEach(function(x){id+=("0"+x.toString(16)).slice(-2);});try{sessionStorage.setItem("mw.testen.id",id);}catch(e){}}
function stop(){clearTimeout(timer);done=true;if(on){sim.src="about:blank";me.src="about:blank";on=false;}}
function platz(act){clearTimeout(timer);done=false;
 var c=new AbortController(),to=setTimeout(function(){c.abort();},12000);
 fetch("api/platz",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:id,act:act}),signal:c.signal})
 .then(function(q){if(!q.ok)throw 0;return q.json();}).then(function(a){clearTimeout(to);fails=0;if(shown==="net")ask("");if(!done)got(a);})
 .catch(function(){clearTimeout(to);if(done)return;fails++;if(fails>=3)ask("net","MoveEye does not answer",t("Please check your internet connection. This page keeps trying by itself."),[["Try again",again],["Simulator only",only]]);
  timer=setTimeout(function(){platz(act);},5000);});}
function got(a){var was=state;state=a.state;
 if(a.state==="yours"){if(shown==="wait"||shown==="busy")ask("");if(!on)start();
  if(a.left!=null)say(t("Only {s} seconds left, then it is the next visitor’s turn.",{s:a.left}),true);
  else if(note.className==="w")say("");
  if(a.sim){if(!t0)return next(5);if(t0>0){t0=-1;if(shown==="slow")ask("");if(a.left==null)say(t("First step: open «Visit» in the simulator and let somebody come. MoveEye shows what it sees."),false,true);}}
  else if(t0>0&&!slowOff&&!blocked&&Date.now()-t0>SLOW*1000)ask("slow","The simulator does not connect",t("It is taking longer than usual. With a slow line just keep waiting."),
   [["Keep waiting",function(){slowOff=true;ask("");}],["Try again",again],["Two windows",two],["Simulator only",only]]);
  return next(a.left!=null?2:t0>0?3:10);}
 if(a.state==="wait"){if(on)return over();ask("wait","Somebody is testing",t("You are waiting: place {n}, at most {m} more minutes. Leave this page open, it starts by itself.",{n:a.pos,m:Math.max(1,Math.ceil(a.left/60))}),
   [["Do not wait",function(){platz("leave");}],["Simulator only",only]]);return next(5);}
 if(on)return over();
 stop();
 if(a.state==="full")return ask("full","Somebody is testing",t("Too many people are waiting. Please try again later."),[["Try again",again],["Simulator only",only]]);
 ask("busy","Somebody is testing",t("Somebody is testing right now. You can wait – at the latest after {m} minutes it is your turn.",{m:Math.max(1,Math.ceil(a.left/60))}),[["Wait",function(){platz("wait");}],["Simulator only",only]]);
 timer=setTimeout(function(){platz("look");},5000);}
function next(s){timer=setTimeout(function(){platz("poll");},s*1000);}
function over(){stop();mark(0);say("");ask("over","Thank you for testing",t("It is the next visitor’s turn now. You can queue again."),[["Queue again",function(){slowOff=false;platz("wait");}],["Simulator only",only]]);}
function nope(){blocked=true;ask("block","It does not work in one window",t("The web server does not allow showing both together. Use two windows side by side."),[["Two windows",two],["Simulator only",only]]);}

/* ---- load both; does the web server allow it? (same address, so the headers can be read) ---- */
function forbids(h){var x=(h.get("X-Frame-Options")||"").toLowerCase(),c=/frame-ancestors([^;,]*)/i.exec(h.get("Content-Security-Policy")||"");
 if(c){var l=c[1].trim().toLowerCase().split(/\s+/);return !l.some(function(v){return v==="*"||v==="'self'"||v===location.protocol||v.replace(/^https?:\/\//,"").replace(/\/$/,"")===location.host;});}
 return x.indexOf("deny")>=0;}
function start(){on=true;blocked=false;t0=Date.now();mark(1);say(t("The simulator is loading (about 80 MB) and connects by itself."));
 sim.src=SIM;me.src="./";
 fetch(SIM,{method:"HEAD",cache:"no-store"}).then(function(q){if(on&&(q.status===404||forbids(q.headers)))nope();}).catch(function(){});}
window.addEventListener("pagehide",function(){mark(0);});
window.addEventListener("pageshow",function(e){if(e.persisted)location.reload();});
document.addEventListener("visibilitychange",function(){if(!document.hidden&&!done&&state){platz(state==="yours"||state==="wait"?"poll":"look");}});
var crash=false;try{crash=sessionStorage.getItem("mw.testen.lauf")==="1";}catch(e){}
if(crash){mark(0);ask("mem","Not enough memory",t("Both together are too much for this device. Please test on a PC or iPad, or open only the simulator."),[["Simulator only",only],["Try again",again]]);}
else if(!window.WebAssembly||!window.WebGL2RenderingContext)ask("mem","Not enough memory",t("Both together are too much for this device. Please test on a PC or iPad, or open only the simulator."),[["Simulator only",only]]);
else platz("look");
})();
</script></body></html>
"""


def ht_page():
    """the page «test» with its texts (de, fr, it, rm; en = the keys)"""
    tx = {"de": {k: DE[k] for k in HT_TX}}
    tx.update({L: {k: TRX[L][k] for k in HT_TX} for L in ("fr", "it", "rm")})
    return (HT_PAGE.replace("/*TX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1)
            .replace("/*SLOW*/100", str(int(HT_SLOW)), 1))


def _ht_routes(app, reply, body):                        # an entry in ROUTE_HOOKS (550)
    from flask import Response, abort

    @app.route("/testen")
    def ht_testen():                                     # only at the web host: there are the web simulator (/Sim/) and the seat
        if not HOST["on"]:
            abort(404)
        return Response(ht_page(), mimetype="text/html")


ROUTE_HOOKS.append(_ht_routes)


def ht_selftest():
    p = ht_page()
    used = set(re.findall(r'data-[tl]="([^"]+)"', HT_PAGE)) | set(re.findall(r'\bt\("([^"]+)"', HT_PAGE)) | set(re.findall(r'\[+"([^"]+)",(?:only|again|two|function)', HT_PAGE)) \
        | set(re.findall(r'ask\("\w+","([^"]+)"', HT_PAGE)) | {x for p_ in re.findall(r'\bt\(shut[^?]*\?"([^"]+)":"([^"]+)"\)', HT_PAGE) for x in p_}
    assert used == set(HT_TX) | {"MoveEye"}, "texts of the page = HT_TX: %s" % sorted(used ^ (set(HT_TX) | {"MoveEye"}))
    assert all(len(v) == 4 and all(v) for v in HT_TX.values()), "test page: 5 languages"
    assert "/*TX*/" not in p and "/*SLOW*/" not in p and 'id="mw-back" href="../"' in p and 'var view="split"' in p, "test page: ×, starts with «split»"
    return True


SELFTEST_EXTRA.append(("Homepage: page «test», simulator and MoveEye in one window (639zzzzw_host_testen)", ht_selftest))
