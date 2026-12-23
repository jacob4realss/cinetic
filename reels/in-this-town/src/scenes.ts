// "Everyone has a jetpack", in six shots. Every shot is a pure function of time, so any frame can be drawn alone.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { addJetpack, addRocketChair, buildCharacter, Character, face, pose, Pose } from './rig';
import { bell, blink, clamp, curve, ease, gait, jump, lerp, ring, snap, TAU } from './motion';
import { buildStreet, buildYard } from './set';

type V3 = [number, number, number];
type Path = [number, ...V3][];
const at = (p: Path, t: number): V3 => [1, 2, 3].map((i) => curve(t, p.map((k) => [k[0], k[i]]))) as V3;

/** a jetpack flier: nose into the speed, bank into the turn, legs trailing behind both */
const fly = (p: Path, t: number, ph: number, yaw?: number): Pose => {
  const d = 0.12;
  const vel = (q: number) => { const a = at(p, q - d), b = at(p, q + d); return [(b[0] - a[0]) / (2 * d), (b[1] - a[1]) / (2 * d), (b[2] - a[2]) / (2 * d)]; };
  const [x, y, z] = at(p, t);
  const [vx, vy, vz] = vel(t);
  const [wx, , wz] = vel(t - 0.16); // the limbs answer late
  const go = clamp(Math.hypot(vx, vz) / 4), late = clamp(Math.hypot(wx, wz) / 4);
  const w = t * 3.1 + ph;
  const sway = Math.sin(w - 0.9), sway2 = Math.sin(w - 1.7);
  return pose({
    x: x + 0.03 * Math.sin(w * 0.63), y: y + 0.05 * Math.sin(w), z, yaw: yaw ?? Math.atan2(vx, vz), pitch: 0.06 + go * 0.5 - 0.03 * vy, roll: 0.05 * Math.sin(w * 0.7),
    lean: 0.06 + go * 0.12 + 0.02 * sway, twist: 0.05 * sway2, hp: -go * 0.3 - 0.04 * sway, hr: 0.05 * sway,
    al: { abd: 0.5 + 0.1 * sway + 0.12 * (1 - late), sw: -0.45 * late, el: 0.45 + 0.1 * sway2 }, ar: { abd: 0.55 - 0.1 * sway, sw: -0.35 * late, el: 0.5 - 0.1 * sway2 },
    fl: { z: -0.1 - 0.16 * late + 0.05 * sway2, y: 0.1 + 0.03 * sway, p: 0.55 + 0.1 * sway2, x: 0.05 }, fr: { z: 0.02 - 0.18 * late - 0.05 * sway, y: 0.2 - 0.03 * sway2, p: 0.5 - 0.1 * sway, x: 0.05 },
    face: face({ smile: 0.8, brow: 0.3, lid: blink(((t + ph) % 2.6), [1.3]) }),
  });
};
const seated = (x: number, y: number, z: number, yaw: number, t: number): Pose => {
  const s = Math.sin(t * 2.7), q = Math.sin(t * 2.7 - 0.9);
  return pose({
    x, y: y + 0.06 * s, z, yaw, roll: 0.05 * Math.sin(t * 2.7 - 0.8), hr: -0.06 * Math.sin(t * 2.7 - 1.2), br: Math.sin(t * 2.2),
    al: { abd: 0.3, sw: 0.3 + 0.03 * q, el: 1.15 + 0.05 * q }, ar: { abd: 0.3, sw: 0.3 - 0.03 * q, el: 1.15 - 0.05 * q },
    fl: { z: 0.42, y: 0.29 + 0.03 * q, p: 0.12 + 0.12 * q, x: 0 }, fr: { z: 0.42, y: 0.29 - 0.03 * s, p: 0.12 - 0.12 * s, x: 0 }, face: face({ smile: 0.9, lid: blink(t % 3.1, [2.2]) }),
  });
};
const along = (s: number, x: number, z: number, yaw: number) => ({ x: x + s * Math.sin(yaw), z: z + s * Math.cos(yaw), yaw });

