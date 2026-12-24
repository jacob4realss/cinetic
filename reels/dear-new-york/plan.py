"""The clock of the whole film: shots, where each line starts, and how long everything lasts."""
import json, os
FPS = 30
_p = next((p for p in ('cues.json', '../tts/cues.json') if os.path.exists(p)), None); C = json.load(open(_p)) if _p else {}
def d(i): return C[i]['s1']-C[i]['s0'] if i in C else 2.0
# shot: [(gap before the line, cue), ...], tail after the last line
PLAN = [
 ('1a', [(.55, '101'), (1.05, '102')], 2.35),
 ('2a', [(.45, '201')], .80),
 ('2b', [(.75, '202')], .60),
 ('2c', [(.40, '203')], .75),
 ('2d', [(.45, '204')], .85),
 ('2e', [(.40, '205'), (.60, '206')], 1.30),
]
SHOTS = {}; LINES = {}; f = 0
for n, L, tail in PLAN:
    t = 0
    for g, i in L: t += g; LINES[i] = (n, t, f/FPS+t); t += d(i)
    k = round((t+tail)*FPS); SHOTS[n] = (f, k/FPS); f += k
TOTAL = f
def at(n, i): assert LINES[i][0] == n; return LINES[i][1]
if __name__ == '__main__':
    for n, (a, b) in SHOTS.items(): print(n, a, round(a/FPS, 2), round(b, 2))
    print('total', TOTAL, TOTAL/FPS)
