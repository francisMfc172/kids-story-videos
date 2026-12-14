import cairocffi as cairo, math, random, sys, os

W, H = 1280, 720

def rgb(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4)) + (a,)

def sky(c, top, bottom, horizon=H):
    g = cairo.LinearGradient(0, 0, 0, horizon)
    g.add_color_stop_rgba(0, *rgb(top)); g.add_color_stop_rgba(1, *rgb(bottom))
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()

def stars(c, n=120, seed=3, maxy=420, alpha=1.0):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, maxy)
        s = r.choice([1.2, 1.6, 2.0, 2.6])
        c.set_source_rgba(1, 1, 0.9, alpha * r.uniform(0.5, 1))
        c.arc(x, y, s, 0, 2*math.pi); c.fill()
    # a few twinkle crosses
    for _ in range(8):
        x, y = r.uniform(0, W), r.uniform(0, maxy)
        c.set_source_rgba(1, 1, 0.85, alpha*0.9); c.set_line_width(2)
        c.move_to(x-7, y); c.line_to(x+7, y); c.move_to(x, y-7); c.line_to(x, y+7); c.stroke()

def moon(c, x, y, r, face=True, glow=True):
    if glow:
        g = cairo.RadialGradient(x, y, r*0.8, x, y, r*3.2)
        g.add_color_stop_rgba(0, 1, 0.98, 0.85, 0.45); g.add_color_stop_rgba(1, 1, 0.98, 0.85, 0)
        c.set_source(g); c.arc(x, y, r*3.2, 0, 2*math.pi); c.fill()
    g = cairo.RadialGradient(x-r*0.3, y-r*0.3, r*0.1, x, y, r)
    g.add_color_stop_rgba(0, *rgb('#fffbe8')); g.add_color_stop_rgba(1, *rgb('#f3e6b4'))
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*rgb('#e6d69a', 0.6))
    for dx, dy, rr in [(-0.35, 0.35, 0.12), (0.4, -0.4, 0.09), (0.45, 0.4, 0.07)]:
        c.arc(x+dx*r, y+dy*r, rr*r, 0, 2*math.pi); c.fill()
    if face:
        c.set_source_rgba(*rgb('#a08a50')); c.set_line_width(max(2, r*0.05)); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for ex in (-0.33, 0.33):
            c.arc(x+ex*r, y-0.08*r, r*0.13, 0.15*math.pi, 0.85*math.pi); c.stroke()
        c.arc(x, y+0.18*r, r*0.25, 0.2*math.pi, 0.8*math.pi); c.stroke()
        c.set_source_rgba(1, 0.6, 0.6, 0.35)
        for ex in (-0.5, 0.5):
            c.arc(x+ex*r, y+0.2*r, r*0.11, 0, 2*math.pi); c.fill()

def sun(c, x, y, r, col='#ffd54a'):
    g = cairo.RadialGradient(x, y, r, x, y, r*3)
    g.add_color_stop_rgba(0, *rgb(col, 0.5)); g.add_color_stop_rgba(1, *rgb(col, 0))
    c.set_source(g); c.arc(x, y, r*3, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*rgb(col)); c.arc(x, y, r, 0, 2*math.pi); c.fill()

def hills(c, y0, col, amp=40, seed=1, freq=1.0):
    r = random.Random(seed); ph = r.uniform(0, 6)
    c.move_to(0, H)
    for x in range(0, W+21, 20):
        y = y0 + amp*math.sin(x/W*math.pi*2*freq + ph) + amp*0.4*math.sin(x/W*math.pi*5*freq + ph*2)
        c.line_to(x, y)
    c.line_to(W, H); c.close_path()
    c.set_source_rgba(*rgb(col)); c.fill()

def hilltop(c, cx, top, col, width=520):
    c.move_to(cx-width, H); c.curve_to(cx-width*0.5, top, cx+width*0.5, top, cx+width, H); c.close_path()
    c.set_source_rgba(*rgb(col)); c.fill()

