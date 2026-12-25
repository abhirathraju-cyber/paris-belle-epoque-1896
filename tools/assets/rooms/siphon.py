"""A soda siphon of the 1890s: thick blue-green glass, pewter head with a lever and a curved spout.   run.sh siphon.py -> public/models/room_siphon.glb
Shape from general knowledge of French siphons; no maker's name. Origin on the counter, spout to the front."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../street')); from lib import *
PW = '#b9b4a6'
def siphon(n):
    out = [(0, 0), (.040, 0), (.046, .004), (.0475, .02), (.0475, .165), (.0455, .19), (.036, .215), (.022, .234), (.0165, .246), (.0165, .262)]; inn = [(.0125, .262), (.0125, .246), (.018, .232), (.0315, .212), (.0405, .188), (.0425, .165), (.0425, .022), (.036, .012), (0, .012)]
    P = [lathe(out + inn, 48, 'glass', '#bfe0dc', deg=30), lathe([(0, .013), (.0418, .013), (.0418, .150), (0, .150)], 40, 'glass', '#d6ece8', deg=30)]
    P += [lathe([(.019, .238), (.0215, .24), (.0215, .262), (.019, .266), (.019, .278), (.0155, .284), (.0155, .306), (.013, .313), (0, .315)], 32, 'nickel', PW, deg=35)] + [lathe([(.0215, z), (.0225, z + .0015), (.0215, z + .003)], 32, 'nickel', PW) for z in (.244, .252)]
    P += [tube(spline([(0, .012, .294), (0, .034, .297), (0, .054, .288), (0, .062, .268), (0, .063, .252)], 6), .0062, 14, 'nickel', PW), lathe([(.0062, 0), (.0078, .002), (.0078, .008), (.0062, .01)], 16, 'nickel', PW, at=(0, .063, .248))]
    P += [tube(spline([(0, .008, .312), (0, -.014, .318), (0, -.04, .304), (0, -.056, .276)], 6), [.0052, .005, .0048, .0056][0], 12, 'nickel', PW), sphere(.0068, (0, -.057, .273), 12, 'nickel', PW), tube([(0, 0, .02), (0, 0, .236)], .0028, 8, 'glass', '#eef6f4')]
    return finish(n, P, ao=.05, grime=.12, low=0)
if __name__ == '__main__':
    reset(); export('artifacts/rooms/room_siphon.glb', [siphon('siphon')]); pack('artifacts/rooms/room_siphon.glb', 'public/models/room_siphon.glb')
