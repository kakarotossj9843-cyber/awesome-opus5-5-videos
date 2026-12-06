"""Storyboard: shots (start, end, draw_fn). Hard cuts between shots; each shot has its own slow camera move."""
import math, random
import cairo
from scenes import *

PLANT = make_plant(seed=3, n=11, yellow_ids=(0, 9), old_ids=(0,))
OLD = 0   # lower outer yellow leaf used in several shots

def cam(ctx, t, t0, t1, z0, z1, fx=W/2, fy=H/2, dx=0, dy=0):
    p = ease((t - t0) / (t1 - t0)); z = z0 + (z1 - z0) * p
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-(fx + dx * p), -(fy + dy * p))

# ---------- 0-5 hook ----------
def s_hook_leaf(ctx, t, t0, t1):
    rgb(ctx, (0.93, 0.88, 0.78)); ctx.paint()
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.12, W/2, 820)
    # blurred background foliage
    for i, (x, y, a) in enumerate([(150, 250, 0.6), (900, 400, 2.4), (200, 1300, -0.4), (950, 1250, 3.6)]):
        leaf(ctx, x, y, a, 520, 180, yellow=0.0, alpha=0.35)
    leaf(ctx, 120, 1200, -0.85, 1100, 330, yellow=1.0, tip=0.7)
    ctx.restore()

def s_hook_can(ctx, t, t0, t1):
    room(ctx, t, 1350)
    ctx.save(); cam(ctx, t, t0, t1, 1.15, 1.2, 540, 900)
    pot(ctx, 420, 1000, 380, 330)
    plant(ctx, 420, 1010, 1.0, t, PLANT)
    lt = t - t0
    tilt = 0.55 * ease(lt / 0.6) - 0.55 * ease((lt - 1.3) / 0.5)   # tilts in, then stops & lifts back
    pour = clamp((lt - 0.45) / 0.2) * (1 - clamp((lt - 1.25) / 0.25))
    tx, ty = watering_can(ctx, 880, 470, 1.0, tilt)
    water_stream(ctx, tx, ty, 1000, t, pour)
    ctx.restore()

# ---------- 5-20 whole plant ----------
def s_whole(ctx, t, t0, t1):
    room(ctx, t, 1300)
    ctx.save(); cam(ctx, t, t0, t1, 0.92, 1.0, 540, 900)
    pot(ctx, 540, 1020, 420, 360); plant(ctx, 540, 1030, 1.1, t, PLANT)
    ctx.restore()

def s_old_leaf(ctx, t, t0, t1):
    room(ctx, t, 1300)
    ctx.save(); cam(ctx, t, t0, t1, 1.7, 1.85, 175, 930)
    pot(ctx, 540, 1020, 420, 360); plant(ctx, 540, 1030, 1.1, t, PLANT, highlight=OLD)
    ctx.restore()

def s_causes(ctx, t, t0, t1):
    room(ctx, t, 1300)
    ctx.save(); cam(ctx, t, t0, t1, 0.85, 0.9, 540, 1000)
    pot(ctx, 540, 1020, 420, 360); plant(ctx, 540, 1030, 1.1, t, PLANT)
    ctx.restore()
    pts = [(220, 330, "drop", wt(1, "riego")), (860, 330, "pot", wt(1, "drenaje")),
           (180, 760, "sun", wt(1, "luz")), (900, 760, "leaf_old", wt(1, "envejecimiento"))]
    for x, y, kind, ta in pts:
        badge(ctx, x, y, 105, (t - ta + 0.1) / 0.45, kind)