// ---- the walk: strolling along until the town flies over his head ----------------------------------------------------
export const WALK = gait({ speed: 1.28, step: 0.48, stance: 0.59, bias: -0.015, heel: 0.3, roll: 0.78, lift: 0.055, kick: 0.03, stop: [1.3, 2.05], phase: -0.1, until: 4 });
const walk = (u: number): Pose => {
  const c = WALK.cyc(u), v = WALK.V(u), late = WALK.V(u - 0.12);
  const sw = (lag: number) => Math.cos(Math.PI * (c - 0.12 - lag)); // +1: the rig's left foot is forward
  const up = Math.cos(TAU * (c - 0.62)); // highest as one leg passes the other
  const side = Math.sin(Math.PI * (c - 0.1));
  const stop = ring(u, 1.86, 1.25, 4.2);
  // the look: eyes, then head, then chest; Kevin crosses from behind him to screen right
  const sky = (d: number) => curve(u - d, [[1.25, 0], [1.5, 1], [2.45, 1], [2.72, 0]]);
  const track = (d: number) => curve(u - d, [[1.2, -0.75], [1.65, -0.55], [2.05, 0.35], [2.45, 0.6], [2.75, -0.5], [3.8, -0.5]]) * ease(u - d, 1.2, 1.5);
  const sag = ease(u, 2.95, 3.35), sigh = bell(u, 2.98, 0.16);
  const gust = ring(u, 1.78, 0.9, 2.6);
  const br = Math.sin(u * 2.4 + 0.6) * (1 - v) + 2.2 * sigh;
  const arm = (s: number, d: number) => ({ abd: 0.13 + 0.02 * v + 0.13 * Math.max(0, gust) - 0.03 * sag, sw: -s * 0.52 * late * sw(d) + 0.05 * v + 0.1 * stop + 0.05 * sag, el: 0.24 + 0.2 * late * (1 - s * sw(d + 0.1)) * 0.8 + 0.12 * stop });
  return pose({
    ...along(WALK.S(u) - WALK.end, 0, 0.9, 0.75),
    hip: v * (-0.064 + 0.02 * up) - 0.014 * (1 - v) - 0.035 * Math.max(0, stop) - 0.012 * sag,
    sx: 0.028 * side * v + 0.022 * ease(u, 2.1, 2.7), hyaw: -0.11 * sw(0) * v, twist: 0.13 * sw(0.06) * late + 0.24 * track(0.14),
    side: -0.035 * side * v + 0.05 * gust - 0.03 * ease(u, 2.1, 2.7), lean: 0.055 * v + 0.13 * stop + 0.09 * sag - 0.05 * sigh, br,
    hy: track(0.07) * 0.95, hp: -0.42 * sky(0.06) + 0.02 * Math.cos(TAU * (c - 0.45)) * v - 0.06 * stop + 0.14 * sag, hr: 0.03 * side * v - 0.09 * sag + 0.05 * gust,
    al: arm(1, 0.1), ar: arm(-1, 0.13),
    fl: WALK.foot(0, u), fr: WALK.foot(1, u),
    face: face({
      lx: track(-0.02) * 1.1, ly: -0.75 * sky(-0.03), lid: (1 + 0.16 * sky(0) - 0.24 * sag) * blink(u, [0.7, 2.62, 3.5]),
      brow: 0.15 + 0.7 * sky(0) - 0.1 * sag, tilt: -0.95 * ease(u, 2.6, 3.1), smile: lerp(lerp(0.75, 0.1, sky(0)), -0.8, ease(u, 2.6, 3.1)), open: 0.42 * sky(0.05),
    }),
  });
};

// ---- two arms --------------------------------------------------------------------------------------------------------
const arms = (u: number): Pose => {
  const down = snap(u, 1.0, 1.26);
  const look = (d: number) => curve(u - d, [[0.08, 0], [0.32, 0.46], [0.52, 0.46], [0.8, -0.46], [0.96, -0.46], [1.2, 0]]);
  const arm = (a0: number, turn: number) => {
    const a = snap(u, a0, a0 + 0.36), e = snap(u, a0 + 0.05, a0 + 0.46);
    return { abd: lerp(0.13, lerp(0.95, 0.42, down), a), sw: lerp(0, lerp(0.6, 0.12, down), a) + 0.05 * ring(u, 1.2, 3, 8), el: lerp(0.22, lerp(0.95, 2.15, down), e) + 0.09 * Math.sin(u * 11 + turn) * e * (1 - down), elz: lerp(0, 0.35 * (1 - down), e) };
  };
  const nod = ring(u, 1.18, 2.2, 6);
  return pose({
    x: 0, z: 0, yaw: -0.12, hip: -0.02 - 0.05 * bell(u, 1.1, 0.12) - 0.03 * nod, sx: 0.03 * look(0.18), side: 0.05 * look(0.16), twist: look(0.1) * 0.22, hy: look(0.04), hyaw: 0.05 * look(0.2),
    lean: 0.03 + 0.07 * nod, hp: 0.12 * bell(u, 0.55, 0.38) + 0.16 * nod, hr: -look(0.1) * 0.14, br: Math.sin(u * 3) + 1.4 * bell(u, 1.3, 0.16),
    al: arm(0.0, 0), ar: arm(0.2, 1.4), fl: { z: 0.03, y: 0, p: 0, x: 0.05 }, fr: { z: -0.03, y: 0, p: 0, x: 0.05 },
    face: face({ lx: look(-0.05) * 2, ly: 0.35 * (1 - down) * ease(u, 0, 0.3), lid: (1.04 - 0.22 * down) * blink(u, [0.66]), brow: lerp(0.55, -0.25, down), tilt: lerp(-0.25, 0.95, down), smile: lerp(-0.1, 0.5, down) }),
  });
};

