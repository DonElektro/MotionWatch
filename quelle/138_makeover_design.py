#@ MoveEye – Teil 138: Makeover Design – Simulations-Streifen auf allen Seiten, einheitliche Ereignis-Symbole. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: ev_icon(), makeover_head()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: –
#@ Entscheide: –
# ----------------------------------------------------------------------------
# 2.96.4 (Makeover-Punkte 2 und 6):
#  2  Simulation sichtbar: läuft MoveEye mit dem Simulator, hat jede Seite oben einen orange-schwarz gestreiften Balken
#     «SIMULATION – Alarme sind nicht echt» und einen orangen Rahmen. Der Balken prüft alle 15 s (/api/simbar), ob das noch so ist.
#  6  Ein Satz Ereignis-Symbole für alles (Push-Titel, Tagebuch, Simulator-Tagebuch, Fenster-Protokoll, Simulator):
#     EV_ICON (Python) = window.EVI (Web). Neue Stellen immer von hier nehmen.
# ----------------------------------------------------------------------------
EV_ICON = {
    "person": "🚶", "animal": "🦊", "vehicle": "🚗", "warm": "🔥", "noise": "🔊", "tamper": "🛑", "gone": "📦", "new": "➕",
    "false": "⚪", "prealarm": "👀", "motion": "👀", "info": "ℹ️", "test": "🧪", "light": "💡", "siren": "🚨", "rec": "🎬",
    "photo": "📷", "protect": "🛡", "sim": "🧪", "weather": "☁", "battery": "🔋", "net": "📶",
}
# the kinds of log_event() -> the symbol in the window's log
LOG_ICON = {"person": "🚶", "car": "🚗", "rec": "🎬", "ai": "🦊", "rain": "☔", "wind": "💨", "web": "📶", "sys": "⚙",
            "sched": "🕑", "servo": "↔", "patrol": "↔", "auto": "⚡"}


def ev_icon(kind):
    return EV_ICON.get(kind, "")


SIMBAR_CSS = (".mwsimbar{position:relative;z-index:260;display:flex;align-items:center;justify-content:center;gap:8px;"
              "background:repeating-linear-gradient(135deg,#f59a4a 0 16px,#1a1206 16px 32px);padding:3px 8px}"
              ".mwsimbar span{background:#f59a4a;color:#1a1206;font:700 11px/1.5 system-ui,sans-serif;letter-spacing:.14em;"
              "padding:1px 10px;border-radius:9px;white-space:nowrap}"
              ".mwsimbar{flex-wrap:wrap;row-gap:2px}.mwsimbar .mwsimn{background:#1a1206;color:#ffd9ad;letter-spacing:.03em;overflow:hidden;text-overflow:ellipsis;max-width:92vw}"
              ".mwsimbar .mwsimn.w{background:#7a1f12;color:#fff}"
              "@media(max-width:600px){.mwsimbar{gap:4px;padding:3px 4px}.mwsimbar span{font-size:10px;letter-spacing:0;padding:1px 6px}}"
              "html.mwsim body{box-shadow:inset 0 0 0 3px #f59a4a}")

SIMBAR_TXT = {"de": "SIMULATION – Alarme sind nicht echt", "fr": "SIMULATION – alarmes non réelles",
              "it": "SIMULAZIONE – allarmi non reali", "rm": "SIMULAZIUN – alarms betg reals", "en": "SIMULATION – alarms are not real"}


def makeover_head():
    """into the <head> of every page (render_page): the symbols, the stripe of the simulation"""
    on = bool(CFG.get("sim_on")); d0 = sim_bar_state()    # zwei Linien (Besitzer 22.12.2026): the stripe names the simulator in use
    words = {L_: [tr("sl-line", L_), tr("sp-direct", L_)] for L_ in LANGS}
    js = ("<script>window.EVI=" + json.dumps(EV_ICON, ensure_ascii=False) + ";(function(){const TX=" + json.dumps(SIMBAR_TXT, ensure_ascii=False)
          + ";const DL=" + json.dumps(norm_lang(CFG.get("lang")) or "de") + ";let on=" + ("true" if on else "false") + ",SN=" + json.dumps(d0["title"], ensure_ascii=False).replace("</", "<\\/") + ",SW=" + json.dumps(d0["warn"])
          + ";const LW=" + json.dumps(words, ensure_ascii=False) + ";const L=()=>{try{return (typeof LANG!=='undefined'&&LANG)||new URLSearchParams(location.search).get('lang')||DL}catch(e){return DL}};"
          "const paint=()=>{document.documentElement.classList.toggle('mwsim',on);let b=document.querySelector('.mwsimbar');"
          "if(on&&!b&&document.body){b=document.createElement('div');b.className='mwsimbar';b.title='MoveEye';const s=document.createElement('span');b.appendChild(s);const n=document.createElement('span');n.className='mwsimn';b.appendChild(n);document.body.prepend(b);}"
          "if(b){b.hidden=!on;b.firstChild.textContent='🧪 '+(TX[L()]||TX.en);const n=b.children[1],w=LW[L()]||LW.en,h=(SN&&SN.host)||'',ph=innerWidth<600&&h.length>14?h.slice(0,13)+'…':h,e=SN&&SN.line?w[0]+' '+SN.line:w[1];"
          "if(n){n.hidden=!h;n.textContent=ph+' · '+e+(SW?' ⚠':'');n.title=h+' · '+e;n.classList.toggle('w',!!SW);}}};"
          "document.addEventListener('DOMContentLoaded',paint);"
          # 3.16: the main page knows sim_on from its state every few seconds -> the stripe follows at once (not only every 15 s)
          "window.mwSimMark=(v,t,w)=>{v=!!v;const c=v!==on||(t&&(JSON.stringify(t)!==JSON.stringify(SN)||!!w!==SW));on=v;if(t){SN=t;SW=!!w;}if(c)paint();};"
          "setInterval(async()=>{try{const r=await (await fetch('/api/simbar')).json();on=r.on;if(r.title){SN=r.title;SW=!!r.warn;}paint();}catch(e){}},15000);setTimeout(paint,1500);"
          # 2.97.0: switch the simulation; armed -> ask «disarm and simulate?» first (sim_set needs confirm)
          "window.mwSimSet=async(v,lang)=>{const P=b=>fetch('/api/sim',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(x=>x.json()).catch(()=>({}));"
          "let r=await P({on:v,lang:lang||L()});if(r&&r.need_confirm){if(!confirm(r.error))return r;r=await P({on:v,confirm:true,lang:lang||L()});}return r;};"
          "})();</script>")
    return "<style>" + SIMBAR_CSS + WORDMARK_CSS + "</style>" + js + simhub_head()
