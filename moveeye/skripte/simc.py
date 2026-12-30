import json,sys,urllib.request
print(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request("http://127.0.0.1:9461/control",sys.argv[1].encode(),{"Content-Type":"application/json"}),timeout=30).read()[:300])
