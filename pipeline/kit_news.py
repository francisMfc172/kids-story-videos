import cairocffi as cairo, math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_kids import W, H, rgb, ellipse, wrap

FONT = "DejaVu Sans"
DATE = os.environ.get("NEWS_DATE", "")

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()

def bg(c, top='#0b1430', bottom='#1b2f63'):
    g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgba(0, *rgb(top)); g.add_color_stop_rgba(1, *rgb(bottom))
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    c.set_source_rgba(1, 1, 1, 0.04); c.set_line_width(1)
    for x in range(0, W, 40): c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H, 40): c.move_to(0, y); c.line_to(W, y)
    c.stroke()

def text(c, s, x, y, size, col=(1, 1, 1, 1), bold=True, center=False):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    if center: x -= c.text_extents(s)[4]/2
    c.set_source_rgba(*col); c.move_to(x, y); c.show_text(s)

def header(c, num, label):
    rrect(c, 50, 36, 120, 52, 10); c.set_source_rgba(*rgb('#e63946')); c.fill()
    text(c, f"No. {num}", 110, 72, 28, center=True)
    text(c, label.upper(), 190, 74, 30, (1, 1, 1, 0.95))
    text(c, "TOP 3 VIRAL", W-60-185, 70, 22, (1, 0.85, 0.3, 1))

def caption(c, s, size=29):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    lines = wrap(c, s, 1120); lh = size*1.4; bh = lh*len(lines)+26; by = H-bh-14
    rrect(c, 50, by, W-100, bh, 14); c.set_source_rgba(0.02, 0.04, 0.12, 0.82); c.fill()
    c.set_source_rgba(*rgb('#e63946')); c.rectangle(50, by+12, 6, bh-24); c.fill()
    for i, ln in enumerate(lines):
        tw = c.text_extents(ln)[4]; c.set_source_rgba(1, 1, 1, 1); c.move_to((W-tw)/2, by+11+size+i*lh); c.show_text(ln)

def phone(c, x, y, s, broken=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -200, 220, 400, 30); c.set_source_rgba(*rgb('#11141c')); c.fill()
    rrect(c, -98, -186, 196, 372, 20); c.set_source_rgba(*rgb('#1f2940')); c.fill()
    cols = ['#e1306c', '#1877f2', '#25d366', '#0084ff', '#f4a261', '#8d99ae', '#2a9d8f', '#e9c46a', '#9b5de5']
    for i, col in enumerate(cols):
        ix, iy = -70+(i % 3)*70, -150+(i//3)*72
        rrect(c, ix-24, iy-24, 48, 48, 12); c.set_source_rgba(*rgb(col, 0.35 if broken and i < 4 else 0.9)); c.fill()
    if broken:
        c.set_source_rgba(*rgb('#ffcc00'))
        c.move_to(0, 40); c.line_to(55, 135); c.line_to(-55, 135); c.close_path(); c.fill()
        text(c, "!", 0, 125, 64, (0.1, 0.1, 0.1, 1), center=True)
    c.restore()

def bubble(c, x, y, w, h, col, txt):
    rrect(c, x, y, w, h, 18); c.set_source_rgba(*rgb(col)); c.fill()
    text(c, txt, x+w/2, y+h/2+10, 26, center=True)

def chart(c, x, y, w, h):
    c.set_source_rgba(1, 1, 1, 0.15); c.set_line_width(2)
    for i in range(5): c.move_to(x, y+h*i/4); c.line_to(x+w, y+h*i/4)
    c.stroke()
    pts = [(0, 0.97), (0.35, 0.95), (0.5, 0.93), (0.56, 0.6), (0.6, 0.12), (0.66, 0.2), (0.75, 0.45), (0.85, 0.75), (1, 0.93)]
    c.move_to(x, y+h)
    for px, py in pts: c.line_to(x+px*w, y+py*h)
    c.line_to(x+w, y+h); c.close_path()
    g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgba(0, *rgb('#e63946', 0.6)); g.add_color_stop_rgba(1, *rgb('#e63946', 0.05))
    c.set_source(g); c.fill()
    c.set_source_rgba(*rgb('#ff6b6b')); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x, y+pts[0][1]*h)
    for px, py in pts[1:]: c.line_to(x+px*w, y+py*h)
    c.stroke()
    text(c, "32,900+ reports", x+0.6*w+18, y+0.12*h-12, 30, (1, 0.9, 0.9, 1))
    text(c, "Instagram problem reports, US", x, y+h+40, 22, (1, 1, 1, 0.7), bold=False)

