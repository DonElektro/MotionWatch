# startet MoveEye mit dem laufenden Simulator (9461) auf Port 8899, Passwort in mw.json (nur lokal, zufaellig)
import sys,os,json,subprocess,tempfile,base64,time,urllib.request,signal
D=sys.argv[1]; PW="x-"+base64.b16encode(os.urandom(5)).decode()
os.system("pkill -f 'port 8899'"); time.sleep(1)
h=tempfile.mkdtemp(); json.dump({"cfg":{"source":"sim:0","thermal_source":"sim:thermal","sim_on":True,"sim_url":"http://127.0.0.1:9461","sim_auto":False,"sim_autostart":False,"sim_autostart_v2":False,"sim_autoupd":False,"update_url":"","lang":"de","setup_done":True,"https_extra":False,"news_popup":False,"tours_auto":False}},open(h+"/motionwatch_settings.json","w"))
env=dict(os.environ,NO_PROXY="*",no_proxy="*"); [env.pop(k,None) for k in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy")]
p=subprocess.Popen([sys.executable,D,"--headless","--port","8899","--bind","127.0.0.1","--config",h,"--web-password",PW],stdout=open("/home/claude/arbeit/mw.log","w"),stderr=subprocess.STDOUT,env=env,start_new_session=True)
json.dump({"pw":PW,"h":h,"pid":p.pid},open("/home/claude/arbeit/mw.json","w"))
O=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for _ in range(90):
    try: O.open("http://127.0.0.1:8899/manifest.webmanifest",timeout=2); print("laeuft"); break
    except Exception: time.sleep(1)
