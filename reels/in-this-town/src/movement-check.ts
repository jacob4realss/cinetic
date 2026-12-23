// Measures the movement without drawing it: do planted feet stay put, does anything go through the ground, does a joint snap?
// Run through reels/in-this-town/render.sh <project> check
(globalThis as any).document = { createElement: () => ({ width: 0, height: 0, getContext: () => new Proxy({}, { get: (_t, k) => (String(k).startsWith('create') ? () => ({ addColorStop() {} }) : () => {}), set: () => true }) }) };
import * as THREE from 'three';
import { buildCharacter } from './rig';
import { HERO, CUTS } from './scenes';
const c = buildCharacter('me'), F = 240;
for (const n of [1, 2, 3, 4, 5]) {
  const T = CUTS[n + 1] - CUTS[n]; let slide = 0, at = 0, low = 9, miss = 0, mt = 0; const hist: number[][] = [];
  const prev: any = {}; 
  for (let i = 0; i <= T * F; i++) {
    const u = i / F; c.applyPose(HERO[n](u)); c.root.updateMatrixWorld(true);
    if (c.reach() > miss) { miss = c.reach(); mt = u; }
    for (const [k, l] of [['L', c.joints.LL], ['R', c.joints.LR]] as const) {
      const b = l.an.localToWorld(new THREE.Vector3(0, -0.15, 0.17)), h = l.an.localToWorld(new THREE.Vector3(0, -0.15, -0.15));
      const toe = l.to.localToWorld(new THREE.Vector3(0, 0, 0.13)); low = Math.min(low, b.y, h.y, toe.y);
      const p = prev[k]; if (p) { let s = 9; if (b.y < 0.0015 && p.b.y < 0.0015) s = Math.min(s, b.distanceTo(p.b) * F); if (h.y < 0.0015 && p.h.y < 0.0015) s = Math.min(s, h.distanceTo(p.h) * F); if (s < 9 && s > slide) { slide = s; at = u; } }
      prev[k] = { b, h };
    }
    const j = c.joints; hist.push([j.LL.th.rotation.x, j.LL.kn.rotation.x, j.LR.th.rotation.x, j.LR.kn.rotation.x, j.L.sh.rotation.x, j.L.sh.rotation.z, j.L.el.rotation.x, j.R.sh.rotation.x, j.R.el.rotation.x, c.head.rotation.x, c.head.rotation.y, c.torso.rotation.x, c.hips.position.y * 2 + c.root.position.y * 2]);
  }
  const names = 'thighL kneeL thighR kneeR shSwing shLift elbowL shR elbowR headX headY torso height'.split(' ');
  // a snap: a jump in angular speed between neighbouring 1/60 s
  const s = F / 60, bad: string[] = [];
  names.forEach((nm, k) => { let m = 0, mt = 0; for (let i = s; i < hist.length - s; i++) { const a = Math.abs(hist[i + s][k] - 2 * hist[i][k] + hist[i - s][k]); if (a > m) { m = a; mt = i / F; } } if (m > 0.13) bad.push(`${nm} ${m.toFixed(2)}@${mt.toFixed(2)}`); });
  console.log(`shot ${n}: planted-foot slide ${slide.toFixed(3)}/s @${at.toFixed(2)} | lowest sole ${low.toFixed(3)} | leg over-reach ${miss.toFixed(3)} @${mt.toFixed(2)} | snaps: ${bad.join(', ') || 'none'}`);
}