def grass_blades(c, y0, col, n=260, seed=5, hmin=30, hmax=90, sway=0.0):
    r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(-10, W+10); h = r.uniform(hmin, hmax); lean = r.uniform(-12, 12) + sway*h
        yb = y0 + r.uniform(0, H-y0)
        c.move_to(x-3, yb); c.curve_to(x-2, yb-h*0.5, x+lean*0.6, yb-h*0.8, x+lean, yb-h)
        c.curve_to(x+lean*0.6+2, yb-h*0.8, x+3, yb-h*0.5, x+3, yb); c.close_path()
        c.set_source_rgba(*rgb(col, r.uniform(0.6, 1))); c.fill()

def acacia(c, x, y, s, trunk='#5a3e2b', leaf='#4f7a3a'):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*rgb(trunk))
    c.move_to(-12, 0); c.curve_to(-10, -80, -40, -140, -80, -170); c.line_to(-66, -176)
    c.curve_to(-30, -150, 0, -120, 4, -110); c.curve_to(10, -140, 50, -165, 70, -180); c.line_to(80, -172)
    c.curve_to(50, -150, 20, -110, 14, 0); c.close_path(); c.fill()
    c.set_source_rgba(*rgb(leaf))
    for dx, dy, rx, ry in [(-110, -185, 90, 26), (0, -200, 130, 32), (100, -190, 90, 26), (-40, -215, 80, 22), (50, -218, 80, 22)]:
        c.save(); c.translate(dx, dy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*math.pi); c.restore(); c.fill()
    c.restore()

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()

def elephant(c, x, y, s, facing=1, body='#9aa3ad', ear='#c99aa6', trunk_up=False, eyes_closed=False, lying=False, shade=None):
    c.save(); c.translate(x, y); c.scale(s*facing, s)
    dark = rgb(body); dark = tuple(v*0.82 for v in dark[:3]) + (1,)
    col = rgb(body)
    if shade:  # tint for night
        col = tuple(a*(1-shade[1]) + b*shade[1] for a, b in zip(col[:3], rgb(shade[0])[:3])) + (1,)
        dark = tuple(v*0.82 for v in col[:3]) + (1,)
    by = -45 if lying else -70
    if not lying:
        c.set_source_rgba(*dark)
        for lx in (-50, 30):
            c.rectangle(lx, by+10, 24, -by-14); c.fill()
        c.set_source_rgba(*col)
        for lx in (-30, 50):
            c.rectangle(lx, by+10, 26, -by-10); c.fill()
            ellipse(c, lx+13, -2, 15, 5); c.fill()
    else:
        c.set_source_rgba(*col)
        ellipse(c, 60, -8, 34, 10); c.fill(); ellipse(c, -55, -8, 30, 10); c.fill()
    # tail
    c.set_source_rgba(*dark); c.set_line_width(5); c.move_to(-82, by-5); c.curve_to(-98, by+5, -96, by+25, -100, by+35); c.stroke()
    # body
    c.set_source_rgba(*col); ellipse(c, -5, by, 85, 52 if not lying else 42); c.fill()
    # head
    hx, hy = 72, by-28
    ellipse(c, hx, hy, 44, 40); c.fill()
    # trunk
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(20); c.set_source_rgba(*col)
    if trunk_up:
        c.move_to(hx+30, hy+10); c.curve_to(hx+70, hy+20, hx+75, hy-30, hx+60, hy-70); c.stroke()
    elif lying:
        c.move_to(hx+30, hy+10); c.curve_to(hx+55, hy+30, hx+60, hy+55, hx+40, hy+62); c.stroke()
    else:
        c.move_to(hx+30, hy+10); c.curve_to(hx+60, hy+25, hx+55, hy+70, hx+70, hy+85); c.stroke()
    # ear
    c.set_source_rgba(*dark); ellipse(c, hx-22, hy+4, 30, 38); c.fill()
    c.set_source_rgba(*rgb(ear, 0.55)); ellipse(c, hx-20, hy+6, 20, 27); c.fill()
    # eye
    c.set_source_rgba(0.15, 0.15, 0.2, 1)
    if eyes_closed:
        c.set_line_width(3); c.arc(hx+16, hy-8, 7, 0.1*math.pi, 0.9*math.pi); c.stroke()
    else:
        c.arc(hx+16, hy-10, 5, 0, 2*math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 1); c.arc(hx+17.5, hy-11.5, 1.6, 0, 2*math.pi); c.fill()
    # cheek
    c.set_source_rgba(1, 0.6, 0.65, 0.35); c.arc(hx+22, hy+8, 7, 0, 2*math.pi); c.fill()
    c.restore()

