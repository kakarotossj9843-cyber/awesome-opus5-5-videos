import sys, ssl, asyncio, json, os, edge_tts, edge_tts.communicate as c
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
for name in ("SSL_CTX", "_SSL_CTX"):
    if hasattr(c, name): setattr(c, name, ctx)
VOICE = "es-MX-DaliaNeural"
async def gen(text, out, rate):
    comm = edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary")
    words = []
    with open(out, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, ch["text"]))
    json.dump(words, open(out + ".words.json", "w"), ensure_ascii=False)
i, rate = int(sys.argv[1]), sys.argv[2]
seg = json.load(open("script.json"))[i]
os.makedirs("voice", exist_ok=True)
asyncio.run(gen(seg["text"], f"voice/{i}.mp3", rate))