# ---------- 20-45 soil check ----------
def s_finger(ctx, t, t0, t1):
    rgb(ctx, (0.90, 0.83, 0.73)); ctx.paint()
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.06, 540, 960)
    pot(ctx, 540, 880, 980, 900, soil_col=SOIL)
    # soil top texture
    rnd = random.Random(5)
    for i in range(160):
        x = 540 + rnd.uniform(-1, 1) * 420; y = 884 + rnd.uniform(-1, 1) * 18
        rgb(ctx, mix(SOIL, SOIL_WET, rnd.random()), 0.8); ctx.arc(x, y, rnd.uniform(3, 8), 0, 2 * math.pi); ctx.fill()
    plant(ctx, 820, 885, 1.3, t, PLANT[3:6])
    lt = t - t0
    tip = -150 + 820 * ease((lt - 0.4) / 1.6) + 330 * ease((t - wt(2, 'mete')) / 1.6)
    # finger sinks into the soil: only the part above the soil surface is visible
    ctx.save(); ctx.rectangle(0, -3000, W, 3000 + 884); ctx.clip()
    finger(ctx, 520, tip, 1.15); ctx.restore()
    if tip > 884:  # little ring of displaced soil
        rgb(ctx, SOIL_WET); ctx.save(); ctx.translate(520, 886); ctx.scale(70, 14); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.save(); ctx.rectangle(0, -3000, W, 3000 + 884); ctx.clip(); finger(ctx, 520, tip, 1.15); ctx.restore()
    ctx.restore()

def cross_section(ctx, t, wet, depth_k, can_pour=0.0, wait_badge=0.0, t0=0, lift=0.0):
    room(ctx, t, 1500, beam=False)
    # cut-away pot
    cx, top, w, h = 540, 520, 820, 880
    shadow(ctx, cx + 30, top + h + 10, 380, 36)
    rgb(ctx, TERRA_D); ctx.move_to(cx - w/2, top); ctx.line_to(cx + w/2, top); ctx.line_to(cx + w*0.37, top + h); ctx.line_to(cx - w*0.37, top + h); ctx.close_path(); ctx.fill()
    inner = (cx - w/2 + 28, top + 30, cx + w/2 - 28, top + h - 26)
    # soil layers: top band dryness follows `wet`; deeper soil always a bit moist
    def soil_poly(y0, y1, col, a=1):
        f = lambda y: (y - top) / h
        rgb(ctx, col, a)
        ctx.move_to(cx - w/2 + 28 + (w*0.13) * f(y0), y0); ctx.line_to(cx + w/2 - 28 - (w*0.13) * f(y0), y0)
        ctx.line_to(cx + w/2 - 28 - (w*0.13) * f(y1), y1); ctx.line_to(cx - w/2 + 28 + (w*0.13) * f(y1), y1); ctx.close_path(); ctx.fill()
    soil_poly(top + 60, top + h - 30, mix(SOIL, SOIL_WET, 0.5 + 0.4 * wet))
    soil_poly(top + 60, top + 260, mix(SOIL_DRY, SOIL_WET, wet))
    rnd = random.Random(9)
    for i in range(260):
        y = rnd.uniform(top + 70, top + h - 40); x = cx + rnd.uniform(-1, 1) * (w/2 - 60 - (w*0.13) * (y - top) / h)
        rgb(ctx, (0, 0, 0) if rnd.random() < .5 else (1, 0.9, 0.8), 0.10); ctx.arc(x, y, rnd.uniform(2, 6), 0, 2 * math.pi); ctx.fill()
    if wet > 0.3:   # moisture glints
        for i in range(30):
            y = rnd.uniform(top + 80, top + 250); x = cx + rnd.uniform(-300, 300)
            rgb(ctx, (0.75, 0.88, 1), 0.5 * wet * (0.6 + 0.4 * math.sin(t * 3 + i))); ctx.arc(x, y, 3.5, 0, 2 * math.pi); ctx.fill()
    else:           # dry cracks
        rgb(ctx, (0.40, 0.29, 0.20), 0.8 * (1 - wet)); ctx.set_line_width(4)
        for x0 in (-220, -40, 150, 280):
            ctx.move_to(cx + x0, top + 62); ctx.line_to(cx + x0 + 18, top + 110); ctx.line_to(cx + x0 + 4, top + 150); ctx.stroke()
    # roots
    rgb(ctx, (0.93, 0.86, 0.72), 0.9); ctx.set_line_width(6)
    for k in range(7):
        a = -0.9 + k * 0.3
        ctx.move_to(cx + 120, top + 70); ctx.curve_to(cx + 120 + 120 * math.sin(a), top + 300, cx + 120 + 260 * math.sin(a), top + 500, cx + 120 + 200 * math.sin(a * 1.4), top + 700); ctx.stroke()
    plant(ctx, cx + 120, top + 62, 0.95, t, PLANT[2:8])
    # finger pushed 2-3 cm in, with depth tick marks beside it
    # wooden stick pushed 2-3 cm in; `lift` pulls it out to show what sticks to it
    sy = top + 60 + 170 * depth_k - 420 * lift
    sx = cx - 160
    rgb(ctx, (0.86, 0.70, 0.48)); ctx.rectangle(sx - 13, sy - 900, 26, 900); ctx.fill()
    rgb(ctx, (0.72, 0.55, 0.35)); ctx.rectangle(sx + 6, sy - 900, 7, 900); ctx.fill()
    if lift > 0 and wet > 0.5:   # moist soil clinging to the tip
        rgb(ctx, SOIL_WET); ctx.move_to(sx - 16, sy - 170); ctx.curve_to(sx - 22, sy - 90, sx - 20, sy - 20, sx - 14, sy)
        ctx.line_to(sx + 14, sy); ctx.curve_to(sx + 22, sy - 60, sx + 18, sy - 120, sx + 16, sy - 170); ctx.close_path(); ctx.fill()
        rnd2 = random.Random(2)
        for i in range(12):
            ctx.arc(sx + rnd2.uniform(-18, 18), sy - rnd2.uniform(0, 170), rnd2.uniform(4, 8), 0, 2 * math.pi); ctx.fill()
    rgb(ctx, (1, 1, 1), 0.9 * depth_k * (1 - lift)); ctx.set_line_width(5)
    ctx.move_to(cx - 250, top + 60); ctx.line_to(cx - 250, top + 210); ctx.stroke()
    for k in range(4):
        ctx.move_to(cx - 270, top + 60 + k * 50); ctx.line_to(cx - 230, top + 60 + k * 50); ctx.stroke()
    if can_pour > 0:
        tx, ty = watering_can(ctx, 900, 230, 0.85, 0.45 * ease(can_pour * 3))
        water_stream(ctx, tx, ty, top + 60, t, clamp(can_pour * 3 - 0.6))
    if wait_badge > 0: badge(ctx, 830, 330, 100, wait_badge, "wait")

