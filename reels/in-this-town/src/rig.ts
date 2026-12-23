// The "In this town" cast: rounded-block characters with solved knees and planted feet.
// A character is built once (buildCharacter) and posed from plain numbers every frame (applyPose).
// Units: a character is about 2.1 tall, faces +z, and stands on y = 0. Angles are radians.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

export type Hair = 'curls' | 'spikes' | 'granny' | 'cap' | 'swoop' | 'afro' | 'bun' | 'mayor';
export type Look = {
  name: string;
  skin: string;
  hair: Hair;
  hairColor: string;
  top: string;
  sleeve?: 'long' | 'short';
  bottom: string;
  shorts?: boolean;
  shoe: string;
  slippers?: boolean;
  glasses?: boolean;
  moustache?: boolean;
  hoodie?: boolean;
  stripe?: boolean;
  chain?: boolean;
  scale?: number;
};

export const CAST: Record<string, Look> = {
  me: { name: 'ME', skin: '#EBC7A4', hair: 'curls', hairColor: '#17161A', top: '#14A3A3', sleeve: 'long', bottom: '#22262F', shorts: true, shoe: '#FF7A12', slippers: true, hoodie: true },
  kevin: { name: 'KEVIN', skin: '#F0CBA8', hair: 'spikes', hairColor: '#EBCB55', top: '#6B2FD0', bottom: '#6B2FD0', shoe: '#0E5A38', stripe: true },
  grandma: { name: 'GRANDMA', skin: '#F2CDB0', hair: 'granny', hairColor: '#C3CAD6', top: '#F490BE', bottom: '#A97BEA', shoe: '#FF9CCB', glasses: true, scale: 0.9 },
  cap: { name: 'CAP KID', skin: '#A8683C', hair: 'cap', hairColor: '#1E5BD6', top: '#4FBF3E', bottom: '#22262F', shoe: '#E8703A' },
  ginger: { name: 'GINGER', skin: '#F1C6A4', hair: 'swoop', hairColor: '#D9571E', top: '#3F97EE', bottom: '#1E3B33', shoe: '#EAD94C' },
  afro: { name: 'BIG T', skin: '#74421F', hair: 'afro', hairColor: '#1B1412', top: '#F2BE22', bottom: '#1D55D8', shoe: '#F0405A', scale: 1.06 },
  bun: { name: 'BUN GIRL', skin: '#EDBF9B', hair: 'bun', hairColor: '#5E3018', top: '#F5F3EF', bottom: '#DE3A34', shoe: '#8A4FE0' },
  mayor: { name: 'THE MAYOR', skin: '#EFC5A0', hair: 'mayor', hairColor: '#6C7480', top: '#DB2424', sleeve: 'long', bottom: '#DB2424', shoe: '#3B2417', moustache: true, chain: true, scale: 1.05 },
};

export type Arm = { abd: number; sw: number; el: number; elz?: number };
/** z, y: where the flat sole would sit (z ahead of the hips). p > 0 rolls up onto the ball, p < 0 back onto the heel.
 *  x moves the foot outward, toe bends the front of the shoe back up so it stays flat while the heel lifts */
export type Foot = { z: number; y: number; p: number; x?: number; toe?: number };
export type Face = { lx: number; ly: number; lid: number; brow: number; tilt: number; smile: number; open: number };
/** what hair, strings and cheeks feel: the body's own speed a moment ago */
export type Drag = { v: number; f: number };
export type Pose = {
  x: number; y: number; z: number; yaw: number; pitch: number; roll: number;
  hip: number; // pelvis height offset (negative crouches; the knees solve themselves)
  lean: number; twist: number; side: number;
  sx: number; hyaw: number; // pelvis: sideways weight shift and turn, the feet stay where they are
  br: number; // breath, -1..1
  hy: number; hp: number; hr: number;
  al: Arm; ar: Arm; fl: Foot; fr: Foot; face: Face;
  stretch: number;
};
export const face = (f: Partial<Face> = {}): Face => ({ lx: 0, ly: 0, lid: 1, brow: 0, tilt: 0, smile: 0.3, open: 0, ...f });
export const pose = (p: Partial<Pose> = {}): Pose => ({
  x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, hip: 0, lean: 0, twist: 0, side: 0, sx: 0, hyaw: 0, br: 0, hy: 0, hp: 0, hr: 0,
  al: { abd: 0.12, sw: 0, el: 0.18 }, ar: { abd: 0.12, sw: 0, el: 0.18 },
  fl: { z: 0, y: 0, p: 0 }, fr: { z: 0, y: 0, p: 0 }, face: face(), stretch: 1, ...p,
});