def giraffe_lying(c, x, y, s, shade=0.45):
    c.save(); c.translate(x, y); c.scale(s, s)
    base = rgb('#e8b04a'); night = rgb('#2b3566')
    col = tuple(a*(1-shade)+b*shade for a, b in zip(base[:3], night[:3])) + (1,)
    spot = tuple(v*0.7 for v in col[:3]) + (1,)
    c.set_source_rgba(*col)
    ellipse(c, 0, -38, 75, 36); c.fill()
    ellipse(c, 55, -6, 28, 9); c.fill(); ellipse(c, -50, -6, 26, 9); c.fill()
    # neck curving round, head resting on back
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(22)
    c.move_to(55, -50); c.curve_to(110, -120, 150, -80, 160, -25); c.stroke()
    ellipse(c, 172, -16, 26, 14); c.fill()
    # spots
    c.set_source_rgba(*spot)
    r = random.Random(int(x))
    for _ in range(9):
        ellipse(c, r.uniform(-55, 55), r.uniform(-60, -20), r.uniform(6, 10), r.uniform(5, 8)); c.fill()
    # ossicones and eye
    c.set_source_rgba(*spot); c.set_line_width(4)
    c.move_to(158, -26); c.line_to(150, -40); c.stroke(); c.move_to(166, -28); c.line_to(162, -43); c.stroke()
    c.set_source_rgba(0.1, 0.1, 0.15, 1); c.set_line_width(2.5); c.arc(178, -20, 5, 0.1*math.pi, 0.9*math.pi); c.stroke()
    c.restore()

def hippo_head(c, x, y, s, shade=0.4):
    c.save(); c.translate(x, y); c.scale(s, s)
    base = rgb('#9b7fa6'); night = rgb('#1e2a55')
    col = tuple(a*(1-shade)+b*shade for a, b in zip(base[:3], night[:3])) + (1,)
    c.set_source_rgba(*col)
    ellipse(c, 0, 0, 70, 34); c.fill()
    ellipse(c, -40, -26, 14, 10); c.fill(); ellipse(c, 40, -26, 14, 10); c.fill()
    ellipse(c, -45, -38, 7, 7); c.fill(); ellipse(c, 45, -38, 7, 7); c.fill()
    c.set_source_rgba(0.12, 0.12, 0.2, 1); c.set_line_width(3)
    for ex in (-40, 40):
        c.arc(ex, -26, 6, 0.1*math.pi, 0.9*math.pi); c.stroke()
    for nx in (-14, 14):
        ellipse(c, nx, -10, 5, 3); c.fill()
    c.restore()

