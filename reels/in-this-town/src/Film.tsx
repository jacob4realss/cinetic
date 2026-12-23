// "In this town, everyone has a jetpack": 17.5 seconds at 60 fps.
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { fonts } from '../../kit';
import { buildWorld, drawCast, drawTown, World } from './scenes';

let r: THREE.WebGLRenderer | null = null;
let world: World | null = null;
/** one renderer, drawn into a 2D canvas; `blur` averages several instants inside the frame's open shutter */
const Town: React.FC<{ t: number; blur?: number; cast?: boolean }> = ({ t, blur = 1, cast }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const { width, height, fps } = useVideoConfig();
  useLayoutEffect(() => {
    if (!r) {
      r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
      world = buildWorld(r);
    }
    const d = window.devicePixelRatio || 1;
    const c = ref.current!;
    c.width = Math.round(width * d);
    c.height = Math.round(height * d);
    r.setSize(c.width, c.height, false);
    world!.camera.aspect = width / height;
    const g = c.getContext('2d')!;
    for (let i = 0; i < blur; i++) {
      if (cast) drawCast(world!, r);
      else drawTown(world!, t + (i / blur) * (0.5 / fps), r);
      g.globalAlpha = 1 / (i + 1);
      g.drawImage(r.domElement, 0, 0);
    }
  }, [t, width, height, blur, cast, fps]);
  return <canvas ref={ref} style={{ width, height }} />;
};

type Cap = { a: number; b: number; y: number; words: string; big?: boolean; x?: number };
const Y = '*';
const CAPS: Cap[] = [
  { a: 0.1, b: 0.9, y: 1450, words: 'IN THIS TOWN' },
  { a: 0.9, b: 2.4, y: 1450, words: 'EVERYONE HAS|A *JETPACK.' },
  { a: 5.15, b: 6.2, y: 1400, words: '*EXCEPT *ME.' },
  { a: 6.3, b: 7.75, y: 1400, words: 'I HAD TWO *ARMS.' },
  { a: 7.85, b: 8.7, y: 1400, words: 'SO I *TRAINED.' },
  { a: 8.75, b: 9.17, y: 235, words: '*HUSS!', big: true, x: -150 },
  { a: 9.17, b: 9.85, y: 265, words: '*HUSS!', big: true, x: 150 },
  { a: 11.38, b: 11.95, y: 1440, words: '*HUSS!', big: true },
  { a: 13.58, b: 14.35, y: 1440, words: '*HUSS!', big: true },
];
const Captions: React.FC<{ t: number }> = ({ t }) => (
  <>
    {CAPS.filter((c) => t >= c.a && t < c.b).map((c) => {
      const u = t - c.a;
      const s = 1 - Math.exp(-u * 13) * Math.cos(u * 22) * (c.big ? 0.5 : 0.22);
      // the big shouts shrink away instead of vanishing in one frame
      const out = c.big ? Math.min(1, (c.b - t) / 0.13) ** 0.7 : 1;
      const size = c.big ? 190 : 82;
      return (
        <div key={c.a} style={{ position: 'absolute', left: 0, right: 0, top: c.y, textAlign: 'center', fontFamily: fonts.inter, fontWeight: 850, fontSize: size, lineHeight: 1.12, letterSpacing: '-0.02em', wordSpacing: '0.09em', opacity: Math.min(1, 0.35 + u * 14) * out, transform: `translateX(${c.x ?? 0}px) scale(${s * (0.6 + 0.4 * out)}) rotate(${c.big ? -5 : 0}deg)`, WebkitTextStroke: `${size * 0.17}px #15130F`, paintOrder: 'stroke fill', filter: 'drop-shadow(0 6px 5px rgba(0,0,0,.28))' }}>
          {c.words.split('|').map((l) => (
            <div key={l}>{l.split(' ').map((w, i) => <span key={i} style={{ color: w.startsWith(Y) ? '#FFD32A' : '#FFFFFF' }}>{i ? ' ' : ''}{w.replace(Y, '')}</span>)}</div>
          ))}
        </div>
      );
    })}
  </>
);

export const FPS = 60;
export const duration = 1050;
export const Film: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{ background: '#6DB8EE' }}>
      <Town t={t} />
      <Captions t={t} />
    </AbsoluteFill>
  );
};

const NAMES: [string, number, number][] = [['GINGER', 125, 880], ['BIG T', 402, 880], ['BUN GIRL', 678, 880], ['THE MAYOR', 955, 880], ['KEVIN', 200, 1550], ['ME', 427, 1550], ['GRANDMA', 660, 1550], ['CAP KID', 875, 1550]];
export const CastSheet: React.FC = () => (
  <AbsoluteFill style={{ background: '#6DB8EE' }}>
    <Town t={0} cast />
    {NAMES.map(([n, x, y]) => (
      <div key={n} style={{ position: 'absolute', left: x - 200, width: 400, top: y, textAlign: 'center', fontFamily: fonts.inter, fontWeight: 850, fontSize: 40, letterSpacing: '-0.02em', color: '#FFF', WebkitTextStroke: '9px #15130F', paintOrder: 'stroke fill' }}>{n}</div>
    ))}
  </AbsoluteFill>
);