// ---- the run ---------------------------------------------------------------------------------------------------------
export const RUN = gait({ speed: 3.5, step: 0.285, stance: 0.19, bias: -0.07, heel: 0.12, roll: 0.95, lift: 0.1, kick: 0.24, phase: -0.12, until: 4 });
/** arms, trunk and hips for a running body; v fades it out when he brakes */
const runBody = (g: typeof RUN, u: number, v: number, stance: number, step: number) => {
  const c = g.cyc(u);
  const sw = (lag: number) => Math.cos(Math.PI * (c - 0.3 - lag));
  const low = Math.cos(TAU * (c - (stance * 0.5) / step)); // deepest in the middle of each footfall
  return {
    hip: v * (-0.125 - 0.045 * low), sx: 0.02 * Math.sin(Math.PI * (c - 0.1)) * v, hyaw: -0.17 * sw(0) * v, twist: 0.24 * sw(0.07) * v, side: -0.03 * Math.sin(Math.PI * c) * v,
    hp: 0.04 * Math.cos(TAU * (c - 0.5)) * v, sw,
  };
};
export const FLAP = 0.42; // seconds a wingbeat
const run = (u: number): Pose => {
  const { sw, ...b } = runBody(RUN, u, 1, 0.19, 0.285);
  const flap = ease(u, 0.72, 1.08);
  const w = (TAU * (u - 0.9)) / FLAP;
  const beat = Math.sin(w), lag = Math.sin(w - 1.05);
  const arm = (s: number) => ({
    abd: lerp(0.17, 1.3 + 0.8 * beat, flap), sw: lerp(-s * 1.0 * sw(0.1) + 0.05, 0, flap), el: lerp(1.5 - s * 0.3 * sw(0.22), 0.16 + 0.1 * lag, flap), elz: 0.42 * lag * flap,
  });
  return pose({
    ...along(RUN.S(u) - 3.5, 0.2, 0.2, 0.92), ...b, twist: b.twist * (1 - 0.55 * flap), lean: 0.27 - 0.03 * flap + 0.03 * Math.cos(TAU * (RUN.cyc(u) - 0.6)), hr: 0.03 * sw(0.2), hy: -0.24, br: Math.sin(u * 9),
    al: arm(1), ar: arm(-1), fl: RUN.foot(0, u), fr: RUN.foot(1, u),
    face: face({ tilt: 0.85, brow: -0.15, smile: -0.15, lx: -0.1, lid: blink(u, [0.5]), open: lerp(0.1, 0.5 - 0.3 * beat, flap) }),
  });
};

