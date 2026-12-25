"""Part 1, 1:30. Picks shots from the full film, trims a little off some ends, and gives everything its new time."""
import json, plan_full as F
from plan_full import C, d, W
FPS = 30; ALIGN = json.load(open('align.json'))
CUT = [('1a', 6), ('2a', 10), ('2b', 0), ('2c', 6), ('2d', 8), ('2e', 18), ('3a', 0), ('3b', 0), ('3c', 12), ('3d', 0), ('4a', 0), ('4b', 0), ('4c', 4),
       ('4i', 12), ('4j', 0), ('4k', 8), ('4l', 10), ('5a', 14), ('6a', 6), ('6c', 0), ('6d', 0), ('6e', 0), ('6f', 0), ('6g', 0)]
SHOTS = {}; LINES = {}; SRC = []; f = 0
for n, x in CUT:
    a, dur = F.SHOTS[n]; k = round(dur*FPS)-x; SHOTS[n] = (f, k/FPS); SRC += list(range(a, a+k))
    for i, (m, t, _) in F.LINES.items():
        if m == n: LINES[i] = (n, t, f/FPS+t); assert t+d(i) < k/FPS+.02 or i == '301', (n, i)
    f += k
BLACK = f; TOTAL = 2700; SRC += [None]*(TOTAL-f)      # the cliffhanger: black, one line, the card
LINES['706'] = ('end', .40, BLACK/FPS+.40); SHOTS['end'] = (BLACK, (TOTAL-BLACK)/FPS); CARD = BLACK/FPS+.40+d('706')+.12
if __name__ == '__main__':
    for n, (a, b) in SHOTS.items(): print(n, a, round(a/FPS, 2), round(b, 2))
    print('black', BLACK, BLACK/FPS, 'card', CARD, 'total', TOTAL/FPS)
