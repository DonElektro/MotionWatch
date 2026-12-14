"""Webseite und lokale API von DruckStudio (nur http://localhost, nur Standardbibliothek).

Schutz: der Server hört nur auf 127.0.0.1; jede POST-Anfrage braucht die Kopfzeile «X-DruckStudio: 1» (eine fremde Webseite
im Browser kann sie ohne Erlaubnis nicht setzen) und der Host muss localhost / 127.0.0.1 sein (gegen DNS-Rebinding).
0.2.2 (MoveEye-Werkstatt, Besitzer 13.12.2026): eine Webseite einer ANDEREN Adresse (MoveEye auf dem Pi) darf die API nur nutzen, wenn
ihre Adresse in den Einstellungen unter «MoveEye-Adresse» steht – dann antwortet DruckStudio auf die Vorabfrage (OPTIONS) mit
Access-Control-Allow-Origin genau dieser Adresse, Allow-Headers Content-Type + X-DruckStudio und Allow-Private-Network. Nie «*»;
die Kopfzeile X-DruckStudio bleibt Pflicht; gedruckt wird nie ohne Klick auf der Seite von DruckStudio.
"""
import json
import os
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from . import auftraege as auf
from . import drucker as drk
from . import einstellungen as est


def handler_fuer(app):
    class H(BaseHTTPRequestHandler):
        server_version = "DruckStudio"
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):            # keine Zugriffszeilen im Protokoll (nur Fehler über app.log)
            pass

        # --- Antworten
        def _senden(self, code, daten, typ="application/json; charset=utf-8", extra=None):
            if isinstance(daten, (dict, list)):
                daten = json.dumps(daten, ensure_ascii=False).encode("utf-8")
            elif isinstance(daten, str):
                daten = daten.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self._cors()
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(daten)

        def _ok(self, **d):
            d["ok"] = True
            self._senden(200, d)

        def _fehler(self, code, text):
            self._senden(code, {"ok": False, "fehler": text})

        def _herkunft(self):
            """die Origin-Kopfzeile, wenn diese Seite die API nutzen darf (CORS): localhost selbst oder eine «MoveEye-Adresse» – sonst «»"""
            o = (self.headers.get("Origin") or "").strip().rstrip("/").lower()
            if not o:
                return ""
            port = int(app.einst.werte.get("port") or 5180)
            erlaubt = {"http://localhost:%d" % port, "http://127.0.0.1:%d" % port}
            for x in re.split(r"[,\s]+", str(app.einst.werte.get("moveeye_adresse") or "")):
                x = x.strip().rstrip("/").lower()
                if re.fullmatch(r"https?://[a-z0-9.\-]+(:\d{1,5})?", x) or re.fullmatch(r"https?://\[[0-9a-f:]+\](:\d{1,5})?", x):
                    erlaubt.add(x)
            return o if o in erlaubt else ""

        def _cors(self):
            o = self._herkunft()
            if o:
                self.send_header("Access-Control-Allow-Origin", o)
                self.send_header("Vary", "Origin")

        def do_OPTIONS(self):                         # 0.2.2: Vorabfrage des Browsers (nur für erlaubte Adressen)
            o = self._herkunft()
            if not self._host_ok() or not o:
                return self._fehler(403, "Adresse nicht erlaubt (Einstellungen → MoveEye-Adresse)")
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-DruckStudio")
            if self.headers.get("Access-Control-Request-Private-Network"):
                self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def _host_ok(self):
            h = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
            return h in ("localhost", "127.0.0.1", "::1")

        def _koerper(self, max_n=auf.MAX_GROESSE * 2):
            n = int(self.headers.get("Content-Length") or 0)
            if n > max_n:
                raise auf.AuftragFehler("Anfrage zu gross")
            return self.rfile.read(n) if n else b""

        def _json(self):
            roh = self._koerper()
            try:
                return json.loads(roh.decode("utf-8") or "{}")
            except ValueError:
                raise auf.AuftragFehler("JSON ungültig")

        # --- GET
        def do_GET(self):
            if not self._host_ok():
                return self._fehler(403, "nur über localhost")
            u = urlparse(self.path)
            p = u.path
            try:
                if p in ("/", "/index.html"):
                    return self._senden(200, SEITE.replace("{{VERSION}}", app.version), "text/html; charset=utf-8")
                if p == "/api/info":
                    return self._ok(version=app.version, name="DruckStudio")
                if p == "/api/einstellungen":
                    return self._ok(einstellungen=app.einst.oeffentlich(), fehlt=app.einst.drucker_fehlt())
                if p == "/api/auftraege":
                    return self._ok(auftraege=app.auftraege.liste())
                m = re.fullmatch(r"/api/auftrag/([\w\-]+)", p)
                if m:
                    return self._ok(auftrag=app.auftraege.laden(m.group(1)))
                m = re.fullmatch(r"/api/auftrag/([\w\-]+)/bild(?:_(\d+))?\.png", p)
                if m:
                    pf = app.auftraege._pfad(m.group(1), "bild_%d.png" % int(m.group(2) or 1))
                    if not os.path.isfile(pf):
                        pf = app.auftraege._pfad(m.group(1), "bild.png")
                    if not os.path.isfile(pf):
                        return self._fehler(404, "kein Bild")
                    with open(pf, "rb") as f:
                        return self._senden(200, f.read(), "image/png")
                if p == "/api/drucker":
                    if parse_qs(u.query).get("verbinden"):
                        try:
                            app.drucker.verbinden()
                        except drk.DruckerFehler:
                            pass
                    return self._ok(drucker=app.drucker.zustand())
                return self._fehler(404, "nicht gefunden")
            except auf.AuftragFehler as e:
                return self._fehler(404, str(e))

        # --- POST
        def do_POST(self):
            if not self._host_ok():
                return self._fehler(403, "nur über localhost")
            if self.headers.get("X-DruckStudio") != "1":
                return self._fehler(403, "Kopfzeile «X-DruckStudio: 1» fehlt")
            u = urlparse(self.path)
            p = u.path
            try:
                if p == "/api/einstellungen":
                    d = self._json()
                    app.einst.setzen(d)
                    app.drucker.neu_verbinden()
                    return self._ok(einstellungen=app.einst.oeffentlich(), fehlt=app.einst.drucker_fehlt())
                if p == "/api/bambu_suchen":
                    return self._ok(pfad=est.bambu_suchen())
                if p == "/api/hochladen":
                    q = parse_qs(u.query)
                    name = unquote(q.get("datei", ["modell.stl"])[0])
                    a = app.auftraege.anlegen(q.get("name", [""])[0], name, self._koerper(), q.get("menge", ["1"])[0])
                    return self._ok(auftrag=a)
                if p == "/api/auftrag":                            # Werkstatt / andere Programme
                    d = self._json()
                    a = app.auftraege.anlegen_api(d)
                    url = "http://localhost:%d/#auftrag=%s" % (app.port, a["id"])
                    if d.get("oeffnen", True) and app.browser:
                        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
                    return self._ok(id=a["id"], url=url, auftrag=a)
                m = re.fullmatch(r"/api/auftrag/([\w\-]+)/teil", p)
                if m:                                              # Teil dazu (Platte zusammenstellen), Datei roh im Körper
                    q = parse_qs(u.query)
                    a = app.auftraege.teil_dazu(m.group(1), unquote(q.get("datei", ["teil.stl"])[0]), self._koerper(),
                                                q.get("menge", ["1"])[0], q.get("name", [None])[0])
                    return self._ok(auftrag=a)
                m = re.fullmatch(r"/api/auftrag/([\w\-]+)/(slicen|drucken|einstellen|loeschen|teil_weg|verteilen)", p)
                if m:
                    aid, was = m.groups()
                    d = self._json()
                    if was == "teil_weg":
                        return self._ok(auftrag=app.auftraege.teil_weg(aid, d.get("nr")))
                    if was == "verteilen":
                        return self._ok(auftrag=app.auftraege.einstellen(aid, {"verteilen": True}))
                    if was == "slicen":
                        app.auftraege.slicen_starten(aid)
                    elif was == "drucken":
                        app.auftraege.drucken(aid, d.get("bestaetigt"), d.get("platte", 1))
                    elif was == "einstellen":
                        app.auftraege.einstellen(aid, d)
                    else:
                        app.auftraege.loeschen(aid)
                        return self._ok()
                    return self._ok(auftrag=app.auftraege.laden(aid))
                m = re.fullmatch(r"/api/drucker/(pause|weiter|abbrechen|verbinden)", p)
                if m:
                    self._json()
                    was = m.group(1)
                    if was == "verbinden":
                        app.drucker.neu_verbinden()
                        app.drucker.verbinden()
                    else:
                        app.drucker.senden(drk.einfacher_befehl({"pause": "pause", "weiter": "resume", "abbrechen": "stop"}[was]))
                    return self._ok(drucker=app.drucker.zustand())
                return self._fehler(404, "nicht gefunden")
            except (auf.AuftragFehler, drk.DruckerFehler) as e:
                return self._fehler(400, str(e))
            except Exception as e:                                  # nie den Zugangscode ausgeben
                app.log.exception("Fehler bei %s", p)
                return self._fehler(500, "Interner Fehler: %s" % type(e).__name__)

    return H