// ---- first try, second try -------------------------------------------------------------------------------------------
export const BRAKE = gait({ speed: 3.1, step: 0.275, stance: 0.2, bias: 0.06, heel: 0.24, roll: 0.8, lift: 0.08, kick: 0.16, stop: [0, 0.62], phase: -0.16, until: 3 });
export const TRY1 = jump(1.52, 3.7, 0.3, 0.035);
export const TRY2 = jump(3.72, 4.6, 0.37, 0.035, 0.42);
const tries = (u: number): Pose => {
  const v = BRAKE.V(u), { sw, ...b } = runBody(BRAKE, u, v, 0.2, 0.275);
  const skid = bell(u, 0.24, 0.24), settle = ring(u, 0.52, 1.5, 5);
  const up = Math.max(0, u - TRY2.off);
  // second time the arms win: each downstroke buys more height
  const y = TRY1.y(u) + (up > 0 ? 4.6 * up - 0.5 * 5.2 * up * up * Math.exp(-up * 0.8) + 0.07 * Math.sin((TAU * up) / FLAP) * ease(up, 0, 0.3) : 0);
  const hip = TRY1.hip(u) + TRY2.hip(Math.min(u, TRY2.off + 0.5)) - 0.07 * ease(u, TRY1.off + 0.2, TRY1.land - 0.02) * (1 - ease(u, TRY1.land + 0.1, TRY1.land + 0.75));
  const fall = u - TRY1.land;
  const hit = fall > 0 ? fall * 5.6 * Math.exp(1 - fall * 5.6) : 0; // 0..1..0, the knees taking the landing
  const off1 = ease(u, TRY1.off - 0.06, TRY1.off + 0.1) * (1 - ease(u, TRY1.land - 0.12, TRY1.land + 0.14)), off2 = ease(u, TRY2.off - 0.06, TRY2.off + 0.12);
  const air = off1 + off2;
  const cr = clamp(-(u < TRY1.off ? TRY1.hip(u) : u < TRY2.off ? TRY2.hip(u) : 0) / 0.34); // how far down the wind-up is
  const w1 = (TAU * (u - TRY1.off + 0.02)) / 0.33, w2 = (TAU * up) / FLAP + 0.5; // panic, then technique
  const raw = lerp(Math.sin(w1), Math.sin(w2), ease(u, 2.4, 3.4)), beat = off1 * Math.sin(w1) + off2 * Math.sin(w2), lag = off1 * Math.sin(w1 - 1) + off2 * Math.sin(w2 - 1.05);
  const wind = (t0: number) => ease(u, t0 - 0.62, t0 - 0.3) * (1 - snap(u, t0 - 0.24, t0 + 0.02));
  const back = Math.max(wind(TRY1.off), wind(TRY2.off));
  const tremble = 0.012 * Math.sin(u * 62) * ease(u, 3.2, 3.42) * (1 - ease(u, 3.44, 3.54));
  const drop = ring(u, TRY1.land, 1.5, 4.6);
  const think = curve(u, [[2.25, 0], [2.55, 1], [2.85, 1], [3.1, 0]]);
  const gl = BRAKE.foot(0, u), gr = BRAKE.foot(1, u);
  const tuck = off1 * Math.sin(Math.PI * clamp((u - TRY1.off) / TRY1.air)) + off2;
  const toe = TRY1.toe(u) * (1 - ease(u, TRY1.off + 0.12, TRY1.land + 0.09)) + TRY2.toe(u);
  const foot = (f: typeof gl, k: number) => ({
    z: f.z - 0.12 * tuck + k * 0.07 * (off1 * Math.sin((TAU * (u - TRY1.off)) / 0.59) + off2 * Math.sin((TAU * up) / 0.62)), y: f.y + tuck * (k > 0 ? 0.13 : 0.2), p: f.p + 0.72 * toe * (1 - 0.15 * off2) , toe: (f.toe ?? 0) + 0.72 * toe * (1 - air), x: 0.015 + 0.03 * ease(u, 0.6, 1),
  });
  const arm = (s: number) => ({
    abd: lerp(lerp(0.17, 0.62, skid) + 0.3 * hit + 0.05 * settle, 1.4 + lerp(0.66, 0.88, ease(u, 2.4, 3.4)) * raw, air),
    sw: (1 - air) * (-s * 0.9 * sw(0.1) * v + 0.25 * skid - 1.05 * back + 0.45 * hit + 0.12 * drop), el: lerp(0.28 + 1.05 * v + 0.35 * back + 0.3 * hit, 0.16 + 0.1 * lag, air), elz: 0.42 * lag,
  });
  return pose({
    ...along(BRAKE.S(u) - BRAKE.end, 0, 0.2, 0.34), y, hip: b.hip + hip - 0.075 * skid - 0.012 * (1 - v) * (1 - air) + 0.02 * settle + tremble,
    sx: b.sx + 0.02 * think, hyaw: b.hyaw, twist: b.twist + 0.12 * think, side: b.side + 0.03 * think,
    lean: 0.2 * v - 0.4 * skid + 0.16 * settle + 0.62 * cr - 0.1 * air + 0.42 * hit + 0.05 * drop, br: Math.sin(u * 5.2) * (1 - air) * 1.3,
    stretch: 1 + 0.045 * bell(u, TRY1.off + 0.03, 0.08) + 0.06 * bell(u, TRY2.off + 0.04, 0.09) - 0.05 * bell(u, TRY1.land + 0.09, 0.09),
    hp: b.hp + 0.12 * skid - 0.22 * cr - 0.16 * air + 0.16 * hit - 0.12 * drop + 0.34 * think * (1 - ease(u, 2.7, 3.0)) - 0.12 * ease(u, 2.8, 3.1) * (1 - off2), hy: -0.24 - 0.18 * think, hr: 0.03 * lag - 0.08 * think,
    al: arm(1), ar: arm(-1), fl: foot(gl, 1), fr: foot(gr, -1),
    face: face({
      tilt: lerp(0.95, -0.7, bell(u, 2.22, 0.24)), brow: lerp(-0.2, 0.7, bell(u, 2.2, 0.24)), smile: lerp(-0.05, -0.5, bell(u, 2.3, 0.3)) + 0.35 * bell(u, 2.95, 0.2),
      lid: lerp(1, 1.18, bell(u, 2.14, 0.1)) * (1 - 0.75 * bell(u, TRY1.land + 0.1, 0.07)) * (1 - 0.3 * ease(u, 3.05, 3.3) * (1 - off2)) * blink(u, [0.82, 2.6]),
      ly: 0.75 * think - 0.55 * bell(u, 2.98, 0.17), lx: -0.15, open: clamp(air * (0.55 - 0.25 * beat) + 0.35 * bell(u, 2.2, 0.12)),
    }),
  });
};

// ---- among the fliers ------------------------------------------------------------------------------------------------
const SKY = 7;
const rise = (u: number): Pose => {
  const smug = ease(u, 1.55, 2.05), w = (TAU * u) / lerp(FLAP, FLAP, smug), beat = Math.sin(w), lag = Math.sin(w - 1.05);
  const big = lerp(1, 0.42, smug);
  const climb = curve(u, [[-0.2, -4.6], [0, -3.9], [0.5, -1.75], [1.0, 0.05], [1.4, 0.62], [1.8, 0.55], [3.4, 0.62]]);
  const arm = { abd: lerp(1.42, 0.78, smug) + 0.86 * big * beat, sw: 0.04, el: 0.16 + 0.12 * lag, elz: 0.42 * big * lag };
  const kick = Math.sin(u * 5.4);
  const turn = curve(u, [[1.5, 0], [1.72, 0.5], [2.05, 0.5], [2.35, -0.5], [2.62, -0.45], [2.9, 0], [3.4, 0]]);
  return pose({
    x: 0, y: SKY + climb + 0.085 * big * Math.sin(w + 2.5), z: 0, yaw: lerp(0.3, 0, ease(u, 0.4, 1.4)), roll: 0.03 * Math.sin(u * 2.1), lean: -0.06 + 0.05 * lag * big, twist: 0.12 * turn, hy: turn, hp: lerp(-0.28, 0.02, smug) + 0.05 * lag * big + 0.12 * ring(u, 2.86, 1.7, 4), hr: -0.1 * turn, br: Math.sin(u * 5),
    al: arm, ar: arm,
    fl: { z: -0.1 + 0.07 * kick, y: 0.12, p: 0.72 + 0.08 * lag, x: 0.03 }, fr: { z: -0.12 - 0.07 * kick, y: 0.2, p: 0.66 - 0.08 * lag, x: 0.03 },
    face: face({ tilt: lerp(0.95, -0.05, smug), brow: lerp(-0.2, 0.4, smug), smile: lerp(0, 1, smug), lid: lerp(1, 0.66, smug) * blink(u, [1.62, 2.86]), open: (1 - smug) * (0.55 - 0.25 * beat), lx: 1.3 * turn, ly: -0.35 * (1 - smug) }),
  });
};