def monkey(c, x, y, s, shade=0.35, baby=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    base = rgb('#8a5a3c'); night = rgb('#1e2a55')
    col = tuple(a*(1-shade)+b*shade for a, b in zip(base[:3], night[:3])) + (1,)
    face = tuple(a*(1-shade)+b*shade for a, b in zip(rgb('#e8c49a')[:3], night[:3])) + (1,)
    c.set_source_rgba(*col); ellipse(c, 0, 0, 42, 48); c.fill()
    c.arc(0, -62, 30, 0, 2*math.pi); c.fill()
    c.arc(-30, -66, 11, 0, 2*math.pi); c.fill(); c.arc(30, -66, 11, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*face); ellipse(c, 0, -56, 20, 18); c.fill()
    c.set_source_rgba(0.12, 0.1, 0.1, 1); c.set_line_width(2.5)
    for ex in (-9, 9):
        c.arc(ex, -62, 5, 0.1*math.pi, 0.9*math.pi); c.stroke()
    c.arc(0, -50, 6, 0.2*math.pi, 0.8*math.pi); c.stroke()
    # tail curl
    c.set_source_rgba(*col); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(25, 35); c.curve_to(60, 60, 70, 20, 50, 15); c.curve_to(40, 13, 40, 28, 50, 28); c.stroke()
    c.restore()

def butterfly(c, x, y, s, col='#ff8fb1'):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*rgb(col))
    ellipse(c, -10, -6, 11, 9); c.fill(); ellipse(c, 10, -6, 11, 9); c.fill()
    ellipse(c, -8, 7, 7, 6); c.fill(); ellipse(c, 8, 7, 7, 6); c.fill()
    c.set_source_rgba(0.2, 0.15, 0.2, 1); ellipse(c, 0, 0, 2.5, 10); c.fill()
    c.restore()

def bubble(c, x, y, r, a=0.7):
    c.set_source_rgba(0.85, 0.92, 1, a); c.set_line_width(2.5); c.arc(x, y, r, 0, 2*math.pi); c.stroke()
    c.set_source_rgba(1, 1, 1, a); c.arc(x-r*0.35, y-r*0.35, r*0.2, 0, 2*math.pi); c.fill()

