"""French (carom) billiard table without pockets, three balls, cues and their rack.   run.sh billiard.py -> public/models/room_billiard.glb
Size of a common café table, playing field about 2.3 by 1.15 m; inferred (docs/SOURCES.md, Rooms)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../street')); from lib import *; import lib
WD, WL, CL = '#5a2f16', '#7a4524', '#2c5a34'
fin = lambda n, P, **k: finish(n, P, **{**dict(ao=.3, grime=.2, wear=.05), **k})
def table(n):
    L, W, H = 2.6, 1.45, .84; P = [box(L - .22, W - .22, .012, (0, 0, H - .045), 'cloth_wool', CL, 0), box(L - .1, W - .1, .16, (0, 0, H - .21), 'varnish', WD, .012)]
    prof = [(-.115, H - .034), (-.112, H - .002), (-.1, H + .004), (-.06, H + .004)]; path = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]; P.append(moulding(prof, path, 'cloth_wool', CL)); P.append(moulding([(-.062, H - .03), (-.06, H + .006), (-.02, H + .008), (0, H - .004), (.006, H - .03), (-.004, H - .06), (-.03, H - .075), (-.05, H - .2), (-.09, H - .215)], path, 'varnish', WL))
    P += [sphere(.006, (x, s * (W / 2 - .035), H + .006), 8, 'cream', scale=(1, 1, .3)) for x in np.linspace(-.9, .9, 7) for s in (-1, 1)]
    for x in (-L / 2 + .24, L / 2 - .24):
        for y in (-W / 2 + .22, W / 2 - .22): P += [lathe([(.05, 0), (.075, .01), (.075, .05), (.05, .07), (.06, .1), (.09, .16), (.1, .24), (.075, .36), (.052, .44), (.06, .48), (.085, .5), (.085, .54), (.07, .56), (.09, .64)], 24, 'varnish', WD, smooth=3, at=(x, y, 0)), box(.2, .2, .06, (x, y, H - .24), 'varnish', WD, .008)]
    P += [box(L - .5, .07, .09, (0, y, .52), 'varnish', WD, .008) for y in (-W / 2 + .22, W / 2 - .22)]; return fin(n, P)
def ball(n): return fin(n, [sphere(.0305, (0, 0, .0305), 28, 'china', {'ball_w': '#f4ecd8', 'ball_y': '#e9d9ae', 'ball_r': '#a01c14'}[n])], ao=.02, low=0)
def cue(n): return fin(n, [tube([(0, 0, 0), (0, 0, .35), (0, 0, .9), (0, 0, 1.4)], [.0145, .0125, .0095, .0062], 12, 'varnish', '#c08a50'), tube([(0, 0, 0), (0, 0, .33)], .0149, 12, 'varnish', '#2a160c'), tube([(0, 0, 1.4), (0, 0, 1.412)], .006, 10, 'leather', '#5a3a20')], ao=.02, low=0)
def rack(n):
    P = [box(.7, .02, .12, (0, .01, 1.3), 'varnish', WD, .006), box(.7, .09, .03, (0, .045, 1.34), 'varnish', WD, .006), box(.74, .12, .05, (0, .06, .12), 'varnish', WD, .006)]; c = cue('c')
    P += [dup(c, (x, .07, .17), (.0, 0, x * 3)) for x in (-.27, -.16, .05, .16, .27)]; bpy.data.objects.remove(c); return fin(n, P)
if __name__ == '__main__':
    reset(); out = [table('billiard'), ball('ball_w'), ball('ball_y'), ball('ball_r'), cue('cue'), rack('cue_rack')]; export('artifacts/rooms/room_billiard.glb', out); pack('artifacts/rooms/room_billiard.glb', 'public/models/room_billiard.glb')