const geo = new Map<string, THREE.BufferGeometry>();
const rbox = (w: number, h: number, d: number, r = 0.05) => {
  const k = [w, h, d, r].join();
  if (!geo.has(k)) geo.set(k, new RoundedBoxGeometry(w, h, d, 5, Math.min(r, Math.min(w, h, d) / 2 - 0.001)));
  return geo.get(k)!;
};
const mats = new Map<string, THREE.MeshStandardMaterial>();
export const mat = (c: string, rough = 0.36, emissive?: string, ei = 1) => {
  const k = [c, rough, emissive, ei].join();
  if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: 0, ...(emissive ? { emissive, emissiveIntensity: ei } : {}) }));
  return mats.get(k)!;
};
export const block = (parent: THREE.Object3D, w: number, h: number, d: number, c: string | THREE.Material, x = 0, y = 0, z = 0, r = 0.05) => {
  const m = new THREE.Mesh(rbox(w, h, d, r), typeof c === 'string' ? mat(c) : c);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
};
const ball = (parent: THREE.Object3D, r: number, c: string, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 18), mat(c));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
};
const grp = (parent: THREE.Object3D, x = 0, y = 0, z = 0) => {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);
  return g;
};

const THIGH = 0.35;
const SHIN = 0.34;
const ANKLE = 0.15;
export const BALL = 0.17; // where the shoe bends, ahead of the ankle
export const HEEL = -0.15;
const HIP = ANKLE + (THIGH + SHIN) * 0.992;

