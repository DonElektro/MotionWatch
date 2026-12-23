#@ MoveEye – Teil 639zzzzk_claude_chat_seite: «Chatten mit Claude» – die Web-Seite /claude (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP). Handy zuerst (390 px), am PC links die Gespräche. 📎 öffnet das Datei-Feld ohne Knopf daneben: mit Rucksack fragt 639zzzzr «Von diesem Gerät / Aus dem Rucksack». Markdown wird nur mit createElement / textContent gebaut (nie HTML aus der Antwort), Links nur http(s), keine fremden Bilder. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm, web
#@ Einstieg: CLAUDE_CHAT_PAGE
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/claude_vollbild_zurueck_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest
#@ Entscheide: Vollbild nur der Chat (Besitzer 05.12.2026); oberer Block zuklappbar, Eingabe in eigener Zeile (08.12.2026); aus dem Vollbild zurück ins; ⤒ / ⤓ rechts nur beim Blättern, 2 s (Besitzer 19.12.2026, Variante A, Codewort)
#@    Fenster von «Mehr» (09.12.2026); 🎙 mit «MoveEye-Lautsprecher» = Mikrofon am Gerät, ohne https Link auf die sichere Seite (Besitzer
#@    12.12.2026)
CLAUDE_CHAT_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,interactive-widget=resizes-content">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Claude</title>
<style>
/*BASECSS*/
main#cc.ui{padding:12px 14px calc(var(--cc-inh,120px) + 36px);max-width:1100px}
.cc-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}html.mw-fenster .cc-back{display:none}
/* the head (owner 23.12.2026, sketch B): ☰ · «Claude / model · profile ▾» opens the settings · new conversation */
.cc-top{display:flex;gap:8px;align-items:center;margin:2px 0 8px}
.cc-top>button{flex:none;min-height:44px;min-width:44px;border-radius:12px;font-size:18px;padding:0 10px;background:var(--u-s);border:var(--u-bw) solid var(--line);color:var(--acc);box-shadow:none}
.cc-top>button.cc-ttl{flex:1 1 auto;min-width:0;background:none;border:0;color:var(--txt);font:inherit;text-align:center;line-height:1.2;padding:2px 4px;cursor:pointer}
.cc-ttl>b{display:block;font-size:17px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc-ttl>span{display:flex;gap:5px;align-items:center;justify-content:center;font-size:13px;color:var(--mut);white-space:nowrap;min-width:0}.cc-ttl>span>span{min-width:0;overflow:hidden;text-overflow:ellipsis}
.cc-ttl .ar{flex:none;transition:transform .15s}.cc-ttl[aria-expanded="true"] .ar{transform:rotate(180deg)}
.cc-ttl .cc-sum-k{flex:none;display:inline-flex;align-items:center;gap:4px;font-weight:600}
.cc-sum-k .ck-mb{display:inline-block;width:20px;height:6px;border-radius:3px;background:rgba(128,128,128,.35);overflow:hidden;flex:none}.cc-sum-k .ck-mb b{display:block;height:100%;background:currentColor;min-width:1px}
@media(max-width:480px){.cc-ttl .ck-mb{display:none}}
.cc-sum-k.ck-g{color:var(--grn)}.cc-sum-k.ck-y{color:var(--yel)}.cc-sum-k.ck-r{color:var(--red)}
/* the settings: one block of rows, folded away with the title (remembered per browser) */
.cc-set{margin:0 0 12px!important}html.cc-tz .cc-set{display:none}
#cc-set select,#cc-set #cc-model{margin-left:auto;min-height:44px;max-width:62%;min-width:0;font:inherit;font-size:15px;background:transparent;color:var(--mut);border:0;text-align:right;text-align-last:right;padding:0 2px}
.cc-set>*+*{border-top:.5px solid var(--line)}.cc-tools>.u-row::before{left:54px!important}.cc-tools>.u-row:first-of-type::before{display:none}
#cc-set #cc-model[hidden]{display:none}
/* the model: the short name in the row, its price below; the list itself (with price and 🧪 🌐) lies invisible over the row */
#cc-set #cc-model-sel{position:absolute;inset:0;width:100%;max-width:none;height:100%;opacity:0;cursor:pointer}.cc-ml:has(select:focus-visible){outline:2px solid var(--acc);outline-offset:-2px}
.cc-ml>.u-v::after{content:" ⌄"}#cc-set #cc-model{position:relative;z-index:1}.cc-ml:has(#cc-model:not([hidden])) .u-v{display:none}.cc-cx.off{opacity:.5}
.cc-chip{display:flex;align-items:center;gap:8px;padding:9px 14px;font-size:13px;color:var(--mut);border-top:.5px solid var(--line);overflow-wrap:anywhere}
.cc-chip i{width:9px;height:9px;border-radius:50%;background:var(--blu);flex:none}.cc-chip.no i{background:var(--red)}
.cc-wrap{display:block}
.cc-side{display:none;border:var(--u-bw) solid var(--line);border-radius:12px;background:var(--panel);padding:8px;margin:0 0 12px}
.cc-side.open{display:block}
.cc-side h3{margin:4px 6px 8px;font-size:15px}
.cc-conv{display:flex;align-items:center;gap:4px;border-radius:10px}
.cc-conv.cur{background:var(--btn2);outline:2px solid var(--acc);outline-offset:-2px}
.cc-conv>button.cc-open{flex:1;min-width:0;text-align:left;background:none;border:0;color:var(--txt);font:inherit;padding:8px 8px;min-height:44px;cursor:pointer}
.cc-conv b{display:block;font-size:14px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc-conv small{display:block;font-size:12px;color:var(--mut)}
.cc-conv>button.sec{flex:none;width:40px;height:40px;padding:0;border-radius:10px;font-size:15px}
.cc-empty{color:var(--mut);font-size:14px;padding:6px 8px}
.cc-pdfrow{margin-top:10px;display:flex;flex-direction:column;gap:6px;align-items:flex-start}.cc-pdfrow button,#cc-pdf-go{min-height:44px;border-radius:12px;padding:0 14px;max-width:100%;white-space:normal}
.cc-card{border:var(--u-bw) solid var(--line);border-radius:12px;background:var(--panel);padding:14px;margin:0 0 12px}
.cc-card h3{margin:0 0 6px;font-size:16px}.cc-card p{margin:4px 0;color:var(--mut);font-size:14px}
.cc-card a.btn{display:inline-flex;align-items:center;min-height:42px;padding:6px 14px;border-radius:12px;text-decoration:none;font-weight:600;background:var(--acc);color:#fff;margin-top:8px}
.cc-chat{display:flex;flex-direction:column;gap:14px}
.cc-me{align-self:flex-end;max-width:88%;background:var(--acc);color:#fff;border-radius:18px 18px 6px 18px;padding:10px 14px;font-size:16px;overflow-wrap:anywhere;white-space:pre-wrap}
.cc-files{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;white-space:normal}
.cc-files img{width:96px;height:96px;object-fit:cover;border-radius:10px;display:block;background:rgba(0,0,0,.2)}
.cc-file{display:inline-flex;align-items:center;gap:4px;font-size:13px;background:rgba(0,0,0,.18);border-radius:8px;padding:4px 8px;max-width:100%;overflow-wrap:anywhere}
.cc-ai{max-width:100%;min-width:0;font-size:16px;line-height:1.55;overflow-wrap:anywhere}
.cc-ai .cc-md>:first-child{margin-top:0}.cc-ai .cc-md>:last-child{margin-bottom:0}
.cc-md p{margin:0 0 10px;white-space:pre-wrap}.cc-md ul,.cc-md ol{margin:0 0 10px;padding-left:24px}.cc-md li{margin:2px 0}.cc-md li>ul,.cc-md li>ol{margin:2px 0}
.cc-md h3,.cc-md h4,.cc-md h5,.cc-md h6{margin:14px 0 6px;line-height:1.3}.cc-md h3{font-size:19px}.cc-md h4{font-size:17px}.cc-md h5,.cc-md h6{font-size:15px}
.cc-md blockquote{margin:0 0 10px;padding:2px 0 2px 12px;border-left:3px solid var(--line);color:var(--mut)}
.cc-md hr{border:0;border-top:1px solid var(--line);margin:12px 0}
.cc-md code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em;background:var(--btn2);border-radius:5px;padding:1px 5px}
.cc-md a{color:var(--acc)}
.cc-code{margin:0 0 10px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:rgba(0,0,0,.28)}
.cc-code-h{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 6px 4px 12px;font-size:12px;color:var(--mut);border-bottom:1px solid var(--line)}
.cc-code-h button{min-height:32px;font-size:13px;padding:0 10px}
.cc-code pre{margin:0;padding:10px 12px;overflow-x:auto;font-size:13.5px;line-height:1.45}.cc-code pre code{background:none;padding:0;font-size:inherit;white-space:pre}
.cc-tbl{overflow-x:auto;margin:0 0 10px;max-width:100%}
.cc-tbl table{border-collapse:collapse;font-size:14px;min-width:60%}.cc-tbl th,.cc-tbl td{border:1px solid var(--line);padding:5px 9px;vertical-align:top;text-align:left}
.cc-tbl th{background:var(--btn2)}
.cc-cur::after{content:"▍";animation:cccur 1s steps(2) infinite;color:var(--acc)}@keyframes cccur{50%{opacity:0}}
.cc-wait{color:var(--mut);font-size:14px}.cc-err{color:var(--red);font-size:14px;margin-top:6px;overflow-wrap:anywhere}.cc-note{color:var(--mut);font-size:13px;margin-top:6px}
.cc-act{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:8px;font-size:12px;color:var(--mut)}.cc-act button{min-height:34px;font-size:13px;padding:0 10px}
.cc-intro{color:var(--mut);font-size:14px;line-height:1.5}
.cc-in{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--hdr);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-top:1px solid var(--line);
  padding:8px 12px calc(8px + env(safe-area-inset-bottom))}
.cc-in-w{max-width:1100px;margin:0 auto}
.cc-att{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}.cc-att:empty{display:none}
.cc-att span{display:inline-flex;align-items:center;gap:6px;font-size:13px;border:1px solid var(--line);border-radius:10px;padding:3px 4px 3px 8px;max-width:100%;overflow-wrap:anywhere;background:var(--panel)}
.cc-att img{width:32px;height:32px;object-fit:cover;border-radius:6px}.cc-att button{min-height:30px;width:30px;padding:0;border-radius:8px}
.cc-hint{font-size:13px;color:var(--red);margin:0 0 6px}.cc-hint:empty{display:none}
/* input (owner 23.12.2026, sketch B): the switches 🙂 👁 ⛶ 🌐 with their names above, below in one line ＋, the text (grows up to 5 lines, then it
   scrolls inside), 🎙 and ➤; above the iPhone keyboard (visualViewport, --cc-kb) */
.cc-in form{display:flex;gap:6px;align-items:flex-end}.cc-in form>textarea{flex:1 1 0}
.cc-in textarea{display:block;width:100%;box-sizing:border-box;min-width:0;resize:none;font:inherit;font-size:16px;line-height:22px;height:48px;min-height:48px;max-height:136px;overflow-y:hidden;
  border-radius:24px;padding:12px 16px;background:var(--field);color:var(--txt);border:1px solid var(--line)}
.cc-in .cc-row{display:flex;gap:6px;min-width:0;margin:0 0 8px}
.cc-in .cc-row>button{flex:1 1 0;width:auto;min-width:0;height:50px;padding:2px;border-radius:12px;font-size:18px;line-height:1.1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;overflow:hidden}
.cc-in .cc-row>button::after{content:attr(data-l);font-size:11px;font-weight:500;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.cc-in .cc-row>button[hidden]{display:none}
#cc-row>button[aria-pressed="true"]{background:var(--acc);color:#fff;border-color:var(--acc)}
#cc-form>button,#cc-q{border-radius:24px}
.cc-plus{margin:0 0 8px!important}
.cc-in form>button{flex:none;width:48px;height:48px;border-radius:50%;font-size:20px;padding:0;display:grid;place-items:center}
.cc-in{transform:translateY(calc(-1 * var(--cc-kb,0px)))}html.cc-kb .cc-in{padding-bottom:8px}
@media (max-height:500px){.cc-in{padding-top:6px}.cc-in form{gap:4px}.cc-in form>button{width:42px;height:42px;font-size:18px}.cc-in .cc-row>button{height:38px;flex-direction:row;gap:5px}.cc-in textarea{height:44px;min-height:44px;padding:10px 16px}}
.cc-in #cc-go.stop{background:var(--red);color:#fff}
@media (max-width:360px){.cc-in form{gap:4px}.cc-in form>button{width:44px;height:44px}.cc-in .cc-row>button::after{font-size:10px}}
.cc-in #cc-mic{touch-action:none;-webkit-user-select:none;user-select:none}.cc-in #cc-mic.rec{background:var(--red);color:#fff;animation:ccrec 1s infinite}
@keyframes ccrec{50%{opacity:.6}}
.cc-in #cc-hush{width:auto;height:auto;min-height:36px;border-radius:12px;font-size:14px;padding:4px 12px;margin:0 0 6px;display:inline-flex;align-items:center}
.cc-in #cc-hush[hidden]{display:none}
.cc-listen{margin-top:8px;min-height:44px;font-size:15px;font-weight:700;border-radius:12px;padding:0 14px}
.cc-vc .in{padding:0 14px 14px}.cc-vc .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}
.cc-vc .row button{min-height:42px;border-radius:12px;padding:0 14px;font-size:15px}.cc-vc input{width:90px;min-height:38px;font:inherit;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:4px 8px}
.cc-vc .st{font-size:14px;margin:4px 0}.cc-vc.on{border-color:var(--blu)}
.cc-vc .tg{display:flex;gap:8px;align-items:flex-start;margin:8px 0 2px;font-size:15px;cursor:pointer}.cc-vc .tg input{width:22px;height:22px;min-height:0;flex:none;margin:0}
.cc-vc .mut{color:var(--mut);font-size:13px;margin:2px 0 6px 30px}.cc-vc a{color:var(--acc)}
.cc-acts{display:flex;flex-direction:column;gap:6px;margin:0 0 8px}
.cc-x{border:1px solid var(--line);border-radius:10px;background:var(--panel)}.cc-x>summary{cursor:pointer;padding:7px 10px;font-size:13px;color:var(--mut);min-height:34px}
.cc-x .cc-xl{font-size:12px;color:var(--mut);padding:4px 10px 0}.cc-x pre{margin:2px 10px 8px;padding:8px 10px;overflow-x:auto;font-size:12.5px;background:rgba(0,0,0,.28);border-radius:8px;max-height:320px}
.cc-x pre.err{color:var(--red)}.cc-pin{width:7em;font:inherit;padding:2px 6px}.cc-xf{font-size:13px;color:var(--mut);overflow-wrap:anywhere}.cc-xf.bad{color:var(--red)}.cc-xf a{color:var(--acc);font-weight:600}
.cc-pvs{display:flex;flex-direction:column;gap:8px;margin:2px 0 8px}
.cc-pv{border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--txt);overflow:hidden;cursor:pointer;max-width:520px;text-align:left;font-size:14px;white-space:normal}
.cc-pv:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.cc-pv-h{display:flex;align-items:center;gap:8px;padding:7px 10px;min-height:40px}.cc-pv-h b{flex:1;min-width:0;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc-pv-h small{color:var(--mut);flex:none}.cc-pv-h .ar{color:var(--mut);flex:none}
.cc-pv-b{border-top:1px solid var(--line);max-height:260px;overflow:hidden;position:relative}
.cc-pv-b img{display:block;max-width:100%;max-height:260px;margin:0 auto;object-fit:contain;background:rgba(0,0,0,.25)}
.cc-pv-b pre{margin:0;padding:8px 10px;font-size:12.5px;line-height:1.4;white-space:pre-wrap;overflow-wrap:anywhere;font-family:ui-monospace,Menlo,Consolas,monospace}
.cc-pv-b .cc-md{padding:8px 10px;font-size:14px}.cc-pv-b .cc-tbl{margin:0;padding:6px}.cc-pv-b .cc-tbl table{font-size:12.5px}
.cc-pv-b audio,.cc-pv-b video{display:block;width:100%;max-height:260px;background:#000}
.cc-pv-b .cc-pv-m{padding:10px;color:var(--mut);font-size:13px}
.cc-pv-f{position:absolute;left:0;right:0;bottom:0;height:34px;background:linear-gradient(transparent,var(--panel));pointer-events:none}
.cc-me .cc-pv{max-width:100%;width:260px}
.cc-files img{cursor:pointer}
.cc-src{margin:10px 0 0;padding:8px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel);font-size:13.5px}
.cc-src b{display:block;font-size:13px;color:var(--mut);margin:0 0 4px}.cc-src ol{margin:0;padding-left:22px}.cc-src li{margin:3px 0;overflow-wrap:anywhere}
.cc-src a{color:var(--acc)}.cc-src small{color:var(--mut)}.cc-src li.un{opacity:.75}
.cc-vc input.cc-dom{width:100%;max-width:520px}
#cc-view{position:fixed;inset:0;z-index:60;background:var(--bg,#0a0e14);display:flex;flex-direction:column;padding:env(safe-area-inset-top) env(safe-area-inset-right) 0 env(safe-area-inset-left)}
#cc-view[hidden]{display:none}
.cc-vbar{display:flex;align-items:center;gap:8px;padding:8px 10px;border-bottom:1px solid var(--line);background:var(--hdr,var(--panel))}
.cc-vbar b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:15px}
.cc-vbar button,.cc-vbar a{flex:none;min-height:44px;border-radius:12px;padding:0 14px;font-size:15px;display:inline-flex;align-items:center;text-decoration:none;font-weight:600}
.cc-vbar a{background:var(--acc);color:#fff}
.cc-vbody{flex:1;min-height:0;overflow:auto;-webkit-overflow-scrolling:touch;padding:12px 14px calc(16px + env(safe-area-inset-bottom))}
.cc-vbody>img{display:block;max-width:100%;max-height:calc(100vh - 120px);margin:0 auto;object-fit:contain}
.cc-vbody pre{margin:0;font-size:13px;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere;font-family:ui-monospace,Menlo,Consolas,monospace}
.cc-vbody video,.cc-vbody audio{display:block;width:100%;max-height:calc(100vh - 140px);background:#000}
.cc-vbody .cc-md{max-width:860px;margin:0 auto;font-size:16px;line-height:1.55}
.cc-vnote{color:var(--mut);font-size:13px;margin:10px 0}.cc-vbody .btn{display:inline-flex;align-items:center;min-height:42px;padding:6px 14px;border-radius:12px;text-decoration:none;font-weight:600;background:var(--acc);color:#fff;margin:8px 0}
.cc-vcard{max-width:420px;margin:30px auto;text-align:center;border:1px solid var(--line);border-radius:16px;background:var(--panel);padding:20px}.cc-vcard i{font-size:44px;font-style:normal;display:block}
html.cc-vopen,html.cc-vopen>body{overflow:hidden}
@media(min-width:900px){
  main#cc.ui{padding-top:18px}
  .cc-wrap{display:grid;grid-template-columns:270px minmax(0,1fr);gap:16px;align-items:start}
  .cc-side{display:block;max-height:70vh;overflow:auto;margin:0}
  #cc-list-btn{display:none}
  .cc-in-w{padding-left:286px}
  .cc-me,.cc-ai{font-size:15px}
}
/* ⛶ full screen (owner 05.12.2026): only the chat - no menu bars; ⛶ or × back. /claude/voll starts like this (bookmark, home screen).
   Alarms still come as a toast / sound / vibration (they live on <body>, not in the hidden header). */
.cc-top #cc-full-x{display:none;font-size:20px}
html.cc-full header,html.cc-full #cc-back{display:none!important}
html.cc-full .cc-top #cc-full-x{display:block}
html.cc-full main#cc.ui{padding-top:0;max-width:1400px}
html.cc-full .cc-top{position:sticky;top:0;z-index:15;margin:0 -14px 10px;padding:calc(6px + env(safe-area-inset-top)) max(14px,env(safe-area-inset-right)) 6px max(14px,env(safe-area-inset-left));
  background:var(--hdr);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
html.cc-full .cc-in-w{max-width:1400px}
@media(min-width:900px){html.cc-full .cc-side{position:sticky;top:72px;max-height:calc(100vh - 170px)}}
.cc-plist{border-top:.5px solid var(--line);padding:6px 8px 8px}.cc-plist[hidden]{display:none}
.cc-plist-h{display:flex;align-items:center;gap:8px;padding:0 0 4px 6px}.cc-plist-h b{flex:1;font-size:14px}.cc-plist-h button{min-height:40px;min-width:40px;border-radius:10px;padding:0}
.cc-pi{display:flex;flex-direction:column;align-items:flex-start;gap:2px;width:100%;text-align:left;min-height:48px;border-radius:10px;padding:6px 10px;margin:2px 0;
  background:none;border:1px solid transparent;color:var(--txt);font:inherit;cursor:pointer}
.cc-pi b{font-size:15px;font-weight:600}.cc-pi small{font-size:12px;color:var(--mut);overflow-wrap:anywhere}
.cc-pi[aria-checked="true"]{border-color:var(--blu);background:var(--btn2)}.cc-pi[aria-checked="true"] b::after{content:" ✓";color:var(--blu)}
.cc-plist-n{margin:6px 6px 0;font-size:12px;color:var(--mut);overflow-wrap:anywhere}
/* no automatic scrolling (owner 05.12.2026): «↓ New answer» while there is something new below; the live preview of a picture
   (SVG / HTML) while Claude writes it - both in one dock above the input line */
.cc-dock{position:fixed;left:0;right:0;bottom:calc(var(--cc-inh,120px) + var(--cc-kb,0px));z-index:19;pointer-events:none;display:flex;flex-direction:column;align-items:center;gap:8px;padding:0 10px 8px}
.cc-dock>*{pointer-events:auto}
#cc-newbtn{min-height:40px;border-radius:999px;padding:0 16px;font-size:14px;font-weight:700;background:var(--acc);color:#fff;border:0;box-shadow:0 4px 14px rgba(0,0,0,.35)}
#cc-newbtn[hidden],#cc-live[hidden]{display:none}
/* 5.7.0 (Besitzer 19.12.2026, Variante A): ⤒ / ⤓ right, only while scrolling, gone after 2 s */
.cc-jump{position:fixed;right:max(10px,env(safe-area-inset-right));z-index:40;width:40px;height:40px;border-radius:50%;border:0;background:rgba(42,52,72,.93);color:#fff;font-size:19px;line-height:40px;padding:0;box-shadow:0 2px 8px rgba(0,0,0,.45);opacity:0;pointer-events:none;transition:opacity .25s}
.cc-jump.on{opacity:1;pointer-events:auto}#cc-jt{top:max(110px,22vh)}#cc-jb{bottom:calc(var(--cc-inh,64px) + var(--cc-kb,0px) + 64px)}
@media (prefers-reduced-motion:reduce){.cc-jump{transition:none}}
.cc-live{width:min(1080px,100%);border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:0 6px 22px rgba(0,0,0,.4);overflow:hidden}
.cc-live-h{display:flex;align-items:center;gap:8px;padding:4px 4px 4px 12px;font-size:13px;border-bottom:1px solid var(--line)}
.cc-live-h b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}.cc-live-h small{color:var(--mut);flex:none}
.cc-live-h button{flex:none;min-height:34px;min-width:34px;padding:0;border-radius:10px;font-size:17px}
.cc-live-b{height:150px;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.04)}
.cc-live-b img{max-width:100%;max-height:100%;object-fit:contain;display:block}
.cc-live-b iframe{width:100%;height:100%;border:0;background:#fff}
html.cc-live-on main#cc.ui{padding-bottom:340px}
@media(min-width:900px){.cc-dock{align-items:flex-end;padding-right:max(14px,calc((100vw - 1100px) / 2))}.cc-dock #cc-newbtn{align-self:center}
  .cc-live{width:380px}.cc-live-b{height:260px}html.cc-live-on main#cc.ui{padding-bottom:400px}}
</style>
<script>try { if (location.pathname === "/claude/voll" || sessionStorage.getItem("mw-cc-full") === "1") document.documentElement.classList.add("cc-full"); } catch (e) {}
try { if (localStorage.getItem("mw-cc-top-open") !== "1") document.documentElement.classList.add("cc-tz"); } catch (e) { document.documentElement.classList.add("cc-tz"); }</script>
</head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main id="cc" class="ui">
  <a class="cc-back" href="/more" id="cc-back">‹ More</a>
  <div class="cc-top">
    <button type="button" id="cc-list-btn" aria-expanded="false">☰</button>
    <button type="button" class="cc-ttl" id="cc-sum" aria-expanded="false" aria-controls="cc-set"><b id="cc-title">Claude</b><span><span class="cc-sum-m" id="cc-sum-m"></span><i class="cc-sum-k" id="cc-sum-k" style="font-style:normal" hidden><span class="ck-n"></span><i class="ck-mb"><b></b></i></i><i class="ar" style="font-style:normal">▾</i></span></button>
    <button type="button" id="cc-new">✎</button>
    <button type="button" id="cc-full-x">×</button>
  </div>
  <div class="u-bl cc-set" id="cc-set" data-u-set>
    <button type="button" class="u-row u-go" id="cc-prof-btn" aria-haspopup="true" aria-expanded="false" aria-controls="cc-plist"><span class="u-ic">🎭</span><span class="u-t" id="cc-prof-l">Profile</span><span class="u-v" id="cc-prof-n">…</span></button>
    <div class="cc-plist" id="cc-plist" hidden><div class="cc-plist-h"><b id="cc-plist-t">Profile</b><button type="button" class="sec" id="cc-plist-x">×</button></div><div id="cc-plist-in"></div><p class="cc-plist-n" id="cc-plist-n"></p></div>
    <div class="cc-tools"><label class="u-row cc-ml"><span class="u-ic">🧠</span><span class="u-t"><span id="cc-model-l">Model</span><small id="cc-model-p"></small></span><span class="u-v" id="cc-model-n" aria-hidden="true"></span><select id="cc-model-sel"></select><input id="cc-model" list="cc-models" autocomplete="off" spellcheck="false" maxlength="80" hidden></label>
      <datalist id="cc-models"></datalist>
      <label class="u-row cc-rd"><span class="u-ic">🔊</span><span class="u-t" id="cc-read-l">Read aloud</span><select id="cc-read"><option value="off">off</option><option value="phone">Phone</option><option value="pi">MoveEye loudspeaker</option></select></label>
      <label class="u-row cc-cx" id="cc-wx"><span class="u-ic">🌐</span><span class="u-t" id="cc-web-l">Search the internet</span><input type="checkbox" class="sw" role="switch" id="cc-web"></label>
      <label class="u-row cc-cx" id="cc-cx"><span class="u-ic">🧪</span><span class="u-t" id="cc-code-l">Run code</span><input type="checkbox" class="sw" role="switch" id="cc-code"></label>
    </div>
    <div class="cc-chip" id="cc-chip"><i></i><span id="cc-chip-t">…</span></div>
    <details class="u-fold cc-vc" id="cc-tl" data-mwb-skip hidden><summary class="u-row u-go"><span class="u-ic">⚙️</span><span class="u-t" id="cc-tl-t">Tools</span></summary><div class="in" id="cc-tl-in"></div></details>
    <details class="u-fold cc-vc" id="cc-vc" data-mwb-skip hidden><summary class="u-row u-go"><span class="u-ic">🎙</span><span class="u-t" id="cc-vc-t">Voice at the device</span></summary><div class="in"><p class="st" id="cc-vc-s"></p><p class="cc-intro" id="cc-vc-p"></p><div class="row"><button type="button" id="cc-vc-go"></button><label><span id="cc-vc-il">End after silence (s)</span> <input type="number" id="cc-vc-idle" min="20" max="600" step="10"></label></div></div></details>
    <!--CCAI--></div>
  <div class="cc-wrap">
    <aside class="cc-side" id="cc-side"><h3 id="cc-side-t">Conversations</h3><div id="cc-list"></div></aside>
    <div style="min-width:0">
      <section class="cc-card" id="cc-pdf" hidden><p id="cc-pdf-p"></p><p class="mut" id="cc-pdf-n"></p><button type="button" id="cc-pdf-go"></button></section>
      <section class="cc-card" id="cc-nocloud" hidden><h3 id="cc-nc-t"></h3><p id="cc-nc-p"></p><a class="btn" href="/blinki" id="cc-nc-a"></a></section>
      <section id="cc-intro"><div class="u-grid" id="cc-ex" style="margin:0 0 12px" hidden></div><p class="cc-intro" id="cc-intro-p"></p><p class="cc-intro" id="cc-intro-q"></p></section>
      <div class="cc-chat" id="cc-chat" aria-live="polite"></div>
    </div>
  </div>
</main>
<div id="cc-view" hidden role="dialog" aria-modal="true" aria-labelledby="cc-vname"><div class="cc-vbar"><button type="button" class="sec" id="cc-vback">‹ Back</button><b id="cc-vname"></b><a id="cc-vdl" href="#">⬇ Download</a></div><div class="cc-vbody" id="cc-vbody"></div></div>
<button type="button" class="cc-jump" id="cc-jt" aria-hidden="true" tabindex="-1">⤒</button><button type="button" class="cc-jump" id="cc-jb" aria-hidden="true" tabindex="-1">⤓</button>
<div class="cc-dock" id="cc-dock"><button type="button" id="cc-newbtn" hidden>↓ New answer</button>
  <div class="cc-live" id="cc-live" hidden><div class="cc-live-h"><b id="cc-live-t"></b><small id="cc-live-s"></small><button type="button" class="sec" id="cc-live-x">×</button></div>
  <div class="cc-live-b" id="cc-live-b" data-n="0" data-final="0"></div></div></div>
<div class="cc-in"><div class="cc-in-w ui"><button type="button" class="sec" id="cc-hush" hidden>🔇 Stop reading</button><div class="cc-hint" id="cc-hint"></div><div class="cc-att" id="cc-att"></div>
  <div class="cc-row" id="cc-row"><button type="button" class="sec" id="cc-face-in" aria-pressed="false" hidden>🙂</button><button type="button" class="sec" id="cc-live-btn" aria-pressed="true">👁</button><button type="button" class="sec" id="cc-full-in" aria-pressed="false">⛶</button><button type="button" class="sec" id="cc-web-in" aria-pressed="false" hidden>🌐</button></div>
  <div class="u-bl cc-plus" id="cc-plus" hidden><button type="button" class="u-row" id="cc-p-file"><span class="u-ic">📎</span><span class="u-t"></span></button><!--CCBS--><button type="button" class="u-row" id="cc-p-cam"><span class="u-ic">📷</span><span class="u-t"></span></button></div>
  <form id="cc-form"><button type="button" class="sec" id="cc-clip" aria-expanded="false" aria-controls="cc-plus">＋</button><textarea id="cc-q" rows="1" maxlength="20000" enterkeyhint="send"></textarea><button type="button" class="sec" id="cc-mic" hidden>🎙</button><button type="submit" id="cc-go">➤</button></form>
  <input type="file" id="cc-file" multiple hidden accept="image/jpeg,image/png,image/gif,image/webp,text/*,.txt,.md,.csv,.json,.log,.xml,.yaml,.yml,.ini,.toml,.conf,.cfg,.py,.js,.ts,.html,.css,.sh,.gd,.gpx,.kml,.sql,.tsv"></div></div>
<script>
/*COMMON*/
/*CCHATDE*/
/*MWVOICE*/
/*CCFACE*/
/*CCZEIGEN*/
/*CCROBO*/
/*CCRUCKSACK*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $i = id => document.getElementById(id);
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }};
  const api = async (path, b) => { try { const r = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, b || {}))});
    const j = await r.json(); return j && typeof j === "object" ? j : {ok: false, error: t("No connection to MoveEye.")}; } catch (e) { return {ok: false, error: t("No connection to MoveEye.")}; } };
  const get = async path => { try { const r = await fetch(path, {cache: "no-store"}); return await r.json(); } catch (e) { return null; } };
  let S = null, cid = LS.get("mw-cc-cur", ""), conv = null, cur = null, ATT = [];
  document.title = "MoveEye – " + t("Chat with Claude");
  // ---- Markdown: built from elements and text only (never HTML of the answer); links only http(s); no pictures from elsewhere ----
  const RXI = /(`+)([^`][\s\S]*?)\1|\[([^\]\n]+)\]\(((?:[^()\s]|\([^()\s]*\))+)(?:\s+"[^"]*")?\)|\*\*([^\n]+?)\*\*|(~~)([^\n]+?)~~|\*([^*\s\n](?:[^*\n]*?[^*\s\n])?)\*|(https?:\/\/[^\s<>()\]]+[^\s<>()\].,;:!?'"])/;
  function link(el, href, txt, bare) { if (!/^https?:\/\//i.test(href)) { inline(el, txt); return; }
    const a = E("a"); a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer nofollow";
    if (bare) a.textContent = txt; else inline(a, txt); el.appendChild(a); }     // a bare address: as text (inline() would find it again - endless, 4.40)
  function inline(el, s) {
    s = String(s || ""); let n = 0;
    while (s && n++ < 4000) {
      const m = RXI.exec(s); if (!m) { el.appendChild(document.createTextNode(s)); break; }
      if (m.index) el.appendChild(document.createTextNode(s.slice(0, m.index)));
      if (m[1]) el.appendChild(E("code", "", m[2].replace(/^ (.*) $/, "$1")));
      else if (m[3] != null) link(el, m[4], m[3]);
      else if (m[5] != null) { const b = E("strong"); inline(b, m[5]); el.appendChild(b); }
      else if (m[7] != null) { const d = E("del"); inline(d, m[7]); el.appendChild(d); }
      else if (m[8] != null) { const i = E("em"); inline(i, m[8]); el.appendChild(i); }
      else if (m[9]) link(el, m[9], m[9], true);
      s = s.slice(m.index + m[0].length);
    }
  }
  function copyText(txt, btn) {
    const done = () => { if (btn) { const o = btn.dataset.t || btn.textContent; btn.dataset.t = o; btn.textContent = "✓ " + t("Copied"); setTimeout(() => { btn.textContent = o; }, 1500); } };
    const old = () => { const ta = E("textarea"); ta.value = txt; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.top = "-1000px"; document.body.appendChild(ta);
      ta.select(); try { document.execCommand("copy"); done(); } catch (e) {} ta.remove(); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(txt).then(done, old); else old();
  }
  function codeBlock(code, lang) {
    const w = E("div", "cc-code"), h = E("div", "cc-code-h"), b = E("button", "sec", "📋 " + t("Copy")), pre = E("pre");
    b.type = "button"; b.onclick = () => copyText(code, b); h.append(E("span", "", lang || t("code")), b);
    pre.appendChild(E("code", "", code)); w.append(h, pre); return w;
  }
  const SEP = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;
  const cells = l => { let s = l.trim(); if (s.startsWith("|")) s = s.slice(1); if (s.endsWith("|")) s = s.slice(0, -1); return s.split("|").map(x => x.trim()); };
  function table(lines) {
    const al = cells(lines[1]).map(c => /^:-+:$/.test(c) ? "center" : /-:$/.test(c) ? "right" : "");
    const w = E("div", "cc-tbl"), tb = E("table"), th = E("thead"), tr0 = E("tr"); w.appendChild(tb); tb.appendChild(th); th.appendChild(tr0);
    cells(lines[0]).forEach((c, k) => { const x = E("th"); if (al[k]) x.style.textAlign = al[k]; inline(x, c); tr0.appendChild(x); });
    const bd = E("tbody"); tb.appendChild(bd);
    lines.slice(2).forEach(l => { const r = E("tr"); cells(l).forEach((c, k) => { const x = E("td"); if (al[k]) x.style.textAlign = al[k]; inline(x, c); r.appendChild(x); }); bd.appendChild(r); });
    return w;
  }
  function md(box, src) {
    box.textContent = "";
    const lines = String(src || "").replace(/\r\n?/g, "\n").split("\n"); let i = 0, para = [], stack = [];
    const flush = () => { if (para.length) { const p = E("p"); inline(p, para.join("\n")); box.appendChild(p); para = []; } };
    const endList = () => { stack = []; };
    while (i < lines.length) {
      const l = lines[i]; let m;
      if ((m = l.match(/^\s*(`{3,}|~{3,})\s*([^`\s]*)\s*$/))) {
        flush(); endList(); const f = m[1], code = []; i++;
        while (i < lines.length && !new RegExp("^\\s*" + (f[0] === "`" ? "`" : "~") + "{" + f.length + ",}\\s*$").test(lines[i])) code.push(lines[i++]);
        i++; box.appendChild(codeBlock(code.join("\n"), m[2])); continue;
      }
      if (!l.trim()) { flush(); i++; if (stack.length && !(lines[i] || "").match(/^\s*([-*+]|\d{1,3}[.)])\s+/)) endList(); continue; }
      if ((m = l.match(/^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$/))) { flush(); endList(); const h = E("h" + Math.min(6, m[1].length + 2)); inline(h, m[2]); box.appendChild(h); i++; continue; }
      if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(l) && !para.length) { endList(); box.appendChild(E("hr")); i++; continue; }
      if (/^\s{0,3}>/.test(l)) { flush(); endList(); const q = []; while (i < lines.length && /^\s{0,3}>/.test(lines[i])) q.push(lines[i++].replace(/^\s{0,3}>\s?/, ""));
        const b = E("blockquote"); md(b, q.join("\n")); box.appendChild(b); continue; }
      if (l.includes("|") && i + 1 < lines.length && SEP.test(lines[i + 1]) && lines[i + 1].includes("-")) {
        flush(); endList(); const tl = [l, lines[i + 1]]; i += 2; while (i < lines.length && lines[i].includes("|") && lines[i].trim()) tl.push(lines[i++]);
        box.appendChild(table(tl)); continue; }
      if ((m = l.match(/^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$/))) {
        flush(); const ind = m[1].replace(/\t/g, "    ").length, tag = /\d/.test(m[2]) ? "ol" : "ul";
        while (stack.length && stack[stack.length - 1].ind > ind) stack.pop();
        let top = stack[stack.length - 1];
        if (!top || ind > top.ind || top.el.tagName.toLowerCase() !== tag) {
          const ls = E(tag); if (tag === "ol" && parseInt(m[2], 10) > 1) ls.start = parseInt(m[2], 10);
          if (top && ind > top.ind && top.el.lastElementChild) top.el.lastElementChild.appendChild(ls); else { if (top && ind <= top.ind) stack.pop(); box.appendChild(ls); }
          top = {ind: ind, el: ls}; stack.push(top);
        }
        const li = E("li"); inline(li, m[3]); top.el.appendChild(li); i++; continue;
      }
      if (stack.length && /^\s{2,}\S/.test(l)) { const li = stack[stack.length - 1].el.lastElementChild; if (li) { li.appendChild(E("br")); inline(li, l.trim()); } i++; continue; }
      endList(); para.push(l); i++;
    }
    flush();
  }
  window.MWCC = {md: md};                                   // the test renders tricky Markdown with it
  // ---- preview of files (639zzzzk_claude_x_vorschau): only elements and text; pictures and SVG only as <img>; never HTML of a file ----
  const KB = n => n >= 1048576 ? (Math.round(n / 104857.6) / 10) + " MB" : Math.max(1, Math.round((n || 0) / 1024)) + " KB";
  const WERR = {max_uses_exceeded: "The limit of web searches for this question is reached.", too_many_requests: "The web search is busy right now - try again in a moment.",
    invalid_tool_input: "The search or web address was not valid.", query_too_long: "The search was too long.", request_too_large: "The search was too large (long list of blocked domains?).",
    unavailable: "The web search is not available right now.", url_not_allowed: "This web address is not allowed (blocked domain or protected address).",
    url_not_accessible: "The page could not be loaded.", url_not_in_prior_context: "Claude may only open web addresses that appeared in the chat or in a search.",
    url_too_long: "The web address is too long.", unsupported_content_type: "This kind of page cannot be read (only text, HTML and PDF).", content_too_large: "The page or PDF is too large."};
  const ICO = {image: "🖼", svg: "🖼", pdf: "📄", text: "📄", md: "📝", csv: "📊", json: "🧾", audio: "🎵", video: "🎬", file: "📦"};
  const PVI = {};
  function fileInfo(fid) { if (!PVI[fid]) PVI[fid] = get("/api/claude/file?id=" + encodeURIComponent(fid) + "&lang=" + L()).then(j => { if (!(j && j.ok)) { delete PVI[fid]; return null; }
    if (j.file.thumb === null && j.file.kind === "pdf") setTimeout(() => { delete PVI[fid]; }, 3000); return j.file; }); return PVI[fid]; }
  const extKind = n => { const e = (/\.([A-Za-z0-9]+)$/.exec(n || "") || [])[1]; const x = (e || "").toLowerCase();
    return x === "md" || x === "markdown" ? "md" : x === "csv" || x === "tsv" ? "csv" : x === "json" || x === "geojson" ? "json" : "text"; };
  function attFile(x, mi, k) {                              // an attachment of the user as a «file» for the preview
    const q = mi != null && cid ? "/api/claude/att?cid=" + encodeURIComponent(cid) + "&mi=" + mi + "&k=" + k : "";
    if (x.kind === "image") { const loc = x.local && x.local.thumb; return {name: x.name, size: x.size, kind: "image", small: x.thumb ? "data:image/jpeg;base64," + x.thumb : "",
      raw: loc || (q && x.full !== false ? q : (x.thumb ? "data:image/jpeg;base64," + x.thumb : "")), dl: loc || (q || ""), att: ""}; }
    let txt = x.head || "";
    if (x.local && x.local.data) { try { txt = new TextDecoder().decode(Uint8Array.from(atob(x.local.data), c => c.charCodeAt(0))); } catch (e) {} }
    const kind = extKind(x.name);
    return {name: x.name, size: x.size, kind: kind, sep: /\.tsv$/i.test(x.name) ? "\t" : ",", text: txt, cut: !x.local && (x.size || 0) > txt.length + 4, att: x.local ? "" : q,
      dl: "", blob: !!x.local};
  }
  function csvRows(src, sep, maxR) {                         // a small CSV reader: quotes, «""», line breaks inside quotes
    const rows = []; let row = [], f = "", q = false, i = 0; src = String(src || "");
    while (i < src.length && rows.length < maxR) { const c = src[i];
      if (q) { if (c === '"') { if (src[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"' && !f) q = true; else if (c === sep) { row.push(f); f = ""; } else if (c === "\n" || c === "\r") { if (c === "\r" && src[i + 1] === "\n") i++; row.push(f); rows.push(row); row = []; f = ""; }
      else f += c; i++; }
    if ((f || row.length) && rows.length < maxR) { row.push(f); rows.push(row); }
    return rows;
  }
  function csvTable(rows, maxC) {
    const w = E("div", "cc-tbl"), tb = E("table"); w.appendChild(tb); const hd = E("thead"), bd = E("tbody"); tb.append(hd, bd);
    rows.forEach((r, k) => { const tr = E("tr"); r.slice(0, maxC).forEach(c => tr.appendChild(E(k ? "td" : "th", "", c.length > 200 ? c.slice(0, 200) + "…" : c)));
      if (r.length > maxC) tr.appendChild(E(k ? "td" : "th", "", "…")); (k ? bd : hd).appendChild(tr); });
    return w;
  }
  function jsonText(src, cut) { if (!cut) { try { return JSON.stringify(JSON.parse(src), null, 2); } catch (e) {} } return String(src || ""); }
  function textInto(box, f, big) {                           // text / Markdown / CSV / JSON - always as text or built elements
    const src = String(f.text || ""), lim = big ? 65536 : 900;
    if (f.kind === "md") { const d = E("div", "cc-md"); md(d, src.slice(0, big ? lim : 1400)); box.appendChild(d); }
    else if (f.kind === "csv") { const rows = csvRows(src, f.sep || ",", big ? 500 : 6); box.appendChild(csvTable(rows, big ? 40 : 6));
      if (big) box.appendChild(E("div", "cc-vnote", rows.length + " " + t("rows") + (f.cut || rows.length >= 500 ? " · " + t("Shortened – the whole file: download.") : ""))); }
    else { const p = E("pre"); const x = f.kind === "json" ? jsonText(src, f.cut) : src; p.textContent = big ? x.slice(0, lim) : x.split("\n").slice(0, 14).join("\n").slice(0, lim); box.appendChild(p); }
    if (big && f.cut && f.kind !== "csv") box.appendChild(E("div", "cc-vnote", t("Shortened – the whole file: download.")));
  }
  function mediaEl(f, big) { const v = E(f.kind === "audio" ? "audio" : "video"); v.controls = true; v.preload = big ? "metadata" : "none";
    if (f.kind === "video") { v.playsInline = true; v.setAttribute("playsinline", ""); if (f.small) v.poster = f.small; } v.src = f.raw; return v; }
  function pvCard(f) {
    const c = E("div", "cc-pv"), h = E("div", "cc-pv-h"), b = E("div", "cc-pv-b"); c.tabIndex = 0; c.setAttribute("role", "button");
    c.setAttribute("aria-label", t("Show it big") + ": " + f.name); c.title = t("Show it big");
    h.append(E("span", "", ICO[f.kind] || "📦"), E("b", "", f.name), E("small", "", f.size ? KB(f.size) : ""), E("span", "ar", "⤢")); c.appendChild(h);
    const img = src => { const im = E("img"); im.loading = "lazy"; im.alt = f.name; im.src = src; im.onerror = () => { im.replaceWith(E("div", "cc-pv-m", t("No preview for this file type."))); }; return im; };
    if ((f.kind === "image" || f.kind === "svg") && (f.small || (f.raw && !f.raw_big))) b.appendChild(img(f.small || f.raw));
    else if (f.kind === "pdf") b.appendChild(f.small ? img(f.small) : E("div", "cc-pv-m", f.thumb === null ? t("The first page is being prepared …") : "PDF"));
    else if (f.kind === "audio" || f.kind === "video") b.appendChild(mediaEl(f, false));
    else if (["text", "md", "csv", "json"].includes(f.kind)) { textInto(b, f, false); b.appendChild(E("div", "cc-pv-f")); }
    else b.appendChild(E("div", "cc-pv-m", t("No preview for this file type.")));
    c.appendChild(b);
    c.onclick = e => { if (e.target.closest("audio,video,a")) return; e.preventDefault(); e.stopPropagation(); view(f); };
    c.onkeydown = e => { if ((e.key === "Enter" || e.key === " ") && e.target === c) { e.preventDefault(); view(f); } };
    return c;
  }
  // ---- the big view over the chat: ‹ Back (also Esc and the back of the browser), ⬇ Download ----
  let VW = null, vBlob = "";
  function vClose(fromPop) {
    if (!VW) return; const was = VW; VW = null; const w = $i("cc-view"); w.hidden = true; $i("cc-vbody").textContent = ""; document.documentElement.classList.remove("cc-vopen");
    if (vBlob) { URL.revokeObjectURL(vBlob); vBlob = ""; }
    if (!fromPop && was.pushed) { try { history.back(); } catch (e) {} }
    if (was.back && was.back.focus) try { was.back.focus(); } catch (e) {}
  }
  async function view(f) {
    if (VW) vClose(false);
    VW = {f: f, back: document.activeElement, pushed: false};
    try { history.pushState({ccv: 1}, "", location.href); VW.pushed = true; } catch (e) {}
    const w = $i("cc-view"), body = $i("cc-vbody"), dl = $i("cc-vdl"); body.textContent = ""; $i("cc-vname").textContent = f.name;
    $i("cc-vback").textContent = t("‹ Back"); dl.textContent = t("⬇ Download"); dl.setAttribute("download", f.name || "datei"); dl.hidden = false;
    if (f.dl) dl.href = f.dl; else if (f.blob || f.att) { dl.href = "#"; dl.hidden = true; } else dl.hidden = true;
    w.hidden = false; document.documentElement.classList.add("cc-vopen"); $i("cc-vback").focus();
    if (f.att && f.kind !== "image") { const j = await get(f.att + "&lang=" + L()); if (j && j.ok) { f = Object.assign({}, f, {text: j.text, cut: j.cut, att: ""}); } }
    if (!VW) return;
    if (f.kind !== "image" && (f.blob || (!f.dl && f.text != null))) { vBlob = URL.createObjectURL(new Blob([f.text || ""], {type: "text/plain"})); dl.href = vBlob; dl.hidden = false; }
    const im = src => { const x = E("img"); x.alt = f.name; x.src = src; return x; };
    if ((f.kind === "image" || f.kind === "svg") && (f.raw || f.big)) body.appendChild(im(f.raw_big && f.big ? f.big : (f.raw || f.big)));
    else if (f.kind === "pdf") { if (f.big) body.appendChild(im(f.big)); else body.appendChild(E("div", "cc-vnote", f.thumb === null ? t("The first page is being prepared …") : t("No preview for this file type.")));
      if (f.raw) { const a = E("a", "btn", "📄 " + t("Open the PDF")); a.href = f.raw; a.target = "_blank"; a.rel = "noopener noreferrer"; body.appendChild(a); } }
    else if (f.kind === "audio" || f.kind === "video") body.appendChild(mediaEl(f, true));
    else if (["text", "md", "csv", "json"].includes(f.kind)) textInto(body, f, true);
    else { const c = E("div", "cc-vcard"); c.append(E("i", "", ICO[f.kind] || "📦"), E("b", "", f.name), E("p", "cc-vnote", (f.size ? KB(f.size) + " · " : "") + t("No preview for this file type.")));
      if (!dl.hidden) { const a = E("a", "btn", t("⬇ Download")); a.href = dl.href; a.setAttribute("download", f.name || "datei"); c.appendChild(a); } body.appendChild(c); }
  }
  $i("cc-vback").onclick = () => vClose(false);
  window.addEventListener("popstate", () => { if (VW) vClose(true); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && VW) { e.preventDefault(); e.stopPropagation(); vClose(false); } }, true);
  $i("cc-view").addEventListener("keydown", e => { if (e.key !== "Tab") return; const fo = [...$i("cc-view").querySelectorAll("button,a[href]:not([hidden]),audio,video")].filter(x => !x.hidden && x.offsetParent !== null);
    if (!fo.length) return; const a = fo[0], z = fo[fo.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } });
  window.MWCC.view = view; window.MWCC.fileInfo = fileInfo;
  const CX = {view: f => view(f), hint: s => hint(s), ask: (p, x) => askVia(p, x), busy: () => !!cur};   // the helpers for MWCCX (639zzzzk_claude_zzzzz_zeigen)
  // ---- the page ----------------------------------------------------------------------------------------------------------------
  const hint = s => { $i("cc-hint").textContent = s || ""; };
  function labels() {
    $i("cc-back").textContent = "‹ " + t("More"); $i("cc-side-t").textContent = t("Conversations"); $i("cc-model-l").textContent = t("Model");
    $i("cc-list-btn").title = t("Conversations"); $i("cc-list-btn").setAttribute("aria-label", t("Conversations"));
    $i("cc-new").title = t("New conversation"); $i("cc-new").setAttribute("aria-label", t("New conversation"));
    fullPaint(); liveBtnPaint(); $i("cc-newbtn").textContent = "↓ " + t("New answer");
    $i("cc-jt").title = t("To the beginning of the chat"); $i("cc-jt").setAttribute("aria-label", t("To the beginning of the chat"));
    $i("cc-jb").title = t("To the end of the chat"); $i("cc-jb").setAttribute("aria-label", t("To the end of the chat")); $i("cc-live-x").title = t("Close the preview");
    $i("cc-live-x").setAttribute("aria-label", t("Close the preview")); livePaint();
    $i("cc-clip").title = t("Attach a picture or a text file"); $i("cc-clip").setAttribute("aria-label", t("Attach a picture or a text file"));
    [["cc-face-in", "Face"], ["cc-live-btn", "Preview"], ["cc-full-in", "Full screen"], ["cc-web-in", "Internet"]].forEach(([i, k]) => { $i(i).dataset.l = t(k); });
    $i("cc-web-in").title = t("Search the internet"); $i("cc-web-in").setAttribute("aria-label", t("Search the internet"));
    [["cc-p-file", "Picture or text file"], ["cc-p-bs", "Scan a sheet"], ["cc-p-cam", "Camera picture"]].forEach(([i, k]) => { const e = $i(i); if (e) e.querySelector(".u-t").textContent = t(k); });
    $i("cc-ex").replaceChildren(...[["🌙", "What happened last night?"], ["🔋", "How long will the battery last?"], ["🌤", "What will the weather be like tomorrow?"], ["✍️", "Help me write a text."]]
      .map(([i, k]) => UI.tile({ic: i, t: t(k), on: () => { $i("cc-q").value = t(k); grow(); $i("cc-q").focus(); }})));
    $i("cc-q").placeholder = t("Message to Claude …"); goBtn(); sumPaint(); pPaint(); if (!$i("cc-plist").hidden) pListPaint();
    $i("cc-intro-p").textContent = t("Ask anything – Claude answers in detail. Only what you write and attach goes to the cloud service: no data of MoveEye, no camera picture.");
    $i("cc-intro-q").textContent = t("Stored only on this device. Claude cannot switch anything in MoveEye.");
    $i("cc-nc-t").textContent = "☁ " + t("No cloud service set up");
    $i("cc-nc-p").textContent = t("The chat uses the cloud service of Blinki (address, key, format). Enter them under «Ask Blinki» → ⚙️ Blinki settings → Cloud.");
    $i("cc-nc-a").textContent = t("Open «Ask Blinki»") + " ›";
    const rd = $i("cc-read"); [["off", t("off")], ["phone", t("Phone")], ["pi", t("MoveEye loudspeaker")]].forEach(([v, x], k) => { rd.options[k].textContent = x; });
    rd.title = t("Read the answer aloud"); rd.setAttribute("aria-label", t("Read the answer aloud")); rd.value = LS.get("mw-cc-read", "off");
    $i("cc-mic").title = t("Hold to speak"); $i("cc-mic").setAttribute("aria-label", t("Hold to speak")); $i("cc-hush").textContent = "🔇 " + t("Stop reading");
    $i("cc-vc-t").textContent = t("Voice at the device"); $i("cc-read-l").textContent = t("Read aloud"); $i("cc-prof-l").textContent = t("Profile"); $i("cc-vc-il").textContent = t("End after silence (s)");
    $i("cc-vc-p").textContent = t("Start with the QR card «Conversation with Claude» or here. MoveEye listens, Claude answers from the loudspeaker, then MoveEye listens again. End: silence, «Bye Claude» or the button. Stop speaking: button «Acknowledge alarm» or clap twice.");
  }
  function goBtn() { const b = $i("cc-go"), run = !!cur; b.textContent = run ? "⏹" : "➤"; b.classList.toggle("stop", run);
    b.title = run ? t("Stop") : t("Send"); b.setAttribute("aria-label", b.title); }
  function chip() {
    const c = S.cloud || {}, ch = $i("cc-chip"); ch.className = "cc-chip" + (c.ready ? "" : " no");
    $i("cc-chip-t").textContent = c.ready ? "☁ " + t("Sent to") + " " + (c.name || t("Cloud")) : t("No cloud service set up");
    $i("cc-nocloud").hidden = !!c.ready; $i("cc-ex").hidden = !c.ready; $i("cc-q").disabled = !c.ready; $i("cc-clip").disabled = !c.ready;
    const dl = $i("cc-models"); dl.textContent = ""; (S.models || []).forEach(m => { const o = E("option"); o.value = m; dl.appendChild(o); });
    mpaint(); voice(); tools(); pPaint();
  }
  // ---- «🧠 Model»: a list (639zzzzk_claude_zzz_modelle: models of the service, price, 🧪 / 🌐), «Other …» = the text field ----
  var MOTHER = false, MWAIT = 0;
  function mpaint() {
    const sel = $i("cc-model-sel"), inp = $i("cc-model"); if (!sel || !S) return;
    const cur = inp.value.trim(), ML = (S.mlist || []).slice();
    if (cur && !ML.some(m => m.id === cur)) ML.push({id: cur, name: cur});
    sel.textContent = "";
    ML.forEach(m => { const o = E("option"); o.value = m.id;
      o.textContent = (m.name || m.id) + (m.price ? " · " + m.price : "") + (m.code || m.web ? " · " + (m.code ? "🧪" : "") + (m.web ? "🌐" : "") : "") +
        (m.id === S.model ? " · " + t("default") : ""); o.title = m.id;
      sel.appendChild(o); });
    const ot = E("option"); ot.value = "\u0001"; ot.textContent = t("Other …"); sel.appendChild(ot);
    sel.value = MOTHER ? "\u0001" : (cur || S.model || (ML[0] || {}).id || "\u0001");
    inp.hidden = !MOTHER && sel.value !== "\u0001"; inp.placeholder = t("Model name"); inp.setAttribute("aria-label", t("Model name"));
    sel.setAttribute("aria-label", t("Model"));
    const mm = ML.find(m => m.id === sel.value) || {}; $i("cc-model-n").textContent = mm.name || mm.id || "";
    $i("cc-model-p").textContent = [mm.price, (mm.code ? "🧪" : "") + (mm.web ? "🌐" : "")].filter(Boolean).join(" · ");
    sel.title = (S.msrc === "api" || S.msrc === "old" ? t("Models of the service (updated every 24 h)") : t("Known models - the service gave no list")) +
      " · " + t("Price per 1 million tokens (input/output) · 🧪 code · 🌐 internet");
    sumPaint();
    if (S.msrc === "wait" && MWAIT < 3) { MWAIT++; setTimeout(async () => { const st = await get("/api/claude/state?lang=" + L()); if (st && st.state) { S = st.state; mpaint(); } }, 2500); }
  }
  $i("cc-model-sel").onchange = () => { const sel = $i("cc-model-sel"), inp = $i("cc-model");
    if (sel.value === "\u0001") { MOTHER = true; inp.hidden = false; inp.value = ""; inp.focus(); return; }
    MOTHER = false; inp.hidden = true; inp.value = sel.value; inp.onchange(); };
  const when = ts => { if (!ts) return ""; const d = new Date(ts * 1000), n = new Date(), p = x => String(x).padStart(2, "0");
    return (d.toDateString() === n.toDateString() ? "" : p(d.getDate()) + "." + p(d.getMonth() + 1) + ". ") + p(d.getHours()) + ":" + p(d.getMinutes()); };
  function list() {
    const box = $i("cc-list"); box.textContent = "";
    if (!(S.convs || []).length) { box.appendChild(E("div", "cc-empty", t("No conversations yet."))); return; }
    S.convs.forEach(c => {
      const row = E("div", "cc-conv" + (c.id === cid ? " cur" : "")), o = E("button", "cc-open"); o.type = "button"; row.dataset.id = c.id;
      o.append(E("b", "", c.title || "…"), E("small", "", when(c.t) + (c.model ? " · " + c.model : "")));
      o.onclick = () => { openConv(c.id); if (innerWidth < 900) side(false); };
      const rn = E("button", "sec", "✏️"), del = E("button", "sec", "🗑"); rn.type = del.type = "button";
      rn.title = t("Rename"); rn.setAttribute("aria-label", t("Rename") + ": " + (c.title || "")); del.title = t("Delete"); del.setAttribute("aria-label", t("Delete") + ": " + (c.title || ""));
      rn.onclick = async () => { const v = prompt(t("New name of the conversation:"), c.title || ""); if (v == null || !v.trim()) return;
        const j = await api("/api/claude/conv", {action: "rename", id: c.id, title: v}); if (!j.ok) alert(j.error); else { S.convs = j.convs; list(); if (c.id === cid) $i("cc-title").textContent = v.trim(); } };
      del.onclick = async () => { if (!confirm(t("Delete this conversation? It cannot be undone.") + "\n«" + (c.title || "…") + "»")) return;
        const j = await api("/api/claude/conv", {action: "delete", id: c.id}); if (!j.ok) { alert(j.error); return; } S.convs = j.convs;
        if (c.id === cid) { if (cur) cur.gone = true; cur = null; goBtn(); fresh(); } list(); };
      row.append(o, rn, del); box.appendChild(row);
    });
  }
  function side(open) { const s = $i("cc-side"); s.classList.toggle("open", open); $i("cc-list-btn").setAttribute("aria-expanded", open ? "true" : "false"); }
  $i("cc-list-btn").onclick = () => side(!$i("cc-side").classList.contains("open"));
  // ---- ⛶ full screen: only the chat (no menu bars); ⛶ / × / Esc back. /claude/voll starts in it; the browser's own full screen where it can ----
  const VOLL = location.pathname === "/claude/voll", HTML = document.documentElement;
  let fsMine = false;
  function fullPaint() { const on = HTML.classList.contains("cc-full"), x = $i("cc-full-x"), bi = $i("cc-full-in");   // ⛶ only in the row below (owner 08.12.2026)
    x.title = t("Leave full screen"); x.setAttribute("aria-label", x.title);
    bi.setAttribute("aria-pressed", on ? "true" : "false"); bi.title = on ? t("Leave full screen") : t("Full screen"); bi.setAttribute("aria-label", bi.title); }
  function full(on) {
    if (on && window.top !== window) { try {                // in the small window of «Mehr»: the whole tab; remember where it came from
      const tl = window.top.location; try { sessionStorage.setItem("mw-cc-full-back", tl.pathname + tl.search); } catch (e) {}
      tl.href = "/claude/voll"; return; } catch (e) {} }
    // 4.66.0 (owner 09.12.2026): leaving the full screen that came from the window of «Mehr» goes back into that window (its shell with
    // symbol, title and the round ×) - not to the bare page /claude without ×
    let back = ""; try { back = (!on && sessionStorage.getItem("mw-cc-full-back")) || ""; if (!on) sessionStorage.removeItem("mw-cc-full-back"); } catch (e) {}
    if (!on && /^\/[A-Za-z0-9_\/-]*(\?[^#]*)?$/.test(back) && !back.startsWith("/claude") && window.top === window) {
      try { sessionStorage.removeItem("mw-cc-full"); } catch (e) {}
      const fe = document.fullscreenElement || document.webkitFullscreenElement;
      if (fe && fsMine) { fsMine = false; const ex = document.exitFullscreen || document.webkitExitFullscreen; try { const p = ex && ex.call(document); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
      location.replace(back + "#f=" + encodeURIComponent("/claude")); return; }
    HTML.classList.toggle("cc-full", on);
    try { if (on) sessionStorage.setItem("mw-cc-full", "1"); else sessionStorage.removeItem("mw-cc-full"); } catch (e) {}
    if (!on && VOLL) { try { history.replaceState(history.state, "", "/claude" + location.search); } catch (e) {} }
    const fe = document.fullscreenElement || document.webkitFullscreenElement;
    if (on && !fe) { const rq = HTML.requestFullscreen || HTML.webkitRequestFullscreen;      // PC / Android; the iPhone keeps the page view
      if (rq) { try { const p = rq.call(HTML); fsMine = true; if (p && p.catch) p.catch(() => { fsMine = false; }); } catch (e) { fsMine = false; } } }
    if (!on && fe && fsMine) { fsMine = false; const ex = document.exitFullscreen || document.webkitExitFullscreen; try { const p = ex && ex.call(document); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
    fullPaint(); window.scrollTo(0, document.documentElement.scrollHeight);
  }
  const fsOff = () => { if (fsMine && !(document.fullscreenElement || document.webkitFullscreenElement)) { fsMine = false; if (HTML.classList.contains("cc-full")) full(false); } };
  document.addEventListener("fullscreenchange", fsOff); document.addEventListener("webkitfullscreenchange", fsOff);
  $i("cc-full-x").onclick = () => full(false);
  $i("cc-full-in").onclick = () => full(!HTML.classList.contains("cc-full"));   // ⛶ in the row below (no scrolling up)
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !e.defaultPrevented && HTML.classList.contains("cc-full") && !VW) { e.preventDefault(); full(false); } });
  if (VOLL) HTML.classList.add("cc-full");
  fullPaint();
  window.MWCC.full = full;
  // ---- no automatic scrolling: the view stays where it is; «↓ New answer» while something new is below (only sending jumps down once) ----
  let pend = false;
  const below = () => document.documentElement.scrollHeight - (innerHeight + scrollY) > 120;
  function newPaint() { const h = !(pend && below()); if ($i("cc-newbtn").hidden !== h) $i("cc-newbtn").hidden = h; }
  function grew() { if (below()) pend = true; newPaint(); }
  function toEnd(smooth) { pend = false; newPaint(); window.scrollTo({top: document.documentElement.scrollHeight, behavior: smooth ? "smooth" : "auto"}); }
  addEventListener("scroll", () => { if (pend && !below()) pend = false; newPaint(); }, {passive: true});
  // 5.7.0 (Besitzer 19.12.2026, Variante A): ⤒ to the beginning / ⤓ to the end of the chat - only while scrolling, 2 s, only where it helps
  let jtm = 0;
  function jumpPaint(show) { const top = scrollY < 120, end = !below(), a = $i("cc-jt"), b = $i("cc-jb");
    const sa = show && !top, sb = show && !end; a.classList.toggle("on", sa); b.classList.toggle("on", sb);
    a.setAttribute("aria-hidden", sa ? "false" : "true"); b.setAttribute("aria-hidden", sb ? "false" : "true"); a.tabIndex = sa ? 0 : -1; b.tabIndex = sb ? 0 : -1; }
  addEventListener("scroll", () => { jumpPaint(true); clearTimeout(jtm); jtm = setTimeout(() => jumpPaint(false), 2000); }, {passive: true});
  $i("cc-jt").onclick = () => { window.scrollTo({top: 0, behavior: "smooth"}); clearTimeout(jtm); jtm = setTimeout(() => jumpPaint(false), 2000); };
  $i("cc-jb").onclick = () => { toEnd(true); clearTimeout(jtm); jtm = setTimeout(() => jumpPaint(false), 2000); };
  $i("cc-newbtn").onclick = () => toEnd(true);
  try { new ResizeObserver(() => document.documentElement.style.setProperty("--cc-inh", document.querySelector(".cc-in").offsetHeight + "px")).observe(document.querySelector(".cc-in")); } catch (e) {}
  // iPhone: the keyboard covers the bottom of the page (the layout stays) - lift the input over it (visualViewport); Android shrinks the page itself
  function kbFix(vv) { vv = vv || window.visualViewport; if (!vv) return 0;
    const kb = Math.max(0, Math.round(innerHeight - vv.height - vv.offsetTop)), on = kb > 40;
    HTML.style.setProperty("--cc-kb", (on ? kb : 0) + "px"); HTML.classList.toggle("cc-kb", on); return on ? kb : 0; }
  if (window.visualViewport) { visualViewport.addEventListener("resize", () => kbFix()); visualViewport.addEventListener("scroll", () => kbFix()); }
  window.MWCC.kbFix = kbFix;
  // ---- 👁 live preview: a picture (SVG / HTML) grows while Claude writes it - from the file tool (its input as it comes, j.live) or
  // from a ```svg / ```html block of the text. Only as <img> of a blob (SVG: no scripts, nothing from outside) or in an iframe with
  // sandbox="" (HTML: no scripts); never innerHTML of Claude's text ----
  const LV = {on: LS.get("mw-cc-live", "1") === "1", closed: false, k: 0, json: "", kind: "", src: "", name: "", done: false, shown: "", url: "", tm: 0, last: 0};
  function liveBtnPaint() { const b = $i("cc-live-btn"); b.setAttribute("aria-pressed", LV.on ? "true" : "false");
    b.title = t("Live preview of pictures (SVG / HTML) while Claude writes them") + (LV.on ? "" : " · " + t("off")); b.setAttribute("aria-label", b.title); }
  function livePaint() { const sh = LV.on && !LV.closed && !!LV.kind && !!LV.shown; if ($i("cc-live").hidden !== !sh) $i("cc-live").hidden = !sh;
    HTML.classList.toggle("cc-live-on", sh);
    $i("cc-live-t").textContent = "👁 " + t("Live preview") + (LV.name ? " · " + LV.name : ""); $i("cc-live-s").textContent = LV.done ? "✓ " + t("picture complete") : t("is being made …"); }
  $i("cc-live-btn").onclick = () => { LV.on = !LV.on; LS.set("mw-cc-live", LV.on ? "1" : "0"); LV.closed = false; liveBtnPaint(); if (LV.on) liveShow(true); livePaint(); };
  $i("cc-live-x").onclick = () => { LV.closed = true; livePaint(); };
  function liveReset() { LV.k = 0; LV.json = ""; LV.kind = ""; LV.src = ""; LV.name = ""; LV.done = false; LV.shown = ""; LV.closed = false; clearTimeout(LV.tm);
    if (LV.url) URL.revokeObjectURL(LV.url); LV.url = ""; const bx = $i("cc-live-b"); bx.textContent = ""; bx.dataset.n = "0"; bx.dataset.final = "0"; livePaint(); }
  function pjStr(src, key) {                                  // the value of "key" in a JSON that is still being written
    const m = new RegExp('(?:^|[{,\\s])"' + key + '"\\s*:\\s*"').exec(src); if (!m) return null;
    let i = m.index + m[0].length, out = "";
    while (i < src.length) { const c = src[i];
      if (c === '"') return out;
      if (c === "\\") { const n = src[i + 1]; if (n == null) break;
        if (n === "u") { const h = src.substr(i + 2, 4); if (!/^[0-9a-fA-F]{4}$/.test(h)) break; out += String.fromCharCode(parseInt(h, 16)); i += 6; continue; }
        out += ({n: "\n", t: "\t", r: "\r", b: "\b", f: "\f"})[n] || n; i += 2; continue; }
      out += c; i++; }
    return out;
  }
  function kindOf(name, src) { const s = String(src || "").trimStart().slice(0, 300).toLowerCase(), n = String(name || "").toLowerCase();
    if (/\.svg$/.test(n) || s.startsWith("<svg") || (s.startsWith("<?xml") && s.includes("<svg"))) return "svg";
    if (/\.html?$/.test(n) || s.startsWith("<!doctype html") || s.startsWith("<html")) return "html"; return ""; }
  function fenceOf(txt) {                                     // the last ```svg / ```html block of the text, also unfinished
    const re = /(^|\n)[ \t]*(`{3,}|~{3,})[ \t]*(svg|html|xml)[ \t]*\n/gi; let m, last = null; while ((m = re.exec(txt))) last = m;
    if (!last) return null; const body = txt.slice(last.index + last[0].length), f = last[2];
    const e = new RegExp("\\n[ \\t]*\\" + f[0] + "{" + f.length + ",}[ \\t]*(\\n|$)").exec("\n" + body);
    const src = e ? body.slice(0, Math.max(0, e.index - 1)) : body, k = last[3].toLowerCase() === "html" ? "html" : kindOf("", src) || (last[3].toLowerCase() === "svg" ? "svg" : "");
    return k ? {src: src, kind: k, done: !!e, name: k.toUpperCase()} : null;
  }
  function closeSvg(s) {                                      // an unfinished SVG made whole: cut the tag being written, close the open ones
    const i = s.search(/<svg[\s>]/i); if (i < 0) return ""; s = s.slice(i);
    const cm = s.lastIndexOf("<!--"); if (cm > s.lastIndexOf("-->")) s = s.slice(0, cm);
    const cd = s.lastIndexOf("<![CDATA["); if (cd > s.lastIndexOf("]]>")) s = s.slice(0, cd);
    const lt = s.lastIndexOf("<"), gt = s.lastIndexOf(">"); if (lt > gt) s = s.slice(0, lt);
    s = s.replace(/&[#\w]*$/, "");
    const scan = s.replace(/<!--[\s\S]*?-->/g, "").replace(/<!\[CDATA\[[\s\S]*?\]\]>/g, ""), st = [], re = /<(\/?)([a-zA-Z][\w:.-]*)\b(?:[^>"']|"[^"]*"|'[^']*')*?(\/?)>/g; let m;
    while ((m = re.exec(scan))) { if (m[3]) continue; if (m[1]) { const k = st.lastIndexOf(m[2]); if (k >= 0) st.length = k; } else st.push(m[2]); }
    if (!/^<svg[^>]*\sxmlns=/i.test(s)) s = s.replace(/^<svg/i, '<svg xmlns="http://www.w3.org/2000/svg"');
    return s + st.reverse().map(n => "</" + n + ">").join("");
  }
  function liveRender() {
    LV.last = Date.now(); const bx = $i("cc-live-b"), src = LV.src, fin = LV.done;
    if (LV.kind === "svg") { const svg = closeSvg(src); if (!svg) return;
      const url = URL.createObjectURL(new Blob([svg], {type: "image/svg+xml"})), im = new Image(); im.alt = LV.name || "SVG";
      im.onload = () => { if (LV.src !== src && LV.shown && !fin) { URL.revokeObjectURL(url); return; }
        bx.replaceChildren(im); if (LV.url) URL.revokeObjectURL(LV.url); LV.url = url; LV.shown = src; bx.dataset.n = String(src.length); bx.dataset.final = fin ? "1" : "0"; livePaint(); };
      im.onerror = () => URL.revokeObjectURL(url); im.src = url; return; }
    if (LV.kind === "html") { let h = src; const lt = h.lastIndexOf("<"), gt = h.lastIndexOf(">"); if (lt > gt) h = h.slice(0, lt);
      const url = URL.createObjectURL(new Blob([h], {type: "text/html"})); let fr = bx.querySelector("iframe");
      if (!fr) { fr = document.createElement("iframe"); fr.setAttribute("sandbox", ""); fr.setAttribute("referrerpolicy", "no-referrer"); fr.title = LV.name || "HTML"; bx.replaceChildren(fr); }
      fr.src = url; if (LV.url) { const o = LV.url; setTimeout(() => URL.revokeObjectURL(o), 1500); } LV.url = url; LV.shown = src;
      bx.dataset.n = String(src.length); bx.dataset.final = fin ? "1" : "0"; livePaint(); }
  }
  function liveShow(now) { if (!LV.on || !LV.kind) return; clearTimeout(LV.tm);
    const gap = LV.kind === "html" ? 400 : 150, w = now || LV.done ? 0 : Math.max(0, gap - (Date.now() - LV.last)); LV.tm = setTimeout(liveRender, w); }
  function liveFeed(b, v, fin) {                              // v: the job view (live = the tool input from LV.k / LV.json.length)
    const lv = v && v.live;
    if (lv) { if (lv.k !== LV.k || lv.from === 0) { LV.k = lv.k; LV.json = lv.json || ""; } else if (lv.from === LV.json.length) LV.json += lv.json || ""; else LV.k = 0; }
    let c = null;
    if (lv && LV.k === lv.k) { const body = pjStr(LV.json, "content"), path = pjStr(LV.json, "path") || ""; const k = body != null ? kindOf(path, body) : "";
      if (k) c = {src: body, kind: k, done: !!lv.done || fin, name: path.split("/").pop()}; }
    const f = fenceOf(b.text || ""); if (f && (!c || (c.done && !f.done))) c = f;
    if (!c) return;
    if (fin) c.done = true;
    if (c.src === LV.src && c.kind === LV.kind && c.done === LV.done) return;
    LV.src = c.src; LV.kind = c.kind; LV.name = c.name; LV.done = c.done; liveShow(c.done); livePaint();
  }
  window.MWCC.live = LV;
  function fresh() { liveReset(); cid = ""; conv = null; LS.set("mw-cc-cur", ""); $i("cc-chat").textContent = ""; $i("cc-intro").hidden = false;
    $i("cc-title").textContent = "Claude"; $i("cc-model").value = (S && S.model) || LS.get("mw-cc-model", "") || ""; MOTHER = false; mpaint(); if (S) list();
    pFresh(); }
  $i("cc-new").onclick = () => { if (cur) stop(); fresh(); side(false); $i("cc-q").focus(); };
  async function openConv(id) {
    const j = await api("/api/claude/conv", {action: "get", id: id});
    if (!j.ok) { if (id === cid) fresh(); return; }
    if (cur && cur.cid !== id) cur.gone = true;
    if (conv && conv.id !== j.conv.id) liveReset();
    conv = j.conv; cid = conv.id; LS.set("mw-cc-cur", cid); $i("cc-title").textContent = conv.title || "Claude";
    $i("cc-model").value = conv.model || (S && S.model) || ""; MOTHER = false; mpaint(); const box = $i("cc-chat"); box.textContent = ""; $i("cc-intro").hidden = true;
    PF.cur = conv.profile == null ? "" : conv.profile; pApply(pFind(PF.cur), false); pPaint();
    let q = null;
    conv.msgs.forEach((m, mi) => { if (m.role === "user") { q = m; meBubble(m.text, m.files, mi); } else { const b = aiBubble(); b.text = m.text; b.mi = mi; finish(b, {state: m.stopped ? "stopped" : m.err ? "error" : "done", err: m.err, cut: m.cut, model: m.model, acts: m.acts}); } });
    if (conv.job) { const b = aiBubble(); b.job = conv.job; b.cid = cid; cur = b; goBtn(); follow(b); }
    list(); box.lastElementChild && box.lastElementChild.scrollIntoView({block: "end"});
  }
  function meBubble(text, files, mi) {
    const me = E("div", "cc-me", text || ""); if ((files || []).length) { const f = E("div", "cc-files");
      files.forEach((x, k) => { const pf = attFile(x, mi, k);
        if (x.kind === "image" && x.thumb) { const im = E("img"); im.alt = x.name; im.src = "data:image/jpeg;base64," + x.thumb; im.tabIndex = 0; im.setAttribute("role", "button");
          im.title = t("Show it big"); im.onclick = () => view(pf); im.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); view(pf); } }; f.appendChild(im); }
        else if (x.kind === "text" && (pf.text || pf.att)) f.appendChild(pvCard(pf));
        else f.appendChild(E("span", "cc-file", (x.kind === "image" ? "🖼 " : "📄 ") + x.name + (x.size ? " · " + KB(x.size) : ""))); });
      me.appendChild(f); }
    $i("cc-chat").appendChild(me); $i("cc-intro").hidden = true; return me;
  }
  function aiBubble() {
    const it = E("div", "cc-ai"), wait = E("div", "cc-wait"), txt = E("div", "cc-md"), err = E("div", "cc-err"); err.hidden = true;
    it.append(wait, txt, err); $i("cc-chat").appendChild(it); return {it: it, wait: wait, txt: txt, err: err, text: "", n: 0, job: ""};
  }
  function actsBox(b, list) {
    list = list || []; if (!list.length) return;
    if (!b.ab) { b.ab = E("div", "cc-acts"); b.it.insertBefore(b.ab, b.txt); }
    if (b.abn === list.length) return; b.abn = list.length; b.ab.textContent = "";
    const pvf = [];
    const OP = {list: "listed", read: "read", write: "created", ask: "asks to overwrite (say the phrase)", upload: "loaded into the sandbox", saved: "saved", mkdir: "folder ready", outdir: "code results go here",
      ask_move: "asks to move (say the phrase)", ask_delete: "asks to delete (say the phrase)", move: "moved", trash: "moved to the trash", rmdir: "folder deleted", move_no: "not moved", delete_no: "not deleted",
      mem: "remembered", askmem: "asks to change (say the phrase)", askdel: "asks to delete (say the phrase)", askrule: "asks to save the rule (say the phrase)", del: "deleted"};
    list.forEach(a => {
      if (a.k === "code") {
        const d = E("details", "cc-x"); d.appendChild(E("summary", "", t("Code") + (a.tool ? " · " + a.tool : "") + (a.rc != null ? " · rc " + a.rc : "") + (a.err ? " · ⚠ " + t("Error") : "")));
        const pre = (lbl, txt, cls) => { if (!txt) return; d.appendChild(E("div", "cc-xl", lbl)); const p = E("pre", cls || ""); p.appendChild(E("code", "", txt)); d.appendChild(p); };
        pre(t("Code"), a.code); pre(t("Output"), a.out); pre(t("Error"), a.err, "err"); b.ab.appendChild(d);
      } else if (a.k === "file") {
        const r = E("div", "cc-xf" + (a.ok ? "" : " bad"));
        const ex = (/\.([a-z0-9]{1,6})$/i.exec(String(a.path || "")) || [])[1] || "", ic = a.op === "trash" || a.op === "ask_delete" ? "🗑" : ["list", "mkdir", "outdir", "rmdir"].includes(a.op) || !ex ? "📁" :
          /^(jpe?g|png|gif|webp|svg|bmp|heic)$/i.test(ex) ? "🖼" : /^(csv|tsv|xlsx?|ods)$/i.test(ex) ? "📊" : /^(mp3|wav|ogg|m4a|flac|opus)$/i.test(ex) ? "🔊" :
          /^(mp4|mov|webm|mkv|avi)$/i.test(ex) ? "🎞" : "📄";
        r.appendChild(document.createTextNode((a.ok ? ic + " " : "⚠ ") + "🤖 Claude/" + String(a.path || "").replace(/^\/+/, "") + " · " + t(OP[a.op] || a.op) + (a.msg ? " · " + t(a.msg) : "")));
        const fid = a.ok ? (/^[0-9a-f]{6,40}$/.test(a.fid || "") ? a.fid : ((/^\/tausch\/dl\/([0-9a-f]+)$/.exec(a.link || "") || [])[1] || "")) : "";
        if (fid) { r.appendChild(document.createTextNode(" ")); const l = E("a", "", t("Open") + " ›"); l.href = "/tausch/dl/" + fid;
          l.onclick = e => { e.preventDefault(); fileInfo(fid).then(f => f ? view(f) : hint("⚠ " + t("The file is no longer in «🤖 Claude»."))); }; r.appendChild(l);
          if (["write", "saved", "move"].includes(a.op)) { const k = pvf.indexOf(fid); if (k >= 0) pvf.splice(k, 1); pvf.push(fid); } }
        b.ab.appendChild(r);
      } else if (a.k === "web") {
        let host = ""; try { host = a.url ? new URL(a.url).hostname : ""; } catch (e) {}
        const txt = a.op === "search" ? "🌐 " + t("Searched") + ": «" + (a.q || "") + "»" + (a.err ? "" : " · " + (a.n || 0) + " " + t("results"))
          : "🌐 " + t("Page read") + (host ? ": " + host : "");
        b.ab.appendChild(E("div", "cc-xf" + (a.err ? " bad" : ""), txt + (a.err ? " · ⚠ " + t(WERR[a.err] || a.err) : "")));
      } else if (a.k === "info") { b.ab.appendChild(E("div", "cc-xf", "🔎 " + t("Knowledge looked up") + (a.title ? ": " + a.title : "")));
      } else if (a.k === "dev") {                          // 639zzzzk_claude_zzz_steuern: camera, recordings, reminders, radio, control (text made by MoveEye)
        const r = E("div", "cc-xf" + (a.ok ? "" : " bad"), (a.ok ? (a.ic || "🔦") + " " : "⚠ " + (a.ic || "") + " ") + String(a.t || "") + (a.msg ? " · " + t(a.msg) : ""));
        if (a.op === "ask_pin" && a.ok) { const pi = E("input"); pi.type = "password"; pi.inputMode = "numeric"; pi.autocomplete = "off"; pi.placeholder = t("Protection PIN"); pi.className = "cc-pin";
          const pb = E("button", "sec", t("Enter the PIN")); pb.type = "button";
          pb.onclick = async () => { const j = await api("/api/claude/pin", {cid: cid, pin: pi.value}); pi.value = ""; hint(j.ok ? "✓ " + t("PIN noted - now write the phrase.") : "⚠ " + (j.error || "")); };
          r.append(" ", pi, " ", pb); }
        b.ab.appendChild(r);
      } else if (a.k === "note") { const n = E("div", "cc-note", "ℹ️ " + t(a.msg || "")); b.ab.appendChild(n);
        if (a.more) { const w = E("button", "sec", t("Continue") + " ›"); w.type = "button"; w.className = "sec cc-more";
          w.onclick = () => { if (cur) return; $i("cc-q").value = t("Continue"); send(); }; n.append(" ", w); } }
    });
    if (pvf.length) { const box = E("div", "cc-pvs"); b.ab.appendChild(box);
      pvf.slice(-10).forEach(fid => { const ph = E("div"); box.appendChild(ph); fileInfo(fid).then(f => { if (f) ph.replaceWith(pvCard(f)); else ph.remove(); }); }); }
    if (window.MWCCX) { try { MWCCX.acts(b, list, CX); } catch (e) { console.error(e); } }   // 639zzzzk_claude_zzzzz_zeigen: pictures / videos, question cards
    if (window.MWBLT) { try { MWBLT.acts(b, list, CX); } catch (e) { console.error(e); } }   // 639zzzzzzzzzzzzzq: 📄 the scan of a sheet, to check and release
    if (window.MWRKW) { try { MWRKW.acts(b, list, CX); } catch (e) { console.error(e); } }   // 639zzzzk_claude_zzzzzzz_rucksack: «write in the backpack?» cards
  }
  function finish(b, v) {
    b.wait.textContent = ""; actsBox(b, v.acts); md(b.txt, b.text);
    if (v.err) { b.err.hidden = false; b.err.textContent = "⚠ " + v.err; }
    if (v.state === "stopped") { b.err.hidden = false; b.err.textContent = "⏹ " + t("stopped"); }
    const src = (v.acts || []).filter(a => a.k === "src" && /^https?:\/\//i.test(a.url || ""));
    if (src.length) { const box = E("div", "cc-src"), ol = E("ol"); box.append(E("b", "", "🔗 " + t("Sources")), ol);
      src.sort((x, y) => (y.cited ? 1 : 0) - (x.cited ? 1 : 0)).forEach(a => { let host = ""; try { host = new URL(a.url).hostname; } catch (e) {}
        const li = E("li", a.cited ? "" : "un"), l = E("a", "", a.title || host || a.url); l.href = a.url; l.target = "_blank"; l.rel = "noopener noreferrer nofollow";
        li.append(l, document.createTextNode(" "), E("small", "", host)); ol.appendChild(li); });
      b.it.appendChild(box); }
    if (v.cut) b.it.appendChild(E("div", "cc-note", "✂ " + t("The answer was cut off at the length limit.")));
    if (v.left) b.it.appendChild(E("div", "cc-note", "ℹ️ " + t("Earlier parts of this conversation were not sent (too long).")));
    if (!b.text) return;
    const act = E("div", "cc-act"), cp = E("button", "sec", "📋 " + t("Copy")); cp.type = "button"; cp.onclick = () => copyText(b.text, cp); act.appendChild(cp);
    const rb = E("button", "sec cc-say", "🔊 " + t("Read aloud")); rb.type = "button"; rb.onclick = () => { unlock(); readOut(b.mi != null ? {cid: cid, mi: b.mi} : {job: b.job}, true, b); }; act.appendChild(rb);
    if (v.model) act.appendChild(E("span", "", "🧠 " + v.model)); b.it.appendChild(act);
  }
  let rT = 0;
  async function follow(b) {
    if (b.gone) return;
    const j = await get("/api/claude/job?id=" + encodeURIComponent(b.job) + "&from=" + b.n + "&lk=" + LV.k + "&lfrom=" + LV.json.length + "&lang=" + L());
    if (b.gone) return;
    const v = j && j.job;
    if (v && window.MWFACE) MWFACE.job(v);                      // 639zzzzk_claude_zz_gesicht: mood, state, text
    if (!v) { b.wait.textContent = ""; b.err.hidden = false; b.err.textContent = "⚠ " + ((j && j.error) || t("No connection to MoveEye.")); if (cur === b) { cur = null; goBtn(); } return; }
    if (v.text) { b.text += v.text; b.n = v.n; }
    actsBox(b, v.acts);
    const live = v.state === "think" || v.state === "write";
    try { liveFeed(b, v, !live); } catch (e) {}
    if (live) { b.wait.textContent = b.text ? "" : t("Claude writes …");
      if (Date.now() - rT > 250 || !b.txt.childNodes.length) { rT = Date.now(); md(b.txt, b.text);
        grew(); const last = b.txt.lastElementChild; if (last) (last.lastElementChild && last.tagName !== "DIV" ? last.lastElementChild : last).classList.add("cc-cur"); }
      setTimeout(() => follow(b), 300); return; }
    finish(b, v); grew(); if (cur === b) { cur = null; goBtn(); }
    const st = await get("/api/claude/state?lang=" + L()); if (st && st.state) { S = st.state; chip(); list(); }
  }
  function stop() { if (cur) { api("/api/claude/stop", {id: cur.job}); } }
  // ---- attachments: pictures made smaller in the browser (at most 1568 px, JPEG), text files as they are -------------------
  const IMG = /^image\/(jpeg|png|gif|webp)$/;
  const b64 = buf => { let s = ""; const a = new Uint8Array(buf); for (let k = 0; k < a.length; k += 0x8000) s += String.fromCharCode.apply(null, a.subarray(k, k + 0x8000)); return btoa(s); };
  function shrink(file) {
    return new Promise((res, rej) => { const u = URL.createObjectURL(file), im = new Image();
      im.onload = () => { const k = Math.min(1, 1568 / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.max(1, Math.round(im.naturalWidth * k)), h = Math.max(1, Math.round(im.naturalHeight * k));
        const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.drawImage(im, 0, 0, w, h);
        URL.revokeObjectURL(u); let q = 0.85, d = c.toDataURL("image/jpeg", q); while (d.length > 3.9e6 && q > 0.4) { q -= 0.15; d = c.toDataURL("image/jpeg", q); }
        res({name: file.name.replace(/\.[^.]+$/, "") + ".jpg", type: "image/jpeg", data: d.split(",")[1], thumb: d}); };
      im.onerror = () => { URL.revokeObjectURL(u); rej(new Error(t("The picture could not be read."))); }; im.src = u; });
  }
  async function addFiles(fl) {
    hint("");
    for (const f of fl) {
      if (ATT.length >= ((S && S.limits.files) || 4)) { hint(t("At most 4 attachments per message.")); break; }
      try {
        if (IMG.test(f.type)) ATT.push(await shrink(f));
        else { if (f.size > ((S && S.limits.txt_kb) || 100) * 1024) { hint(t("A text file may have at most 100 KB.") + " (" + f.name + ")"); continue; }
          ATT.push({name: f.name, type: f.type || "text/plain", data: b64(await f.arrayBuffer())}); }
      } catch (e) { hint((e && e.message) || t("This file type is not supported (pictures and text files only).")); }
    }
    att();
  }
  function att() {
    const box = $i("cc-att"); box.textContent = "";
    ATT.forEach((a, k) => { const s = E("span"); if (a.thumb) { const im = E("img"); im.alt = ""; im.src = a.thumb; s.appendChild(im); } else s.appendChild(document.createTextNode("📄"));
      s.appendChild(document.createTextNode(a.name)); const x = E("button", "sec", "✕"); x.type = "button"; x.title = t("Remove"); x.setAttribute("aria-label", t("Remove") + ": " + a.name);
      x.onclick = () => { ATT.splice(k, 1); att(); }; s.appendChild(x); box.appendChild(s); });
  }
  const plus = on => { $i("cc-plus").hidden = !on; $i("cc-clip").setAttribute("aria-expanded", String(on)); };   // the ＋ menu: file, sheet, camera picture
  $i("cc-clip").onclick = () => plus($i("cc-plus").hidden); $i("cc-plus").addEventListener("click", () => plus(false)); $i("cc-q").addEventListener("focus", () => plus(false));
  $i("cc-p-file").onclick = () => $i("cc-file").click();
  $i("cc-p-cam").onclick = async () => { try { const x = await fetch("/snapshot.jpg?r=" + Date.now(), {cache: "no-store"}), b = await x.blob(); if (!x.ok || !/^image\//.test(b.type)) throw 0;
    await addFiles([new File([b], "Kamera.jpg", {type: "image/jpeg"})]); } catch (e) { hint("⚠ " + t("No camera picture right now.")); } };
  $i("cc-web-in").onclick = () => { const w = $i("cc-web"); if (!w.disabled) { w.checked = !w.checked; w.onchange(); webPaint(); } };
  $i("cc-file").onchange = e => { addFiles([...e.target.files]); e.target.value = ""; };
  // ---- send ------------------------------------------------------------------------------------------------------------------
  async function send(voiceQ) {
    if (cur) { stop(); sayStop(); return; }
    unlock();
    const q = $i("cc-q").value.trim(); if (!q && !ATT.length) return;
    const files = ATT.slice(), model = $i("cc-model").value.trim();
    hint(""); $i("cc-go").disabled = true;
    const j = await api("/api/claude/ask", {cid: cid, q: q, model: model, voice: !!voiceQ, face: !!(window.MWFACE && MWFACE.on()), profile: pCur(), files: files.map(a => ({name: a.name, type: a.type, data: a.data}))});
    $i("cc-go").disabled = false;
    if (!j.ok) { hint("⚠ " + j.error); return; }
    $i("cc-q").value = ""; grow(); ATT = []; att();
    started(j, q, files, model, voiceQ);
  }
  // an answer has started: the own message, the bubble of Claude (also for the answer of a question card, 639zzzzk_claude_zzzzz_zeigen)
  function started(j, q, files, model, voiceQ) {
    if (model) LS.set("mw-cc-model", model);
    if (j.cid !== cid) { cid = j.cid; LS.set("mw-cc-cur", cid); $i("cc-chat").textContent = ""; $i("cc-title").textContent = ((j.convs || []).find(c => c.id === cid) || {}).title || "Claude"; }
    S.convs = j.convs || S.convs; list();
    meBubble(q, files.map(a => ({name: a.name, kind: a.thumb ? "image" : "text", size: Math.round(a.data.length * 3 / 4), thumb: a.thumb ? a.thumb.split(",")[1] : "", local: a})));
    const b = aiBubble(); b.job = j.job.id; b.cid = cid; b.wait.textContent = t("Claude writes …"); cur = b; goBtn();
    liveReset(); toEnd(false); follow(b);
    if (LS.get("mw-cc-read", "off") !== "off") readOut({job: b.job}, false, b);
  }
  async function askVia(path, extra) {                        // 639zzzzk_claude_zzzzz_zeigen: a question card answers through MoveEye (checked there)
    if (cur) { hint("⚠ " + t("Wait until Claude has answered.")); return null; }
    unlock(); hint(""); const model = $i("cc-model").value.trim();
    const j = await api(path, Object.assign({cid: cid, model: model, profile: pCur()}, extra || {}));
    if (!j.ok) { hint("⚠ " + j.error); return null; }
    started(j, String(j.q || ""), [], model, false); return j;
  }
  $i("cc-model").onchange = async () => { const m = $i("cc-model").value.trim(); if (!m) return; LS.set("mw-cc-model", m); MOTHER = false; mpaint();
    if (cid) { const j = await api("/api/claude/conv", {action: "model", id: cid, model: m}); if (!j.ok) hint("⚠ " + j.error); else { S.convs = j.convs; list(); } } };
  const grow = () => { const a = $i("cc-q"), cs = getComputedStyle(a), lh = parseFloat(cs.lineHeight) || 22,   // up to 5 lines, then it scrolls inside
      ex = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0) + (parseFloat(cs.borderTopWidth) || 0) + (parseFloat(cs.borderBottomWidth) || 0),
      mx = Math.round(lh * 5 + ex); a.style.height = "auto"; const h = a.scrollHeight + (parseFloat(cs.borderTopWidth) || 0) + (parseFloat(cs.borderBottomWidth) || 0);
    a.style.height = Math.min(mx, h) + "px"; a.style.maxHeight = mx + "px"; a.style.overflowY = h > mx + 1 ? "auto" : "hidden"; };
  window.MWCC.grow = grow;
  $i("cc-q").addEventListener("input", grow);
  $i("cc-q").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && innerWidth >= 900) { e.preventDefault(); send(); } });
  $i("cc-form").onsubmit = e => { e.preventDefault(); send(); };
  // ---- voice: read aloud (phone: Piper WAV piece by piece as the answer comes / MoveEye loudspeaker), 🎙 hold to speak -------------
  // iPhone / Safari: sound only after a tap - MWVoice (639zzzzk_blinki_seite) keeps ONE audio element, unlocked by every tap
  // (send, 🎙 let go, 🔊); still blocked -> «🔊 Listen to the answer» at the message instead of failing silently
  let SAY = null;
  const MV = window.MWVoice;
  const unlock = () => { try { MV.unlock(); } catch (e) {} };
  const hushBtn = () => { $i("cc-hush").hidden = !SAY; };
  function sayStop() { const s = SAY; SAY = null; hushBtn(); if (!s) return; s.stop = true; MV.stop(); if (s.pi) api("/api/claude/hush", {}); else if (s.wa) api("/api/claude/hush", {ahead: 1}); }
  function blockedBtn(b, src, n, again) {
    hint("🔇 " + t("The phone blocked the sound - tap «Listen to the answer»."));
    if (!b || !b.it) return; const old = b.it.querySelector(".cc-listen"); if (old) old.remove();
    const x = E("button", "cc-listen", "🔊 " + t("Listen to the answer")); x.type = "button";
    x.onclick = () => { x.remove(); hint(""); sayStop(); sayPhone(src, b, n + 1, again()); };   // again() starts the piece IN the tap
    b.it.appendChild(x); window.MWCC.blocked = (window.MWCC.blocked || 0) + 1;
  }
  const count = (r, ok) => { if (r === "ok") window.MWCC[ok ? "played" : "spoken"] = (window.MWCC[ok ? "played" : "spoken"] || 0) + 1; };
  // Web Audio (Auftrag 08.12.2026): the next pieces are asked for and decoded while one plays (up to 3 in the line), played without a
  // gap; MoveEye computes them ahead too (piper_ahead). Without a running Web Audio (no tap yet, old browser): one piece after the other
  async function sayWA(s, b, src) {
    const line = [], LINE = 3, halt = r => r === "blocked" || r === "stopped";
    let last = "ok", bad = null;
    const take = async () => { const x = line.shift(), r = await x.p; if (halt(r) && !bad) bad = x; return r; };
    while (!s.stop) {
      while (line.length >= LINE && !s.stop && !halt(last)) last = await take();
      if (s.stop || halt(last)) break;
      const j = await api("/api/claude/say", Object.assign({n: s.n}, src)); if (s.stop) break;
      if (j.wait) { await new Promise(r => setTimeout(r, line.length ? 150 : 250)); continue; }
      if (j.end) break;
      if (!j.ok) {                                                // MoveEye has no voice: the phone's own, after the line
        while (line.length && !s.stop && !halt(last)) last = await take();
        if (s.stop || halt(last)) break;
        if (j.plain && MV.canSpeak()) { const r = await MV.speak(j.plain, L()); count(r, false); if (halt(r)) { last = r; bad = {n: s.n, plain: j.plain}; break; } }
        else { hint("⚠ " + (j.error || t("No connection to MoveEye."))); break; }
        s.n++; if (j.more === false) break; continue;
      }
      const url = "/api/ki/voice/" + j.sid + ".wav", n = s.n;
      line.push({n: n, url: url, p: MV.queue(url, j.say || "").then(r => { count(r, true); return r; })});
      s.n++;
    }
    while (line.length && !s.stop && !halt(last)) last = await take();
    if (last === "blocked" && !s.stop) { const x = bad || {n: s.n - 1, url: ""}; blockedBtn(b, src, x.n, () => x.url ? MV.play(x.url) : MV.speak(x.plain || "", L())); }
    return last;
  }
  async function sayPhone(src, b, n0, first) {
    const s = SAY = Object.assign({n: n0 || 0, stop: false}, {src: src}); hushBtn();
    if (first) { const r = await first; count(r, true); if (r !== "ok") s.stop = true; }
    if (!s.stop && MV.queue && MV.wa && MV.wa()) { s.wa = true; await sayWA(s, b, src); if (SAY === s) { SAY = null; hushBtn(); } return; }
    while (!s.stop) {
      const j = await api("/api/claude/say", Object.assign({n: s.n}, src)); if (s.stop) break;
      if (j.wait) { await new Promise(r => setTimeout(r, 400)); continue; }
      if (j.end) break;
      let r; const url = j.ok ? "/api/ki/voice/" + j.sid + ".wav" : "", plain = j.plain || "";
      if (j.ok) { r = await MV.play(url); count(r, true); }
      else if (plain && MV.canSpeak()) { r = await MV.speak(plain, L()); count(r, false); }   // MoveEye has no voice: the phone's own
      else { hint("⚠ " + (j.error || t("No connection to MoveEye."))); break; }
      if (s.stop || r === "stopped") break;
      if (r === "blocked") { blockedBtn(b, src, s.n, () => url ? MV.play(url) : MV.speak(plain, L())); break; }
      s.n++;
      if (!j.ok && j.more === false) break;
    }
    if (SAY === s) { SAY = null; hushBtn(); }
  }
  async function sayPi(src) {
    const j = await api("/api/claude/say", Object.assign({where: "pi"}, src)); if (!j.ok) { hint("⚠ " + j.error); return; }
    const s = SAY = {pi: true, stop: false}; hushBtn();
    for (let k = 0; k < 900 && !s.stop; k++) { await new Promise(r => setTimeout(r, 1000)); const st = await get("/api/claude/state?lang=" + L());
      if (st && st.state && st.state.voice && !st.state.voice.talking && k > 1) { if (st.state.voice.say_err) hint("⚠ " + st.state.voice.say_err); break; } }
    if (SAY === s) { SAY = null; hushBtn(); }
  }
  function readOut(src, button, b) { sayStop(); const m = LS.get("mw-cc-read", "off"); if (m === "pi") sayPi(src); else if (m === "phone" || button) sayPhone(src, b, 0); }
  $i("cc-hush").onclick = sayStop;
  $i("cc-read").onchange = () => { LS.set("mw-cc-read", $i("cc-read").value); if ($i("cc-read").value !== "off") unlock(); else sayStop(); };
  let REC = null, STREAM = null, BM = null;
  // 12.12.2026 (owner): 🔊 = MoveEye loudspeaker -> 🎙 records with the microphone AT THE DEVICE (Bluetooth box: hands-free only while
  // recording, else the USB microphone; 639zzzzk_claude_zzzzzzzz_boxmikro) - the phone microphone is not needed then
  async function bmStart() {
    const b = BM = {on: false, up: false, timer: 0}; $i("cc-mic").classList.add("rec"); hint("⏳ " + t("The microphone at MoveEye starts …"));
    const j = await api("/api/claude/boxmic", {action: "start"});
    if (BM !== b) return;
    if (!j.ok) { BM = null; $i("cc-mic").classList.remove("rec"); hint("⚠ " + (j.error || t("No connection to MoveEye."))); return; }
    b.on = true; hint("🎙 " + t(j.kind === "box" ? "Speak now - the box listens; let go to send" : "Speak now - the microphone at MoveEye listens; let go to send") + (j.note ? " · ⚠ " + j.note : ""));
    b.timer = setTimeout(bmStop, 20000);
    if (b.up) bmStop();                                        // let go while it was starting
  }
  async function bmStop() {
    const b = BM; if (!b) return; if (!b.on) { b.up = true; return; }
    BM = null; clearTimeout(b.timer); $i("cc-mic").classList.remove("rec"); hint("⏳ " + t("MoveEye listens to your recording …"));
    const j = await api("/api/claude/boxmic", {action: "stop"});
    if (!j.ok || !j.text) { hint("⚠ " + (j.error || t("No connection to MoveEye."))); return; }
    hint(""); $i("cc-q").value = j.text; send(true);
  }
  function secureLink(h) {                                     // the secure page (https …:5001, see the manual)
    const a = E("a", "", "https://" + location.hostname + ":" + ((S && S.https_port) || 5001) + "/claude"); a.href = a.textContent; h.appendChild(a); }
  async function recStart(e) {
    if (e) e.preventDefault(); if (REC || BM || cur) return; unlock();
    if (LS.get("mw-cc-read", "off") === "pi") { bmStart(); return; }
    if (!window.isSecureContext || !navigator.mediaDevices || !window.MediaRecorder) {
      const h = $i("cc-hint"); h.textContent = "🔒 " + t("The microphone of the browser needs a secure connection (https). iPhone: open MoveEye with https://") + " ";
      secureLink(h);
      return; }
    try { STREAM = STREAM || await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, noiseSuppression: true, echoCancellation: true}}); }
    catch (er) { hint("⚠ " + t("No access to the microphone. iPhone: Safari › aA › Website Settings › Microphone › Allow. Or set 🔊 to «MoveEye loudspeaker» - then the microphone at the device listens (box or USB).")); return; }
    const ch = [], mime = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus", ""].find(x => !x || (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(x)));
    const r = REC = new MediaRecorder(STREAM, mime ? {mimeType: mime} : undefined);
    r.ondataavailable = ev => { if (ev.data && ev.data.size) ch.push(ev.data); };
    r.onstop = async () => { REC = null; $i("cc-mic").classList.remove("rec"); const dur = Date.now() - r.t0;
      if (dur < 500) { hint(t("Hold the button while you speak.")); return; }
      const blob = new Blob(ch, {type: r.mimeType || mime || "audio/webm"}); hint("⏳ " + t("MoveEye listens to your recording …"));
      try { const res = await (await fetch("/api/ki/stt?lang=" + L(), {method: "POST", headers: {"Content-Type": blob.type || "application/octet-stream"}, body: blob})).json();
        if (!res.ok) { hint("⚠ " + (res.error || "")); return; } hint(""); $i("cc-q").value = res.text; send(true); }
      catch (er) { hint("⚠ " + t("No connection to MoveEye.")); } };
    r.t0 = Date.now(); r.start(); $i("cc-mic").classList.add("rec"); hint("🎙 " + t("Speak now - let go to send"));
    setTimeout(() => { if (REC === r) r.stop(); }, 20000);
  }
  const recStop = e => { unlock(); if (e) e.preventDefault(); if (BM) { bmStop(); return; } if (REC && REC.state === "recording") REC.stop(); };
  $i("cc-mic").addEventListener("pointerdown", recStart); ["pointerup", "pointerleave", "pointercancel"].forEach(ev => $i("cc-mic").addEventListener(ev, recStop));
  $i("cc-mic").addEventListener("contextmenu", e => e.preventDefault());
  // ---- the voice conversation at the device (QR card «Conversation with Claude» or the button here) -----------------------------
  const PH = {listen: "listens", stt: "recognises", think: "thinks", talk: "speaks", start: "listens"};
  let vcN = -1;
  function voice() {
    const v = (S && S.voice) || {}, c = $i("cc-vc"), go = $i("cc-vc-go"), ready = !!(S.cloud && S.cloud.ready);
    $i("cc-mic").hidden = !(v.stt && ready);
    c.hidden = !(ready && (v.stt || v.on)); c.classList.toggle("on", !!v.on);
    $i("cc-vc-s").textContent = v.on ? "🟢 " + t("Voice conversation at the device") + " · " + t(PH[v.phase] || "listens") + " · " + t("ends after %s s of silence").replace("%s", v.left)
      : (v.stt ? "" : "⚠ " + t("No speech recognition yet - set it up under «Ask Blinki»."));
    go.textContent = v.on ? "⏹ " + t("End the conversation") : "🎙 " + t("Start listening at the device"); go.className = v.on ? "" : "sec"; go.disabled = !v.on && !v.stt;
    const id = $i("cc-vc-idle"); if (document.activeElement !== id) id.value = v.idle || 60;
  }
  $i("cc-vc-go").onclick = async () => { const on = S.voice && S.voice.on; const j = await api("/api/claude/voice", {action: on ? "end" : "start"});
    if (!j.ok) hint("⚠ " + j.error); else hint(""); if (j.voice) { S.voice = j.voice; voice(); if (!on && j.voice.cid) { await refresh(); openConv(j.voice.cid); } } };
  $i("cc-vc-idle").onchange = async () => { const j = await api("/api/claude/voice", {action: "idle", value: +$i("cc-vc-idle").value}); if (!j.ok) hint("⚠ " + j.error);
    if (j.voice) { S.voice = j.voice; voice(); } };
  async function refresh() { const st = await get("/api/claude/state?lang=" + L()); if (st && st.state) { S = st.state; chip(); list(); } return st; }
  // ---- tools: the folder «🤖 Claude» in the backpack, code in Anthropic's sandbox ------------------------------------------------
  const setTool = async (key, value) => { const j = await api("/api/claude/tools", {action: "set", key: key, value: value}); if (!j.ok) hint("⚠ " + j.error); if (j.tools) { S.tools = j.tools; tools(); } };
  // ---- 639zzzzzzzp: PDF reading needs pdftotext (poppler-utils) - card after a failed read, row under «⚙️ Tools» --------------------
  let pdfPoll = 0;
  async function pdfGo(btn) {
    btn.disabled = true; const j = await api("/api/pdf_tools", {action: "install"});
    if (j.title) S.pdf = j; if (!j.ok) { hint("⚠ " + (j.error || "error")); btn.disabled = false; pdfCard(); return; }
    hint("⏳ " + (j.text || "")); pdfCard(); clearInterval(pdfPoll);
    pdfPoll = setInterval(async () => { const k = await get("/api/pdf_tools?lang=" + L()); if (!k || !k.title) return; S.pdf = k; pdfCard();
      if (!k.busy) { clearInterval(pdfPoll); hint(k.ready ? "✓ " + k.done_text : "⚠ " + (k.err || k.text)); tools(); } }, 2500);
  }
  function pdfCard() {
    const P = S && S.pdf, c = $i("cc-pdf"); if (!c) return;
    c.hidden = !P || P.ready || !(P.asked || P.busy || P.err); if (c.hidden) return;
    $i("cc-pdf-p").textContent = "📄 " + (P.asked ? P.asked_text : P.title + ": " + P.text) + (P.err ? " · ⚠ " + P.err : "");
    $i("cc-pdf-n").textContent = P.note || "";
    const b = $i("cc-pdf-go"); b.hidden = P.host; b.disabled = !P.can; b.textContent = P.busy ? "⏳ " + P.text : P.btn; b.onclick = () => pdfGo(b);
  }
  function pdfRow(box) {
    const P = S && S.pdf; if (!P) return;
    const d = E("div", "cc-pdfrow"); d.appendChild(E("div", "", "📄 " + P.title + ": " + (P.ready ? "✓ " : "") + P.text + (P.err ? " · ⚠ " + P.err : "")));
    if (!P.ready) { d.appendChild(E("div", "mut", P.note || ""));
      if (!P.host) { const b = E("button", "sec", P.busy ? "⏳ " + P.text : P.btn); b.type = "button"; b.disabled = !P.can; b.onclick = () => pdfGo(b); d.appendChild(b); } }
    box.appendChild(d);
  }
  function tools() {
    pdfCard();
    const T = (S && S.tools) || {}, ready = !!(S.cloud && S.cloud.ready), c = $i("cc-tl"), cx = $i("cc-code");
    c.hidden = !ready; $i("cc-tl-t").textContent = t("Tools");
    const on = k => (T.more || []).some(x => x.key === k && x.on && !x.dis);   // 4.42.0: the intro follows the tools of 639zzzzk_claude_zzz_steuern
    $i("cc-intro-p").textContent = (T.more || []).some(x => x.on && !x.dis) ? t("Ask anything – Claude answers in detail. What you write and attach goes to the cloud service – and what a tool under «⚙️ Tools» reads for your question (a camera picture only when you ask for it).")
      : t("Ask anything – Claude answers in detail. Only what you write and attach goes to the cloud service: no data of MoveEye, no camera picture.");
    $i("cc-intro-q").textContent = on("claude_ctl_on") ? t("Stored only on this device. Claude switches something in MoveEye only with the rights list of Blinki and your phrase (⚙️ Tools).")
      : t("Stored only on this device. Claude cannot switch anything in MoveEye.");
    $i("cc-cx").hidden = !ready; cx.checked = !!T.code_on && !!T.code_ok; cx.disabled = !T.code_ok; $i("cc-cx").classList.toggle("off", !T.code_ok);
    $i("cc-code-l").textContent = t("Run code");
    const wx = $i("cc-web"); $i("cc-wx").hidden = !ready; wx.checked = !!T.web_on && !!T.web_ok; wx.disabled = !T.web_ok; $i("cc-wx").classList.toggle("off", !T.web_ok);
    $i("cc-web-l").textContent = t("Search the internet"); webPaint();
    $i("cc-wx").title = T.web_ok ? t("Claude searches the web and reads web pages at Anthropic (never from this device) and shows the sources below the answer.") : t("Only with the format «Anthropic Messages».");
    $i("cc-cx").title = T.code_ok ? t("Claude runs code in Anthropic’s sandbox (never on this device) and can make files (charts, CSV …) - they land in «🤖 Claude».") : t("Only with the format «Anthropic Messages».");
    const box = $i("cc-tl-in"); if (box.contains(document.activeElement)) return; box.textContent = "";
    const tg = (key, on, label, note, dis) => { const l = E("label", "tg"), i = E("input"); i.type = "checkbox"; i.checked = !!on; i.disabled = !!dis; i.onchange = () => setTool(key, i.checked);
      l.append(i, E("span", "", label)); box.appendChild(l); if (note) box.appendChild(E("div", "mut", note)); return l; };
    tg("claude_files_on", T.files_on, "📁 " + t("Folder «🤖 Claude» in the digital backpack"), t("Claude may list and read the files there (also in subfolders), create new ones (.txt, .md, .csv, .svg, .json) and make subfolders. Overwriting, moving and deleting only after your phrase; deleted files go to the trash «🗑», only you empty it. No other folders, no data of MoveEye."));
    const row = E("div", "row"); const num = (key, val, label, lo, hi) => { const l = E("label"), i = E("input"); i.type = "number"; i.min = lo; i.max = hi; i.value = val;
      i.onchange = () => setTool(key, +i.value); l.append(E("span", "", label + " "), i); row.appendChild(l); };
    num("claude_files_mb", T.files_mb, t("Space in total (MB)"), 10, 20000); num("claude_file_mb", T.file_mb, t("Per file (MB)"), 1, 200);
    box.appendChild(row); box.appendChild(E("div", "mut", t("used") + ": " + Math.round((T.used || 0) / 1048576 * 10) / 10 + " MB"));
    tg("claude_code_on", T.code_on && T.code_ok, "🧪 " + t("Run code"), T.code_ok ? t("Claude runs code in Anthropic’s sandbox (never on this device) and can make files (charts, CSV …) - they land in «🤖 Claude».") : t("Only with the format «Anthropic Messages»."), !T.code_ok);
    const pr = E("div", "mut", t("Costs: running code is billed by Anthropic by time - see the documentation.") + " ");
    if (/^https:\/\//.test(T.price || "")) { const a = E("a", "", t("Prices") + " ›"); a.href = T.price; a.target = "_blank"; a.rel = "noopener noreferrer"; pr.appendChild(a); }
    box.appendChild(pr);
    tg("claude_web_on", T.web_on && T.web_ok, "🌐 " + t("Search the internet"), T.web_ok ? t("Claude searches the web and reads web pages at Anthropic (never from this device) and shows the sources below the answer.") : t("Only with the format «Anthropic Messages»."), !T.web_ok);
    const row2 = E("div", "row"), l2 = E("label"), i2 = E("input"); i2.type = "number"; i2.min = 1; i2.max = 20; i2.value = T.web_max || 5; i2.id = "cc-wmax"; i2.disabled = !T.web_ok;
    i2.onchange = () => setTool("claude_web_max", +i2.value); l2.append(E("span", "", t("Searches per question") + " "), i2); row2.appendChild(l2); box.appendChild(row2);
    const l3 = E("label", "mut"), i3 = E("input", "cc-dom"); i3.type = "text"; i3.id = "cc-wblock"; i3.value = T.web_block || ""; i3.placeholder = "example.com, …"; i3.disabled = !T.web_ok;
    i3.spellcheck = false; i3.autocomplete = "off"; i3.onchange = () => setTool("claude_web_block", i3.value);
    l3.append(E("div", "", t("Blocked domains (comma-separated, e.g. example.com)")), i3); box.appendChild(l3);
    const pw = E("div", "mut", t("Costs: Anthropic bills web searches per search - see the documentation.") + " ");
    if (/^https:\/\//.test(T.web_price || "")) { const a = E("a", "", t("Prices") + " ›"); a.href = T.web_price; a.target = "_blank"; a.rel = "noopener noreferrer"; pw.appendChild(a); }
    box.appendChild(pw);
    if ("mem_on" in T) {                                   // 639zzzzk_claude_z_regeln: rules and memories, the MoveEye description
      tg("claude_mem_on", T.mem_on && T.files_on, "📏 " + t("Rules and memories"), T.files_on ? t("Claude gets your rules («📏 Regeln») and memories («🧠 Erinnerungen») in the folder «🤖 Claude» with every message. «Remember …» saves a new memory; changing a rule or memory only after your phrase.")
        + " · " + (T.mem_n || 0) + " " + t("files") + ", " + Math.round((T.mem_used || 0) / 100) / 10 + " / " + Math.round((T.mem_max || 20000) / 1000) + " KB " + t("sent with every message") : t("Needs the folder «🤖 Claude»."), !T.files_on);
      tg("claude_info_on", T.info_on, "🔎 " + t("Look up knowledge"), t("Claude looks things up in «MoveEye-Wissen»: all features, the menus, the manual, what is new, hardware and pins, the error catalogue – made from this version, without keys or passwords. Only when needed, at most about 8000 characters each time.") + (T.ckn_extra ? " " + T.ckn_extra : ""));   // 21.12.2026: «📖 MoveEye description» + knowledge = one tool (639zzzzk_claude_zzzzzzzzzz_nachschlagen)
    }
    (T.more || []).forEach(x => { tg(x.key, x.on, x.ic + " " + t(x.label), t(x.note) + (x.extra ? " " + x.extra : ""), x.dis).dataset.ccs = x.key;   // 639zzzzk_claude_zzz_steuern
      if (x.href) { const a = E("a", "", t(x.link) + " ›"); a.href = x.href; const d = E("div", "mut"); d.appendChild(a); box.appendChild(d); } });
    pdfRow(box);
  }
  function webPaint() { const w = $i("cc-web"), b = $i("cc-web-in"); b.hidden = $i("cc-wx").hidden || w.disabled; b.setAttribute("aria-pressed", String(w.checked)); }
  $i("cc-code").onchange = () => setTool("claude_code_on", $i("cc-code").checked);
  $i("cc-web").onchange = () => setTool("claude_web_on", $i("cc-web").checked);
  let tick = 0;
  setInterval(async () => {
    tick++;
    if (document.hidden || !S || !(S.voice && (S.voice.on || S.voice.talking) || vcN >= 0 || tick % 4 === 0)) return;
    await refresh(); const v = S.voice || {};
    if (v.on && v.cid === cid && !cur) { const it = (S.convs || []).find(c => c.id === cid); if (it && conv && it.n !== conv.msgs.length) openConv(cid); }
    vcN = v.on || v.talking ? 1 : -1;
  }, 1500);
  // ---- the upper block folds away (owner 08.12.2026): closed by default, remembered per browser; closed: «▸ 🧠 Sonnet 5.5 · 💰 24 %» ----
  var CKS = null;
  function topOpen(on, save) { HTML.classList.toggle("cc-tz", !on); $i("cc-sum").setAttribute("aria-expanded", on ? "true" : "false");
    if (save) LS.set("mw-cc-top-open", on ? "1" : "0"); sumPaint(); }
  $i("cc-sum").onclick = () => topOpen(HTML.classList.contains("cc-tz"), true);
  function mName(id) { const e = ((S && S.mlist) || []).find(m => m.id === id); let n = e && e.name ? e.name : String(id || "");
    const m = /^claude-([a-z]+)((?:-\d{1,2})*)(?:-\d{8})?$/.exec(n); if (m) n = m[1][0].toUpperCase() + m[1].slice(1) + " " + m[2].split("-").filter(x => x).join(".");
    return n.replace(/^Claude /, "").trim(); }
  function sumPaint() { const sm = $i("cc-sum"); if (!sm) return; const o = sm.getAttribute("aria-expanded") === "true";
    const mn = mName(($i("cc-model").value || "").trim() || (S && S.model) || ""); const pn = S && S.profiles ? pLabel(pCur()) : ""; $i("cc-sum-m").textContent = (mn || t("Model")) + (pn ? " · " + pn : "");
    const k = $i("cc-sum-k"), c = CKS, g = !!(c && c.budget > 0 && c.left != null && c.full != null && c.gpct != null);
    k.hidden = !c || (!g && !c.out);
    if (c) { k.className = "cc-sum-k" + (c.out ? " ck-r" : g ? " ck-" + (c.lvl || "g") : ""); k.querySelector(".ck-n").textContent = (c.out ? "⛔" : "💰") + (g ? " " + c.gpct + " %" : "");
      k.querySelector(".ck-mb").hidden = !g; k.querySelector(".ck-mb b").style.width = (g ? c.gpct : 0) + "%"; }
    sm.title = o ? t("Fold away") : t("Show model, voice, tools and credit");
    sm.setAttribute("aria-label", sm.title + (o ? "" : " · " + t("Model") + " " + $i("cc-sum-m").textContent + (k.hidden ? "" : " · " + k.textContent))); }
  async function ckTick() { try { const r = await fetch("/api/cloud/kosten?kurz=1", {cache: "no-store"}); const j = await r.json(); CKS = j && j.ok && j.ck ? j.ck : null; } catch (e) {}
    sumPaint(); setTimeout(ckTick, document.hidden ? 60000 : 30000); }
  topOpen(!HTML.classList.contains("cc-tz"), false); ckTick();
  // ---- profiles (owner 08.12.2026, 639zzzzk_claude_zzzzzzz_profile): rule text + model + voice / speed, files in «🤖 Claude/📏 Regeln/Profile»;
  // chosen per conversation (🎭 name ▾ → list); a new conversation takes the last one (in the face mode: «Sprechen») ----
  var PF = {cur: null};
  const PDE = {"Wie Claude hier": "Like Claude here", "Unterwegs": "On the go", "Sprechen": "Speaking"};
  const VN = {off: "off", phone: "Phone", pi: "MoveEye loudspeaker"};
  const pLabel = n => n ? (PDE[n] ? t(PDE[n]) : n) : t("No profile");
  const faceOn = () => { try { return !!(window.MWFACE && MWFACE.on && MWFACE.on()); } catch (e) { return false; } };
  const pList = () => (S && S.profiles && S.profiles.list) || [];
  const pFind = n => n ? pList().find(p => p.name === n) || null : null;
  function pDefault() { const P = (S && S.profiles) || {}; return faceOn() ? (P.last_face != null ? P.last_face : "Sprechen") : (P.last != null ? P.last : "Wie Claude hier"); }
  function pCur() { return PF.cur == null ? pDefault() : PF.cur; }
  function pApply(p, all) {                                   // speed always; model and voice when chosen / for a new conversation
    try { if (window.MWVoice) MWVoice.rate = p && p.tempo ? p.tempo : 1; } catch (e) {}
    if (!all || !p) return;
    if (p.model && p.model !== ($i("cc-model").value || "").trim()) { $i("cc-model").value = p.model; MOTHER = false; if (cid) $i("cc-model").onchange(); else { LS.set("mw-cc-model", p.model); mpaint(); } }
    if (p.voice && $i("cc-read").value !== p.voice) { $i("cc-read").value = p.voice; $i("cc-read").dispatchEvent(new Event("change")); }
  }
  function pFresh() { PF.cur = pDefault(); pApply(pFind(PF.cur), true); pPaint(); }
  function pPaint() {
    const n = pCur(), b = $i("cc-prof-btn"); $i("cc-prof-n").textContent = pLabel(n) + (n && S && S.profiles && !pFind(n) ? " ?" : ""); sumPaint();
    b.title = t("Profile") + ": " + pLabel(n); b.setAttribute("aria-label", t("Choose the profile") + " · " + pLabel(n));
    $i("cc-plist-t").textContent = "🎭 " + t("Choose the profile"); $i("cc-plist-x").title = t("Close"); $i("cc-plist-x").setAttribute("aria-label", t("Close"));
  }
  function pListPaint() {
    const box = $i("cc-plist-in"), n = pCur(), P = (S && S.profiles) || {}; box.textContent = "";
    [...pList(), {name: ""}].forEach(p => { const b = E("button", "cc-pi"); b.type = "button"; b.setAttribute("role", "menuitemradio"); b.dataset.name = p.name;
      b.setAttribute("aria-checked", p.name === n ? "true" : "false"); b.appendChild(E("b", "", (p.name ? "🎭 " : "") + pLabel(p.name)));
      const d = []; if (p.model) d.push("🧠 " + mName(p.model)); if (p.voice) d.push("🔊 " + t(VN[p.voice] || p.voice)); if (p.tempo && p.tempo !== 1) d.push("⏩ " + t("Reading speed") + " " + p.tempo);
      if (!p.name) d.push(t("Only the general rules")); else if (p.desc) d.push(p.desc);
      if (d.length) b.appendChild(E("small", "", d.join(" · "))); b.onclick = () => pChoose(p.name); box.appendChild(b); });
    $i("cc-plist-n").textContent = (P.list ? (P.on === false ? "⚠ " + t("The rule text of a profile goes to Claude only with «📏 Rules and memories» (⚙️ Tools).") + " " : "")
      + t("Your own profiles: a .md file in the backpack «🤖 Claude/📏 Regeln/Profile» (head: modell, stimme, tempo, then ---, then the rules). Files directly in «📏 Regeln» apply to all profiles.")
      : t("Profiles need the folder «🤖 Claude» in the digital backpack."));
  }
  function pShow(on) { const l = $i("cc-plist"); l.hidden = !on; $i("cc-prof-btn").setAttribute("aria-expanded", on ? "true" : "false"); if (on) pListPaint(); }
  async function pChoose(n) {
    const j = await api("/api/claude/profile", {action: "set", cid: cid, name: n, face: faceOn()});
    if (!j.ok) { hint("⚠ " + j.error); return; }
    hint(""); if (j.profiles) S.profiles = j.profiles; PF.cur = n; if (conv && conv.id === cid) conv.profile = n;
    pShow(false); pApply(pFind(n), true); pPaint(); $i("cc-prof-btn").focus();
  }
  $i("cc-prof-btn").onclick = async () => { if (!$i("cc-plist").hidden) { pShow(false); return; } pShow(true);
    const j = await get("/api/claude/profile?lang=" + L()); if (j && j.ok && j.profiles && S) { S.profiles = j.profiles; pPaint(); } };
  $i("cc-plist-x").onclick = () => { pShow(false); $i("cc-prof-btn").focus(); };
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !$i("cc-plist").hidden && !VW) { e.preventDefault(); e.stopPropagation(); pShow(false); } }, true);
  try { let fo = HTML.classList.contains("cc-face-on");                 // face on / off with a new conversation: its profile («Sprechen»)
    new MutationObserver(() => { const f = HTML.classList.contains("cc-face-on"); if (f === fo) return; fo = f; if (!cid && S) pFresh(); }).observe(HTML, {attributes: true, attributeFilter: ["class"]}); } catch (e) {}
  window.MWCC.prof = () => ({cur: pCur(), list: pList().map(p => p.name), rate: window.MWVoice ? MWVoice.rate : null});
  labels();
  const st = await get("/api/claude/state?lang=" + L());
  if (!st || !st.state) { hint("⚠ " + ((st && st.error) || t("No connection to MoveEye."))); return; }
  S = st.state; chip(); list();
  if (cid && S.convs.some(c => c.id === cid)) openConv(cid); else fresh();
  if (innerWidth < 900 && !cid && S.convs.length) side(true);
})();
</script>
</body></html>
"""