def zzz(c, x, y, s=1.0, a=0.9):
    c.select_font_face("Comic Relief", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_source_rgba(1, 1, 0.9, a)
    for i, sz in enumerate([22, 30, 38]):
        c.set_font_size(sz*s); c.move_to(x+i*22*s, y-i*30*s); c.show_text("z")

NIGHT = ('#2b3566', 0.5)

def draw(scene, c):
    if scene == 'day':
        sky(c, '#7ec8ef', '#fde9b0', 470); sun(c, 1080, 120, 55)
        hills(c, 430, '#d9b44a', 25, 2); acacia(c, 1040, 470, 1.15)
        hills(c, 520, '#e9c25a', 20, 4, 1.3); grass_blades(c, 520, '#c99a2e', 300, 7, 25, 70)
        elephant(c, 470, 560, 1.25, 1, trunk_up=True)
        butterfly(c, 700, 330, 1.6); butterfly(c, 820, 270, 1.2, '#9fd3ff')
    elif scene == 'sunset':
        sky(c, '#5b4a9e', '#ff9e6d', 470); sun(c, 640, 440, 80, '#ffb35c')
        hills(c, 470, '#5a3a5c', 25, 2)
        grass_blades(c, 540, '#3d2747', 260, 8, 25, 70); hills(c, 600, '#3d2747', 12, 3)
        elephant(c, 380, 555, 1.45, 1, body='#8a7a96', ear='#c99aa6', shade=('#4a3550',0.45))
        elephant(c, 860, 555, 0.95, -1, body='#8a7a96', ear='#c99aa6', shade=('#4a3550',0.45))
    elif scene == 'moonrise':
        sky(c, '#1f2a5c', '#b06a9a', 520); stars(c, 60, 4, 300, 0.7); moon(c, 820, 430, 95, face=False)
        hills(c, 470, '#2f2d5e', 35, 5); hills(c, 560, '#232352', 20, 6)
        grass_blades(c, 600, '#1a1a40', 200, 9, 25, 60)
        elephant(c, 300, 560, 1.4, 1, shade=NIGHT); elephant(c, 580, 560, 0.95, 1, trunk_up=True, shade=NIGHT)
    elif scene == 'hill':
        sky(c, '#0f1a44', '#3a4a8c', 700); stars(c, 140, 5); moon(c, 980, 170, 100)
        hills(c, 560, '#26305e', 30, 7); hilltop(c, 480, 430, '#1d2754', 560)
        elephant(c, 470, 520, 1.15, 1, trunk_up=True, shade=NIGHT)
    elif scene == 'giraffes':
        sky(c, '#0f1a44', '#34457f', 700); stars(c, 110, 6); moon(c, 180, 140, 70)
        hills(c, 520, '#1f2a58', 20, 8); acacia(c, 760, 600, 1.7, '#2a2340', '#25385c')
        hills(c, 610, '#18224a', 12, 9)
        giraffe_lying(c, 520, 560, 1.35, 0.2); giraffe_lying(c, 880, 565, 0.95, 0.2)
    elif scene == 'hippos':
        sky(c, '#0f1a44', '#34457f', 440); stars(c, 100, 7, 300); moon(c, 800, 150, 70)
        hills(c, 400, '#1f2a58', 18, 10)
        g = cairo.LinearGradient(0, 430, 0, H); g.add_color_stop_rgba(0, *rgb('#2c3f7a')); g.add_color_stop_rgba(1, *rgb('#16224d'))
        c.set_source(g); c.rectangle(0, 430, W, H); c.fill()
        for i in range(10):  # moon reflection
            c.set_source_rgba(1, 0.97, 0.8, 0.35-i*0.03); ellipse(c, 800, 460+i*26, 60-i*3, 4); c.fill()
        hippo_head(c, 260, 500, 1.3, 0.15); hippo_head(c, 1060, 510, 1.1, 0.15); hippo_head(c, 560, 545, 0.8, 0.15)
        for bx, by, r in [(230, 430, 10), (248, 402, 7), (238, 380, 5), (1040, 440, 9), (1055, 414, 6), (545, 500, 7), (560, 478, 5)]:
            bubble(c, bx, by, r)
    elif scene == 'monkeys':
        sky(c, '#0f1a44', '#34457f', 700); stars(c, 120, 8); moon(c, 1080, 150, 75)
        c.set_source_rgba(*rgb('#2a2340')); c.rectangle(130, 0, 80, H); c.fill()
        c.move_to(170, 360); c.curve_to(450, 330, 700, 360, 980, 300); c.line_to(985, 330); c.curve_to(700, 395, 450, 365, 170, 400); c.close_path(); c.fill()
        c.set_source_rgba(*rgb('#2f4a6e'))
        for lx, ly, r in [(170, 60, 130), (330, 40, 110), (470, 70, 90), (90, 200, 90), (280, 170, 80), (820, 270, 55), (900, 250, 50), (960, 285, 45), (870, 300, 40)]:
            c.arc(lx, ly, r, 0, 2*math.pi); c.fill()
        monkey(c, 560, 300, 1.4); monkey(c, 555, 320, 0.6, shade=0.25)
        zzz(c, 640, 170)
    elif scene == 'grass':
        sky(c, '#0f1a44', '#34457f', 700); stars(c, 130, 9); moon(c, 1060, 140, 70)
        hills(c, 470, '#1f2a58', 22, 11)
        grass_blades(c, 430, '#2d4470', 300, 12, 90, 200, sway=0.15)
        elephant(c, 560, 560, 1.15, 1, eyes_closed=True, shade=NIGHT)
        grass_blades(c, 640, '#24385f', 160, 13, 30, 70, sway=0.2)
    elif scene == 'home':
        sky(c, '#0f1a44', '#34457f', 700); stars(c, 130, 10); moon(c, 1060, 140, 70)
        hills(c, 520, '#1f2a58', 22, 12); grass_blades(c, 600, '#1a2448', 220, 14, 25, 60)
        elephant(c, 440, 560, 1.5, 1, shade=NIGHT)
        elephant(c, 760, 560, 1.0, -1, shade=NIGHT)
    elif scene == 'sleep':
        sky(c, '#0a1236', '#2c3a75', 700); stars(c, 200, 11); moon(c, 640, 150, 85)
        hills(c, 560, '#1a234c', 18, 13); grass_blades(c, 600, '#151e42', 240, 15, 20, 50)
        elephant(c, 450, 565, 1.5, 1, eyes_closed=True, lying=True, shade=NIGHT)
        elephant(c, 790, 570, 0.95, -1, eyes_closed=True, lying=True, shade=NIGHT)
        zzz(c, 820, 430, 0.9)
    elif scene in ('title', 'end'):
        sky(c, '#0a1236', '#3a4a8c', 700); stars(c, 180, 12); moon(c, 1040, 160, 90)
        hills(c, 560, '#1a234c', 22, 14); grass_blades(c, 610, '#151e42', 220, 16, 20, 50)
        if scene == 'title':
            elephant(c, 260, 690, 1.1, 1, trunk_up=True, shade=NIGHT)
        else:
            elephant(c, 300, 690, 1.0, 1, eyes_closed=True, lying=True, shade=NIGHT)

def wrap(c, text, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if c.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur); return lines

def caption(c, text, size=31):
    c.select_font_face("Comic Relief", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    lines = wrap(c, text, 1120); lh = size*1.35
    bh = lh*len(lines) + 26; by = H - bh - 14
    c.set_source_rgba(0.04, 0.06, 0.18, 0.62)
    x0, x1, r = 50, W-50, 22
    c.new_sub_path(); c.arc(x1-r, by+r, r, -math.pi/2, 0); c.arc(x1-r, by+bh-r, r, 0, math.pi/2)
    c.arc(x0+r, by+bh-r, r, math.pi/2, math.pi); c.arc(x0+r, by+r, r, math.pi, 1.5*math.pi); c.close_path(); c.fill()
    for i, ln in enumerate(lines):
        tw = c.text_extents(ln)[4]
        c.set_source_rgba(1, 0.98, 0.9, 1); c.move_to((W-tw)/2, by + 11 + size + i*lh); c.show_text(ln)

def title_text(c, big, small):
    c.select_font_face("Comic Relief", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, y in [(big[0], 70, 250), (big[1], 70, 335), (small, 32, 410)]:
        c.set_font_size(sz); tw = c.text_extents(txt)[4]
        c.set_source_rgba(0.05, 0.05, 0.2, 0.6); c.move_to((W-tw)/2+3, y+3); c.show_text(txt)
        c.set_source_rgba(1, 0.95, 0.75, 1); c.move_to((W-tw)/2, y); c.show_text(txt)

def render(scene, text, out):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    draw(scene, c)
    if scene == 'title':
        title_text(c, TITLE, SUBTITLE)
    elif scene == 'end':
        title_text(c, END_TITLE, END_SUBTITLE)
    elif not os.environ.get('NO_CAPTION'):
        caption(c, text.replace('...', '…'))
    s.write_to_png(out)

# Set these from a story's own scene file (two lines each for the big titles)
TITLE = ("Little Tembo", "and the Sleepy Moon"); SUBTITLE = "A Bedtime Story"
END_TITLE = ("The End", "Sweet Dreams"); END_SUBTITLE = "Goodnight, little one"

def main():
    import json
    chunks = json.load(open(sys.argv[1])); os.makedirs(sys.argv[2], exist_ok=True)
    only = set(int(i) for i in sys.argv[3:]) if len(sys.argv) > 3 else None
    for i, (scene, text) in enumerate(chunks):
        if only is None or i in only:
            render(scene, text, f"{sys.argv[2]}/{i:02d}.png")

if __name__ == '__main__':
    main()
