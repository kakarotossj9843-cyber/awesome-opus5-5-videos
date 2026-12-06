"""Illustrated scenes for the yellow-leaves video, drawn with pycairo (no text inside images)."""
import math, random, json, os, re, unicodedata
import cairo

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
VOICE_OFFSET = [0.08] + [0.3] * (len(SCRIPT) - 1)

def _n(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))
def wt(sec, word, nth=0):
    """absolute time when `word` is spoken in section `sec`"""
    ws = json.load(open(os.path.join(HERE, f"voice/{sec}.mp3.words.json")))
    hits = [a for a, b, w in ws if _n(w).startswith(_n(word))]
    return SCRIPT[sec]["start"] + VOICE_OFFSET[sec] + hits[nth]

# ---------------- utils ----------------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
def rgb(ctx, c, a=1): ctx.set_source_rgba(c[0], c[1], c[2], a)

GREEN, GREEN_L, GREEN_D = (0.22, 0.55, 0.29), (0.42, 0.73, 0.38), (0.13, 0.38, 0.20)
YELLOW, YELLOW_D = (0.95, 0.82, 0.30), (0.80, 0.62, 0.16)
BROWN_TIP = (0.55, 0.38, 0.18)
TERRA, TERRA_L, TERRA_D = (0.79, 0.44, 0.29), (0.88, 0.55, 0.38), (0.60, 0.31, 0.20)
SOIL, SOIL_WET, SOIL_DRY = (0.33, 0.22, 0.15), (0.19, 0.12, 0.08), (0.58, 0.45, 0.32)
SKIN, SKIN_D, NAIL = (0.93, 0.74, 0.60), (0.80, 0.59, 0.46), (0.98, 0.86, 0.80)
WATER = (0.45, 0.72, 0.92)
CAN, CAN_D = (0.34, 0.58, 0.60), (0.22, 0.42, 0.45)

# ---------------- backgrounds ----------------
def room(ctx, t, table_y=1250, warm=1.0, beam=True):
    g = cairo.LinearGradient(0, 0, 0, table_y)
    g.add_color_stop_rgb(0, 0.97, 0.93, 0.86); g.add_color_stop_rgb(1, 0.90, 0.83, 0.73)
    ctx.set_source(g); ctx.rectangle(0, 0, W, table_y); ctx.fill()
    if beam:  # soft diagonal sunlight from upper left, slowly breathing
        a = 0.16 + 0.04 * math.sin(t * 0.7)
        g = cairo.LinearGradient(0, 0, W, H)
        g.add_color_stop_rgba(0, 1, 0.97, 0.85, a * warm); g.add_color_stop_rgba(0.7, 1, 0.97, 0.85, 0)
        ctx.set_source(g)
        ctx.move_to(-100, -50); ctx.line_to(650, -50); ctx.line_to(W + 200, H * 0.8); ctx.line_to(200, H); ctx.close_path(); ctx.fill()
    # wooden table
    g = cairo.LinearGradient(0, table_y, 0, H)
    g.add_color_stop_rgb(0, 0.74, 0.55, 0.37); g.add_color_stop_rgb(1, 0.52, 0.36, 0.23)
    ctx.set_source(g); ctx.rectangle(0, table_y, W, H - table_y); ctx.fill()
    rgb(ctx, (0.85, 0.68, 0.48), 0.6); ctx.rectangle(0, table_y, W, 8); ctx.fill()
    ctx.set_line_width(2)
    for i in range(7):  # wood grain
        y = table_y + 60 + i * 95
        rgb(ctx, (0.45, 0.30, 0.18), 0.18); ctx.move_to(0, y)
        ctx.curve_to(W * 0.3, y + 18, W * 0.7, y - 14, W, y + 8); ctx.stroke()

def shadow(ctx, cx, cy, rx, ry, a=0.25):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()