const buildHair = (head: THREE.Group, l: Look) => {
  const top = grp(head, 0, 0.44, 0);
  const c = l.hairColor;
  const side = (h = 0.17) => {
    for (const s of [-1, 1]) block(head, 0.05, h, 0.13, c, s * 0.232, 0.33, 0.055, 0.02);
  };
  const back = (h = 0.3, y = 0.31) => block(head, 0.47, h, 0.1, c, 0, y, -0.18, 0.045);
  if (l.hair === 'curls') {
    block(head, 0.49, 0.15, 0.45, c, 0, 0.475, -0.01, 0.06);
    back(); side();
    const spots: [number, number, number, number, number][] = [
      [-0.16, 0.47, 0.2, 0.13, 0.3], [-0.03, 0.5, 0.215, 0.14, -0.2], [0.11, 0.47, 0.205, 0.13, 0.25], [0.2, 0.5, 0.12, 0.13, -0.3],
      [-0.2, 0.53, 0.08, 0.14, 0.2], [-0.08, 0.57, 0.09, 0.15, 0.4], [0.07, 0.58, 0.08, 0.15, -0.25], [0.17, 0.55, -0.03, 0.14, 0.3],
      [-0.16, 0.56, -0.08, 0.15, -0.3], [0.0, 0.6, -0.07, 0.15, 0.2], [0.1, 0.55, -0.17, 0.14, 0.1], [-0.08, 0.54, -0.18, 0.14, -0.2],
      [-0.23, 0.44, -0.08, 0.12, 0.1], [0.23, 0.44, -0.08, 0.12, -0.1],
    ];
    for (const [x, y, z, s, r] of spots) block(top, s, s, s, c, x, y - 0.44, z, 0.038).rotation.set(r, r * 1.3, r * 0.8);
  } else if (l.hair === 'spikes') {
    block(head, 0.49, 0.12, 0.45, c, 0, 0.465, 0, 0.05);
    back(); side(0.2);
    for (let i = 0; i < 9; i++) {
      const a = (i / 8 - 0.5) * 2;
      const m = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.24 - Math.abs(a) * 0.07, 6), mat(c));
      m.position.set(a * 0.19, 0.16 - Math.abs(a) * 0.04, i % 2 ? 0.08 : -0.06);
      m.rotation.set(i % 2 ? 0.2 : -0.2, 0, -a * 0.6);
      m.castShadow = true;
      top.add(m);
    }
  } else if (l.hair === 'granny' || l.hair === 'bun') {
    block(head, 0.49, 0.13, 0.45, c, 0, 0.47, 0, 0.06);
    block(head, 0.43, 0.08, 0.08, c, 0, 0.44, 0.2, 0.038);
    back(0.32); side(0.2);
    ball(top, 0.115, c, 0, 0.16, l.hair === 'granny' ? -0.05 : -0.1);
  } else if (l.hair === 'cap') {
    block(head, 0.49, 0.17, 0.46, c, 0, 0.485, -0.005, 0.07);
    block(head, 0.4, 0.035, 0.24, c, 0, 0.43, 0.3, 0.017).rotation.x = 0.12;
    ball(head, 0.025, c, 0, 0.575, 0);
    for (const s of [-1, 1]) block(head, 0.04, 0.13, 0.13, '#1B1412', s * 0.23, 0.34, 0.03, 0.015);
    block(head, 0.45, 0.16, 0.08, '#1B1412', 0, 0.34, -0.185, 0.03);
  } else if (l.hair === 'swoop') {
    block(head, 0.5, 0.14, 0.46, c, 0, 0.475, 0, 0.06);
    block(head, 0.3, 0.11, 0.13, c, -0.09, 0.46, 0.2, 0.05).rotation.z = 0.22;
    block(head, 0.2, 0.09, 0.11, c, 0.14, 0.475, 0.2, 0.04).rotation.z = -0.3;
    back(); side(0.2);
  } else if (l.hair === 'afro') {
    block(head, 0.58, 0.3, 0.54, c, 0, 0.53, -0.03, 0.13);
    block(head, 0.55, 0.28, 0.3, c, 0, 0.36, -0.15, 0.1);
  } else {
    block(head, 0.49, 0.12, 0.45, c, 0, 0.465, 0, 0.05);
    block(head, 0.42, 0.1, 0.14, c, 0.04, 0.5, 0.17, 0.045).rotation.z = 0.12;
    back(); side(0.2);
  }
  return top;
};