def s_section_wet(ctx, t, t0, t1):
    lt = t - t0
    ctx.save(); cam(ctx, t, t0, t1, 1.05, 1.12, 540, 900)
    cross_section(ctx, t, wet=1.0, depth_k=1.0, lift=ease((t - wt(2, "sale")) / 1.2), wait_badge=(t - wt(2, "espera") + 0.1) / 0.45)
    ctx.restore()

def s_section_dry(ctx, t, t0, t1):
    lt = t - t0
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.05, 540, 900)
    cross_section(ctx, t, wet=0.0, depth_k=1.0, lift=ease((t - wt(2, "sale", 1)) / 1.2))
    ctx.restore()

# ---------- 45-65 drainage ----------
def s_pot_bottom(ctx, t, t0, t1):
    room(ctx, t, 1500, beam=True)
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.1, 540, 900)
    lt = t - t0; rot = 0.25 + 0.15 * ease(lt / 3)
    # pot lifted & tilted toward camera: show the base ellipse with three holes
    cx, cy = 540, 820
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.12)
    rgb(ctx, TERRA_D); ctx.move_to(-330, -420); ctx.line_to(330, -420); ctx.line_to(250, 120); ctx.line_to(-250, 120); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(0, 140); ctx.scale(260, 260 * (0.55 + rot))
    g = cairo.RadialGradient(-0.3, -0.3, 0.1, 0, 0, 1)
    g.add_color_stop_rgb(0, *TERRA_L); g.add_color_stop_rgb(1, *TERRA)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill()
    rgb(ctx, (0.18, 0.11, 0.07))
    for hx, hy in ((0, 0), (-0.5, 0.05), (0.5, 0.05)):
        ctx.save(); ctx.translate(hx, hy); ctx.arc(0, 0, 0.11, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()
    ctx.restore()
    # hands holding pot
    for side in (-1, 1):
        ctx.save(); ctx.translate(cx + side * 330, cy - 100); ctx.rotate(side * 0.35)
        rgb(ctx, SKIN); ctx.save(); ctx.scale(80, 150); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.rectangle(-70 + side * 30, -700, 140, 650); ctx.fill(); ctx.restore()
    ctx.restore()

def s_drain_flow(ctx, t, t0, t1):
    room(ctx, t, 1550, beam=False)
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.08, 540, 1000)
    cx, top, w, h = 540, 560, 700, 760
    # saucer
    shadow(ctx, cx + 20, 1430, 420, 40)
    rgb(ctx, TERRA_D); ctx.move_to(cx - 400, 1340); ctx.line_to(cx + 400, 1340); ctx.line_to(cx + 360, 1420); ctx.line_to(cx - 360, 1420); ctx.close_path(); ctx.fill()
    lt = t - t0
    fill_k = clamp((lt - 2.0) / 4.0)
    rgb(ctx, WATER, 0.75); ctx.rectangle(cx - 380, 1400 - 50 * fill_k, 760, 50 * fill_k + 2); ctx.fill()
    # pot cut-away on little feet
    rgb(ctx, TERRA_D); ctx.move_to(cx - w/2, top); ctx.line_to(cx + w/2, top); ctx.line_to(cx + w*0.37, top + h); ctx.line_to(cx - w*0.37, top + h); ctx.close_path(); ctx.fill()
    rgb(ctx, mix(SOIL, SOIL_WET, 0.6)); ctx.move_to(cx - w/2 + 28, top + 60); ctx.line_to(cx + w/2 - 28, top + 60); ctx.line_to(cx + w*0.37 - 24, top + h - 28); ctx.line_to(cx - w*0.37 + 24, top + h - 28); ctx.close_path(); ctx.fill()
    # gaps in base = holes
    rgb(ctx, (0.90, 0.83, 0.73))
    for hx in (-120, 0, 120): ctx.rectangle(cx + hx - 22, top + h - 30, 44, 32); ctx.fill()
    # water seeping down through soil
    rnd = random.Random(11)
    for i in range(70):
        ph = (lt * 0.45 + i / 70) % 1
        y = top + 70 + ph * (h - 110); x = cx + rnd.uniform(-1, 1) * (w/2 - 60 - 60 * ph)
        rgb(ctx, (0.70, 0.86, 1), 0.55); ctx.arc(x, y, 4, 0, 2 * math.pi); ctx.fill()
    # drops leaving the holes
    for hx in (-120, 0, 120):
        for k in range(4):
            ph = (lt * 1.2 + k / 4 + hx / 500) % 1
            if lt < 1.5: continue
            y = top + h + 6 + ph * (1395 - 50 * fill_k - top - h)
            rgb(ctx, WATER, 0.9); ctx.save(); ctx.translate(cx + hx, y); ctx.scale(1, 1.6); ctx.arc(0, 0, 9, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    plant(ctx, cx, top + 60, 1.0, t, PLANT)
    tx, ty = watering_can(ctx, 900, 260, 0.8, 0.5)
    water_stream(ctx, tx, ty, top + 60, t, 1.0)
    ctx.restore()

def s_saucer(ctx, t, t0, t1):
    room(ctx, t, 1250, beam=True)
    ctx.save(); cam(ctx, t, t0, t1, 0.95, 1.02, 540, 1000)
    lt = t - t0
    # pot lifted off its saucer, saucer still holding water, then tipped out
    lift = ease(lt / 1.2) * 260
    tilt = 0.45 * ease((t - wt(3, "retirala") + 0.2) / 1.0)
    cx, cy = 540, 1180
    shadow(ctx, cx + 20, cy + 70, 380, 34)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt)
    ctx.save(); ctx.scale(340, 70); rgb(ctx, TERRA_D); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(0, -10); ctx.scale(305, 54); rgb(ctx, TERRA); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    wk = 1 - clamp((t - wt(3, "retirala") - 0.6) / 1.6)
    if wk > 0:
        ctx.save(); ctx.translate(90 * (1 - wk), -10); ctx.scale(270 * wk + 6, 44 * wk + 3)
        rgb(ctx, WATER, 0.85); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.restore()
    if 0.05 < wk < 0.98:
        ex, ey = cx + 340 * math.cos(tilt), cy + 340 * math.sin(tilt)
        for k in range(14):
            ph = (lt * 2 + k / 14) % 1
            rgb(ctx, WATER, 0.8); ctx.arc(ex + 6, ey + ph * 380, 8, 0, 2 * math.pi); ctx.fill()
    pot(ctx, cx, 760 - lift, 420, 360); plant(ctx, cx, 770 - lift, 1.0, t, PLANT)
    ctx.restore()