/** the hero's pose in each shot; the movement check reads these without drawing anything */
export const HERO: Record<number, (u: number) => Pose> = { 1: walk, 2: arms, 3: run, 4: tries, 5: rise };

// ---- the world -----------------------------------------------------------------------------------------------------
export const CUTS = [0, 2.4, 6.2, 7.75, 9.85, 14.35, 17.5];
/** seconds at which something can be heard */
export const SOUND = {
  steps: [...WALK.falls.map((t) => ({ t: CUTS[1] + t, on: 'stone', v: 0.5 })).filter((s) => s.t < CUTS[2]), ...RUN.falls.map((t) => ({ t: CUTS[3] + t, on: 'grass', v: 0.8 })).filter((s) => s.t < CUTS[4]), ...BRAKE.falls.map((t) => ({ t: CUTS[4] + t, on: 'grass', v: 0.7 }))],
  jumps: [CUTS[4] + TRY1.off, CUTS[4] + TRY2.off], land: CUTS[4] + TRY1.land, cuts: CUTS, flap: FLAP, panic: 0.33,
};
export type Cam = { p: V3; l: V3; fov: number; roll?: number };
export type World = ReturnType<typeof buildWorld>;
export const buildWorld = (r: THREE.WebGLRenderer) => {
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFShadowMap;
  r.toneMapping = THREE.NeutralToneMapping;
  r.toneMappingExposure = 1.02;
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.5;
  pm.dispose();
  const c = document.createElement('canvas');
  c.width = 4;
  c.height = 512;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#2B7FD0');
  gr.addColorStop(0.55, '#6DB8EE');
  gr.addColorStop(1, '#C9E8FA');
  g.fillStyle = gr;
  g.fillRect(0, 0, 4, 512);
  const sky = new THREE.CanvasTexture(c);
  sky.colorSpace = THREE.SRGBColorSpace;
  scene.background = sky;
  scene.fog = new THREE.Fog('#BFE0F6', 13, 62); // distance goes pale
  scene.add(new THREE.HemisphereLight('#DDEEFF', '#A9A48C', 0.95));
  const sun = new THREE.DirectionalLight('#FFEBCB', 2.75);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 8, bottom: -6, near: 1, far: 40 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 5;
  scene.add(sun, sun.target);
  // a cool light from behind lifts the characters off the background
  const rim = new THREE.DirectionalLight('#D5ECFF', 1.7);
  rim.position.set(5, 6, -8);
  scene.add(rim);
  const street = buildStreet(), yard = buildYard();
  scene.add(street, yard);
  const ch: Record<string, Character> = {};
  for (const k of ['me', 'kevin', 'grandma', 'cap', 'ginger', 'afro', 'bun', 'mayor']) {
    ch[k] = buildCharacter(k);
    scene.add(ch[k].root);
  }
  const jets: Record<string, (t: number, p?: number) => void> = {
    kevin: addJetpack(ch.kevin, '#F0405A'), cap: addJetpack(ch.cap, '#2470E0'), ginger: addJetpack(ch.ginger, '#8A4FE0'), grandma: addRocketChair(ch.grandma), mayor: addJetpack(ch.mayor, '#E9B322'), bun: addJetpack(ch.bun, '#22A046'), afro: addJetpack(ch.afro, '#E8394A'),
  };
  // soft contact shadow under whoever stands on the ground
  const bc = document.createElement('canvas');
  bc.width = bc.height = 128;
  const bg = bc.getContext('2d')!;
  const rg = bg.createRadialGradient(64, 64, 4, 64, 64, 64);
  rg.addColorStop(0, 'rgba(10,20,30,.62)');
  rg.addColorStop(0.5, 'rgba(10,20,30,.26)');
  rg.addColorStop(1, 'rgba(10,20,30,0)');
  bg.fillStyle = rg;
  bg.fillRect(0, 0, 128, 128);
  const blobs = [0, 1].map(() => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(bc), transparent: true, depthWrite: false }));
    m.rotation.order = 'YXZ';
    scene.add(m);
    return m;
  });
  const dc = document.createElement('canvas');
  dc.width = dc.height = 128;
  const dg = dc.getContext('2d')!, dr = dg.createRadialGradient(64, 64, 0, 64, 64, 64);
  dr.addColorStop(0, 'rgba(255,255,255,.9)');
  dr.addColorStop(0.55, 'rgba(255,255,255,.55)');
  dr.addColorStop(1, 'rgba(255,255,255,0)');
  dg.fillStyle = dr;
  dg.fillRect(0, 0, 128, 128);
  const dustTex = new THREE.CanvasTexture(dc);
  const puffs = Array.from({ length: 36 }, () => {
    const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#F3EFDF', transparent: true, depthWrite: false }));
    scene.add(m);
    return m;
  });
  const leaves = Array.from({ length: 9 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.062, 0.008, 0.036), new THREE.MeshLambertMaterial({ color: ['#6CC04A', '#F2B51D', '#3BB04A'][i % 3] }));
    scene.add(m);
    return m;
  });
  const camera = new THREE.PerspectiveCamera(36, 9 / 16, 0.1, 120);
  return { scene, camera, sun, street, yard, ch, jets, blobs, puffs, leaves };
};

