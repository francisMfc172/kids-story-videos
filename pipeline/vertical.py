# Turn landscape scene frames (drawn with NO_CAPTION=1) into 1080x1920 Shorts frames.
# usage: vertical.py chunks.json landscape_dir out_dir "Story Title"
import sys, os, json, cv2, numpy as np, cairocffi as cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_kids import wrap
VW, VH = 1080, 1920
NEWS = os.environ.get('VSTYLE') == 'news'
FONT = 'DejaVu Sans' if NEWS else 'Comic Relief'
ZOOM = 1.0 if NEWS else 1.25
chunks = json.load(open(sys.argv[1])); src, dst, title = sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(dst, exist_ok=True)
for i, (scene, text) in enumerate(chunks):
    im = cv2.imread(f"{src}/{i:02d}.png")
    # blurred cover background
    sc = VH / im.shape[0]; big = cv2.resize(im, (int(im.shape[1]*sc), VH))
    x0 = (big.shape[1]-VW)//2; bg = big[:, x0:x0+VW]
    small = cv2.resize(bg, (VW//8, VH//8)); small = cv2.GaussianBlur(small, (0, 0), 6)
    bg = cv2.resize(small, (VW, VH)); bg = cv2.addWeighted(bg, 0.55, np.zeros_like(bg), 0.45, 0)
    zw = int(VW*ZOOM); fg = cv2.resize(im, (zw, int(im.shape[0]*zw/im.shape[1]))); cx = (zw-VW)//2; fg = fg[:, cx:cx+VW]
    top = (520 if NEWS else 400) if scene not in ('title', 'end') else (VH-fg.shape[0])//2
    bg[top:top+fg.shape[0]] = fg
    rgba = cv2.cvtColor(bg, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bytearray(rgba.tobytes())), cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    if scene not in ('title', 'end'):
        c.set_font_size(44 if NEWS else 48)
        for k, ln in enumerate(wrap(c, title, 960)[:2]):
            tw = c.text_extents(ln)[4]
            c.set_source_rgba(0, 0, 0, 0.5); c.move_to((VW-tw)/2+3, 220+k*62+3); c.show_text(ln)
            c.set_source_rgba(1, 0.93, 0.7, 1); c.move_to((VW-tw)/2, 220+k*62); c.show_text(ln)
        size = 50 if NEWS else 54; c.set_font_size(size)
        lines = wrap(c, text.replace('...', '…'), 940); lh = size*1.3
        y0 = top + fg.shape[0] + 90
        for k, ln in enumerate(lines):
            tw = c.text_extents(ln)[4]
            c.set_source_rgba(0, 0, 0, 0.6); c.move_to((VW-tw)/2+3, y0+k*lh+3); c.show_text(ln)
            c.set_source_rgba(1, 1, 1, 1); c.move_to((VW-tw)/2, y0+k*lh); c.show_text(ln)
    surf.write_to_png(f"{dst}/{i:02d}.png")
