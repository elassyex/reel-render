import json,sys,urllib.parse,subprocess,re
T=sys.argv[1:]
u="https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=extmetadata|size&format=json&titles="+urllib.parse.quote("|".join("File:"+t for t in T))
r=subprocess.check_output(["curl","-s","-m","30","-A","ElassyReelBot/1.0 (educational)",u]);print(r[:150]) if not r.startswith(b"{") else None;d=json.loads(r)
for p in d["query"]["pages"].values():
    i=p["imageinfo"][0];m=i["extmetadata"]
    a=re.sub("<[^>]+>","",m.get("Artist",{}).get("value",""))[:40]
    print(p["title"][5:],"|",m.get("LicenseShortName",{}).get("value"),"|",a,"|",i["width"],"x",i["height"])