const drawFace = (g: CanvasRenderingContext2D, f: Face, l: Look) => {
  const S = 256;
  g.setTransform(2, 0, 0, 2, 0, 0);
  g.clearRect(0, 0, S, S);
  g.lineCap = 'round';
  const dark = '#17130F';
  for (const s of [-1, 1]) {
    const ex = S / 2 + s * 51;
    const ey = 112;
    const o = Math.max(0, Math.min(1.2, f.lid));
    if (o > 0.12) {
      g.save();
      g.beginPath();
      g.ellipse(ex, ey, 22, 29 * o, 0, 0, Math.PI * 2);
      g.fillStyle = '#FFFFFF';
      g.fill();
      g.clip();
      g.beginPath();
      g.ellipse(ex + f.lx * 11, ey + f.ly * 13, 15, 20, 0, 0, Math.PI * 2);
      g.fillStyle = dark;
      g.fill();
      g.beginPath();
      g.arc(ex + f.lx * 11 + 5, ey + f.ly * 13 - 8, 5.5, 0, Math.PI * 2);
      g.fillStyle = '#FFFFFF';
      g.fill();
      g.restore();
      g.beginPath();
      g.ellipse(ex, ey, 22, 29 * o, 0, Math.PI * 1.08, Math.PI * 1.92);
      g.strokeStyle = dark;
      g.lineWidth = 6;
      g.stroke();
    } else {
      g.beginPath();
      g.moveTo(ex - 20, ey + 2);
      g.quadraticCurveTo(ex, ey + 9, ex + 20, ey + 2);
      g.strokeStyle = dark;
      g.lineWidth = 6;
      g.stroke();
    }
    // tilt > 0 is determined (inner ends down), < 0 worried
    const by = ey - 46 - f.brow * 14;
    g.beginPath();
    g.moveTo(ex - s * 21, by + f.tilt * 12);
    g.lineTo(ex + s * 21, by - f.tilt * 9);
    g.strokeStyle = l.hair === 'cap' ? '#1B1412' : l.hairColor;
    g.lineWidth = 9;
    g.stroke();
  }
  const my = 196;
  if (f.open > 0.06) {
    g.beginPath();
    g.ellipse(S / 2, my, 17 + 8 * Math.max(0, f.smile), 5 + 21 * f.open, 0, 0, Math.PI * 2);
    g.fillStyle = '#4A1518';
    g.fill();
    g.save();
    g.clip();
    g.beginPath();
    g.ellipse(S / 2, my + 5 + 20 * f.open, 14, 11, 0, 0, Math.PI * 2);
    g.fillStyle = '#E86A6A';
    g.fill();
    g.fillStyle = '#FFFFFF';
    g.fillRect(S / 2 - 30, my - 30, 60, 30 - 5 - 21 * f.open + 6 + 5 * f.open);
    g.restore();
  } else {
    g.beginPath();
    g.moveTo(S / 2 - 24, my - f.smile * 7);
    g.quadraticCurveTo(S / 2, my + f.smile * 17, S / 2 + 24, my - f.smile * 7);
    g.strokeStyle = dark;
    g.lineWidth = 6.5;
    g.stroke();
  }
};

