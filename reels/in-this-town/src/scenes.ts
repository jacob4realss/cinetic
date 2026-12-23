// Ten seconds of "everyone has a jetpack". Every shot is a pure function of time, so any frame can be drawn alone.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { addJetpack, addRocketChair, buildCharacter, Character, face, pose, Pose } from './rig';
import { buildStreet, buildYard } from './set';

const TAU = Math.PI * 2;
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
/** rest to rest, no corner in speed or acceleration */
export const ease = (t: number, a: number, b: number) => {
  const p = clamp((t - a) / (b - a));
  return p * p * p * (p * (p * 6 - 15) + 10);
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
  const u = (t - k[i][0]) / h;
  const u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * k[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (3 * u2 - 2 * u3) * k[i + 1][1] + (u3 - u2) * h * m(i + 1);
};
const blink = (t: number, at: number[]) => at.reduce((v, a) => Math.min(v, 1 - Math.exp(-(((t - a) / 0.045) ** 2))), 1);

type V3 = [number, number, number];
type Path = [number, ...V3][];
const at = (p: Path, t: number): V3 => [1, 2, 3].map((i) => curve(t, p.map((k) => [k[0], k[i]]))) as V3;

/** a jetpack flier: nose into the speed, bank into the turn, legs trailing behind both */
const fly = (p: Path, t: number, ph: number, yaw?: number): Pose => {
  const d = 0.12;
  const [x, y, z] = at(p, t);
  const a = at(p, t - d), b = at(p, t + d);
  const vx = (b[0] - a[0]) / (2 * d), vz = (b[2] - a[2]) / (2 * d);
  const sp = Math.hypot(vx, vz);
  const go = clamp(sp / 4);
  const bob = 0.05 * Math.sin(t * 3.1 + ph);
  const sway = Math.sin(t * 3.1 + ph - 0.9);
  return pose({
    x, y: y + bob, z, yaw: yaw ?? Math.atan2(vx, vz), pitch: 0.08 + go * 0.5, roll: 0.05 * Math.sin(t * 2.2 + ph),
    lean: 0.06 + go * 0.12, hp: -go * 0.3, hr: 0.05 * sway,
    al: { abd: 0.55 + 0.1 * sway, sw: -0.35 * go, el: 0.45 + 0.08 * sway }, ar: { abd: 0.55 - 0.1 * sway, sw: -0.35 * go, el: 0.45 - 0.08 * sway },
    fl: { z: -0.1 - 0.12 * go + 0.03 * sway, y: 0.1 + 0.03 * sway, p: 0.55, x: 0.08 }, fr: { z: 0.02 - 0.14 * go - 0.03 * sway, y: 0.2 - 0.03 * sway, p: 0.5, x: 0.08 },
    face: face({ smile: 0.8, brow: 0.3 }),
  });
};
const seated = (x: number, y: number, z: number, yaw: number, t: number): Pose => {
  const s = Math.sin(t * 2.7);
  return pose({
    x, y: y + 0.06 * s, z, yaw, roll: 0.05 * Math.sin(t * 2.7 - 0.8), hr: -0.06 * Math.sin(t * 2.7 - 1.2),
    al: { abd: 0.3, sw: 0.3, el: 1.15 }, ar: { abd: 0.3, sw: 0.3, el: 1.15 },
    fl: { z: 0.42, y: 0.29 + 0.02 * s, p: 0 }, fr: { z: 0.42, y: 0.29 - 0.02 * s, p: 0 }, face: face({ smile: 0.9 }),
  });
};

// ---- the run -------------------------------------------------------------------------------------------------------
const CYCLE = 0.62, DUTY = 0.34, SPEED = 3.7;
const STANCE = SPEED * DUTY * CYCLE;
/** a foot that stays where it lands: in stance it moves back at exactly the speed the body moves forward */
const runFoot = (ph: number) => {
  const p = ((ph % 1) + 1) % 1;
  if (p < DUTY) {
    const u = p / DUTY;
    return { z: lerp(STANCE * 0.42, -STANCE * 0.58, u), y: 0, p: lerp(-0.16, 0, clamp(u * 4)) + 0.75 * ease(u, 0.45, 1) };
  }
  const u = (p - DUTY) / (1 - DUTY);
  const m = -(SPEED * CYCLE) * (1 - DUTY);
  const u2 = u * u, u3 = u2 * u;
  const z = (2 * u3 - 3 * u2 + 1) * -STANCE * 0.58 + (u3 - 2 * u2 + u) * m + (3 * u2 - 2 * u3) * STANCE * 0.42 + (u3 - u2) * m;
  return { z: Math.max(-0.62, z), y: 0.36 * Math.sin(Math.PI * Math.pow(u, 0.72)) ** 2, p: curve(u, [[0, 0.75], [0.25, 1.15], [0.62, 0.35], [0.88, -0.2], [1, -0.16]]) };
};
const run = (t: number, flap: number): Pose => {
  const ph = t / CYCLE;
  const L = runFoot(ph), R = runFoot(ph + 0.5);
  const c = Math.cos(2 * TAU * (ph - DUTY / 2));
  const s = Math.sin(TAU * (ph + 0.09));
  const lag = Math.sin(TAU * (ph + 0.02));
  const hip = -0.075 - 0.05 * c;
  const w = TAU * 2 * (ph - 0.1);
  const f = { abd: 1.25 + 0.75 * Math.sin(w), elz: 0.35 * Math.sin(w - 1.1) };
  const mix = (n: number, q: number) => lerp(n, q, flap);
  return pose({
    x: SPEED * t, yaw: Math.PI / 2, hip, lean: 0.24 + 0.03 * c, twist: 0.2 * s * (1 - flap * 0.6), hp: 0.05 - 0.05 * Math.cos(2 * TAU * (ph - DUTY / 2) - 0.7), side: 0.02 * s,
    // arms oppose the legs
    al: { abd: mix(0.16, f.abd), sw: mix(-0.95 * s, 0), el: mix(1.45 - 0.25 * lag, 0.15), elz: mix(0, f.elz) },
    ar: { abd: mix(0.16, f.abd), sw: mix(0.95 * s, 0), el: mix(1.45 + 0.25 * lag, 0.15), elz: mix(0, f.elz) },
    fl: { ...L, x: 0.02 }, fr: { ...R, x: 0.02 },
    face: face({ tilt: 0.8, brow: -0.2, smile: -0.2, lx: 0.1, open: flap * (0.45 + 0.35 * Math.sin(w)) }),
  });
};

// ---- the world -----------------------------------------------------------------------------------------------------
export const CUTS = [0, 2.5, 4.1, 5.5, 7.6, 10];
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
  scene.add(new THREE.HemisphereLight('#E2F1FF', '#B5AA94', 1.15));
  const sun = new THREE.DirectionalLight('#FFF1DA', 2.5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 8, bottom: -6, near: 1, far: 40 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 5;
  scene.add(sun, sun.target);
  const street = buildStreet(), yard = buildYard();
  scene.add(street, yard);
  const ch: Record<string, Character> = {};
  for (const k of ['me', 'kevin', 'grandma', 'cap', 'ginger', 'afro', 'bun', 'mayor']) {
    ch[k] = buildCharacter(k);
    scene.add(ch[k].root);
  }
  const jets: Record<string, (t: number, p?: number) => void> = {
    kevin: addJetpack(ch.kevin, '#F0405A'), cap: addJetpack(ch.cap, '#2470E0'), ginger: addJetpack(ch.ginger, '#8A4FE0'), grandma: addRocketChair(ch.grandma),
  };
  const camera = new THREE.PerspectiveCamera(36, 9 / 16, 0.1, 120);
  return { scene, camera, sun, street, yard, ch, jets };
};

export const drawTown = (w: World, t: number, r: THREE.WebGLRenderer) => {
  const { ch, jets } = w;
  const shot = CUTS.findIndex((c, i) => t < CUTS[i + 1] && t >= c);
  const n = shot < 0 ? 4 : shot;
  const u = t - CUTS[n];
  w.street.visible = n < 2;
  w.yard.visible = n >= 2;
  for (const c of Object.values(ch)) c.root.visible = false;
  const show = (k: string, p: Pose, power = 1) => {
    ch[k].root.visible = true;
    ch[k].applyPose(p);
    jets[k]?.(t, power);
  };
  let cam: Cam;
  let focus: V3 = [0, 0, 0];

  if (n === 0) {
    // the town, already in the air
    show('ginger', fly([[-0.5, 1.7, 3.5, -4], [1, 0.75, 3.75, -1.9], [2.6, -1.0, 3.9, -0.9]], u, 1));
    show('cap', fly([[0.5, -2.7, 1.5, -1.7], [1.5, -0.95, 2.05, -1.2], [2.8, 0.9, 3.4, -1.4]], u, 2.4));
    const gx = curve(u, [[-0.5, 1.05], [1.3, 0.72], [2.6, 0.35]]);
    show('grandma', { ...seated(gx, curve(u, [[-0.5, 0.2], [1.2, 0.75], [2.6, 1.15]]), 0.9, -0.42 + 0.12 * Math.sin(u * 1.4), u), hy: curve(u, [[0, 0.1], [0.9, 0.35], [2.2, 0.15]]) });
    show('kevin', fly([[-0.5, -1.6, 4.6, -4.6], [0.5, -0.95, 2.35, -0.8], [1.3, -0.6, 0.85, 2.2], [1.95, -0.62, 0.35, 5], [2.5, -1.9, 0.9, 8.2]], u, 0));
    cam = { p: [curve(u, [[0, -0.25], [2.5, 0.1]]), curve(u, [[0, 1.35], [2.5, 1.75]]), curve(u, [[0, 8.6], [2.5, 7.7]])], l: [0.05, curve(u, [[0, 2.35], [2.5, 2.55]]), 0], fov: 38 };
  } else if (n === 1) {
    // me, watching one go over, then the look to camera
    const k = curve(u, [[0, -0.75], [0.3, -0.45], [0.62, 0.5], [0.85, 0.62], [1.15, 0.04], [1.6, 0]]);
    const up = curve(u, [[0, -0.34], [0.5, -0.4], [0.85, -0.3], [1.2, 0.1], [1.6, 0.12]]);
    const br = Math.sin(u * 3.4);
    const gust = Math.exp(-(((u - 0.52) / 0.2) ** 2));
    const sag = ease(u, 0.85, 1.3);
    show('me', pose({
      hip: -0.012 - 0.008 * br - 0.02 * gust, twist: k * 0.22, side: 0.07 * gust, lean: 0.07 * sag, hy: k * 0.9, hp: up, hr: 0.05 * gust - 0.06 * sag,
      al: { abd: 0.13 + 0.16 * gust - 0.03 * sag, sw: 0.05 * br, el: 0.2 }, ar: { abd: 0.13 + 0.2 * gust - 0.03 * sag, sw: -0.03 * br, el: 0.2 },
      fl: { z: 0.02, y: 0, p: 0, x: 0.04 }, fr: { z: -0.02, y: 0, p: 0, x: 0.04 },
      face: face({ lx: k * 0.8, ly: up * 1.6, lid: (1.08 - 0.2 * sag) * blink(u, [0.97]), brow: 0.7 - 0.5 * sag, tilt: -0.9 * sag, smile: lerp(0.1, -0.75, sag), open: 0.35 * (1 - ease(u, 0.75, 1)) }),
    }));
    show('kevin', fly([[-0.3, -4.2, 2.7, -1.6], [0.5, 0, 2.95, -1.2], [1.3, 4.6, 3.7, -1.5]], u, 0));
    cam = { p: [0.12, 1.42, curve(u, [[0, 5.7], [0.9, 5.45], [1.6, 4.5]])], l: [0, curve(u, [[0, 1.72], [0.9, 1.7], [1.6, 1.62]]), 0], fov: 36 };
  } else if (n === 2) {
    // two arms: raise, look at one, look at the other, decide
    const a1 = ease(u, 0.02, 0.42), a2 = ease(u, 0.2, 0.6);
    const down = ease(u, 0.92, 1.24);
    const look = curve(u, [[0, 0], [0.3, 0.42], [0.5, 0.45], [0.78, -0.45], [0.92, -0.42], [1.18, 0]]);
    const s = Math.sin(u * 9) * 0.03;
    const A = (a: number) => ({ abd: lerp(0.13, lerp(0.95, 0.5, down), a), sw: lerp(0, lerp(0.55, 0.15, down), a), el: lerp(0.2, lerp(0.95, 2.1, down), a) + s, elz: lerp(0, 0.35 * (1 - down), a) });
    show('me', pose({
      yaw: -0.12, hip: -0.015 - 0.045 * Math.sin(Math.PI * down) + 0.006 * Math.sin(u * 4), twist: look * 0.2, hy: look, hp: lerp(0.02, 0.1, a1) * (1 - down) + 0.04 * Math.sin(Math.PI * down * 2), hr: -look * 0.12,
      al: A(a1), ar: A(a2), fl: { z: 0.03, y: 0, p: 0, x: 0.09 }, fr: { z: -0.03, y: 0, p: 0, x: 0.09 },
      face: face({ lx: look * 2, ly: 0.35 * (1 - down) * a1, lid: (1 - 0.18 * down) * blink(u, [0.63]), brow: lerp(0.5, -0.25, down), tilt: lerp(-0.2, 0.95, down), smile: lerp(-0.1, 0.55, down) }),
    }));
    cam = { p: [curve(u, [[0, 0.35], [1.4, 0]]), 1.5, curve(u, [[0, 4.9], [1.4, 4.25]])], l: [0, 1.55, 0], fov: 35 };
  } else if (n === 3) {
    // training
    const p = run(u + 0.2, ease(u, 0.75, 1.15));
    p.x -= 3.6;
    show('me', p);
    const cx = p.x + curve(u, [[0, 0.5], [2.1, 0.12]]);
    cam = { p: [cx + 0.5, 1.3, curve(u, [[0, 6.1], [2.1, 5.5]])], l: [cx, 1.38, 0], fov: 36, roll: -0.015 };
    focus = [p.x, 0, 0];
  } else {
    // the jump that keeps going
    const J = 0.42;
    const v = Math.max(0, u - J);
    const crouch = ease(u, 0.04, 0.34) * (1 - ease(u, 0.34, 0.5));
    const air = ease(u, J - 0.02, J + 0.25);
    const w0 = TAU * lerp(2.5, 2.5, 0) * (v + 0.05);
    const beat = Math.sin(w0), lagb = Math.sin(w0 - 1.0);
    const climb = curve(u, [[J, 0], [J + 0.22, 0.82], [1.0, 1.6], [1.5, 2.75], [1.95, 3.28], [2.4, 3.42]]);
    // each downstroke lifts him: height answers the arms a quarter beat later
    const y = climb + air * 0.075 * Math.sin(w0 + 2.6);
    const smug = ease(u, 1.5, 1.95);
    const up = { abd: lerp(0.15, lerp(1.45, 0.86, smug) + lerp(0.85, 0.46, smug) * beat, air), sw: lerp(0, -0.95, crouch) * (1 - air), el: lerp(0.25, 0.12, air), elz: air * 0.42 * lagb };
    const kick = 0.1 * Math.sin(w0 * 0.5);
    const tuck = air * lerp(1, 0.55, smug);
    show('me', pose({
      yaw: lerp(0.38, 0, ease(u, 0.5, 1.7)), y, hip: -0.27 * crouch, lean: 0.55 * crouch - 0.05 * air, hp: -0.12 * crouch - 0.2 * air * (1 - smug), hr: 0.03 * lagb * air,
      stretch: 1 - 0.05 * crouch + 0.075 * Math.exp(-(((u - 0.5) / 0.09) ** 2)), al: up, ar: up,
      fl: { z: 0.03 - 0.12 * tuck + kick * air, y: 0.12 * tuck, p: 0.85 * ease(u, J - 0.08, J + 0.05) * (1 - 0.25 * smug), x: 0.05 }, fr: { z: -0.03 - 0.12 * tuck - kick * air, y: 0.2 * tuck, p: 0.8 * ease(u, J - 0.08, J + 0.05) * (1 - 0.25 * smug), x: 0.05 },
      face: face({ tilt: lerp(0.95, -0.1, smug), brow: lerp(-0.2, 0.35, smug), smile: lerp(0, 1, smug), lid: lerp(1, 0.62, smug) * blink(u, [1.72]), open: (1 - smug) * air * (0.45 + 0.35 * beat), ly: -0.3 * air * (1 - smug) }),
    }));
    const see = ease(u, 1.05, 1.6);
    const kx = -1.22, kp = fly([[0, kx, 3.5, -1.9], [3, kx, 3.5, -1.9]], u, 0, 0.35);
    show('kevin', { ...kp, hy: lerp(-0.5, 0.35, see), hp: lerp(0, 0.12, see) - 0.1 * ease(u, 1.5, 2), face: face({ lx: lerp(-0.4, 0.9, see), smile: lerp(0.8, 0, see), open: 0.75 * see, brow: 0.3 + 0.7 * see, lid: 1 + 0.18 * see }) }, 0.8);
    show('grandma', { ...seated(1.24, 3.35, -2.0, -0.4, u), hy: lerp(0.5, -0.3, see), face: face({ lx: lerp(0.4, -0.9, see), smile: lerp(0.8, 0, see), open: 0.6 * see, brow: 0.3 + 0.7 * see, lid: 1 + 0.15 * see }) }, 0.8);
    const cy = curve(u, [[0, 0], [0.45, 0.05], [0.8, 0.75], [1.5, 2.6], [2.0, 3.12], [2.4, 3.25]]);
    cam = { p: [0.1, 1.05 + cy, curve(u, [[0, 5.3], [0.5, 5.5], [1.6, 7.0], [2.4, 6.6]])], l: [0, 1.32 + cy * 0.99, 0], fov: 36 };
    focus = [0, y * 0.6, 0];
  }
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
    w.jets[k]?.(0, k === 'grandma' ? 0.75 : 0.5);
  }
  w.sun.target.position.set(0, 1, 0);
  w.sun.position.set(-4, 11, 9);
  w.camera.fov = 32;
  w.camera.position.set(0, 2.6, 14.2);
  w.camera.lookAt(0, 2.25, 0);
  w.camera.updateProjectionMatrix();
  r.render(w.scene, w.camera);
};