def globe_pin(c, x, y, r, label, lon_off=0.0):
    g = cairo.RadialGradient(x-r*0.3, y-r*0.3, r*0.1, x, y, r); g.add_color_stop_rgba(0, *rgb('#3f7fd9')); g.add_color_stop_rgba(1, *rgb('#173a7a'))
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(2)
    for k in range(-2, 3):
        c.save(); c.translate(x, y); c.scale(max(0.05, abs(math.cos(k*0.6+lon_off))), 1); c.arc(0, 0, r, 0, 2*math.pi); c.restore(); c.stroke()
    for k in range(-2, 3):
        yy = y+k*r*0.38; hw = math.sqrt(max(0, r*r-(yy-y)**2)); c.move_to(x-hw, yy); c.line_to(x+hw, yy); c.stroke()
    c.set_source_rgba(*rgb('#4caf50', 0.85))
    for dx, dy, rx, ry in [(-0.2, -0.1, 0.35, 0.25), (0.25, 0.2, 0.22, 0.3), (-0.3, 0.45, 0.18, 0.15)]:
        ellipse(c, x+dx*r, y+dy*r, rx*r, ry*r); c.fill()
    px, py = x+r*0.15, y+r*0.05
    c.set_source_rgba(*rgb('#e63946')); c.arc(px, py-38, 22, math.pi, 0); c.line_to(px, py); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 1); c.arc(px, py-40, 8, 0, 2*math.pi); c.fill()
    rrect(c, px+30, py-80, 300, 56, 12); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    text(c, label, px+180, py-42, 28, (0.08, 0.1, 0.2, 1), center=True)