export type Character = ReturnType<typeof buildCharacter>;
export const buildCharacter = (key: string) => {
  const l = CAST[key];
  const root = new THREE.Group();
  const body = grp(root);
  const hips = grp(body, 0, HIP, 0);
  const pelvis = grp(hips);
  block(pelvis, 0.47, 0.2, 0.28, l.bottom, 0, 0.05, 0, 0.06);
  const torso = grp(pelvis, 0, 0.13, 0);
  block(torso, 0.5, 0.12, 0.3, l.top, 0, 0.06, 0, 0.05);
  const chest = block(torso, 0.53, 0.42, 0.31, l.top, 0, 0.31, 0, 0.08);
  const strings: THREE.Group[] = [];
  if (l.hoodie) {
    block(torso, 0.4, 0.12, 0.13, l.top, 0, 0.5, -0.14, 0.06);
    block(torso, 0.32, 0.11, 0.03, '#0F8F90', 0, 0.17, 0.155, 0.014);
    for (const s of [-1, 1]) {
      const st = grp(torso, s * 0.055, 0.48, 0.166);
      block(st, 0.016, 0.16, 0.014, '#FFFFFF', 0, -0.08, 0, 0.006);
      strings.push(st);
    }
  }
  if (l.stripe) block(torso, 0.538, 0.035, 0.318, '#FFFFFF', 0, 0.4, 0, 0.015);
  if (l.chain) {
    const c = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.022, 10, 32, Math.PI), new THREE.MeshStandardMaterial({ color: '#E9B322', metalness: 0.6, roughness: 0.3 }));
    c.position.set(0, 0.42, 0.165);
    c.rotation.z = Math.PI;
    torso.add(c);
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.025, 24), c.material);
    d.position.set(0, 0.26, 0.17);
    d.rotation.x = Math.PI / 2;
    torso.add(d);
  }
  block(torso, 0.17, 0.12, 0.17, l.skin, 0, 0.55, 0, 0.05);
  const head = grp(torso, 0, 0.58, 0);
  block(head, 0.45, 0.46, 0.41, l.skin, 0, 0.26, 0, 0.095);
  block(head, 0.055, 0.05, 0.05, l.skin, 0, 0.225, 0.21, 0.02);
  for (const s of [-1, 1]) block(head, 0.04, 0.1, 0.08, l.skin, s * 0.235, 0.24, -0.03, 0.018);
  const hair = buildHair(head, l);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const g2 = canvas.getContext('2d')!;
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const fm = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.4), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 1, envMapIntensity: 0.6, polygonOffset: true, polygonOffsetFactor: -2 }));
  fm.position.set(0, 0.265, 0.2065);
  head.add(fm);
  if (l.glasses) {
    const gm = new THREE.MeshStandardMaterial({ color: '#C9962B', metalness: 0.5, roughness: 0.3 });
    for (const s of [-1, 1]) {
      const t = new THREE.Mesh(new THREE.TorusGeometry(0.069, 0.012, 10, 36), gm);
      t.position.set(s * 0.082, 0.29, 0.232);
      head.add(t);
    }
  }
  if (l.moustache) for (const s of [-1, 1]) block(head, 0.09, 0.035, 0.03, '#4B4F57', s * 0.042, 0.19, 0.213, 0.015).rotation.z = -s * 0.25;

  const arm = (s: number) => {
    const sh = grp(torso, s * 0.315, 0.44, 0);
    sh.rotation.order = 'ZXY';
    ball(sh, 0.098, l.top);
    block(sh, 0.165, 0.27, 0.17, l.top, 0, -0.14, 0, 0.055);
    const el = grp(sh, 0, -0.285, 0);
    el.rotation.order = 'ZXY';
    const lower = l.sleeve === 'long' ? l.top : l.skin;
    ball(el, 0.07, lower);
    block(el, 0.145, 0.24, 0.15, lower, 0, -0.13, 0, 0.05);
    block(el, 0.13, 0.13, 0.13, l.skin, 0, -0.295, 0, 0.055);
    block(el, 0.05, 0.085, 0.06, l.skin, -s * 0.055, -0.275, 0.05, 0.022);
    return { sh, el };
  };
  const leg = (s: number) => {
    const th = grp(hips, s * 0.125, 0, 0);
    th.rotation.order = 'ZXY';
    block(th, 0.215, THIGH - 0.02, 0.235, l.bottom, 0, -THIGH / 2 + 0.01, 0, 0.06);
    const kn = grp(th, 0, -THIGH, 0);
    const lower = l.shorts ? l.skin : l.bottom;
    ball(kn, 0.088, lower);
    block(kn, 0.175, SHIN, 0.19, lower, 0, -SHIN / 2, 0, 0.055);
    const an = grp(kn, 0, -SHIN, 0);
    const to = grp(an, 0, -ANKLE, BALL);
    if (l.slippers) {
      block(an, 0.235, 0.05, 0.345, '#F3EFE8', 0, -0.125, 0.022, 0.022);
      block(to, 0.235, 0.05, 0.15, '#F3EFE8', 0, 0.025, 0.06, 0.022);
      block(an, 0.225, 0.045, 0.33, l.shoe, 0, -0.085, 0.022, 0.02);
      block(an, 0.23, 0.12, 0.17, l.shoe, 0, -0.03, 0.1, 0.055);
      block(to, 0.226, 0.1, 0.155, l.shoe, 0, 0.09, 0.045, 0.045);
      ball(an, 0.052, '#FFBE6B', 0, 0.04, 0.13);
    } else {
      block(an, 0.24, 0.065, 0.36, '#FAFAFA', 0, -0.117, 0.02, 0.03);
      block(to, 0.24, 0.065, 0.165, '#FAFAFA', 0, 0.033, 0.055, 0.03);
      block(an, 0.225, 0.13, 0.34, l.shoe, 0, -0.045, 0.02, 0.06);
      block(to, 0.222, 0.11, 0.17, l.shoe, 0, 0.095, 0.035, 0.05);
      for (let i = 0; i < 3; i++) block(an, 0.12, 0.014, 0.022, '#FAFAFA', 0, 0.022 - i * 0.004, 0.05 + i * 0.045, 0.006);
    }
    return { th, kn, an, to };
  };
  // the rig's own left is +x (it faces +z)
  const L = arm(1), R = arm(-1), LL = leg(1), LR = leg(-1);
  root.scale.setScalar(l.scale ?? 1);

  const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
  let miss = 0;
  const solve = (j: ReturnType<typeof leg>, f: Foot, p: Pose, s: number) => {
    // roll the sole about whichever edge is on the ground, so that edge never slides
    const c = Math.cos(f.p), n = Math.sin(f.p), piv = f.p > 0 ? BALL : HEEL;
    v.set(s * (0.125 + (f.x ?? 0.015)) - p.sx, f.y + ANKLE * c + piv * n - (HIP + p.hip), f.z + piv + ANKLE * n - piv * c);
    v.applyAxisAngle(Y, -p.hyaw);
    const dx = v.x - s * 0.125, down = Math.hypot(dx, v.y), th = Math.atan2(dx, -v.y);
    const want = Math.hypot(v.z, down);
    const d = Math.min(THIGH + SHIN - 0.0015, Math.max(0.24, want));
    miss = Math.max(miss, want - d);
    const phi = Math.atan2(v.z, down);
    const a = Math.acos((THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d));
    const k = Math.PI - Math.acos((THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN));
    j.th.rotation.set(-(phi + a), 0, th);
    j.kn.rotation.x = k;
    // the shoe keeps its own angle in the world, whatever the leg above it does
    q1.setFromEuler(e.set(k - phi - a, 0, th, 'ZXY')).invert();
    j.an.quaternion.copy(q1.multiply(q2.setFromEuler(e.set(f.p, -p.hyaw, 0, 'YXZ'))));
    // near the ground the toe bends as much as it must to stay out of it
    j.to.rotation.x = -Math.max(f.toe ?? 0, f.p - Math.asin(Math.min(1, Math.max(0, p.y + f.y) / 0.14)));
  };
  let last = '';
  const applyPose = (p: Pose, g: Drag = { v: 0, f: 0 }) => {
    miss = 0;
    root.position.set(p.x, p.y, p.z);
    root.rotation.set(p.pitch, p.yaw, p.roll, 'YXZ');
    body.scale.set(1 / Math.sqrt(p.stretch), p.stretch, 1 / Math.sqrt(p.stretch));
    hips.position.set(p.sx, HIP + p.hip, 0);
    hips.rotation.y = p.hyaw;
    chest.scale.set(1 + 0.012 * p.br, 1 + 0.01 * p.br, 1 + 0.035 * p.br);
    const dv = Math.max(-1, Math.min(1, g.v / 4)), df = Math.max(-1, Math.min(1, g.f / 5));
    hair.scale.set(1 + 0.05 * dv, 1 - 0.2 * dv, 1 + 0.05 * dv);
    hair.rotation.x = -0.16 * df;
    strings.forEach((q, i) => q.rotation.set(-Math.max(0, 0.75 * -dv + 0.3 * Math.abs(df) + p.lean * 0.9), 0, 0.14 * p.twist + (i ? 0.03 : -0.03)));
    pelvis.rotation.set(p.lean * 0.35, -p.twist * 0.5, p.side * 0.5);
    torso.rotation.set(p.lean * 0.65, p.twist, p.side * 0.5);
    torso.position.y = 0.13 + 0.006 * p.br;
    head.rotation.set(p.hp - p.lean * 0.7, p.hy - p.twist * 0.6, p.hr, 'YXZ');
    for (const [j, a, s] of [[L, p.al, 1], [R, p.ar, -1]] as const) {
      j.sh.rotation.set(-a.sw, 0, s * a.abd);
      j.el.rotation.set(-a.el, 0, s * (a.elz ?? 0));
    }
    solve(LL, p.fl, p, 1);
    solve(LR, p.fr, p, -1);
    const k = JSON.stringify(p.face);
    if (k !== last) {
      drawFace(g2, p.face, l);
      tex.needsUpdate = true;
      last = k;
    }
  };
  applyPose(pose());
  return { root, torso, hips, head, applyPose, look: l, joints: { L, R, LL, LR }, reach: () => miss };
};