# ---------- 65-85 light ----------
def window_bg(ctx, t, light=1.0):
    rgb(ctx, (0.93, 0.88, 0.80)); ctx.paint()
    wx, wy, ww, wh = 140, 120, 800, 1000
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgb(0, 0.70, 0.84, 0.96); g.add_color_stop_rgb(1, 0.93, 0.95, 0.96)
    ctx.set_source(g); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    # distant trees outside
    rgb(ctx, (0.55, 0.72, 0.55), 0.6)
    for x, r in ((260, 120), (420, 160), (760, 140), (900, 110)):
        ctx.arc(x, wy + wh - 80, r, math.pi, 2 * math.pi); ctx.fill()
    rgb(ctx, (0.98, 0.97, 0.94)); ctx.set_line_width(34); ctx.rectangle(wx, wy, ww, wh); ctx.stroke()
    ctx.set_line_width(22); ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); ctx.move_to(wx, wy + wh * 0.45); ctx.line_to(wx + ww, wy + wh * 0.45); ctx.stroke()
    # sill
    rgb(ctx, (0.99, 0.98, 0.95)); ctx.rectangle(60, wy + wh, 960, 60); ctx.fill()
    rgb(ctx, (0.85, 0.80, 0.72)); ctx.rectangle(60, wy + wh + 60, 960, 20); ctx.fill()
    # light rays
    for k in range(5):
        a = (0.10 + 0.04 * math.sin(t * 0.8 + k)) * light
        g = cairo.LinearGradient(0, wy, 0, H)
        g.add_color_stop_rgba(0, 1, 0.96, 0.80, a); g.add_color_stop_rgba(1, 1, 0.96, 0.80, 0)
        ctx.set_source(g)
        x0 = wx + 80 + k * 150
        ctx.move_to(x0, wy); ctx.line_to(x0 + 90, wy); ctx.line_to(x0 + 380, H); ctx.line_to(x0 + 200, H); ctx.close_path(); ctx.fill()
    rnd = random.Random(4)
    for i in range(40):  # dust motes in light
        x = (rnd.uniform(100, 1000) + t * rnd.uniform(5, 15)) % W; y = (rnd.uniform(200, 1500) + 20 * math.sin(t * 0.5 + i))
        rgb(ctx, (1, 1, 0.95), 0.35 * light); ctx.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()