def server(app, port):
    return ThreadingHTTPServer(("127.0.0.1", port), handler_fuer(app))


SEITE = r"""<!DOCTYPE html>
<html lang="de-CH"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DruckStudio</title>
<style>
:root{--bg:#f3f5f8;--k:#fff;--t:#17202e;--m:#5d687a;--l:#d9dee7;--a:#1f7a5a;--r:#b3261e;--g:#9a6700}
@media (prefers-color-scheme:dark){:root{--bg:#10151d;--k:#18202c;--t:#e7ecf3;--m:#9aa5b6;--l:#2a3444;--a:#3fb68b;--r:#ff8a80;--g:#e3b341}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:15px/1.5 system-ui,"Segoe UI",sans-serif}
header{display:flex;align-items:center;gap:12px;padding:10px 16px;background:var(--k);border-bottom:1px solid var(--l);position:sticky;top:0}
header b{font-size:18px}header nav{margin-left:auto;display:flex;gap:6px}
button,.knopf{font:inherit;padding:7px 14px;border-radius:8px;border:1px solid var(--l);background:var(--k);color:var(--t);cursor:pointer}
button.haupt{background:var(--a);border-color:var(--a);color:#fff}button.gefahr{border-color:var(--r);color:var(--r)}
button:disabled{opacity:.45;cursor:default}
main{max-width:900px;margin:0 auto;padding:16px}
.karte{background:var(--k);border:1px solid var(--l);border-radius:12px;padding:16px;margin-bottom:14px;position:relative}
.karte h2{margin:0 0 10px;font-size:18px;padding-right:40px}
.zu{position:absolute;top:10px;right:10px;width:34px;height:34px;border-radius:50%;padding:0;font-size:20px;line-height:1}
label{display:block;margin:10px 0 4px;color:var(--m);font-size:13px}
input[type=text],input[type=password],input[type=number],select{width:100%;padding:8px;border:1px solid var(--l);border-radius:8px;background:var(--bg);color:var(--t);font:inherit}
.zeile{display:flex;gap:8px;align-items:center}.zeile>input{flex:1}
.ab{border:2px dashed var(--l);border-radius:12px;padding:26px;text-align:center;color:var(--m);cursor:pointer}
.ab.ueber{border-color:var(--a);color:var(--a)}
table{width:100%;border-collapse:collapse}td{padding:6px 4px;border-bottom:1px solid var(--l);vertical-align:top}
.klein{color:var(--m);font-size:13px}.rot{color:var(--r)}.gelb{color:var(--g)}.gruen{color:var(--a)}
.balken{height:12px;background:var(--l);border-radius:6px;overflow:hidden}.balken>div{height:100%;background:var(--a);width:0}
img.vorschau{max-width:260px;border-radius:8px;border:1px solid var(--l);background:#fff;float:right;margin-left:12px}
.liste a{color:inherit;text-decoration:none;display:block}.liste tr:hover{background:var(--bg);cursor:pointer}
dialog{border:1px solid var(--l);border-radius:12px;background:var(--k);color:var(--t);max-width:420px}
</style></head><body>
<header><b>🖨 DruckStudio</b><span class="klein">{{VERSION}}</span>
<nav><button onclick="geh('')">Aufträge</button><button onclick="geh('zusammenstellen')">Platte zusammenstellen</button><button onclick="geh('drucker')">Drucker</button><button onclick="geh('einstellungen')">Einstellungen</button></nav></header>
<main id="m"></main>
<dialog id="dlg"><p id="dlgText"></p><div class="zeile" style="justify-content:flex-end"><button onclick="dlgAntwort(false)">Abbrechen</button><button class="haupt" id="dlgJa" onclick="dlgAntwort(true)">Ja, drucken</button></div></dialog>
<script>
const $=s=>document.querySelector(s), M=$("#m");
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(p,d,roh){const o={method:d===undefined&&!roh?"GET":"POST",headers:{"X-DruckStudio":"1"}};
 if(roh){o.body=roh}else if(d!==undefined){o.body=JSON.stringify(d);o.headers["Content-Type"]="application/json"}
 const r=await fetch(p,o);const j=await r.json().catch(()=>({ok:false,fehler:"keine Antwort"}));if(!j.ok)throw new Error(j.fehler||r.status);return j}
function geh(h){location.hash=h}
let timer=null;function wieder(f,ms){clearTimeout(timer);timer=setTimeout(f,ms)}
const zeit=s=>s==null?"–":(s>=3600?Math.floor(s/3600)+" h ":"")+Math.round(s%3600/60)+" min";
const ZU='<button class="zu" title="Schliessen" onclick="geh(\'\')">×</button>';
let dlgR=null;function frage(t){$("#dlgText").textContent=t;$("#dlg").showModal();return new Promise(r=>dlgR=r)}
function dlgAntwort(j){$("#dlg").close();dlgR&&dlgR(j)}
const STATUS={neu:"neu – noch nicht geslict",slicen:"wird geslict …",bereit:"bereit zum Drucken",gesperrt:"gesperrt (Prüfung)",fehler:"Fehler",senden:"wird gesendet …",gesendet:"an Drucker gesendet"};

async function seiteListe(){
 const j=await api("/api/auftraege");
 M.innerHTML=`<div class="karte"><h2>Neues Modell</h2>
 <div class="ab" id="ab">STL oder 3MF hierher ziehen oder <u>Datei wählen</u><input type="file" id="datei" accept=".stl,.3mf" hidden></div>
 <div class="zeile" style="margin-top:8px"><label style="margin:0">Menge</label><input type="number" id="menge" value="1" min="1" max="50" style="width:90px;flex:none"></div>
 <p class="klein" id="abInfo"></p><p class="klein">Mehrere Teile auf eine Platte: <a href="#zusammenstellen">Platte zusammenstellen</a></p></div>
 <div class="karte"><h2>Aufträge</h2>${j.auftraege.length?`<table class="liste">${j.auftraege.map(a=>`<tr onclick="geh('auftrag=${a.id}')"><td><b>${esc(a.name)}</b><br><span class="klein">${a.teile.length==1?esc(a.teile[0].datei)+" · "+a.teile[0].menge+"×":a.teile.length+" Teile, "+a.teile.reduce((s,t)=>s+t.menge,0)+" Stück"}${a.anordnung&&a.anordnung.platten.length>1?" · "+a.anordnung.platten.length+" Platten":""} · ${esc(a.herkunft)}</span></td><td class="${a.status=="bereit"?"gruen":a.status=="gesperrt"||a.status=="fehler"?"rot":""}">${esc(STATUS[a.status]||a.status)}</td></tr>`).join("")}</table>`:'<p class="klein">Noch keine Aufträge.</p>'}</div>`;
 const ab=$("#ab"),inp=$("#datei");ab.onclick=()=>inp.click();inp.onchange=()=>inp.files[0]&&hoch(inp.files[0]);
 ab.ondragover=e=>{e.preventDefault();ab.classList.add("ueber")};ab.ondragleave=()=>ab.classList.remove("ueber");
 ab.ondrop=e=>{e.preventDefault();ab.classList.remove("ueber");e.dataTransfer.files[0]&&hoch(e.dataTransfer.files[0])};
}
async function hoch(f){$("#abInfo").textContent="Lade hoch …";
 try{const j=await api("/api/hochladen?datei="+encodeURIComponent(f.name)+"&menge="+($("#menge").value||1),undefined,f);
  await api("/api/auftrag/"+j.auftrag.id+"/slicen",{});geh("auftrag="+j.auftrag.id)}
 catch(e){$("#abInfo").innerHTML='<span class="rot">'+esc(e.message)+'</span>'}}

const mm=v=>v==null?"–":(Math.round(v*10)/10)+"";
function plattenSvg(an,nr){
 const [x0,y0,x1,y1]=an.bereich,W=x1-x0,H=y1-y0,sk=Math.min(380/W,300/H),r=an.rand;
 const X=x=>(x-x0)*sk,Y=y=>(y1-y)*sk;let s=`<svg width="${W*sk+2}" height="${H*sk+2}" viewBox="-1 -1 ${W*sk+2} ${H*sk+2}" style="background:var(--bg);border-radius:6px;max-width:100%">`;
 s+=`<rect x="0" y="0" width="${W*sk}" height="${H*sk}" fill="none" stroke="var(--m)"/><rect x="${r*sk}" y="${r*sk}" width="${(W-2*r)*sk}" height="${(H-2*r)*sk}" fill="none" stroke="var(--l)" stroke-dasharray="4 3"/>`;
 for(const q of an.sperren||[])s+=`<rect x="${X(q[0])}" y="${Y(q[3])}" width="${(q[2]-q[0])*sk}" height="${(q[3]-q[1])*sk}" fill="var(--r)" opacity=".25"><title>Sperrfläche</title></rect>`;
 for(const t of an.platten[nr]||[]){const fx=X(t.x-t.b/2),fy=Y(t.y+t.t/2),fw=t.b*sk,fh=t.t*sk;
  s+=`<g><title>${esc(t.name)} – ${mm(t.b)} × ${mm(t.t)} mm${t.gedreht?" (90° gedreht)":""}</title><rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" rx="2" fill="var(--a)" opacity=".75"/>`+
   (fw>34&&fh>12?`<text x="${fx+fw/2}" y="${fy+fh/2+4}" font-size="${Math.min(11,fh*.6)}" text-anchor="middle" fill="#fff">${esc(t.name.slice(0,Math.floor(fw/6)))}${t.gedreht?" ↻":""}</text>`:"")+`</g>`}
 return s+"</svg>"}

async function seiteAuftrag(id,zeigePl){
 let a;try{a=(await api("/api/auftrag/"+id)).auftrag}catch(e){M.innerHTML=`<div class="karte">${ZU}<p class="rot">${esc(e.message)}</p></div>`;return}
 const an=a.anordnung,erg=a.ergebnisse||[],beschaeftigt=a.status=="slicen"||a.status=="senden";
 const np=an?an.platten.length:0;let pl=Math.min(zeigePl||window._pl||0,Math.max(np-1,0));window._pl=pl;
 const teile=a.teile.map(t=>`<tr><td><b>${esc(t.name)}</b><br><span class="klein">${esc(t.datei)}${t.projekt?" · Bambu-Projekt":""} · ${(t.stuecke||[]).map(s=>mm(s.b)+" × "+mm(s.t)+" × "+mm(s.h)+" mm").join(", ")}</span></td>
  <td style="width:90px"><input type="number" min="1" max="50" value="${t.menge}" data-nr="${t.nr}" class="tm" ${beschaeftigt?"disabled":""}></td>
  <td style="width:40px">${a.teile.length>1?`<button title="Teil entfernen" onclick="teilWeg('${a.id}',${t.nr})" ${beschaeftigt?"disabled":""}>✕</button>`:""}</td></tr>`).join("");
 const ergPl=n=>erg.find(r=>r.platte==n);
 const ergHtml=erg.map(r=>{const p=r.info||{};return `<div class="karte" style="margin:10px 0 0;padding:12px">
  ${r.bild?`<img class="vorschau" style="max-width:160px" src="/api/auftrag/${a.id}/bild_${r.platte}.png?${a.status}${r.platte}" alt="Vorschau">`:""}
  <b>Platte ${r.platte}</b> – <span class="${r.status=="gesperrt"?"rot":"gruen"}">${esc(STATUS[r.status]||r.status)}</span>
  <div class="klein">Druckzeit <b>${zeit(p.zeit_s)}</b> · ${p.gewicht_g!=null?p.gewicht_g.toFixed(1)+" g":"–"} · ${(p.filamente||[]).map(f=>`<span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:${esc(f.farbe)};border:1px solid var(--l)"></span> ${esc(f.typ)} ${f.gramm!=null?f.gramm.toFixed(1)+" g":""}`).join(", ")}</div>
  ${(p.warnungen||[]).length?`<div class="gelb klein">${p.warnungen.map(esc).join("<br>")}</div>`:""}
  ${r.pruefung.length?`<div class="rot klein"><b>Gesperrt:</b> ${r.pruefung.map(esc).join("; ")}</div>`:""}
  <div style="margin-top:8px;clear:both"><button class="haupt" onclick="drucken('${a.id}',${r.platte})" ${!beschaeftigt&&(r.status=="bereit"||r.status=="gesendet")&&!r.pruefung.length?"":"disabled"}>🖨 Platte ${r.platte} drucken …</button></div></div>`}).join("");
 M.innerHTML=`<div class="karte">${ZU}<h2>${esc(a.name)}</h2>
 <p>Status: <b class="${a.status=="bereit"?"gruen":a.status=="gesperrt"||a.status=="fehler"?"rot":""}">${esc(STATUS[a.status]||a.status)}</b>${a.status=="senden"?" ("+(a.upload||0)+" %)":""} <span class="klein">· Herkunft: ${esc(a.herkunft)}</span></p>
 <table>${teile}</table>
 <div class="zeile" style="margin-top:8px;flex-wrap:wrap"><button onclick="$('#dazu').click()" ${beschaeftigt?"disabled":""}>＋ Teil hinzufügen</button><input type="file" id="dazu" accept=".stl,.3mf" multiple hidden>
 ${a.teile.length==1&&a.teile[0].projekt?`<label style="margin:0"><input type="checkbox" id="eigen" ${a.eigene_einstellungen?"checked":""}> Einstellungen des Projekts verwenden (ohne Vorlage, ohne Verteilen)</label>`:""}</div>
 ${an?`<h3 style="margin:16px 0 6px;font-size:16px">Platte – Draufsicht</h3>
  ${np>1?`<div class="zeile" style="margin-bottom:6px">${an.platten.map((_,i)=>`<button onclick="seiteAuftrag('${a.id}',${i})" ${i==pl?'class="haupt"':""}>Platte ${i+1}</button>`).join("")}</div>`:""}
  ${np?plattenSvg(an,pl):""}
  <div class="klein">${esc(an.quelle)} · Rand ${an.rand} mm · Abstand ${an.abstand} mm · ↻ = 90° gedreht${np?` · Platte ${pl+1}: ${an.platten[pl].length} Teil(e)`:""}</div>
  ${np>1?`<p class="gelb">Nicht alles passt auf eine Platte: <b>${np} Platten</b> – jede wird einzeln geslict und gedruckt.</p>`:""}
  ${an.zu_gross.length?`<p class="rot">Zu gross für das Bett (wird weggelassen): ${[...new Set(an.zu_gross.map(z=>z.name+" ("+mm(z.b)+" × "+mm(z.t)+" × "+mm(z.h)+" mm)"))].map(esc).join(", ")}</p>`:""}`:""}
 ${(a.hinweise||[]).map(h=>`<p class="gelb klein">${esc(h)}</p>`).join("")}
 ${a.fehler&&!(a.pruefung||[]).length?`<pre class="rot" style="white-space:pre-wrap">${esc(a.fehler)}</pre>`:""}
 ${(a.pruefung||[]).length?`<p class="klein">Meist fehlt in der Vorlage die Filament-/Düsen-Zuordnung. Vorlage in Bambu Studio prüfen und neu speichern.</p>`:""}
 ${ergHtml}
 <div class="zeile" style="margin-top:12px;flex-wrap:wrap;clear:both">
  <button ${erg.length?"":'class="haupt"'} onclick="slicen('${a.id}')" ${beschaeftigt||(an&&!np)?"disabled":""}>${a.status=="neu"?"Slicen":"Neu slicen"}${np>1?" ("+np+" Platten)":""}</button>
  ${an?`<button onclick="verteilen('${a.id}')" ${beschaeftigt?"disabled":""}>Neu verteilen</button>`:""}
  <button class="gefahr" style="margin-left:auto" onclick="weg('${a.id}')">Auftrag löschen</button></div></div>`;
 document.querySelectorAll(".tm").forEach(i=>i.onchange=()=>api("/api/auftrag/"+a.id+"/einstellen",{teile:{[i.dataset.nr]:+i.value}}).then(()=>seiteAuftrag(a.id)).catch(e=>alert(e.message)));
 if($("#eigen"))$("#eigen").onchange=()=>api("/api/auftrag/"+a.id+"/einstellen",{eigene_einstellungen:$("#eigen").checked}).then(()=>seiteAuftrag(a.id)).catch(e=>alert(e.message));
 $("#dazu").onchange=async()=>{try{for(const f of $("#dazu").files)await api("/api/auftrag/"+a.id+"/teil?datei="+encodeURIComponent(f.name),undefined,f)}catch(e){alert(e.message)}seiteAuftrag(a.id)};
 if(beschaeftigt)wieder(()=>seiteAuftrag(id),1500);
 if(a.status=="gesendet"&&a.gesendet_um&&Date.now()/1000-a.gesendet_um<5)wieder(()=>location.hash=="#auftrag="+id&&geh("drucker"),2500);
}
async function slicen(id){try{await api("/api/auftrag/"+id+"/slicen",{});seiteAuftrag(id)}catch(e){alert(e.message)}}
async function verteilen(id){try{await api("/api/auftrag/"+id+"/verteilen",{});seiteAuftrag(id)}catch(e){alert(e.message)}}
async function teilWeg(id,nr){if(!confirm("Teil aus dem Auftrag entfernen?"))return;try{await api("/api/auftrag/"+id+"/teil_weg",{nr});seiteAuftrag(id)}catch(e){alert(e.message)}}
async function weg(id){if(!confirm("Auftrag löschen?"))return;await api("/api/auftrag/"+id+"/loeschen",{});geh("")}
async function drucken(id,pl){const a=(await api("/api/auftrag/"+id)).auftrag;const r=(a.ergebnisse||[]).find(x=>x.platte==pl)||{};
 if(!await frage(`«${a.name}»${a.ergebnisse.length>1?" – Platte "+pl:""} jetzt auf dem X2D drucken? Druckzeit ${zeit(r.info&&r.info.zeit_s)}. Ist die Druckplatte leer und das richtige Filament geladen?`))return;
 try{await api("/api/auftrag/"+id+"/drucken",{bestaetigt:true,platte:pl});seiteAuftrag(id)}catch(e){alert(e.message)}}

let ZS=[];
function seiteZusammen(){
 M.innerHTML=`<div class="karte">${ZU}<h2>Platte zusammenstellen</h2>
 <p class="klein">Mehrere Teile (STL / 3MF) wählen, Menge je Teil angeben – DruckStudio verteilt sie auf das X2D-Bett (Teile bleiben in Druckausrichtung, 90° Drehung erlaubt). Passt nicht alles, kommt eine zweite Platte dazu.</p>
 <div class="ab" id="ab">Teile hierher ziehen oder <u>Dateien wählen</u><input type="file" id="datei" accept=".stl,.3mf" multiple hidden></div>
 <table id="zsl" style="margin-top:10px"></table>
 <label>Name des Auftrags</label><input type="text" id="zsname" placeholder="z. B. Gehäuse v6 – alle Teile">
 <div class="zeile" style="margin-top:12px"><button class="haupt" id="zsok" onclick="zusammenOk()">Auf Platte verteilen</button><span id="zsinfo" class="klein"></span></div></div>`;
 const ab=$("#ab"),inp=$("#datei");ab.onclick=()=>inp.click();
 const dazu=fs=>{for(const f of fs)if(/\.(stl|3mf)$/i.test(f.name))ZS.push({f,menge:1});zeigeZS()};
 inp.onchange=()=>dazu(inp.files);ab.ondragover=e=>{e.preventDefault();ab.classList.add("ueber")};ab.ondragleave=()=>ab.classList.remove("ueber");
 ab.ondrop=e=>{e.preventDefault();ab.classList.remove("ueber");dazu(e.dataTransfer.files)};zeigeZS();
}
function zeigeZS(){$("#zsl").innerHTML=ZS.map((z,i)=>`<tr><td>${esc(z.f.name)} <span class="klein">${Math.round(z.f.size/1024)} KB</span></td><td style="width:90px"><input type="number" min="1" max="50" value="${z.menge}" onchange="ZS[${i}].menge=+this.value"></td><td style="width:40px"><button onclick="ZS.splice(${i},1);zeigeZS()">✕</button></td></tr>`).join("")||'<tr><td class="klein">Noch keine Teile gewählt.</td></tr>';$("#zsok").disabled=!ZS.length}
async function zusammenOk(){$("#zsok").disabled=true;$("#zsinfo").textContent="Lade hoch …";
 try{const n=$("#zsname").value||(ZS.length>1?"Platte mit "+ZS.length+" Teilen":"");
  const j=await api("/api/hochladen?datei="+encodeURIComponent(ZS[0].f.name)+"&menge="+ZS[0].menge+"&name="+encodeURIComponent(n),undefined,ZS[0].f);
  for(const z of ZS.slice(1))await api("/api/auftrag/"+j.auftrag.id+"/teil?datei="+encodeURIComponent(z.f.name)+"&menge="+z.menge,undefined,z.f);
  ZS=[];window._pl=0;geh("auftrag="+j.auftrag.id)}
 catch(e){$("#zsinfo").innerHTML='<span class="rot">'+esc(e.message)+'</span>';$("#zsok").disabled=false}}

async function seiteDrucker(){
 let d;try{d=(await api("/api/drucker?verbinden=1")).drucker}catch(e){d={fehler:e.message}}
 const st=d.gcode_state||"–",pz=d.mc_percent||0;
 M.innerHTML=`<div class="karte">${ZU}<h2>Drucker</h2>
 <p>${d.verbunden?'<span class="gruen">● verbunden</span>':'<span class="rot">● nicht verbunden</span>'} ${d.fehler?'<br><span class="rot">'+esc(d.fehler)+'</span>':""}</p>
 <table><tr><td>Zustand</td><td><b>${esc(st)}</b> ${esc(d.subtask_name||"")}</td></tr>
 <tr><td>Fortschritt</td><td><div class="balken"><div style="width:${pz}%"></div></div>${pz} % ${d.layer_num!=null?"· Schicht "+d.layer_num+" / "+(d.total_layer_num||"?"):""}</td></tr>
 <tr><td>Restzeit</td><td>${d.mc_remaining_time!=null?zeit(d.mc_remaining_time*60):"–"}</td></tr>
 ${d.print_error?`<tr><td>Fehler</td><td class="rot">Code ${d.print_error} (0x${Number(d.print_error).toString(16).toUpperCase()})</td></tr>`:""}
 ${(d.hms||[]).length?`<tr><td>Meldungen (HMS)</td><td class="gelb">${d.hms.map(h=>esc(JSON.stringify(h))).join("<br>")}</td></tr>`:""}</table>
 <div class="zeile" style="margin-top:12px"><button onclick="cmd('pause')">⏸ Pause</button><button onclick="cmd('weiter')">▶ Weiter</button>
 <button class="gefahr" onclick="cmd('abbrechen')">⏹ Abbrechen</button><button style="margin-left:auto" onclick="cmd('verbinden')">Neu verbinden</button></div></div>`;
 wieder(seiteDrucker,3000);
}
async function cmd(c){if(c=="abbrechen"&&!confirm("Druck wirklich abbrechen?"))return;try{await api("/api/drucker/"+c,{});seiteDrucker()}catch(e){alert(e.message)}}

async function seiteEinst(){
 const j=await api("/api/einstellungen"),e=j.einstellungen;
 const f=(k,t,typ="text",hilfe="")=>`<label>${t}</label><input type="${typ}" id="e_${k}" value="${esc(e[k])}">${hilfe?`<div class="klein">${hilfe}</div>`:""}`;
 M.innerHTML=`<div class="karte">${ZU}<h2>Einstellungen</h2>
 <label>Bambu Studio (bambu-studio.exe)</label><div class="zeile"><input type="text" id="e_bambu_studio" value="${esc(e.bambu_studio)}"><button onclick="suchen()">Suchen</button></div>
 <label>X2D-Vorlage (.3mf, z. B. X2D_Vorlage.3mf, in Bambu Studio gespeichert – ganzer Pfad)</label><input type="text" id="e_vorlage" value="${esc(e.vorlage)}">
 ${f("drucker_ip","Drucker-IP (z. B. 192.168.1.61)")}${f("seriennummer","Seriennummer")}
 ${f("moveeye_adresse","MoveEye-Adresse (z. B. http://raspberrypi.local:5000 oder http://192.168.1.50:5000; mehrere mit Komma)","text","Nur die Werkstatt dieser MoveEye darf Teile an DruckStudio schicken («An DruckStudio senden»). Leer = nur diese Seite selbst. Gedruckt wird nie ohne deinen Klick hier.")}
 <label>Zugangscode (Access Code) ${e.zugangscode_gesetzt?'<span class="gruen">– gespeichert</span>':'<span class="rot">– fehlt</span>'}</label>
 <input type="password" id="e_zugangscode" value="" autocomplete="off" placeholder="${e.zugangscode_gesetzt?"leer lassen = behalten":"vom Drucker-Bildschirm"}">
 <div class="klein">Wird nur auf diesem Laptop gespeichert, nie angezeigt und nie ins Protokoll geschrieben.</div>
 <details style="margin-top:12px"><summary>Erweitert</summary>
 <label>Slicen</label><select id="e_strategie"><option value="einsetzen">Modell in die Vorlage setzen (empfohlen)</option><option value="zusammen">Vorlage + Modell gemeinsam an Bambu Studio</option></select>
 ${f("zusatz_argumente","Zusätzliche Bambu-Studio-Optionen (z. B. --uptodate)")}${f("slice_zeitlimit_s","Zeitlimit Slicen (Sekunden)","number")}
 <label>Platte zusammenstellen: Verteilen</label><select id="e_anordnen"><option value="druckstudio">wie in der Vorschau (DruckStudio)</option><option value="bambu">Bambu Studio ordnet jede Platte neu an</option></select>
 ${f("rand_mm","Rand zur Platte (mm)","number")}${f("abstand_mm","Abstand zwischen Teilen (mm)","number")}
 <label><input type="checkbox" id="e_bett_ganz" ${e.bett_ganz?"checked":""}> Ganzes Bett nutzen (Hauptdüse 256 × 256 mm; sonst nur der Bereich, den beide Düsen erreichen: 235,5 × 256 mm)</label>
 <label><input type="checkbox" id="e_ams_verwenden" ${e.ams_verwenden?"checked":""}> AMS verwenden</label>
 ${f("ams_zuordnung","AMS-Zuordnung (leer = Filament 1, 2 … → Fach 0, 1 …; z. B. «0,1»)")}
 <label><input type="checkbox" id="e_bett_nivellieren" ${e.bett_nivellieren?"checked":""}> Bett nivellieren</label>
 <label><input type="checkbox" id="e_flow_kalibrieren" ${e.flow_kalibrieren?"checked":""}> Flow kalibrieren</label>
 <label><input type="checkbox" id="e_zeitraffer" ${e.zeitraffer?"checked":""}> Zeitraffer</label>
 ${f("t_erlaubt_extra","Zusätzlich erlaubte T-Befehle (Zahlen, Komma)","text","Nur ändern, wenn ein gültiger Druck fälschlich gesperrt wird.")}
 ${f("port","Port dieser Seite (nach Neustart)","number")}
 <label><input type="checkbox" id="e_zugangscode_loeschen"> Gespeicherten Zugangscode löschen</label></details>
 <div class="zeile" style="margin-top:14px"><button class="haupt" onclick="speichern()">Speichern</button><span id="eInfo" class="klein"></span></div></div>`;
 $("#e_strategie").value=e.strategie;$("#e_anordnen").value=e.anordnen;
}
async function suchen(){const j=await api("/api/bambu_suchen",{});if(j.pfad)$("#e_bambu_studio").value=j.pfad;else alert("Bambu Studio nicht gefunden – Pfad bitte eintragen.")}
async function speichern(){const d={};document.querySelectorAll("[id^=e_]").forEach(i=>{d[i.id.slice(2)]=i.type=="checkbox"?i.checked:i.value});
 try{const j=await api("/api/einstellungen",d);$("#eInfo").innerHTML=j.fehlt.length?'<span class="gelb">Gespeichert. Für das Drucken fehlt noch: '+esc(j.fehlt.join(", "))+'</span>':'<span class="gruen">Gespeichert.</span>';$("#e_zugangscode").value=""}
 catch(e){$("#eInfo").innerHTML='<span class="rot">'+esc(e.message)+'</span>'}}

function route(){clearTimeout(timer);const h=location.hash.slice(1);
 if(h.startsWith("auftrag="))seiteAuftrag(h.slice(8));else if(h=="drucker")seiteDrucker();else if(h=="einstellungen")seiteEinst();else if(h=="zusammenstellen")seiteZusammen();else seiteListe()}
window.onhashchange=route;route();
</script></body></html>
"""
