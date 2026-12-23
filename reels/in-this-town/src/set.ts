// The town: a shop street and a back yard, in the series' colours.
import * as THREE from 'three';
import { block as solid, glow, mat } from './rig';

// buildings are matte, so the glossy characters stand out against them
const block: typeof solid = (p, w, h, d, c, ...rest) => solid(p, w, h, d, typeof c === 'string' ? matte(c) : c, ...rest);

const mattes = new Map<string, THREE.MeshLambertMaterial>();
const matte = (c: string) => {
  if (!mattes.has(c)) mattes.set(c, new THREE.MeshLambertMaterial({ color: c }));
  return mattes.get(c)!;
};

const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 8;
  return t;
};
const rnd = (seed: number) => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

const ground = (g: THREE.Object3D, map: THREE.Texture) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshLambertMaterial({ map }));
  m.rotation.x = -Math.PI / 2;
  m.receiveShadow = true;
  g.add(m);
};
const house = (g: THREE.Object3D, x: number, z: number, w: number, h: number, c: string, roof = '#8E3B2C') => {
  block(g, w, h, 3, c, x, h / 2, z - 1.5, 0.12);
  block(g, w + 0.5, 0.4, 3.5, roof, x, h + 0.18, z - 1.5, 0.08);
  for (const s of [-1, 1]) {
    block(g, w * 0.23, h * 0.25, 0.08, '#FFFFFF', x + s * w * 0.25, h * 0.66, z + 0.01, 0.03);
    block(g, w * 0.19, h * 0.21, 0.08, mat('#A9DBF7', 0.15), x + s * w * 0.25, h * 0.66, z + 0.03, 0.02);
  }
};
const tree = (g: THREE.Object3D, x: number, z: number, s = 1) => {
  const t = new THREE.Group();
  t.position.set(x, 0, z);
  t.scale.setScalar(s);
  block(t, 0.28, 1.5, 0.28, '#74401F', 0, 0.75, 0, 0.06);
  block(t, 1.5, 0.8, 1.3, '#2F9A3D', 0, 1.75, 0, 0.16);
  block(t, 1.05, 0.7, 0.95, '#3BB04A', 0, 2.35, 0, 0.16);
  g.add(t);
};
const cloud = (g: THREE.Object3D, x: number, y: number, z: number, s: number) => {
  const c = new THREE.Group();
  c.position.set(x, y, z);
  c.scale.setScalar(s);
  const m = new THREE.MeshStandardMaterial({ color: '#FFFFFF', roughness: 1, emissive: '#C9E3F8', emissiveIntensity: 0.45 });
  for (const [a, b, w, h] of [[0, 0, 2.6, 0.7], [-0.4, 0.45, 1.2, 0.7], [0.55, 0.35, 1, 0.55]]) block(c, w, h, 0.9, m, a, b, 0, 0.24).castShadow = false;
  g.add(c);
};