def s_window(ctx, t, t0, t1):
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.08, 540, 900)
    window_bg(ctx, t)
    pot(ctx, 540, 900, 320, 220); plant(ctx, 540, 905, 0.8, t, PLANT)
    ctx.restore()

def s_two_plants(ctx, t, t0, t1):
    ctx.save(); cam(ctx, t, t0, t1, 0.95, 1.0, 540, 960)
    rgb(ctx, (0.93, 0.88, 0.80)); ctx.paint()
    # left: bright half with sun; right: shaded half
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.55); g.add_color_stop_rgba(0.5, 1, 0.95, 0.75, 0.0)
    g.add_color_stop_rgba(0.5, 0.2, 0.22, 0.3, 0.10); g.add_color_stop_rgba(1, 0.2, 0.22, 0.3, 0.30)
    ctx.set_source(g); ctx.paint()
    room(ctx, t, 1250, beam=False) if False else None
    rgb(ctx, (0.72, 0.53, 0.36)); ctx.rectangle(0, 1250, W, H); ctx.fill()
    badge(ctx, 270, 330, 95, (t - t0 - 0.3) / 0.5, "sun")
    # succulent-ish (needs lots of light): fat rosette
    pot(ctx, 270, 1000, 300, 240)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.33
        ctx.save(); ctx.translate(270, 1000); ctx.rotate(a); rgb(ctx, mix((0.45, 0.66, 0.52), (0.60, 0.78, 0.62), k / 9))
        ctx.move_to(0, -20); ctx.curve_to(120, -60, 200, -20, 240 - abs(k - 4) * 20, 0); ctx.curve_to(200, 20, 120, 60, 0, 20); ctx.fill(); ctx.restore()
    # shade-tolerant fern-ish on the right
    pot(ctx, 810, 1000, 300, 240)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.28 + 0.03 * math.sin(t + k)
        ex, ey = 810 + math.cos(a) * 420, 1000 + math.sin(a) * 420
        rgb(ctx, GREEN_D); ctx.set_line_width(5); ctx.move_to(810, 1000); ctx.line_to(ex, ey); ctx.stroke()
        for j in range(1, 9):
            px, py = 810 + math.cos(a) * 420 * j / 9, 1000 + math.sin(a) * 420 * j / 9
            for s in (-1, 1):
                leaf(ctx, px, py, a + s * 1.1, 70 * (1 - j / 12), 18 * (1 - j / 12), 0)
    ctx.restore()

