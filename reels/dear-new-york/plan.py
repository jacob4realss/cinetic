"""The clock of the whole film: shots, where each line starts, and how long everything lasts."""
import json, os
FPS = 30
_p = next((p for p in ('cues.json', '../tts/cues.json') if os.path.exists(p)), None); C = json.load(open(_p)) if _p else {}
def d(i): return C[i]['s1']-C[i]['s0'] if i in C else 2.0
def W(i, k): return C[i]['words'][k][0] if i in C else 1.0      # when word k starts
# shot: [(gap before the line, cue), ...], tail after the last line
PLAN = [
 ('1a', [(.55, '101'), (1.05, '102')], 2.35),
 ('2a', [(.45, '201')], .80),
 ('2b', [(.75, '202')], .60),
 ('2c', [(.40, '203')], .75),
 ('2d', [(.45, '204')], .85),
 ('2e', [(.40, '205'), (.60, '206')], 1.30),
 ('3a', [(.45, '301')], None),      # the coat; cuts to his hand on "Most people"
 ('3b', [], None),
 ('3c', [(1.50, '302')], 1.90),
 ('3d', [(1.55, '303')], 1.55),
 ('4a', [(3.05, '401')], .45),      # black, silence, THUD
 ('4b', [(.40, '402')], .75),
 ('4c', [(.65, '403')], .65),
 ('4d', [(.95, '404')], .45),       # bakery
 ('4e', [(.40, '405')], .45),
 ('4f', [(.45, '406')], .40),
 ('4g', [(.75, '407')], .55),
 ('4h', [(.35, '408')], .60),
 ('4i', [(.75, '409')], 1.60),      # bar: the piano stops
 ('4j', [(.45, '410')], .55),
 ('4k', [(.50, '411')], 1.75),      # a shadow with ears
 ('4l', [], 3.20),                  # carried off, the phone falls
]
SHOTS = {}; LINES = {}; f = 0
for n, L, tail in PLAN:
    t = 0
    for g, i in L: t += g; LINES[i] = (n, t, f/FPS+t); t += d(i)
    if n == '3a': t = LINES['301'][1]+W('301', 11)-.10; tail = 0
    if n == '3b': t = d('301')-W('301', 11)+.10; tail = .40
    k = round((t+tail)*FPS); SHOTS[n] = (f, k/FPS); f += k
TOTAL = f
def at(n, i): assert LINES[i][0] == n; return LINES[i][1]
if __name__ == '__main__':
    for n, (a, b) in SHOTS.items(): print(n, a, round(a/FPS, 2), round(b, 2))
    print('total', TOTAL, TOTAL/FPS)