def tiger(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    org, dk = rgb('#f08a24'), rgb('#2b1b10')
    c.set_source_rgba(*org); c.arc(-80, -95, 38, 0, 2*math.pi); c.fill(); c.arc(80, -95, 38, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*rgb('#fde7cf')); c.arc(-80, -95, 20, 0, 2*math.pi); c.fill(); c.arc(80, -95, 20, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*org); ellipse(c, 0, 0, 130, 120); c.fill()
    c.set_source_rgba(*rgb('#fff4e6')); ellipse(c, -40, 50, 55, 42); c.fill(); ellipse(c, 40, 50, 55, 42); c.fill(); ellipse(c, 0, 75, 50, 40); c.fill()
    c.set_source_rgba(*dk)
    for sx in (-1, 1):
        for i, (a, b) in enumerate([(100, -40), (115, 0), (105, 40)]):
            c.move_to(sx*128, b-12); c.line_to(sx*(128-a*0.45), b); c.line_to(sx*128, b+10); c.close_path(); c.fill()
    for dx in (-25, 0, 25):
        c.move_to(dx-10, -118); c.line_to(dx, -75); c.line_to(dx+10, -118); c.close_path(); c.fill()
    for ex in (-48, 48):
        c.set_source_rgba(*rgb('#c8e26a')); ellipse(c, ex, -10, 22, 16); c.fill()
        c.set_source_rgba(*dk); ellipse(c, ex, -10, 6, 14); c.fill()
    c.set_source_rgba(*rgb('#d9536f')); c.move_to(-20, 30); c.line_to(20, 30); c.line_to(0, 52); c.close_path(); c.fill()
    c.set_source_rgba(*dk); c.set_line_width(4); c.move_to(0, 52); c.line_to(0, 70); c.stroke()
    c.arc(-18, 70, 18, 0, math.pi); c.stroke(); c.arc(18, 70, 18, 0, math.pi); c.stroke()
    c.restore()

def leaves(c, seed=1, n=40):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.choice([r.uniform(0, 300), r.uniform(980, W)]), r.uniform(80, H)
        c.save(); c.translate(x, y); c.rotate(r.uniform(-1, 1)); c.set_source_rgba(*rgb(r.choice(['#1f6f43', '#2d8a52', '#145a35']), 0.9))
        ellipse(c, 0, 0, r.uniform(40, 80), r.uniform(14, 24)); c.fill(); c.restore()

def drone(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgba(*rgb('#d0d6e2'))
    rrect(c, -40, -15, 80, 30, 10); c.fill(); c.set_line_width(6); c.set_source_rgba(*rgb('#9aa4b8'))
    for sx in (-1, 1):
        c.move_to(sx*40, 0); c.line_to(sx*80, -20); c.stroke(); ellipse(c, sx*80, -26, 40, 6); c.fill()
    c.set_source_rgba(*rgb('#e63946')); c.arc(0, 18, 9, 0, 2*math.pi); c.fill()
    c.restore()

def museum(c, disco=True):
    # glass vault
    cx, base, rr = W/2, 560, 560
    c.set_source_rgba(*rgb('#2a2f55')); c.rectangle(0, base, W, H-base); c.fill()
    c.set_source_rgba(*rgb('#c9b27c', 0.5)); c.set_line_width(4)
    for k in range(12):
        a = math.pi + k*math.pi/11
        c.move_to(cx, base); c.line_to(cx+rr*math.cos(a), base+rr*math.sin(a)*0.85)
    c.stroke()
    for f in (0.45, 0.7, 1.0):
        c.save(); c.translate(cx, base); c.scale(rr*f, rr*f*0.85); c.arc(0, 0, 1, math.pi, 2*math.pi); c.restore(); c.stroke()
    # clock
    c.set_source_rgba(*rgb('#f2e3b3', 0.9)); c.arc(cx, 150, 52, 0, 2*math.pi); c.fill()
    c.set_source_rgba(*rgb('#3a2f1f')); c.set_line_width(5); c.move_to(cx, 150); c.line_to(cx, 112); c.move_to(cx, 150); c.line_to(cx+28, 160); c.stroke()
    if disco:
        r = random.Random(4)
        for i in range(14):  # lasers
            col = r.choice(['#ff3cac', '#00e5ff', '#7cff6b', '#ffd23f'])
            c.set_source_rgba(*rgb(col, 0.55)); c.set_line_width(3)
            c.move_to(cx, 300); c.line_to(r.uniform(-100, W+100), H); c.stroke()
        dbx, dby = cx, 300
        c.set_source_rgba(0.75, 0.78, 0.85, 1); c.arc(dbx, dby, 60, 0, 2*math.pi); c.fill()
        c.save(); c.arc(dbx, dby, 60, 0, 2*math.pi); c.clip()
        for i in range(-6, 7):
            for j in range(-6, 7):
                c.set_source_rgba(*(r.choice([(0.95, 0.95, 1, 1), (0.55, 0.6, 0.75, 1), (1, 0.6, 0.9, 1), (0.6, 0.95, 1, 1)])))
                c.rectangle(dbx+i*10, dby+j*10, 9, 9); c.fill()
        c.restore()
        c.set_source_rgba(0.8, 0.8, 0.9, 1); c.set_line_width(2); c.move_to(dbx, 0); c.line_to(dbx, 240); c.stroke()
        # dancers
        for i in range(16):
            x = 80+i*75+r.uniform(-15, 15); y = 610+r.uniform(-15, 25); sc = r.uniform(0.8, 1.1)
            c.set_source_rgba(0.05, 0.05, 0.12, 0.95)
            c.arc(x, y-70*sc, 14*sc, 0, 2*math.pi); c.fill()
            rrect(c, x-14*sc, y-55*sc, 28*sc, 60*sc, 10*sc); c.fill()
            c.set_line_width(8*sc); c.set_line_cap(cairo.LINE_CAP_ROUND)
            up = r.random() < 0.5
            c.move_to(x-12*sc, y-45*sc); c.line_to(x-30*sc, y-(85 if up else 20)*sc)
            c.move_to(x+12*sc, y-45*sc); c.line_to(x+30*sc, y-(20 if up else 85)*sc); c.stroke()

def glass(c, x, y, s, col1, col2, swirl=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-70, -120); c.line_to(70, -120); c.line_to(0, -20); c.close_path()
    g = cairo.LinearGradient(0, -120, 0, -20); g.add_color_stop_rgba(0, *rgb(col1)); g.add_color_stop_rgba(1, *rgb(col2))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(4); c.stroke()
    if swirl:
        c.set_source_rgba(*rgb('#ffe066', 0.9)); c.set_line_width(4)
        for k in range(3):
            c.arc(-25+k*25, -95+k*12, 10, 0, 1.6*math.pi); c.stroke()
    else:
        c.set_source_rgba(*rgb('#2b8a3e')); c.arc(30, -112, 12, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5); c.move_to(0, -20); c.line_to(0, 60); c.stroke()
    ellipse(c, 0, 62, 40, 8); c.fill()
    c.restore()

def draw(scene, c):
    if scene == 'title':
        bg(c);
        rrect(c, 340, 180, 600, 70, 12); c.set_source_rgba(*rgb('#e63946')); c.fill()
        text(c, "TODAY'S TOP 3", W/2, 230, 44, center=True)
        text(c, "VIRAL STORIES", W/2, 340, 88, (1, 0.85, 0.3, 1), center=True)
        text(c, DATE, W/2, 410, 32, (1, 1, 1, 0.85), bold=False, center=True)
        for i, (ic, col) in enumerate([("1", '#4cc9f0'), ("2", '#f08a24'), ("3", '#ff3cac')]):
            c.set_source_rgba(*rgb(col)); c.arc(W/2-120+i*120, 480, 30, 0, 2*math.pi); c.fill()
            text(c, ic, W/2-120+i*120, 492, 32, center=True)
    elif scene == 'meta1':
        bg(c); header(c, 1, "Meta apps go down worldwide")
        phone(c, 420, 340, 1.05)
        bubble(c, 640, 200, 420, 70, '#e1306c', "Instagram: can't load feed")
        bubble(c, 700, 300, 420, 70, '#25d366', "WhatsApp: not sending")
        bubble(c, 640, 400, 420, 70, '#1877f2', "Facebook: down")
    elif scene == 'meta2':
        bg(c); header(c, 1, "Meta apps go down worldwide")
        chart(c, 140, 140, 1000, 290)
    elif scene == 'tiger1':
        bg(c, '#0d2a1d', '#1d4d33'); leaves(c, 2); header(c, 2, "Escaped tiger finally caught")
        globe_pin(c, 380, 370, 180, "Chennai, India", 0.3)
        tiger(c, 1000, 390, 0.9)
    elif scene == 'tiger2':
        bg(c, '#0d2a1d', '#1d4d33'); leaves(c, 5, 60); header(c, 2, "Escaped tiger finally caught")
        tiger(c, 640, 400, 1.05)
        drone(c, 330, 280, 1.0); drone(c, 960, 300, 0.85)
        text(c, "8 DAYS ON THE RUN", W/2, 160, 40, (1, 0.85, 0.3, 1), center=True)
    elif scene == 'orsay1':
        bg(c, '#1a0b2e', '#3a1b5c'); museum(c); header(c, 3, "Museum turns into a disco")
    elif scene == 'orsay2':
        bg(c, '#1a0b2e', '#3a1b5c'); header(c, 3, "Museum turns into a disco")
        glass(c, 480, 380, 1.5, '#1e3a8a', '#4f7de0', swirl=True)
        glass(c, 800, 380, 1.5, '#ff6b6b', '#c1121f')
        text(c, "1,500 guests  ·  €40 tickets  ·  sold out in minutes", W/2, 160, 30, (1, 0.85, 0.3, 1), center=True)
    elif scene == 'end':
        bg(c)
        text(c, "THANKS FOR WATCHING", W/2, 300, 64, (1, 0.85, 0.3, 1), center=True)
        rrect(c, W/2-180, 360, 360, 80, 16); c.set_source_rgba(*rgb('#e63946')); c.fill()
        text(c, "SUBSCRIBE", W/2, 415, 40, center=True)
        text(c, "New viral news every morning and evening", W/2, 500, 28, (1, 1, 1, 0.8), bold=False, center=True)

def render(scene, s_text, out):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST)
    draw(scene, c)
    if scene not in ('title', 'end') and not os.environ.get('NO_CAPTION'): caption(c, s_text)
    s.write_to_png(out)

def main():
    chunks = json.load(open(sys.argv[1])); os.makedirs(sys.argv[2], exist_ok=True)
    only = set(int(i) for i in sys.argv[3:]) if len(sys.argv) > 3 else None
    for i, (scene, t) in enumerate(chunks):
        if only is None or i in only: render(scene, t, f"{sys.argv[2]}/{i:02d}.png")

if __name__ == '__main__':
    main()
