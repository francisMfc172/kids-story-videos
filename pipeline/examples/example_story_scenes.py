# Example of a story's own scene file. Copy, rename, and redraw for each new story.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import kit_kids as k
from kit_kids import *
_orig = k.draw

k.TITLE = ("Zuri's", "Super Sunny Day"); k.SUBTITLE = "A Morning Story"
k.END_TITLE = ("Have a", "Wonderful Day!"); k.END_SUBTITLE = "See you tonight for a bedtime story"

def draw(scene, c):
    if scene in ('title', 'end', 'wake'):
        sky(c, '#ffd9a8', '#bfe6ff', 470); sun(c, 1000, 200, 70)
        hills(c, 470, '#8cc66a', 25, 2); grass_blades(c, 520, '#5fa04a', 200, 7, 20, 50)
        elephant(c, 460, 560, 1.2, 1, body='#a8b3c2', trunk_up=True)
    else:
        _orig(scene, c)   # fall back to the kit's built-in scenes

k.draw = draw
if __name__ == '__main__':
    k.main()