# ---------- 85-105 pruning ----------
def s_clean_scissors(ctx, t, t0, t1):
    room(ctx, t, 1150)
    ctx.save(); cam(ctx, t, t0, t1, 1.15, 1.25, 540, 900)
    lt = t - t0
    # cloth wiping across the blade
    scissors(ctx, 420, 900, 1.6, -0.2, 0.18, shine=clamp((lt - 1.3) / 0.3) * (1 - clamp((lt - 2.4) / 0.4)))
    cx = 380 + 380 * (0.5 + 0.5 * math.sin(lt * 5)) if lt < 1.3 else 1300
    rgb(ctx, (0.96, 0.96, 0.98)); ctx.save(); ctx.translate(cx, 870); ctx.rotate(0.3)
    ctx.move_to(-120, -90); ctx.curve_to(0, -130, 90, -70, 130, -100); ctx.line_to(110, 110); ctx.curve_to(40, 140, -60, 90, -120, 110); ctx.close_path(); ctx.fill()
    rgb(ctx, (0.80, 0.84, 0.90)); ctx.set_line_width(3); ctx.move_to(-90, -40); ctx.curve_to(0, -60, 40, -20, 100, -40); ctx.stroke()
    ctx.restore()
    ctx.restore()

def s_snip(ctx, t, t0, t1):
    room(ctx, t, 1400)
    lt = t - t0
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.06, 540, 900)
    # big close-up: a stem with one old yellow leaf + healthy green leaves
    rgb(ctx, GREEN_D); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(780, 1500); ctx.curve_to(700, 1100, 620, 700, 560, 200); ctx.stroke()
    leaf(ctx, 640, 640, -2.6, 420, 140, 0.0)
    leaf(ctx, 600, 420, -0.6, 380, 130, 0.0)
    cut_t = 2.4
    # yellow leaf petiole from stem at (700,1040)
    if lt < cut_t:
        rgb(ctx, mix(GREEN_D, YELLOW_D, 0.6)); ctx.set_line_width(12)
        ctx.move_to(700, 1040); ctx.line_to(560, 1120); ctx.stroke()
        leaf(ctx, 560, 1120, 2.75, 470, 160, 1.0, tip=0.8)
    else:
        f = lt - cut_t
        rgb(ctx, mix(GREEN_D, YELLOW_D, 0.6)); ctx.set_line_width(12)
        ctx.move_to(700, 1040); ctx.line_to(680, 1052); ctx.stroke()   # small clean stub near the stem
        ctx.save(); ctx.translate(-80 * f, 900 * f * f); ctx.rotate(0.25 * f)
        ctx.translate(560, 1120); ctx.rotate(-0.0)
        rgb(ctx, mix(GREEN_D, YELLOW_D, 0.6)); ctx.move_to(120, -68); ctx.line_to(0, 0); ctx.stroke()
        leaf(ctx, 0, 0, 2.75, 470, 160, 1.0, tip=0.8); ctx.restore()
    # scissors approach, close on cut_t, open again
    ap = ease((lt - 0.1) / 1.8)
    sx, sy = 1200 - 520 * ap, 1180 - 120 * ap
    op = 0.55 if lt < cut_t - 0.25 else (0.0 if lt < cut_t + 0.4 else 0.4)
    scissors(ctx, sx, sy, 1.25, math.pi * 1.06, op)
    ctx.restore()