type Puff = { t: number; x: number; z: number; n: number; r: number; dir?: number };
/** dust: thrown out fast, slowed by the air, gone in half a second */
const drawDust = (w: World, u: number, list: Puff[]) => {
  let i = 0;
  for (const p of list) {
    const a = (u - p.t) / 0.62;
    if (a <= 0 || a >= 1) continue;
    for (let k = 0; k < p.n && i < w.puffs.length; k++, i++) {
      const j = Math.sin(k * 12.9 + p.t * 7) * 0.5 + 0.5, an = p.dir !== undefined ? p.dir + (j - 0.5) * 1.5 : ((k + j * 0.6) / p.n) * TAU;
      const d = p.r * (0.35 + 0.9 * (1 - (1 - a) ** 3)) * (0.75 + 0.5 * j), m = w.puffs[i];
      m.visible = true;
      m.position.set(p.x + Math.sin(an) * d, 0.03 + p.r * (0.12 + 0.35 * j) * Math.sin(a * 2), p.z + Math.cos(an) * d);
      m.scale.setScalar(p.r * (0.4 + 0.5 * (1 - (1 - a) ** 2)) * (0.7 + 0.6 * j));
      m.material.opacity = 0.7 * (1 - a) ** 1.4;
    }
  }
  for (; i < w.puffs.length; i++) w.puffs[i].visible = false;
};
const footDust = (g: typeof RUN, x: number, z: number, yaw: number, u: number, r: number): Puff[] =>
  g.falls.filter((t) => t < u && t > u - 0.7).map((t) => ({ t, ...along(g.S(t) + 0.15 - (g === RUN ? 3.5 : g.end), x, z, yaw), n: 4, r, dir: yaw + Math.PI }));