export const buildStreet = () => {
  const g = new THREE.Group();
  const r = rnd(7);
  ground(g, tex(512, 512, (c) => {
    c.fillStyle = '#DAD3C6';
    c.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
      const v = 214 + r() * 16;
      c.fillStyle = `rgb(${v},${v - 5},${v - 15})`;
      c.fillRect(x * 64 + 1.5, y * 64 + 1.5, 61, 61);
    }
  }, 18, 18));
  // the jetpack shop
  block(g, 6.4, 5.4, 3, '#1D2340', 1.5, 2.7, -5, 0.14);
  block(g, 5, 2.2, 0.1, mat('#A8D8F2', 0.12, '#7FC4EA', 0.35), 1.5, 1.45, -3.48, 0.04);
  for (let i = 0; i < 12; i++) block(g, 0.5, 0.09, 1.1, i % 2 ? '#FFFFFF' : '#EF4260', -1.25 + i * 0.5, 2.92, -3.05, 0.03).rotation.x = 0.42;
  const neon = new THREE.MeshBasicMaterial({ color: '#7CFFC0' });
  const line = (pts: number[][], closed = false) => {
    const v = closed ? [...pts, pts[0]] : pts;
    for (let i = 1; i < v.length; i++) {
      const [ax, ay] = v[i - 1], [bx, by] = v[i];
      const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, Math.hypot(bx - ax, by - ay), 4, 10), neon);
      m.position.set(1.5 + (ax + bx) / 2, 4.2 + (ay + by) / 2, -3.42);
      m.rotation.z = Math.atan2(by - ay, bx - ax) - Math.PI / 2;
      g.add(m);
    }
  };
  line([[-0.42, -0.35], [-0.42, 0.3], [-0.24, 0.55], [-0.06, 0.3], [-0.06, -0.35]], true);
  line([[0.42, -0.35], [0.42, 0.3], [0.24, 0.55], [0.06, 0.3], [0.06, -0.35]], true);
  for (const s of [-1, 1]) line([[s * 0.36, -0.42], [s * 0.24, -0.75], [s * 0.12, -0.42]]);
  const n = glow('#1FE08A', 3.4);
  n.position.set(1.5, 4.15, -3.35);
  g.add(n);
  house(g, -5.2, -4, 5.4, 4.4, '#F3BC2C', '#F2EFE8');
  house(g, 8.2, -4, 5.4, 4.8, '#7CCB72', '#F2EFE8');
  house(g, -11.5, -5, 5.5, 5.2, '#6FB1F0');
  house(g, 14.5, -5, 5.5, 5, '#F27F92');
  tree(g, -2.75, -2.7, 0.95);
  tree(g, 5.6, -2.5, 1.05);
  for (const x of [-1.7, 4.75]) {
    block(g, 0.12, 3, 0.12, '#20242F', x, 1.5, -2.3, 0.04);
    block(g, 0.4, 0.42, 0.4, mat('#FFFFFF', 0.3, '#FFF2CC', 0.7), x, 3.15, -2.3, 0.1);
  }
  const col = ['#F2B51D', '#2470E0', '#22A046', '#E8394A'];
  for (let i = 0; i < 22; i++) {
    const u = i / 21;
    const m = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.36, 4), mat(col[i % 4]));
    m.position.set(-6 + u * 14, 5.2 - Math.sin(u * Math.PI * 3) ** 2 * 0.45, -2.6);
    m.rotation.x = Math.PI;
    g.add(m);
  }
  cloud(g, -6, 9, -20, 1.6); cloud(g, 5, 11, -22, 2); cloud(g, 13, 8, -20, 1.5);
  return g;
};

export const buildYard = () => {
  const g = new THREE.Group();
  const r = rnd(11);
  ground(g, tex(512, 512, (c) => {
    c.fillStyle = '#58B552';
    c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 1500; i++) {
      c.fillStyle = r() > 0.5 ? 'rgba(122,208,104,.4)' : 'rgba(52,140,62,.3)';
      c.fillRect(r() * 512, r() * 512, 7 + r() * 12, 4 + r() * 7);
    }
  }, 14, 14));
  for (let i = 0; i < 74; i++) block(g, 0.2, 1.15, 0.07, '#FAF7F0', -14 + i * 0.4, 0.58, -2.2, 0.03);
  for (const y of [0.35, 0.82]) block(g, 30, 0.12, 0.05, '#EFEBE2', 0.6, y, -2.27, 0.02);
  // tufts break up the flat lawn
  const blade = new THREE.InstancedMesh(new THREE.ConeGeometry(0.028, 0.17, 4), new THREE.MeshLambertMaterial({ color: '#4FAE4B' }), 1100);
  const o = new THREE.Object3D();
  for (let i = 0; i < 1100; i++) {
    const a = Math.floor(i / 4), q = rnd(a * 97 + 13);
    q();
    o.position.set(-9 + q() * 18 + (i % 4) * 0.035, 0.07, -2 + q() * 5.5 + ((i * 7) % 4) * 0.02);
    o.rotation.set((i % 3) * 0.16 - 0.16, i, (i % 4) * 0.22 - 0.33);
    o.scale.setScalar(0.7 + q() * 0.6);
    o.updateMatrix();
    blade.setMatrixAt(i, o.matrix);
  }
  blade.receiveShadow = true;
  g.add(blade);
  // a second row of roofs, for when the camera goes up
  ['#F3BC2C', '#6FB1F0', '#F27F92', '#7CCB72', '#B78BEA', '#F3BC2C', '#6FB1F0'].forEach((c, i) => house(g, -19 + i * 6.3, -13 - (i % 2) * 1.2, 4.8, 3.2 + (i % 3) * 0.5, c, i % 2 ? '#8E3B2C' : '#46618C'));
  const cs = ['#6FB1F0', '#F27F92', '#B78BEA', '#F3BC2C', '#7CCB72', '#F27F92'];
  cs.forEach((c, i) => house(g, -13 + i * 5.7, -4.4 - (i % 2) * 0.6, 4.6, 3 + (i % 3) * 0.35, c));
  tree(g, -4.4, -3.1, 1.05); tree(g, 7.3, -3.2, 1.2);
  cloud(g, -5, 7.5, -16, 1.3); cloud(g, 3.4, 9.6, -18, 1.5); cloud(g, -1.8, 12.5, -17, 1.1); cloud(g, 9, 8, -17, 1.4);
  return g;
};