# ---------------- pot & soil ----------------
def pot(ctx, cx, top, w, h, soil_col=SOIL, show_soil=True):
    bw = w * 0.74; rim = h * 0.16
    shadow(ctx, cx + 30, top + h + 8, w * 0.65, 34)
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
    g.add_color_stop_rgb(0, TERRA_D[0], TERRA_D[1], TERRA_D[2]); g.add_color_stop_rgb(0.35, *TERRA_L); g.add_color_stop_rgb(1, *TERRA_D)
    ctx.set_source(g)
    ctx.move_to(cx - w / 2 * 0.94, top + rim); ctx.line_to(cx + w / 2 * 0.94, top + rim)
    ctx.line_to(cx + bw / 2, top + h); ctx.curve_to(cx + bw / 4, top + h + 14, cx - bw / 4, top + h + 14, cx - bw / 2, top + h)
    ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
    g.add_color_stop_rgb(0, *TERRA); g.add_color_stop_rgb(0.35, 0.93, 0.62, 0.45); g.add_color_stop_rgb(1, *TERRA)
    ctx.set_source(g); ctx.rectangle(cx - w / 2, top, w, rim); ctx.fill()
    if show_soil:
        ctx.save(); ctx.translate(cx, top + 4); ctx.scale(w / 2 * 0.92, 20)
        rgb(ctx, soil_col); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()

# ---------------- leaves & plant ----------------
def leaf(ctx, x, y, ang, L, wd, yellow=0.0, tip=0.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.move_to(0, 0)
    ctx.curve_to(L * 0.15, -wd * 1.1, L * 0.75, -wd * 0.8, L, 0)
    ctx.curve_to(L * 0.75, wd * 0.8, L * 0.15, wd * 1.1, 0, 0)
    path = ctx.copy_path()
    base = mix(GREEN, YELLOW, yellow); light = mix(GREEN_L, (0.99, 0.91, 0.50), yellow)
    g = cairo.LinearGradient(0, -wd, L * 0.3, wd)
    g.add_color_stop_rgba(0, *light, alpha); g.add_color_stop_rgba(1, *base, alpha)
    ctx.set_source(g); ctx.fill()
    if tip > 0:  # browned tip
        ctx.append_path(path); ctx.clip()
        g = cairo.LinearGradient(L * (1 - 0.35 * tip), 0, L, 0)
        g.add_color_stop_rgba(0, *BROWN_TIP, 0); g.add_color_stop_rgba(0.4, *BROWN_TIP, 0.85 * alpha); g.add_color_stop_rgba(1, *BROWN_TIP, alpha)
        ctx.set_source(g); ctx.paint(); ctx.reset_clip()
    # veins
    vc = mix((0.70, 0.88, 0.62), (1, 0.96, 0.75), yellow)
    rgb(ctx, vc, 0.75 * alpha); ctx.set_line_width(max(1.2, wd * 0.07))
    ctx.move_to(L * 0.03, 0); ctx.line_to(L * 0.95, 0); ctx.stroke()
    ctx.set_line_width(max(0.8, wd * 0.035))
    for k in range(1, 5):
        px = L * k / 5.5
        for s in (-1, 1):
            ctx.move_to(px, 0); ctx.curve_to(px + L * 0.06, s * wd * 0.3, px + L * 0.12, s * wd * 0.55, px + L * 0.16, s * wd * 0.62); ctx.stroke()
    ctx.restore()

def make_plant(seed=3, n=11, yellow_ids=(1, 8), old_ids=()):
    rnd = random.Random(seed); stems = []
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) / ((n - 1) / 2) * 1.15 + rnd.uniform(-0.08, 0.08)
        L = rnd.uniform(260, 420) * (1 - 0.25 * abs(i - (n - 1) / 2) / ((n - 1) / 2))
        stems.append(dict(a=a, L=L, bend=rnd.uniform(-0.35, 0.35), lw=rnd.uniform(0.95, 1.15),
                          yellow=1.0 if i in yellow_ids else 0.0, tip=0.6 if i in old_ids else 0.0, ph=rnd.uniform(0, 6)))
    return stems

