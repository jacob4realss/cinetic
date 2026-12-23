// Movement that has weight: gaits with feet locked to the ground, ballistic jumps, impacts that are absorbed.
// Everything is a pure function of time, so 30, 60 or 120 frames a second give the same movement.
import { Foot } from './rig';

export const TAU = Math.PI * 2;
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
/** rest to rest, no corner in speed or acceleration */
export const ease = (t: number, a: number, b: number) => {
  const p = clamp((t - a) / (b - a));
  return p * p * p * (p * (p * 6 - 15) + 10);
};
/** quick off the mark, soft landing: reactions and gestures */
export const snap = (t: number, a: number, b: number) => {
  const p = clamp((t - a) / (b - a));
  return ease(1 - (1 - p) ** 1.8, 0, 1);
};
/** a smooth curve through [time, value] keys: speed carries through each key and never overshoots it */
export const curve = (t: number, k: number[][]) => {
  const n = k.length;
  if (t <= k[0][0]) return k[0][1];
  if (t >= k[n - 1][0]) return k[n - 1][1];
  let i = 0;
  while (t > k[i + 1][0]) i++;
  const sl = (j: number) => (k[j + 1][1] - k[j][1]) / (k[j + 1][0] - k[j][0]);
  const m = (j: number) => {
    if (j === 0) return sl(0);
    if (j === n - 1) return sl(n - 2);
    const a = sl(j - 1), b = sl(j);
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  };
  const h = k[i + 1][0] - k[i][0];
  const u = (t - k[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * k[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (3 * u2 - 2 * u3) * k[i + 1][1] + (u3 - u2) * h * m(i + 1);
};
/** a knock that rings out: starts from rest position at t0, swings once or twice, settles */
export const ring = (t: number, t0: number, hz: number, damp: number) => (t <= t0 ? 0 : Math.exp(-damp * (t - t0)) * Math.sin(TAU * hz * (t - t0)));
export const bell = (t: number, at: number, w: number) => Math.exp(-(((t - at) / w) ** 2));
export const blink = (t: number, at: number[]) => at.reduce((v, a) => Math.min(v, 1 - bell(t, a, t < a ? 0.035 : 0.06)), 1);

// ---- gaits ---------------------------------------------------------------------------------------------------------
type Step = { s: number; a: number; b: number };
export type GaitSpec = {
  speed: number; // units a second
  step: number; // seconds from one footfall to the next
  stance: number; // seconds a foot stays down
  bias: number; // how far behind centre the feet land (negative) at full speed
  heel: number; roll: number; // sole angle at landing and at push-off
  lift: number; kick: number; // height and tuck of the swinging foot
  stop?: [number, number]; // brake from .. to rest
  phase?: number; until: number;
};
/** Plans every footfall in advance. A planted foot has one fixed place on the ground until it leaves it. */
export const gait = (g: GaitSpec) => {
  const [ta, tb] = g.stop ?? [1e6, 1e6 + 1];
  const S = (t: number) => {
    const p = clamp((t - ta) / (tb - ta));
    return g.speed * (Math.min(t, tb) - (tb - ta) * (p ** 6 - 3 * p ** 5 + 2.5 * p ** 4));
  };
  const V = (t: number) => 1 - ease(t, ta, tb);
  const end = S(tb);
  const feet: [Step[], Step[]] = [[], []];
  const falls: number[] = [];
  let last = 1e9;
  for (let i = -4; ; i++) {
    const a = i * g.step + (g.phase ?? 0);
    if (a > g.until || last <= 0) break;
    const s = S(a + g.stance / 2) + g.bias * V(a);
    const done = last < 1e9 || (g.stop !== undefined && end - s < 0.09 + 0.02 * g.speed);
    if (done) last = last < 1e9 ? last - 1 : 1;
    feet[((i % 2) + 2) % 2].push({ s: done ? lerp(s, end, 0.5) : s, a, b: done ? 1e9 : a + g.stance });
    if (a >= 0) falls.push(a);
  }
  const foot = (side: 0 | 1, t: number): Foot => {
    const f = feet[side];
    let i = f.length - 1;
    while (i > 0 && t < f[i].a) i--;
    const c = f[i], n = f[i + 1];
    const body = S(t);
    if (t <= c.b || !n) {
      const len = c.b < 1e8 ? c.b - c.a : g.stance;
      const u = (t - c.a) / len;
      const v = V(c.a + 0.01);
      const p = -g.heel * lerp(0.5, 1, v) * (1 - ease(u, -0.12, 0.24)) + (c.b < 1e8 ? g.roll * ease(u, 0.42, 1.12) : 0);
      return { z: c.s - body, y: 0, p, toe: Math.max(0, p) };
    }
    const u = (t - c.b) / (n.a - c.b);
    const p0 = g.roll * ease(1, 0.42, 1.12), h0 = -g.heel * lerp(0.5, 1, V(n.a + 0.01)) * (1 - ease(0, -0.12, 0.24));
    const size = clamp((n.s - c.s) / (g.speed * g.step * 2), 0.25, 1);
    const w = u * u * (3 - 2 * u);
    return {
      z: lerp(c.s, n.s, w) - body,
      y: size * (g.lift * Math.sin(Math.PI * u) ** 1.5 * (1 + 0.5 * (1 - u)) + g.kick * Math.sin(Math.PI * clamp(u / 0.82)) ** 2),
      p: curve(u, [[-0.2, p0 * 0.8], [0, p0], [0.18, p0 + 0.25 + g.kick * 1.5], [0.62, 0.12], [0.86, h0 * 1.15], [1, h0]]),
      toe: p0 * Math.exp(-u * 7) * (1 - u),
    };
  };
  return { S, V, end, falls, foot, cyc: (t: number) => (t - (g.phase ?? 0)) / g.step };
};

// ---- jumps ---------------------------------------------------------------------------------------------------------
export const GRAVITY = 12.5; // for a 2.1-unit body
/** crouch, drive up at constant force, fly under gravity, land and absorb. y is height off the ground, hip the leg bend */
export const jump = (at: number, v0: number, depth: number, tip = 0.055, hold = 0.3) => {
  const push = (2 * (depth + tip)) / v0;
  const off = at, air = (2 * v0) / GRAVITY, land = off + air, k = 5.6;
  return {
    off, land, push, air,
    y: (t: number) => (t < off || t > land ? 0 : v0 * (t - off) - 0.5 * GRAVITY * (t - off) ** 2),
    hip: (t: number) => {
      if (t < off - push) return -depth * ease(t, off - push - hold, off - push - 0.02);
      if (t < off) return -depth + 0.5 * (v0 / push) * (t - off + push) ** 2;
      if (t < land) return tip * (1 - ease(t, off, off + air * 0.7));
      const x = t - land;
      return -v0 * x * Math.exp(-k * x) ;
    },
    /** 1 while driving off the toes */
    toe: (t: number) => ease(t, off - push * 0.75, off + 0.02),
  };
};