// ---- jetpacks ------------------------------------------------------------------------------------------------------
let glowTex: THREE.CanvasTexture | null = null;
export const glow = (color: string, size: number) => {
  if (!glowTex) {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d')!;
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,255,255,1)');
    r.addColorStop(0.35, 'rgba(255,255,255,.38)');
    r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r;
    g.fillRect(0, 0, 128, 128);
    glowTex = new THREE.CanvasTexture(c);
  }
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.7 }));
  s.scale.setScalar(size);
  return s;
};
const flame = (parent: THREE.Object3D, x: number, y: number, z: number, size = 1) => {
  const g = grp(parent, x, y, z);
  const cone = (r: number, h: number, c: string, o: number) => {
    const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 20, 1, true), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false }));
    m.rotation.x = Math.PI;
    m.position.y = -h / 2;
    g.add(m);
  };
  cone(0.095 * size, 0.72 * size, '#FF7A1A', 0.75);
  cone(0.062 * size, 0.46 * size, '#FFD23E', 0.9);
  cone(0.03 * size, 0.2 * size, '#FFFFFF', 1);
  const gl = glow('#FF9A3C', 0.55 * size);
  gl.position.y = -0.12;
  g.add(gl);
  // two unrelated slow waves: a flicker without a pop
  return (t: number, power = 1) => g.scale.set(1, power * (1 + 0.13 * Math.sin(t * 31 + x * 9) + 0.09 * Math.sin(t * 47 + x * 5)), 1);
};
export const addJetpack = (c: Character, color: string) => {
  const g = grp(c.torso, 0, 0.29, -0.25);
  block(g, 0.2, 0.32, 0.12, '#D8DCE4', 0, 0, 0.03, 0.04);
  const fs = [-1, 1].map((s) => {
    block(g, 0.19, 0.44, 0.19, color, s * 0.15, 0, -0.02, 0.085);
    block(g, 0.195, 0.05, 0.195, '#FFFFFF', s * 0.15, 0.06, -0.02, 0.02);
    ball(g, 0.075, '#FFCE2E', s * 0.15, 0.2, -0.02);
    block(g, 0.13, 0.08, 0.13, '#3A3F4B', s * 0.15, -0.24, -0.02, 0.03);
    return flame(g, s * 0.15, -0.27, -0.02);
  });
  for (const s of [-1, 1]) block(c.torso, 0.055, 0.44, 0.33, '#3A3F4B', s * 0.17, 0.3, 0.002, 0.02);
  return (t: number, power = 1) => fs.forEach((f, i) => f(t + i * 0.37, power));
};
export const addRocketChair = (c: Character) => {
  const g = grp(c.root, 0, 0, 0);
  const red = '#B3203B';
  block(g, 0.74, 0.18, 0.66, red, 0, 0.6, 0.08, 0.08);
  block(g, 0.74, 0.86, 0.17, red, 0, 1.02, -0.27, 0.08);
  for (const s of [-1, 1]) {
    block(g, 0.15, 0.3, 0.62, red, s * 0.42, 0.79, 0.08, 0.07);
    block(g, 0.17, 0.05, 0.64, '#E9B322', s * 0.42, 0.95, 0.08, 0.022);
  }
  block(g, 0.6, 0.12, 0.5, '#3A3F4B', 0, 0.47, 0.05, 0.05);
  const fs = [[-0.2, -0.1], [0.2, -0.1], [-0.2, 0.2], [0.2, 0.2]].map(([x, z]) => flame(g, x, 0.42, z, 1.15));
  return (t: number, power = 1) => fs.forEach((f, i) => f(t + i * 0.21, power));
};
