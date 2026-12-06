"""Assemble the 120 s vertical video: photo shots with slow push/pan + hard cuts,
word-timed Spanish captions, voice-over and low soft music.
Usage: python3 render.py out.mp4"""
import json, math, os, subprocess, sys, wave, re, unicodedata
import numpy as np, cairo

W, H, FPS, TOTAL, SR = 1080, 1920, 30, 120.0, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
sys.path.insert(0, HERE)
from story import SHOTS   # [(start, end, draw_fn)]
VOICE_OFFSET = [0.08] + [0.3] * (len(SCRIPT) - 1)

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))

# ---------- captions: align TTS word timings to script tokens (keeps punctuation) ----------
def captions():
    chunks = []
    for i, seg in enumerate(SCRIPT):
        words = json.load(open(os.path.join(HERE, f"voice/{i}.mp3.words.json")))
        toks = seg["text"].split(); ti = 0; timed = []
        for (a, b, w) in words:
            while ti < len(toks) and not norm(toks[ti]).startswith(norm(w)[:3]): ti += 1
            if ti >= len(toks): break
            off = seg["start"] + VOICE_OFFSET[i]
            timed.append([a + off, b + off, toks[ti]]); ti += 1
        cur = []
        for k, tw in enumerate(timed):
            cur.append(tw)
            txt = " ".join(x[2] for x in cur)
            if len(txt) >= 16 or tw[2][-1] in ".,:?!" or k == len(timed) - 1:
                chunks.append(cur); cur = []
    out = []
    for j, ch in enumerate(chunks):
        end = ch[-1][1] + 0.35
        if j + 1 < len(chunks): end = min(end, chunks[j + 1][0][0])
        out.append((ch[0][0], end, ch))
    return out

def ease(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def draw_caption(ctx, chunk, t):
    c0, c1, words = chunk
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 74; ctx.set_font_size(size)
    space = ctx.text_extents(" ").x_advance
    # wrap into lines no wider than 860px
    lines, cur, cw = [], [], 0
    for w in words:
        ww = ctx.text_extents(w[2]).x_advance
        if cur and cw + space + ww > 860: lines.append((cur, cw)); cur, cw = [], 0
        cw = cw + (space if cur else 0) + ww; cur.append((w, ww))
    if cur: lines.append((cur, cw))
    started = [w[0] for w in words if w[0] <= t]
    active = started[-1] if started and t < words[-1][1] + 0.05 else None
    pop = 0.9 + 0.1 * ease((t - c0) / 0.12)
    y = 1380 - (len(lines) - 1) * 46
    for line, lw in lines:
        x = W / 2 - lw * pop / 2
        for (a, b, txt), ww in line:
            ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop); ctx.move_to(0, 0); ctx.text_path(txt); ctx.restore()
            ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgba(0, 0, 0, 0.9); ctx.set_line_width(12)
            ctx.stroke_preserve()
            ctx.set_source_rgb(1, 0.86, 0.2) if a == active else ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            x += (ww + space) * pop
        y += 92

def mix_audio(path):
    def load(f):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()
    N = int(TOTAL * SR)
    voice = np.zeros(N, np.float32)
    for i, seg in enumerate(SCRIPT):
        a = load(os.path.join(HERE, f"voice/{i}.mp3")); s = int((seg["start"] + VOICE_OFFSET[i]) * SR)
        voice[s:s + len(a)] += a[:N - s]
    voice /= np.abs(voice).max() / 0.92
    music = load(os.path.join(HERE, "music.wav"))[:N]
    music = np.pad(music, (0, N - len(music)))
    # music sits low (~ -20 dB under voice), dipping a little more while she speaks
    env = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(8820) / 8820, mode="same")
    music *= 0.11 * (1 - 0.35 * np.clip(env * 3, 0, 1))
    out = voice + music
    out /= max(1.0, np.abs(out).max() / 0.97)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

NOCAPS = "--nocaps" in sys.argv
if NOCAPS: sys.argv.remove("--nocaps")

def write_srt(path):
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, ws) in enumerate(captions(), 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{' '.join(w[2] for w in ws)}\n\n")

def main(out, preview=None):
    caps = captions()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    if preview is not None:
        nf = 0
    else:
        wav = out + ".wav"; mix_audio(wav)
    if preview is None: ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-t", f"{TOTAL}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", out], stdin=subprocess.PIPE)
    nf = int(TOTAL * FPS)
    if preview is not None:   # write single frames as PNGs for checking
        for tt in preview:
            t0, t1, fn = next(s for s in SHOTS if s[0] <= tt < s[1] or s is SHOTS[-1])
            ctx.save(); fn(ctx, tt, t0, t1); ctx.restore()
            for c in caps:
                if c[0] <= tt < c[1]: draw_caption(ctx, c, tt); break
            surf.write_to_png(f"{out}_{tt:06.2f}.png")
        return
    for f in range(nf):
        t = f / FPS
        t0, t1, fn = next(s for s in SHOTS if s[0] <= t < s[1] or s is SHOTS[-1])
        ctx.save(); fn(ctx, t, t0, t1); ctx.restore()
        g = cairo.LinearGradient(0, H * 0.62, 0, H)   # keeps captions readable
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
        ctx.set_source(g); ctx.paint()
        for c in caps if not NOCAPS else []:
            if c[0] <= t < c[1]: draw_caption(ctx, c, t); break
        surf.flush(); ff.stdin.write(surf.get_data())
        if f % 600 == 0: print(f"frame {f}/{nf}", flush=True)
    ff.stdin.close(); ff.wait(); os.remove(wav); print("saved", out)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        main(sys.argv[2], [float(x) for x in sys.argv[3:]])
    elif len(sys.argv) > 2 and sys.argv[1] == "--srt":
        write_srt(sys.argv[2])
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "hojas_amarillas.mp4")