def s_healthy(ctx, t, t0, t1):
    room(ctx, t, 1300)
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 0.94, 540, 900)
    pot(ctx, 540, 1020, 420, 360)
    plant(ctx, 540, 1030, 1.1, t, PLANT, hide=(OLD,), yellow_over={9: 0.85})
    ctx.restore()
    sh = clamp((t - wt(5, "limpias") + 0.1) / 0.4)
    if sh > 0:
        scissors(ctx, 820, 1600, 0.8, -0.4, 0.15, shine=sh * (1 - clamp((t - wt(5, "limpias") - 1.6) / 0.5)))

# ---------- 105-115 summary ----------
def s_summary(ctx, t, t0, t1):
    room(ctx, t, 1300)
    ctx.save(); cam(ctx, t, t0, t1, 0.9, 0.95, 540, 1000)
    pot(ctx, 540, 1020, 420, 360); plant(ctx, 540, 1030, 1.1, t, PLANT, hide=(OLD,), yellow_over={9: 0.85})
    ctx.restore()
    for x, kind, word in ((150, "eye", "observa"), (410, "soil", "tierra"), (670, "pot", "drenaje"), (930, "sun", "luz")):
        ta = wt(6, word)
        badge(ctx, x, 360, 105, (t - ta + 0.15) / 0.45, kind, check=(t - ta - 0.35) / 0.4)

# ---------- 115-120 close ----------
def s_close(ctx, t, t0, t1):
    ctx.save(); cam(ctx, t, t0, t1, 1.12, 1.0, 540, 900)
    window_bg(ctx, t, light=1.2)
    pot(ctx, 540, 900, 320, 220); plant(ctx, 540, 905, 0.8, t, PLANT, hide=(OLD,), yellow_over={9: 0.85})
    ctx.restore()
    if t > t1 - 0.6:
        rgb(ctx, (0, 0, 0), (t - (t1 - 0.6)) / 0.6 * 0.8); ctx.paint()

def zoom_shot(z0, z1, fx, fy):
    def f(ctx, t, t0, t1):
        room(ctx, t, 1300)
        ctx.save(); cam(ctx, t, t0, t1, z0, z1, fx, fy)
        pot(ctx, 540, 1020, 420, 360); plant(ctx, 540, 1030, 1.1, t, PLANT)
        ctx.restore()
    return f

def s_stick_in(ctx, t, t0, t1):
    ctx.save(); cam(ctx, t, t0, t1, 1.0, 1.06, 540, 900)
    cross_section(ctx, t, wet=1.0, depth_k=ease((t - t0) / 1.8))
    ctx.restore()

SHOTS = [
    (0.0, 2.6, s_hook_leaf), (2.6, 5.0, s_old_leaf),
    (5.0, 9.0, s_whole), (9.0, 11.6, zoom_shot(1.6, 1.7, 540, 640)), (11.6, 14.6, s_old_leaf),
    (14.6, 17.0, s_hook_leaf), (17.0, 21.0, zoom_shot(1.5, 1.6, 540, 1180)), (21.0, 25.0, s_whole),
    (25.0, 30.8, s_finger), (30.8, 33.8, s_stick_in), (33.8, 41.3, s_section_wet), (41.3, 50.0, s_section_dry),
    (50.0, 54.9, s_pot_bottom), (54.9, 60.5, s_drain_flow), (60.5, 66.6, s_saucer), (66.6, 75.0, s_drain_flow),
    (75.0, 77.9, s_window), (77.9, 83.2, s_two_plants), (83.2, 89.2, s_window), (89.2, 95.0, s_two_plants),
    (95.0, 98.2, s_old_leaf), (98.2, 100.1, s_clean_scissors), (100.1, 104.2, s_snip), (104.2, 110.0, s_healthy),
    (110.0, 115.0, s_summary), (115.0, 120.0, s_close),
]