export const drawTown = (w: World, t: number, r: THREE.WebGLRenderer) => {
  const { ch, jets } = w;
  const shot = CUTS.findIndex((c, i) => t < CUTS[i + 1] && t >= c);
  const n = shot < 0 ? CUTS.length - 2 : shot;
  const u = t - CUTS[n];
  w.street.visible = n < 2;
  w.yard.visible = n >= 2;
  for (const c of Object.values(ch)) c.root.visible = false;
  for (const b of w.blobs) b.visible = false;
  /** draws a character from its movement, and lets loose parts feel how it was moving a moment ago */
  const show = (k: string, f: (u: number) => Pose, power = 1) => {
    const p = f(u), a = f(u - 0.03), b = f(u - 0.09);
    ch[k].root.visible = true;
    ch[k].applyPose(p, { v: (a.y + a.hip - b.y - b.hip) / 0.06, f: ((a.x - b.x) * Math.sin(p.yaw) + (a.z - b.z) * Math.cos(p.yaw)) / 0.06 });
    jets[k]?.(t, power);
    return p;
  };
  const ground = (p: Pose, i = 0) => {
    const b = w.blobs[i], h = Math.max(0, p.y);
    b.visible = h < 2;
    b.position.set(p.x, 0.012, p.z);
    b.rotation.set(-Math.PI / 2, p.yaw, 0);
    b.scale.set(1.05 + h * 0.5, 1.15 + h * 0.5, 1);
    (b.material as THREE.MeshBasicMaterial).opacity = 1 / (1 + h * 2.4);
  };
  let cam: Cam;
  let focus: V3 = [0, 0, 0];
  let dust: Puff[] = [];

  if (n === 0) {
    // the town, already in the air: Kevin dives at the lens in the first second
    show('ginger', (q) => fly([[-0.5, 2.1, 3.0, -4], [1, 1.25, 3.45, -2.1], [2.6, 0.75, 4.3, -1.3]], q, 1));
    show('cap', (q) => fly([[0.5, -3.2, 1.0, -1.7], [1.5, -1.0, 1.75, -1.2], [2.7, 0.3, 2.6, -1.0]], q, 2.4));
    show('mayor', (q) => fly([[-0.5, -2.4, 6.0, -8.5], [1.2, -0.9, 5.7, -7.5], [2.6, 0.5, 6.0, -7.8]], q, 4));
    show('grandma', (q) => ({ ...seated(curve(q, [[-0.5, 1.12], [1.3, 0.78], [2.6, 0.4]]), curve(q, [[-0.5, 0.2], [1.2, 0.75], [2.6, 1.15]]), 0.9, -0.42 + 0.12 * Math.sin(q * 1.4), q), hy: curve(q, [[0, -0.35], [0.7, -0.1], [1.15, 0.5], [1.7, 0.45], [2.2, 0.2]]) }));
    show('kevin', (q) => fly([[-0.5, -1.7, 4.4, -4.4], [0.25, -1.05, 2.5, -1.0], [0.95, -0.62, 1.0, 2.0], [1.55, -0.66, 0.45, 4.9], [2.1, -2.1, 1.0, 8.2]], q, 0));
    cam = { p: [curve(u, [[0, -0.25], [2.4, 0.1]]), curve(u, [[0, 1.3], [2.4, 1.75]]), curve(u, [[0, 8.5], [2.4, 7.6]])], l: [0.05, curve(u, [[0, 2.35], [2.4, 2.6]]), 0], fov: 38 };
  } else if (n === 1) {
    // the walk, the shadow overhead, the look
    const p = show('me', walk);
    ground(p);
    show('kevin', (q) => fly([[1.1, -3.6, 2.35, -2.2], [1.75, -0.6, 2.3, -1.5], [2.35, 1.9, 2.8, -1.7], [2.9, 4.8, 3.7, -2.4]], q, 0));
    show('bun', (q) => fly([[-0.5, 3.6, 3.5, -2.9], [1.0, 1.7, 3.75, -2.7], [2.3, -0.6, 4.1, -2.9], [3.8, -3.4, 4.3, -3]], q, 3));
    const f = curve(u, [[0, 0], [1.6, 1], [3.8, 1]]), push = ease(u, 2.55, 3.8);
    cam = { p: [p.x + lerp(1.25, 0.75, f) - 0.25 * push, lerp(1.2, 1.38, push), p.z + lerp(lerp(4.7, 4.9, f), 3.5, push)], l: [p.x + 0.02, lerp(lerp(1.16, 1.42, ease(u, 0.9, 1.7)), 1.5, push), p.z], fov: 36 };
    focus = [p.x, 0, p.z];
  } else if (n === 2) {
    ground(show('me', arms));
    const c = ease(u, 0.0, 1.55);
    cam = { p: [lerp(0.35, 0.05, c), 1.5, lerp(4.75, 4.05, c)], l: [0, 1.53, 0], fov: 35 };
  } else if (n === 3) {
    // training, seen from in front so his face stays in the shot
    const p = show('me', run);
    ground(p);
    show('cap', (q) => fly([[-0.5, -5.5, 3.9, -6], [1, -2.2, 4.3, -6.2], [2.4, 1.6, 4.2, -6]], q, 2.4));
    const f = curve(u, [[0, 0.32], [2.1, 0]]);
    cam = { p: [p.x + 1.95 + f, 1.05, p.z + curve(u, [[0, 4.7], [2.1, 4.25]])], l: [p.x + 0.12 + f * 0.6, 1.3, p.z], fov: 38, roll: -0.02 };
    focus = [p.x, 0, p.z];
    dust = footDust(RUN, 0.2, 0.2, 0.92, u, 0.3);
  } else if (n === 4) {
    // brakes, tries, lands like a sack, tries again
    const p = show('me', tries);
    ground(p);
    show('ginger', (q) => fly([[-0.6, 3.6, 5.4, -9], [0.5, -0.2, 6.6, -9], [1.2, -4.6, 7.4, -9]], q, 1));
    const lift = curve(u, [[0, 0], [1.5, 0], [1.8, 0.16], [2.15, 0], [3.7, 0], [4.05, 0.62], [4.5, 1.05]]);
    const knock = 0.035 * ring(u, TRY1.land, 7, 8), near = ease(u, 2.35, 3.35) * (1 - ease(u, 3.45, 4.0));
    cam = { p: [lerp(0.55, 0.2, ease(u, 0, 1.2)), 1.12 + knock - 0.12 * near, lerp(5.35, 4.55, near) + 0.35 * ease(u, 3.6, 4.2)], l: [lerp(-0.12, 0, ease(u, 0, 0.7)), 1.24 + knock * 1.4 + lift, 0], fov: 37 };
    focus = [p.x, 0, p.z];
    dust = [...footDust(BRAKE, 0, 0.2, 0.34, u, 0.42), { t: TRY1.off, x: 0, z: 0.2, n: 7, r: 0.4 }, { t: TRY1.land, x: 0, z: 0.25, n: 13, r: 0.72 }, { t: TRY2.off, x: 0, z: 0.2, n: 14, r: 0.85 }];
  } else {
    // up between them
    const p = show('me', rise);
    show('kevin', (q) => {
      const s = snap(q, 0.98, 1.24), down = curve(q, [[1.95, 0], [2.2, 1], [2.55, 1], [2.8, 0]]), jolt = ring(q, 1.0, 1.7, 3.2);
      const b = fly([[0, -1.12, SKY + 0.78, -2.3], [4, -1.12, SKY + 0.78, -2.3]], q, 0, 0.45);
      return { ...b, y: b.y + 0.12 * jolt, lean: b.lean - 0.14 * jolt + 0.1 * down, hy: lerp(-0.35, 0.42, s) - 0.25 * down, hp: lerp(0.02, -0.02, s) + 0.42 * down, al: { ...b.al, abd: b.al.abd + 0.3 * Math.max(0, jolt) }, ar: { ...b.ar, abd: b.ar.abd + 0.35 * Math.max(0, jolt) },
        face: face({ lx: lerp(-0.4, 0.9, snap(q, 0.9, 1.05)) - 0.6 * down, ly: 0.7 * down, smile: lerp(0.8, -0.35, s), open: 0.8 * s * (1 - 0.85 * down), brow: 0.3 + 0.7 * s, tilt: -0.6 * s, lid: (1 + 0.2 * s) * blink(q, [0.5, 1.95, 2.72]) }) };
    }, 0.8);
    show('grandma', (q) => {
      const s = snap(q, 1.14, 1.42), jolt = ring(q, 1.16, 1.5, 3), b = seated(1.1, SKY - 0.62, -1.9, -0.4, q);
      const clap = ease(q, 2.1, 2.4), c = Math.sin(TAU * (q - 2.1) * 3.1);
      return { ...b, lean: -0.1 * jolt, hy: lerp(0.4, -0.35, s), hp: -0.05 * s, al: { ...b.al, abd: 0.3 - 0.12 * clap, sw: b.al.sw + 0.4 * clap, elz: -clap * (0.42 + 0.22 * c) }, ar: { ...b.ar, abd: 0.3 - 0.12 * clap, sw: b.ar.sw + 0.4 * clap, elz: -clap * (0.42 + 0.22 * c) },
        face: face({ lx: lerp(0.4, -0.9, snap(q, 1.06, 1.2)), smile: lerp(lerp(0.8, 0, s), 1, clap), open: 0.65 * s * (1 - 0.4 * clap), brow: 0.3 + 0.6 * s, lid: (1 + 0.15 * s) * blink(q, [0.8, 2.05]) }) };
    }, 0.8);
    const f = curve(u, [[0, 0], [1.2, 0.55], [3.15, 1]]);
    cam = { p: [lerp(0.25, 0.05, f), SKY + 1.75, lerp(6.7, 5.75, f)], l: [0, SKY + lerp(0.95, 1.3, f), -0.4], fov: 37 };
    focus = [0, p.y * 0.5 + 3, 0];
  }
  drawDust(w, u, dust);
  w.leaves.forEach((m, i) => {
    // slow leaves on the breeze, each on its own path
    const a = i * 2.399, q = t * (0.32 + 0.05 * (i % 5)) + i * 1.7;
    m.visible = n >= 2 && n < 5;
    m.position.set(focus[0] - 4 + ((q * 1.1 + i * 0.77) % 8), 0.5 + ((i * 0.61) % 3.4) + 0.18 * Math.sin(q * 3 + a), focus[2] - 1.9 + ((i * 0.83) % 2.6) + 0.2 * Math.sin(q * 2));
    m.rotation.set(q * 2.1 + a, q * 1.3, Math.sin(q * 3) * 0.8);
  });
  w.sun.target.position.set(...focus);
  w.sun.position.set(focus[0] - 5, focus[1] + 11, focus[2] + 7);
  w.camera.fov = cam.fov;
  w.camera.position.set(...cam.p);
  w.camera.lookAt(...cam.l);
  if (cam.roll) w.camera.rotateZ(cam.roll);
  w.camera.updateProjectionMatrix();
  r.render(w.scene, w.camera);
};