def plant(ctx, cx, by, s, t, stems, sway=1.0, hide=(), yellow_over=None, highlight=None):
    """returns dict id->(leaf base x,y,angle,L) in screen space"""
    out = {}
    order = sorted(range(len(stems)), key=lambda i: -abs(stems[i]["a"] + math.pi / 2))
    for i in order:
        st = stems[i]
        if i in hide: continue
        a = st["a"] + sway * 0.03 * math.sin(t * 1.1 + st["ph"])
        L = st["L"] * s
        ex, ey = cx + math.cos(a) * L, by + math.sin(a) * L
        mx, my = cx + math.cos(a + st["bend"]) * L * 0.5, by + math.sin(a + st["bend"]) * L * 0.5
        rgb(ctx, GREEN_D); ctx.set_line_width(9 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(cx, by); ctx.curve_to(mx, my, mx, my, ex, ey); ctx.stroke()
        la = math.atan2(ey - my, ex - mx)
        y = st["yellow"] if yellow_over is None else yellow_over.get(i, st["yellow"])
        Ll, wl = 170 * s * st["lw"], 62 * s * st["lw"]
        if highlight == i:
            ctx.save(); g = cairo.RadialGradient(ex + math.cos(la) * Ll / 2, ey + math.sin(la) * Ll / 2, 10, ex + math.cos(la) * Ll / 2, ey + math.sin(la) * Ll / 2, Ll)
            pulse = 0.35 + 0.2 * math.sin(t * 5)
            g.add_color_stop_rgba(0, 1, 1, 0.85, pulse); g.add_color_stop_rgba(1, 1, 1, 0.85, 0)
            ctx.set_source(g); ctx.paint(); ctx.restore()
        leaf(ctx, ex, ey, la, Ll, wl, y, st["tip"])
        # a second smaller leaf midway
        leaf(ctx, mx, my, la - 0.9 * (1 if st["a"] > -math.pi / 2 else -1), Ll * 0.6, wl * 0.6, y * 0.5)
        out[i] = (ex, ey, la, Ll)
    return out

# ---------------- props ----------------
def watering_can(ctx, x, y, s, tilt, pour=0.0, t=0.0):
    """x,y = body centre. tilt radians (+ = spout down). Returns spout tip coords."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    # spout
    rgb(ctx, CAN_D); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-60, 40); ctx.line_to(-260, -110); ctx.stroke()
    rgb(ctx, CAN); ctx.save(); ctx.translate(-268, -116); ctx.rotate(-0.65); ctx.rectangle(-22, -34, 34, 68); ctx.fill(); ctx.restore()
    # body
    g = cairo.LinearGradient(-110, 0, 120, 0)
    g.add_color_stop_rgb(0, *CAN_D); g.add_color_stop_rgb(0.4, 0.50, 0.75, 0.76); g.add_color_stop_rgb(1, *CAN_D)
    ctx.set_source(g)
    ctx.move_to(-100, -90); ctx.line_to(100, -90); ctx.line_to(115, 110); ctx.line_to(-115, 110); ctx.close_path(); ctx.fill()
    rgb(ctx, (0.6, 0.85, 0.86), 0.5); ctx.rectangle(-100, -90, 200, 14); ctx.fill()
    # handle
    rgb(ctx, CAN_D); ctx.set_line_width(22)
    ctx.arc(10, -90, 95, math.pi * 1.05, math.pi * 1.95); ctx.stroke()
    ctx.restore()
    # spout tip in screen space
    tx, ty = -280 * s, -126 * s
    return x + tx * math.cos(tilt) - ty * math.sin(tilt), y + tx * math.sin(tilt) + ty * math.cos(tilt)

def water_stream(ctx, x0, y0, y_end, t, amount=1.0, spread=1.0):
    if amount <= 0: return
    rnd = random.Random(int(t * 30))
    for k in range(int(26 * amount)):
        ph = (t * 1.8 + k / 26.0) % 1.0
        yy = y0 + (y_end - y0) * ph ** 1.6
        xx = x0 - 30 * spread * ph + rnd.uniform(-10, 10) * spread * ph
        rgb(ctx, WATER, 0.75 * amount); ctx.save(); ctx.translate(xx, yy); ctx.scale(1, 2.2)
        ctx.arc(0, 0, 4.5, 0, 2 * math.pi); ctx.fill(); ctx.restore()

def finger(ctx, x, tip_y, s=1.0, ang=0.0):
    """index finger pointing down, tip at (x, tip_y); hand extends upward off frame"""
    ctx.save(); ctx.translate(x, tip_y); ctx.rotate(ang); ctx.scale(s, s)
    g = cairo.LinearGradient(-45, 0, 45, 0)
    g.add_color_stop_rgb(0, *SKIN_D); g.add_color_stop_rgb(0.45, *SKIN); g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.move_to(-42, -900); ctx.line_to(-42, -40); ctx.arc_negative(0, -40, 42, math.pi, 0); ctx.line_to(42, -900); ctx.close_path(); ctx.fill()
    # knuckle lines
    rgb(ctx, SKIN_D, 0.8); ctx.set_line_width(3)
    for yk in (-190, -205, -360, -372):
        ctx.move_to(-22, yk); ctx.curve_to(-8, yk + 6, 8, yk + 6, 22, yk); ctx.stroke()
    # nail (back of finger faces camera)
    rgb(ctx, NAIL); ctx.save(); ctx.translate(0, -62); ctx.scale(26, 40); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # rest of the hand (fist) above
    g = cairo.LinearGradient(-120, 0, 200, 0)
    g.add_color_stop_rgb(0, *SKIN_D); g.add_color_stop_rgb(0.5, *SKIN); g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.move_to(-60, -520); ctx.curve_to(-70, -700, 220, -760, 240, -560)
    ctx.curve_to(250, -470, 120, -430, 30, -470); ctx.close_path(); ctx.fill()
    ctx.rectangle(-60, -1400, 300, 880); ctx.fill()
    rgb(ctx, SKIN_D, 0.7); ctx.set_line_width(3)
    for xx in (60, 120, 180):
        ctx.move_to(xx, -560); ctx.curve_to(xx + 10, -520, xx + 10, -500, xx, -470); ctx.stroke()
    ctx.restore()

def scissors(ctx, x, y, s, ang, open_a, shine=0.0):
    """pivot at (x,y); blades point along +x rotated by ang"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    for side in (-1, 1):
        ctx.save(); ctx.rotate(side * open_a / 2)
        g = cairo.LinearGradient(0, -20, 0, 20)
        g.add_color_stop_rgb(0, 0.92, 0.93, 0.95); g.add_color_stop_rgb(0.5, 0.70, 0.72, 0.76); g.add_color_stop_rgb(1, 0.85, 0.86, 0.88)
        ctx.set_source(g)
        ctx.move_to(-10, -side * 2); ctx.line_to(260, -side * 2); ctx.line_to(-10, side * 26 * -1 if side < 0 else 26); ctx.close_path(); ctx.fill()
        # handle ring
        rgb(ctx, (0.85, 0.30, 0.28)); ctx.set_line_width(20)
        ctx.save(); ctx.translate(-110, side * 34); ctx.scale(1.3, 0.85); ctx.arc(0, 0, 42, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
        ctx.move_to(-10, side * 6); ctx.line_to(-62, side * 26); ctx.stroke()
        ctx.restore()
    rgb(ctx, (0.45, 0.46, 0.5)); ctx.arc(0, 0, 11, 0, 2 * math.pi); ctx.fill()
    if shine > 0:
        sparkle(ctx, 170, -6, 40 * shine, shine)
    ctx.restore()

def sparkle(ctx, x, y, r, a):
    ctx.save(); ctx.translate(x, y); rgb(ctx, (1, 1, 1), a)
    for rot in (0, math.pi / 2):
        ctx.save(); ctx.rotate(rot + math.pi / 4 * 0)
        ctx.move_to(-r, 0); ctx.curve_to(-r * 0.1, -r * 0.1, -r * 0.1, -r * 0.1, 0, -r)
        ctx.curve_to(r * 0.1, -r * 0.1, r * 0.1, -r * 0.1, r, 0)
        ctx.curve_to(r * 0.1, r * 0.1, r * 0.1, r * 0.1, 0, r)
        ctx.curve_to(-r * 0.1, r * 0.1, -r * 0.1, r * 0.1, -r, 0); ctx.fill(); ctx.restore()
    ctx.restore()

def badge(ctx, x, y, r, k, kind, check=0.0):
    """round white icon badge popping in with k (0..1)"""
    if k <= 0: return
    sc = back(k)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    shadow(ctx, 0, r * 0.9, r * 0.9, r * 0.25, 0.25)
    rgb(ctx, (1, 1, 1), 0.96); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill()
    icon(ctx, kind, r * 0.62)
    if check > 0:
        cs = back(check)
        ctx.save(); ctx.translate(r * 0.72, -r * 0.72); ctx.scale(cs, cs)
        rgb(ctx, (0.26, 0.66, 0.36)); ctx.arc(0, 0, r * 0.34, 0, 2 * math.pi); ctx.fill()
        rgb(ctx, (1, 1, 1)); ctx.set_line_width(r * 0.09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(-r * 0.16, 0); ctx.line_to(-r * 0.04, r * 0.12); ctx.line_to(r * 0.18, -r * 0.12); ctx.stroke()
        ctx.restore()
    ctx.restore()

def icon(ctx, kind, r):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "drop":
        rgb(ctx, WATER); ctx.move_to(0, -r); ctx.curve_to(r * 0.9, 0, r * 0.75, r * 0.95, 0, r * 0.95)
        ctx.curve_to(-r * 0.75, r * 0.95, -r * 0.9, 0, 0, -r); ctx.fill()
        rgb(ctx, (1, 1, 1), 0.7); ctx.arc(-r * 0.25, r * 0.35, r * 0.15, 0, 2 * math.pi); ctx.fill()
    elif kind == "pot":
        rgb(ctx, TERRA); ctx.move_to(-r * 0.8, -r * 0.55); ctx.line_to(r * 0.8, -r * 0.55); ctx.line_to(r * 0.55, r * 0.7); ctx.line_to(-r * 0.55, r * 0.7); ctx.close_path(); ctx.fill()
        rgb(ctx, TERRA_L); ctx.rectangle(-r * 0.9, -r * 0.8, r * 1.8, r * 0.3); ctx.fill()
        rgb(ctx, WATER)
        for dx in (-0.3, 0, 0.3):
            ctx.save(); ctx.translate(r * dx, r * 0.98); ctx.scale(1, 1.5); ctx.arc(0, 0, r * 0.09, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    elif kind == "sun":
        rgb(ctx, (0.98, 0.74, 0.22)); ctx.arc(0, 0, r * 0.45, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(r * 0.13)
        for k in range(8):
            a = k * math.pi / 4; ctx.move_to(math.cos(a) * r * 0.65, math.sin(a) * r * 0.65); ctx.line_to(math.cos(a) * r * 0.92, math.sin(a) * r * 0.92); ctx.stroke()
    elif kind == "leaf_old":
        leaf(ctx, -r * 0.8, r * 0.5, -0.6, r * 1.9, r * 0.6, yellow=1.0, tip=0.8)
    elif kind == "soil":
        rgb(ctx, SOIL_WET); ctx.rectangle(-r * 0.9, -r * 0.1, r * 1.8, r * 0.9); ctx.fill()
        rgb(ctx, SKIN); ctx.rectangle(-r * 0.16, -r, r * 0.32, r * 1.3); ctx.fill()
        ctx.arc(0, r * 0.3, r * 0.16, 0, math.pi); ctx.fill()
    elif kind == "eye":
        rgb(ctx, (0.30, 0.42, 0.40)); ctx.move_to(-r, 0); ctx.curve_to(-r * 0.4, -r * 0.8, r * 0.4, -r * 0.8, r, 0)
        ctx.curve_to(r * 0.4, r * 0.8, -r * 0.4, r * 0.8, -r, 0); ctx.fill()
        rgb(ctx, (1, 1, 1)); ctx.arc(0, 0, r * 0.42, 0, 2 * math.pi); ctx.fill()
        rgb(ctx, (0.25, 0.55, 0.35)); ctx.arc(0, 0, r * 0.3, 0, 2 * math.pi); ctx.fill()
        rgb(ctx, (0.1, 0.1, 0.1)); ctx.arc(0, 0, r * 0.15, 0, 2 * math.pi); ctx.fill()
    elif kind == "wait":   # hourglass
        rgb(ctx, (0.55, 0.42, 0.30)); ctx.set_line_width(r * 0.12)
        ctx.move_to(-r * 0.55, -r * 0.85); ctx.line_to(r * 0.55, -r * 0.85); ctx.move_to(-r * 0.55, r * 0.85); ctx.line_to(r * 0.55, r * 0.85); ctx.stroke()
        ctx.move_to(-r * 0.42, -r * 0.8); ctx.line_to(r * 0.42, -r * 0.8); ctx.line_to(0, 0); ctx.close_path()
        ctx.move_to(-r * 0.42, r * 0.8); ctx.line_to(r * 0.42, r * 0.8); ctx.line_to(0, 0); ctx.close_path()
        rgb(ctx, (0.62, 0.78, 0.90)); ctx.fill_preserve(); rgb(ctx, (0.55, 0.42, 0.30)); ctx.set_line_width(r * 0.07); ctx.stroke()
        rgb(ctx, (0.93, 0.80, 0.50)); ctx.move_to(-r * 0.25, r * 0.78); ctx.line_to(r * 0.25, r * 0.78); ctx.line_to(0, r * 0.45); ctx.close_path(); ctx.fill()
