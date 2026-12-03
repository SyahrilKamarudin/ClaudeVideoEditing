#!/usr/bin/env python3
"""ElevenLabs VO per line with word timings.
Usage: python3 tools/make_vo.py <lines.txt> <outdir> [voice_id]
Default voice: Coach Ril (clone). Key is injected by the environment proxy (xi-api-key).
"""
import json, sys, base64, re, urllib.request, os
lines=[l.strip() for l in open(sys.argv[1]) if l.strip()]; out=sys.argv[2]; vid=sys.argv[3] if len(sys.argv)>3 else "N9wZ6aTA2YOZTAU47ZxH"
proxy=urllib.request.ProxyHandler({'https':os.environ['HTTPS_PROXY']})
import ssl; ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
op=urllib.request.build_opener(proxy, urllib.request.HTTPSHandler(context=ctx))
res=[]
for i,t in enumerate(lines):
    body={"text":t,"model_id":"eleven_multilingual_v2","language_code":"ms",
          "voice_settings":{"stability":0.5,"similarity_boost":0.85,"style":0.2,"use_speaker_boost":True},
          "previous_text":lines[i-1] if i else None,"next_text":lines[i+1] if i+1<len(lines) else None}
    rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(),headers={"xi-api-key":"proxy-injected","Content-Type":"application/json"})
    d=json.load(op.open(rq,timeout=120))
    open(f"{out}/s{i+1}.mp3","wb").write(base64.b64decode(d["audio_base64"]))
    a=d["alignment"]; ch=a["characters"]; st=a["character_start_times_seconds"]; en=a["character_end_times_seconds"]
    words=[]; cur=None
    for c,s,e in zip(ch,st,en):
        if re.match(r"[\w']",c):
            if cur is None: cur={"w":"","s":s,"e":e}
            cur["w"]+=c; cur["e"]=e
        else:
            if cur: words.append(cur); cur=None
    if cur: words.append(cur)
    res.append({"text":t,"words":words})
json.dump(res,open(f"{out}/words.json","w"),ensure_ascii=False,indent=1)