/** the whole cast in two rows */
export const drawCast = (w: World, r: THREE.WebGLRenderer) => {
  w.street.visible = w.yard.visible = false;
  for (const m of [...w.blobs, ...w.puffs, ...w.leaves]) m.visible = false;
  const o: [string, number, number, number, Partial<Pose>][] = [
    ['kevin', -1.45, 0, -0.9, { al: { abd: 0.5, sw: 0.1, el: 1.9, elz: -0.9 }, ar: { abd: 0.2, sw: 0, el: 0.2 }, face: face({ smile: 0.8, lid: 0.75, tilt: 0.3 }) }],
    ['me', -0.48, 0, 0.9, { al: { abd: 0.2, sw: 0, el: 0.25 }, face: face({ smile: 0.5 }) }],
    ['grandma', 0.52, 0, 0.9, { al: { abd: 0.25, sw: 0.4, el: 1.3 }, ar: { abd: 0.25, sw: 0.4, el: 1.3 }, face: face({ smile: 0.9 }) }],
    ['cap', 1.45, 0, 0.6, { ar: { abd: 2.5, sw: 0, el: 0.3 }, face: face({ smile: 0.8, open: 0.5 }) }],
    ['ginger', -1.55, 1, -1.5, {}], ['afro', -0.52, 1, -1.5, {}], ['bun', 0.52, 1, -1.5, {}], ['mayor', 1.55, 1, -1.5, {}],
  ];
  for (const [k, x, row, , extra] of o) {
    const c = w.ch[k];
    c.root.visible = true;
    c.applyPose(pose({ x: x * (row ? 1.12 : 0.98), y: row ? 2.75 : 0.05, z: 0, yaw: -x * 0.13, face: face({ smile: 0.6 }), ...(k === 'grandma' ? { hip: 0, fl: { z: 0.42, y: 0.29, p: 0 }, fr: { z: 0.42, y: 0.29, p: 0 } } : {}), ...extra }));
    w.jets[k]?.(0, k === 'grandma' ? 0.75 : 0.02);
  }
  w.sun.target.position.set(0, 1, 0);
  w.sun.position.set(-4, 11, 9);
  w.camera.fov = 32;
  w.camera.position.set(0, 2.6, 14.2);
  w.camera.lookAt(0, 2.25, 0);
  w.camera.updateProjectionMatrix();
  r.render(w.scene, w.camera);
};
